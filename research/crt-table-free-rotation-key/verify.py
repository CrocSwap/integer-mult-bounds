"""Exact finite checks for the padded rotation and the transported repair key."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
import json
from pathlib import Path
import random
import sys

from key import Axis, Node, compile_row, repair_key
from rotation import Switch, rotation_toggle, schedule

PACKAGE = Path(__file__).resolve().parent
ROOT = PACKAGE.parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def load_source(name: str, relative: str):
    path = ROOT / relative
    specification = spec_from_file_location(name, path)
    module = module_from_spec(specification)
    sys.modules[name] = module
    specification.loader.exec_module(module)
    return module


def authenticate() -> None:
    manifest = json.loads((PACKAGE / "SOURCES.json").read_text())
    for row in manifest["files"]:
        if row["usage"] == "input":
            data = (ROOT / row["path"]).read_bytes()
            require(sha256(data).hexdigest() == row["sha256"], "changed source " + row["path"])


def reference_rotation(value: int, modulus: int, offset: int) -> int:
    return (value + offset) % modulus if value < modulus else value


def apply_axis(width: int, modulus: int, offset: int, value: int, rows: tuple) -> int:
    for switch in rows:
        bit = switch.target(width)
        toggle = rotation_toggle(switch, width, modulus, offset, value)
        if bit is not None:
            other = rotation_toggle(switch, width, modulus, offset, value ^ (1 << bit))
            require(toggle == other, "switch reads its own target bit")
            value ^= toggle << bit
        else:
            require(toggle == 0, "padding slot is not inactive")
    return value


def check_rotations() -> tuple[int, int]:
    count = 0
    for width in range(1, 6):
        rows = schedule(width + 1)
        require(len(rows) == 12 * (width + 1) - 3, "incorrect common schedule length")
        for modulus in range(2, (1 << width) + 1):
            for offset, value in product(range(modulus), range(1 << width)):
                expected = reference_rotation(value, modulus, offset)
                require(apply_axis(width, modulus, offset, value, rows) == expected,
                        "padded rotation mismatch")
                count += 1

    wide = 0
    for width in (31, 80, 129):
        limit = 1 << width
        rows = schedule(width)
        for modulus in (limit // 2 + 1, limit - 1, limit):
            for offset in (0, 1, modulus // 2, modulus - 1):
                for value in (0, 1, modulus - 2, modulus - 1, limit - 1):
                    end = apply_axis(width, modulus, offset, value, rows)
                    require(end == reference_rotation(value, modulus, offset), "wide rotation")
                    require(apply_axis(width, modulus, -offset % modulus, end, rows) == value,
                            "wide inverse")
                    wide += 1
    return count, wide


def check_single_touch_obstruction(width: int, modulus: int, offset: int) -> None:
    size = 1 << width
    destinations = [reference_rotation(x, modulus, offset) for x in range(size)]
    require(all(any((x ^ y) & (1 << bit) for x, y in enumerate(destinations))
                for bit in range(width)), "obstruction fixture leaves a bit unchanged")
    for order in permutations(1 << bit for bit in range(width)):
        prefix = 0
        counts = []
        for bit in order:
            prefix |= bit
            images = {(x & ~prefix) | (value & prefix) for x, value in enumerate(destinations)}
            counts.append(len(images))
        require(min(counts) < size, "one-touch schedule unexpectedly works")


def transported_node(placement) -> Node:
    widths = (4, 4, 5, 5)
    moduli = (11, 13, 17)
    end = sum(widths)
    axes = []
    for width, modulus in zip(widths[:3], moduli, strict=True):
        # Placement names bits from the MSB end. The middle field uses LSB indices.
        points = (placement.map_position(end - 1 - bit) for bit in range(width))
        positions = tuple(placement.length - placement.H - 1 - position for position in points)
        require(all(0 <= bit < placement.length - 3 * placement.H for bit in positions),
                "logical axis intersects the borrowed fields")
        axes.append(Axis(modulus, positions))
        end -= width
    return Node.compile(tuple(axes[:2]), tuple(axes[2:]))


def check_transported_rows(node: Node, y_bits: int) -> int:
    """Compare the full schedule against brute reconstruction on copied axes."""
    axis = node.right[0]
    rows = [compile_row((node,), switch) for switch in schedule(len(axis.positions))]
    inverse = pow(11, -1, 13)
    checked = 0
    for y in range(0, 1 << y_bits, 7):
        a, b = (axis.read(y) for axis in node.left)
        old = axis.read(y)
        left = 0
        if a < 11 and b < 13:
            left = next(k for k in range(143) if k % 11 == a and k * inverse % 13 == b)
        expected = reference_rotation(old, 17, left * pow(143, -1, 17) % 17)
        current = y
        for positions, source in rows:
            for position, toggle in zip(positions, source(current), strict=True):
                current ^= toggle << position
        require(axis.read(current) == expected, "incorrect transported rotation")
        allowed = sum(1 << position for position in axis.positions)
        require((y ^ current) & ~allowed == 0, "rotation changed a spectator")
        checked += 1
    return checked


def check_key(word, source, addresses) -> tuple[int, int]:
    bad = 0
    stale = 0
    for address in addresses:
        state = word.unpack(address)
        seen = []

        def live(y: int) -> tuple[int, ...]:
            result = source(y)
            seen.append(result)
            return result

        produced = word.run(state, source)
        target = word.ideal(state, source)
        require(repair_key(word, produced, live) == target, "incorrect full key")
        require(len(seen) == 3, "key did not issue exactly three current queries")
        require(word.good(produced) == word.good(state) == word.good(target),
                "guard class changed")
        if word.good(state):
            require(produced == target, "raw word disagrees at a good address")
        else:
            bad += 1
            frozen = source(produced[2])
            stale += repair_key(word, produced, lambda _: frozen) != target
    return bad, stale


def check_two_targets(word_type) -> tuple[int, int]:
    left = (Axis(3, (3, 10)),)
    right = (Axis(7, (0, 1, 2)), Axis(11, (4, 5, 6, 7)))
    node = Node.compile(left, right)
    switch = Switch(0, "pivot", 0)
    targets, source = compile_row((node,), switch)
    require(targets == (2, 7), "wrong simultaneous targets")
    selected, first_only = compile_row((node,), switch, frozenset((2,)))
    require(selected == (2,), "wrong color subset")
    for y in range(1 << 13):
        result = source(y)
        require(first_only(y) == result[:1], "color subset changed its switch")
        for position in targets:
            require(result == source(y ^ (1 << position)), "read another active target")
    check_mixed_width_endpoints(node)
    word = word_type(1, 3, 13, targets, 5)
    sample = random.Random(1823).sample(range(word.size), 2048)
    return check_key(word, source, sample)


def check_mixed_width_endpoints(node: Node) -> None:
    rows = tuple(compile_row((node,), switch) for switch in schedule(4))
    for entry in range(0, 1 << 13, 16):
        a = node.left[0].read(entry)
        left = a if a < 3 else 0
        first, second = node.right
        expected = (reference_rotation(first.read(entry), 7, left * pow(3, -1, 7) % 7),
                    reference_rotation(second.read(entry), 11, left * pow(21, -1, 11) % 11))
        y = entry
        for positions, source in rows:
            for position, toggle in zip(positions, source(y), strict=True):
                y ^= toggle << position
        require(tuple(axis.read(y) for axis in node.right) == expected,
                "mixed-width rotation or right-prefix inverse mismatch")


def main() -> None:
    authenticate()
    compact = load_source("compact", "research/crt-arbitrary-source-repair/verify.py")
    allocator = load_source("allocator", "research/crt-reservoir-placement/allocator.py")
    placement = allocator.Placement(18, 1, ((2, 3), (3, 4), (4, 5)))
    node = transported_node(placement)
    count, wide = check_rotations()
    check_single_touch_obstruction(3, 6, 3)
    check_single_touch_obstruction(4, 11, 5)
    y_bits = placement.length - 3 * placement.H
    transported = check_transported_rows(node, y_bits)
    switch = Switch(1, "shift", 3)
    targets, source = compile_row((node,), switch)
    word = compact.Word(1, 1, y_bits, targets, 5)
    bad, stale = check_key(word, source, range(word.size))
    bad_two, stale_two = check_two_targets(compact.Word)
    require(stale > 0 and stale_two > 0, "fixtures did not exercise negative controls")
    print(f"PASS padded={count} wide={wide} transported={transported} "
          f"keys={word.size} bad={bad} stale={stale} "
          f"two_target_keys=2048 two_target_bad={bad_two} two_target_stale={stale_two}")


if __name__ == "__main__":
    main()
