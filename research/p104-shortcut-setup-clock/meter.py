"""Meter the fixed #8089 producer and receiver with the pinned WASI image."""

from argparse import ArgumentParser
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import runpy
import sys

PACKAGE = Path(__file__).resolve().parent
REPO = PACKAGE.parents[1]
SOURCE = REPO / "research/p104-shortcut-eta-target"
PORTABLE = REPO / "research/frequency-weighted-native-multiplier/portable"
GUEST_MODULES = ("compiler_state.py", "tape_directory.py", "consumer.py", "fixed_directory.py")


def rebuild(work):
    _, runtime = runpy.run_path(str(SOURCE / "install.py"))["build"](work / "source")
    return runtime


def runtime_image(runtime):
    paths = sorted(path for path in runtime.rglob("*") if path.is_file())
    if len(paths) != 107 or any(path.is_symlink() for path in paths):
        raise ValueError("Unexpected fixed runtime inventory")
    return {path.relative_to(runtime).as_posix(): path.read_bytes() for path in paths}


def directory_receipt():
    return json.loads((SOURCE / "DIRECTORY.json").read_bytes())


def prepare_meter(wasm, archive):
    from wasmtime import Config, Engine, Module, _bindings

    if version("wasmtime") != "38.0.0" or not __debug__:
        raise ValueError("Use Wasmtime 38.0.0 and Python with assertions enabled")
    sys.path.insert(0, str(PORTABLE))
    try:
        support = runpy.run_path(str(PORTABLE / "run.py"))
    finally:
        sys.path.pop(0)
    blob = support["verified"](wasm.read_bytes(), support["WASM"])
    lib = support["library"](archive)
    code = support["catalogue"](blob)
    opcodes, depth, free = support["census"](blob)
    shape = (depth, free, code["max_locals"], code["max_params"], code["max_results"],
             code["max_body_bytes"], sum(opcodes.values()))
    assert shape == (284, 274, 187, 18, 1, 106184, 2665134)
    config = Config()
    config.consume_fuel = True
    config.strategy = "cranelift"
    _bindings.wasmtime_config_cranelift_nan_canonicalization_set(config.ptr(), True)
    engine = Engine(config)
    return support, engine, Module(engine, blob), lib, code, depth, free


def flights(inputs, work, support, engine, module, lib):
    seeds = {"/machine/" + name: data for name, data in inputs.items()}
    seeds.update({"/compiler/" + name: (PORTABLE / name).read_bytes() for name in GUEST_MODULES})
    seeds["/compiler/target_flight.py"] = (PACKAGE / "target_flight.py").read_bytes()
    expected = directory_receipt()
    flight = support["flight"]
    issuer, producer = flight(
        engine, module, lib, seeds | {"/flight/mode": b"producer"}, "target_flight", (),
    )
    dag = bytes(issuer.files["/tmp/target.dag"])
    del issuer
    digest = sha256(dag).hexdigest()
    if digest != expected["emitter"]["directory_sha256"]:
        raise ValueError("Guest producer differs from #8089's native directory")
    (work / "installed-native.dag").write_bytes(dag)
    census = support["inspect"](work / "installed-native.dag")
    assert census["records"] == expected["emitter"]["directory_records"]
    assert census["bytes"] == expected["emitter"]["directory_bytes"]

    receiver_inputs = seeds | {"/flight/mode": b"receiver", "/machine/installed-native.dag": dag}
    consumer, receiver = flight(engine, module, lib, receiver_inputs, "target_flight", ())
    linked = support["machine_files"](consumer)
    assert linked["installed-native.dag"] == dag
    emitted_files = set(GUEST_MODULES) - {"consumer.py"}
    assert set(linked) == set(inputs) | emitted_files | {"installed-native.dag"}
    for name in ("grades.py", "raw_binary_stage.py", "strong_binary.py"):
        assert sha256(linked[name]).hexdigest() == expected["receiver"]["linked_source_sha256"][name]
    return producer, receiver, census, digest, support["signature"](linked)


def meter(wasm, archive, work):
    work.mkdir(parents=True, exist_ok=False)
    inputs = runtime_image(rebuild(work))
    support, engine, module, lib, code, depth, free = prepare_meter(wasm, archive)
    producer, receiver, census, digest, linked_digest = flights(
        inputs, work, support, engine, module, lib,
    )
    local = sum(support["local_time_bound"](stage, code, depth, free) for stage in (producer, receiver))
    full = sum(support["time_bound"](stage, code, depth) for stage in (producer, receiver))
    receipt = {
        "module": code, "max_depth": depth, "max_free_segment": free,
        "producer": producer, "receiver": receiver,
        "directory": census, "directory_sha256": digest,
        "runtime_sha256": support["signature"](inputs),
        "runtime_bytes": sum(map(len, inputs.values())),
        "guest_adapter_sha256": sha256((PACKAGE / "target_flight.py").read_bytes()).hexdigest(),
        "linked_sha256": linked_digest,
        "local_transitions": str(local), "full_store_transitions": str(full),
    }
    (work / "clock.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(f"PASS_PORTABLE_SETUP_CLOCK local < 2^{local.bit_length()}, full store < 2^{full.bit_length()}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--wasm", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    arguments = parser.parse_args()
    meter(arguments.wasm, arguments.archive, arguments.work)
