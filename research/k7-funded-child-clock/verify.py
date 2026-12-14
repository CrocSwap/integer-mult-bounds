"""Regenerate the two-price certificate and exercise the installed signed programs."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from runpy import run_path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "p104-k7-31bit-wide-datum"
PROFILE = run_path(str(HERE / "profile.py"))
PIN = "ee4b27b01287119fc89582f1c36b7dcda678e140"
SCOPES = ("reference", "price", "calendar", "raw", "exterior", "nested", "product", "setup")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def authenticate():
    inputs = json.loads((HERE / "SOURCES.json").read_text())["files"]
    for row in inputs:
        if row["usage"] == "input":
            path = HERE.parents[1] / row["path"]
            assert path.resolve() == path and digest(path) == row["sha256"], path
    source = run_path(str(BASE / "verify.py"))
    source["authenticate"]()
    return source


def edit(path, pairs):
    text = path.read_text()
    for old, new in pairs:
        if text.count(old) != 1:
            raise ValueError(f"Nonunique edit in {path.name}: {old!r}")
        text = text.replace(old, new, 1)
    if path.suffix == ".py":
        compile(text, path.name, "exec")
    return text


def apply(peer, runtime, scratch):
    """Start from the authenticated #8101 assembly in disposable storage."""
    assert digest(runtime / "installations.py") == PROFILE["OLD_IMAGE"]
    proposed = edit(runtime / "installations.py", PROFILE["SELECTOR"]).encode()
    assert sha256(proposed).hexdigest() == PROFILE["NEW_IMAGE"]
    overlay = run_path(str(HERE / "price_edits.py"))["EDITS"]
    overlay.update({
        "check_stage_seam.py": PROFILE["SEAM"],
        "check_ordinary_floor.py": ((PROFILE["OLD"], PROFILE["NEW"]),),
        "runtime.patch": PROFILE["SELECTOR"],
    })
    changed = {}
    for name, pairs in overlay.items():
        path = peer / name
        before = digest(path)
        path.write_text(edit(path, pairs))
        changed[name] = {"before": before, "after": digest(path)}
    manifest = peer / "SOURCES.json"
    before = digest(manifest)
    data = json.loads(manifest.read_bytes())
    assert data["runtime_images"]["installations.py"]["after"] == PROFILE["OLD_IMAGE"]
    assert data["local_sources"]["runtime.patch"] == changed["runtime.patch"]["before"]
    data["runtime_images"]["installations.py"]["after"] = PROFILE["NEW_IMAGE"]
    data["local_sources"]["runtime.patch"] = changed["runtime.patch"]["after"]
    manifest.write_text(json.dumps(data, indent=2) + "\n")
    changed["SOURCES.json"] = {"before": before, "after": digest(manifest)}
    census = scratch / "check_installed.py"
    census.write_text(edit(BASE / "source/wide/check_installed.py", PROFILE["CENSUS"]))
    return dict(predecessor=PIN, changed=changed, census=digest(census),
                baseline_image=PROFILE["OLD_IMAGE"], installed_image=PROFILE["NEW_IMAGE"],
                sparse_dispatch=digest(HERE / "sparse_seam.py"))


def files(root):
    return {str(p.relative_to(root)): digest(p) for p in root.rglob("*") if p.is_file()}


def execute(mode, scratch, source):
    env = dict(os.environ, **source["THREAD_ENV"], TMPDIR=str(scratch))
    peer = source["prepare"](scratch, env)
    original = scratch / "original"
    source["install"](peer, original, env)

    def call(script, *args, capture=False):
        return source["python"](script, *args, env=env, capture=capture)

    def dispatch(runtime):
        call(HERE / "sparse_seam.py", peer / "check_stage_seam.py", runtime)

    if mode == "reference":
        shutil.copyfile(BASE / "RESULT.json", peer / "RESULT.json")
        call(peer / "verify.py", "price")
        dispatch(original)
        return
    assembly = apply(peer, original, scratch)
    runtime = scratch / "candidate"
    call(peer / "bootstrap.py", runtime)
    assert digest(runtime / "installations.py") == PROFILE["NEW_IMAGE"]
    old, new = files(original), files(runtime)
    assert old.keys() == new.keys()
    assert {name for name in old if old[name] != new[name]} == {"installations.py"}
    assembly["runtime_inventory"] = new
    if mode == "generate":
        result = json.loads(call(peer / "receipt.py", runtime, capture=True))
        for name, value in (("RESULT.json", result), ("ASSEMBLY.json", assembly)):
            (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
        return
    assert assembly == json.loads((HERE / "ASSEMBLY.json").read_bytes())
    if mode == "price":
        audit = json.loads(call(HERE / "independent.py", original, runtime, HERE / "RESULT.json", capture=True))
        assert audit == json.loads((HERE / "INDEPENDENT.json").read_bytes())
        assert audit["fixed_domain_infimum_gap_1e18_interval"][0] > 0
        assert audit["limit_tariff_gap_1e18_interval"][1] < 0
        print(audit["status"], audit["booked_gain"], digest(HERE / "INDEPENDENT.json"), flush=True)
        shutil.copyfile(HERE / "RESULT.json", peer / "RESULT.json")
        call(peer / "verify.py", "price")
    elif mode == "calendar":
        for name in ("check_calendar", "check_ownership", "check_cutoff"):
            call(peer / (name + ".py"), runtime)
        dispatch(runtime)
        call(peer / "check_ordinary_floor.py", runtime)
    elif mode == "setup":
        call(peer.parent / "tiered-native-multiplier/check_serial_setup.py")
        call(peer / "check_wide_setup.py")
        call(peer / "check_w5664.py", runtime)
        stock = scratch / "stock"
        stock.mkdir()
        call(scratch / "check_installed.py", "--profile", "funded", "--runtime", runtime,
             "--portable", peer / "portable", "--scratch", stock)
    else:
        assert mode in ("raw", "exterior", "nested", "product")
        call(peer / "verify.py", mode)


def main():
    if sys.version_info[:2] != (3, 12) or not __debug__:
        raise RuntimeError("Requires CPython 3.12 with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=(*SCOPES, "generate"))
    mode = parser.parse_args().mode
    source = authenticate()
    with TemporaryDirectory(prefix="k7-funded-") as temp:
        scratch = Path(temp).resolve()
        source["reserve"](scratch)
        execute(mode, scratch, source)
    print("PASS_K7_FUNDED", mode, digest(HERE / "RESULT.json"))


if __name__ == "__main__":
    main()
