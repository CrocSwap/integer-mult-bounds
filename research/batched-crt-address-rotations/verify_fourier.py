#!/usr/bin/env python3
"""Check the fixed-pair Fourier schedule and occupied-fiber return."""

from cmath import exp
from math import pi, sin, sqrt


def require(condition, context):
    if not condition:
        raise ValueError(context)


def reverse_bits(value, width):
    result = 0
    for bit in range(width):
        result = (result << 1) | ((value >> bit) & 1)
    return result


def dif_schedule(size):
    schedule = []
    for power in range(size.bit_length() - 1, 0, -1):
        length = 1 << power
        half = length // 2
        for start in range(0, size, length):
            for j in range(half):
                schedule.append((start + j, start + j + half, j * (size // length)))
    return schedule


def monomial(power, size):
    coefficients = [0] * (size // 2)
    power %= size
    coefficients[power % (size // 2)] = 1 if power < size // 2 else -1
    return coefficients


def shift(coefficients, power, size):
    shifted = [0] * (size // 2)
    for index, value in enumerate(coefficients):
        destination = (index + power) % size
        signed = value if destination < size // 2 else -value
        shifted[destination % (size // 2)] = signed
    return shifted


def check_exact_dif():
    checked = 0
    for height in range(1, 7):
        size = 1 << height
        schedule = dif_schedule(size)
        for column in range(size):
            values = [[0] * (size // 2) for _ in range(size)]
            values[column][0] = 1
            for i, j, power in schedule:
                left = values[i]
                right = values[j]
                values[i] = [a + b for a, b in zip(left, right, strict=True)]
                diff = [a - b for a, b in zip(left, right, strict=True)]
                values[j] = shift(diff, power, size)
            for row, value in enumerate(values):
                frequency = reverse_bits(row, height)
                require(value == monomial(frequency * column, size), ("DIF entry", size, row, column))
                checked += 1
    return checked


def phase(turns):
    return exp(2j * pi * turns)


def apply_dif(values, schedule, size, adjoint):
    calls = reversed(schedule) if adjoint else schedule
    for i, j, power in calls:
        rotation = phase(power / size)
        left = values[i]
        right = values[j]
        if adjoint:
            right *= rotation.conjugate()
        values[i] = (left + right) / sqrt(2)
        values[j] = (left - right) / sqrt(2)
        if not adjoint:
            values[j] *= rotation


def make_chirp_gates(modulus, size, scale, reversed_frequency):
    width = size.bit_length() - 1
    gates = []
    for row in range(size):
        freq = reverse_bits(row, width) if reversed_frequency else row
        z = sum(
            phase(-shift * shift / (2 * modulus) + freq * shift / size)
            for shift in range(1 - modulus, modulus)
        ) * scale / sqrt(modulus)
        require(abs(z) < 0.5, ("scaled chirp", modulus, row, z))
        gates.append((z, sqrt(1 - abs(z) ** 2)))
    return gates


def apply_chirp_unitary(values, schedule, gates, boundary, adjoint):
    size = len(gates)
    for i, coeff in enumerate(boundary):
        values[i] *= coeff.conjugate() if adjoint else coeff
    apply_dif(values, schedule, size, False)
    for i, (z, complement) in enumerate(gates):
        if adjoint:
            z = z.conjugate()
        left = values[i]
        right = values[size + i]
        values[i] = z * left + complement * right
        values[size + i] = complement * left - z.conjugate() * right
    apply_dif(values, schedule, size, True)
    for i, coeff in enumerate(boundary):
        values[i] *= coeff.conjugate() if adjoint else coeff


def reflect(values, start, end):
    for i in range(start, end):
        values[i] = -values[i]


def apply_amplified(values, modulus, schedule, gates, boundary, rounds, adjoint):
    if not adjoint:
        apply_chirp_unitary(values, schedule, gates, boundary, False)
    for _ in range(rounds):
        if not adjoint:
            reflect(values, 0, modulus)
        apply_chirp_unitary(values, schedule, gates, boundary, True)
        reflect(values, modulus, len(values))
        apply_chirp_unitary(values, schedule, gates, boundary, False)
        if adjoint:
            reflect(values, 0, modulus)
    if adjoint:
        apply_chirp_unitary(values, schedule, gates, boundary, True)


def chi(value, modulus):
    return phase((value * value + (modulus % 2) * value) / (2 * modulus))


def fourier_reference(values):
    modulus = len(values)
    return [
        sum(value * phase(i * j / modulus) for j, value in enumerate(values)) / sqrt(modulus)
        for i in range(modulus)
    ]


def embed(index, bit_positions):
    return sum(((index >> j) & 1) << pos for j, pos in enumerate(bit_positions))


def check_four_fibers(modulus):
    width = (modulus - 1).bit_length()
    padded = 1 << width
    size = 2 * padded
    rounds = 64
    scale = sin(pi / (4 * rounds + 2))
    schedule = dif_schedule(size)
    gates = make_chirp_gates(modulus, size, scale, True)
    boundary = [phase(i * i / (2 * modulus)) for i in range(modulus)]
    spectrum = fourier_reference([chi(i, modulus).conjugate() for i in range(modulus)])
    address_bits = tuple(range(0, width + 2, 2)) + tuple(range(1, width + 2, 2))
    current = [complex((i % 7) - 2, (2 * i % 11) - 4) for i in range(4 * padded)]
    expected = current.copy()
    max_error = 0.0

    for fiber in range(4):
        mask = fiber * padded
        physical = [embed(i ^ mask, address_bits) for i in range(4 * padded)]
        for i, j, _ in schedule:
            bit = (i ^ j).bit_length() - 1
            require(physical[i] ^ physical[j] == 1 << address_bits[bit], "nonphysical FFT pair")
        for i in range(size):
            require(physical[i] ^ physical[size + i] == 1 << address_bits[-1], "nonphysical chirp pair")
        workspace = [current[address] for address in physical]
        target = fourier_reference(workspace[:modulus])
        for i, value in enumerate(target):
            expected[physical[i]] = value

        for i in range(modulus):
            workspace[i] *= chi(-i, modulus)
        apply_amplified(workspace, modulus, schedule, gates, boundary, rounds, False)
        for i in range(modulus):
            workspace[i] *= spectrum[i]
        apply_amplified(workspace, modulus, schedule, gates, boundary, rounds, True)
        for i in range(modulus):
            workspace[i] *= chi(i, modulus)
        for i, address in enumerate(physical):
            current[address] = workspace[i]
            max_error = max(max_error, abs(current[address] - expected[address]))
        require(max_error < 1e-9, ("Fourier or occupied return error", modulus, fiber, max_error))
    return len(current), max_error


def check_frequency_control():
    modulus = 3
    size = 8
    scale = sin(pi / 258)
    schedule = dif_schedule(size)
    source = [2 + 1j, -1 + 2j, 4 - 3j] + [0j] * (2 * size - modulus)
    boundary = [phase(i * i / (2 * modulus)) for i in range(modulus)]
    expected = [v * scale for v in fourier_reference(source[:modulus])]
    errors = []
    for reversed_frequency in (True, False):
        output = source.copy()
        gates = make_chirp_gates(modulus, size, scale, reversed_frequency)
        apply_chirp_unitary(output, schedule, gates, boundary, False)
        errors.append(max(abs(a - b) for a, b in zip(output[:modulus], expected, strict=True)))
    require(errors[0] < 1e-12 and errors[1] > 1e-4, ("wrong frequency control", errors))


def main():
    entries = check_exact_dif()
    results = [check_four_fibers(a) for a in (2, 3, 4, 5, 6, 7, 8, 9)]
    check_frequency_control()
    count = sum(count for count, _ in results)
    error = max(error for _, error in results)
    print(f"Exact bit-reversed Fourier entries: {entries}")
    print(f"Four-fiber checks: {count} positions, maximum numerical error {error:.3g}")
    print("PASS_FOUR_FIBER_FOURIER")


if __name__ == "__main__":
    main()
