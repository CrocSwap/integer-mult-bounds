"""CRT weights, current-address control rows, and the retained repair-key word."""
from collections.abc import Callable
from dataclasses import dataclass
from math import prod

from rotation import Switch, rotation_toggle


@dataclass(frozen=True)
class Axis:
    modulus: int
    positions: tuple[int, ...]  # Logical least-significant bit first.

    def read(self, y: int) -> int:
        return sum(((y >> position) & 1) << bit
                   for bit, position in enumerate(self.positions))


@dataclass(frozen=True)
class Node:
    left: tuple[Axis, ...]
    right: tuple[Axis, ...]
    product: int
    weights: tuple[int, ...]
    inverse_prefixes: tuple[int, ...]

    @classmethod
    def compile(cls, left: tuple[Axis, ...], right: tuple[Axis, ...]) -> "Node":
        product = prod(axis.modulus for axis in left)
        prefix = 1
        weights = []
        for axis in left:
            complement = product // axis.modulus
            inverse = pow(complement, -1, axis.modulus)
            weights.append((prefix * complement * inverse) % product)
            prefix *= axis.modulus

        inverse_prefixes = []
        prefix = product
        for axis in right:
            inverse_prefixes.append(pow(prefix, -1, axis.modulus))
            prefix *= axis.modulus
        return cls(left, right, product, tuple(weights), tuple(inverse_prefixes))

    def reconstruct(self, y: int) -> int:
        current = tuple(axis.read(y) for axis in self.left)
        if any(value >= axis.modulus for value, axis in zip(current, self.left, strict=True)):
            return 0
        products = (value * weight for value, weight in zip(current, self.weights, strict=True))
        return sum(products) % self.product


def compile_row(
    nodes: tuple[Node, ...], switch: Switch, selected: frozenset[int] | None = None,
) -> tuple[tuple[int, ...], Callable[[int], tuple[int, ...]]]:
    """Return physical targets and a query for one color of a common switch row."""
    groups = []
    targets = []
    for node in nodes:
        active = []
        for axis, inverse in zip(node.right, node.inverse_prefixes, strict=True):
            width = len(axis.positions)
            bit = switch.target(width)
            if bit is None:
                continue
            position = axis.positions[bit]
            if selected is None or position in selected:
                targets.append(position)
                active.append((position, axis, inverse))
        if active:
            groups.append((node, tuple(active)))

    positions = tuple(sorted(targets))
    if len(positions) != len(set(positions)):
        raise ValueError("active targets must have disjoint physical positions")

    def source(y: int) -> tuple[int, ...]:
        bits = {}
        for node, active in groups:
            left = node.reconstruct(y)
            for position, axis, inverse in active:
                offset = (left * inverse) % axis.modulus
                bits[position] = rotation_toggle(
                    switch, len(axis.positions), axis.modulus, offset, axis.read(y),
                )
        return tuple(bits[position] for position in positions)

    return positions, source


def repair_key(word, state: tuple[int, int, int], source) -> tuple[int, int, int]:
    # Word.run implements the original modular updates, including cross-digit
    # carries on exceptional inputs. Both it and ideal read the current state.
    return word.ideal(word.run(state, source, inverse=True), source)
