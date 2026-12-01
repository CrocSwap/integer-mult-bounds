"""Target-independent bit switches for a padded cyclic rotation."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Switch:
    interval: int
    phase: str
    bit: int

    def target(self, width: int) -> int | None:
        if self.phase == "pivot":
            return width - 1
        limit = width if self.phase in ("shift", "unshift") else width - 1
        return self.bit if self.bit < limit else None


def schedule(width: int) -> tuple[Switch, ...]:
    """Use this common schedule for all axis widths at most width."""
    high_to_low = range(width - 1, -1, -1)
    phases = (
        ("shift", high_to_low),
        ("fold", range(width - 2, -1, -1)),
        ("pivot", range(1)),
        ("unfold", range(width - 1)),
        ("unshift", high_to_low),
    )
    return tuple(Switch(interval, phase, bit)
                 for interval in range(3) for phase, bits in phases for bit in bits)


def addition_toggle(value: int, offset: int, bit: int) -> int:
    """Descent in bit order leaves the input lower bits at their old values."""
    mask = (1 << bit) - 1
    carry = (value & mask) + (offset & mask) > mask
    return ((offset >> bit) & 1) ^ carry


def reversal_toggle(
    switch: Switch, width: int, value: int, start: int, stop: int,
) -> int:
    target = switch.target(width)
    if target is None or stop - start <= 1:
        return 0

    center = (start + stop) // 2
    negation = (start + stop) % 2 == 1
    if switch.phase == "shift":
        return addition_toggle(value, -center, target)
    if switch.phase == "unshift":
        return addition_toggle(value, center, target)
    if switch.phase in ("fold", "unfold"):
        lower = value & ((1 << target) - 1)
        enabled = not negation or lower != 0
        return ((value >> (width - 1)) & 1) & enabled

    pivot = 1 << (width - 1)
    low = value & (pivot - 1)
    if negation and low == 0:
        return 0
    fixed = 0 if not negation else (low & -low).bit_length()
    folded_mask = pivot - (1 << fixed)
    modulus_mask = (pivot << 1) - 1
    first = (center + low) & modulus_mask
    second = (center + (pivot | (low ^ folded_mask))) & modulus_mask
    return int(start <= first < stop and start <= second < stop)


def rotation_toggle(
    switch: Switch, width: int, modulus: int, offset: int, value: int,
) -> int:
    if offset == 0:
        return 0
    intervals = ((0, modulus), (0, offset), (offset, modulus))
    start, stop = intervals[switch.interval]
    return reversal_toggle(switch, width, value, start, stop)
