"""Check the fixed setup invoice or rebuild the native comparison."""

from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
import sys
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

from meter import GUEST_MODULES, PACKAGE, PORTABLE, SOURCE, directory_receipt, rebuild, runtime_image

WASM_SHA256 = "e5dc5a398b07b54ea8fdb503bf68fb583d533f10ec3f930963e02b9505f7a763"
HEIGHTS = [[3000, 3080, 1024], [8192, 106000, 1681001, 85406]]


def read_clock():
    return json.loads((PACKAGE / "CLOCK.json").read_bytes())


def totals(clock, reference):
    code = clock["module"]
    assert code["sha256"] == WASM_SHA256
    shape = (code["bytes"], code["max_body_bytes"], code["max_locals"],
             code["max_params"], code["max_results"])
    assert shape == (26267204, 106184, 187, 18, 1)
    depth, free = clock["max_depth"], clock["max_free_segment"]
    assert (depth, free) == (284, 274)
    assert clock["guest_adapter_sha256"] == sha256((PACKAGE / "target_flight.py").read_bytes()).hexdigest()

    expected = reference["emitter"]
    assert clock["directory_sha256"] == expected["directory_sha256"]
    census = clock["directory"]
    assert census["records"] == expected["directory_records"]
    assert census["bytes"] == expected["directory_bytes"]
    assert census["largest_integer_bits"] < 4096 and census["largest_key_bytes"] <= 28
    assert census["edges"] < 2**23 and census["bytes"] < 2**26

    produced = json.loads(clock["producer"]["result"])
    assert produced == {"heights": HEIGHTS, "records": expected["directory_records"]}
    linked = reference["receiver"]
    ordinary = [[row["height"], row["owner_bits"]] for row in linked["ordinary_receivers"]]
    positive = [[row["height"], row["carrier_bits"], row["owner_bits"]]
                for row in linked["positive_suppliers"]]
    received = json.loads(clock["receiver"]["result"])
    assert received == {"ordinary": ordinary, "positive": positive, "getters": 7}

    pricing = runpy.run_path(str(PORTABLE / "verify_receipt.py"))
    stages = (clock["producer"], clock["receiver"])
    assert all(0 < stage["fuel"] < 2**40 for stage in stages)
    assert all(0 < stage["host_calls"] < 2**16 for stage in stages)
    local = sum(pricing["local_time_bound"](stage, code, depth, free) for stage in stages)
    full = sum(pricing["time_bound"](stage, code, depth) for stage in stages)
    assert str(local) == clock["local_transitions"] and local < 2**113
    assert str(full) == clock["full_store_transitions"] and full < 2**142
    return local, full


def check_clock():
    clock, reference = read_clock(), directory_receipt()
    local, full = totals(clock, reference)
    for phase, field, bad in (
        ("producer", "fuel", 2**40),
        ("receiver", "host_calls", 2**16),
        ("producer", "result", '{"heights":[],"records":0}'),
        ("receiver", "result", '{"ordinary":[],"positive":[],"getters":6}'),
    ):
        damaged = deepcopy(clock)
        damaged[phase][field] = bad
        try:
            totals(damaged, reference)
        except AssertionError:
            continue
        raise AssertionError(f"Accepted changed {phase} {field}")
    print(f"PASS_FIXED_SETUP_INVOICE local={local} full_store={full}; four controls rejected")


def tree_digest(blobs):
    return sha256(
        b"".join(name.encode() + b"\x00" + digest for name, digest in sorted(blobs.items()))
    ).hexdigest()


def check_images(inputs, clock, reference):
    blobs = {name: sha256(data).digest() for name, data in inputs.items()}
    assert tree_digest(blobs) == clock["runtime_sha256"]
    assert sum(map(len, inputs.values())) == clock["runtime_bytes"]

    for name in GUEST_MODULES:
        if name != "consumer.py":
            blobs[name] = sha256((PORTABLE / name).read_bytes()).digest()
    for name in ("grades.py", "raw_binary_stage.py", "strong_binary.py"):
        blobs[name] = bytes.fromhex(reference["receiver"]["linked_source_sha256"][name])
    blobs["installed-native.dag"] = bytes.fromhex(clock["directory_sha256"])
    assert tree_digest(blobs) == clock["linked_sha256"]


def check_native():
    clock, reference = read_clock(), directory_receipt()
    with TemporaryDirectory(prefix="shortcut-setup-native-") as temp:
        work = Path(temp)
        inputs = runtime_image(rebuild(work))
        check_images(inputs, clock, reference)
        run = subprocess.run(
            [sys.executable, "-IB", str(SOURCE / "check_receiver.py"), "run", str(work / "source")],
            check=True, capture_output=True, text=True, timeout=150,
        )
    assert json.loads(run.stdout) == reference
    print("PASS_NATIVE_BYTE_COMPARISON_AND_RECEIVER_CONTROLS", clock["directory_sha256"])


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("clock", "native"))
    args = parser.parse_args()
    if args.mode == "clock":
        check_clock()
    else:
        check_native()
