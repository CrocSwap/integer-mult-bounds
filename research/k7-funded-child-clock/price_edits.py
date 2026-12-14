"""First-order source edits to the authenticated #8101 receipt and 192-bit price check."""

EDITS = {
    "receipt.py": (
        ("ORDINARY_DEBIT = Q(1411814, 2**20)",
         "DEBIT_8101 = Q(1411814, 2**20)\nORDINARY_DEBIT = Q(1411297, 2**20)"),
        ("CHILD_TARIFF = Q(3672423495, 1573357616)\nRECURSIVE_CLOCK_BUDGET = 2925",
         """TARIFF_8101 = Q(3672423495, 1573357616)
RECURSIVE_CLOCK_BUDGET = 2**24
CHILD_TARIFF = Q(6277647, 2690420) * Q(RECURSIVE_CLOCK_BUDGET, RECURSIVE_CLOCK_BUDGET - 1)
ENTRY_CLOCK_BITS = 47
TERMINAL_CLOCK_BITS = 16"""),
        ("""        # #8076: per-stage envelope grows by 3 per stage for CHILD_TARIFF 2401/1024.
        bound = 128 + 3 * len(heights) + 320 * sum(heights)""",
         """        # Pay for the new geometric sum separately at each terminal stage.
        bound = 128 + TERMINAL_CLOCK_BITS * len(heights) + 320 * sum(heights)"""),
        ("""        # #8076: charge the square of the new geometric child sum 2401 (+5 entry bits).
        bound = 40 + 22 + 16384 * sum(heights) + sum(additions)""",
         """        # The complete squared entry allowance includes the original 17 bits.
        bound = 40 + ENTRY_CLOCK_BITS + 16384 * sum(heights) + sum(additions)"""),
        ("""    assert contraction == Q(2924, 2925) and geometric_sum == RECURSIVE_CLOCK_BUDGET == 2925
    # Same five-bit entry and three-bit-per-stage terminal allowances as #8076/#8098.
    assert RECURSIVE_CLOCK_BUDGET < 8*376 and (Q(7, 10)*RECURSIVE_CLOCK_BUDGET)**2 < 2**22
    assert (Q(7, 10)*(RECURSIVE_CLOCK_BUDGET + 1))**2 >= 2**22""",
         """    contraction_8101 = mean16 / TARIFF_8101
    assert contraction_8101 == Q(2924, 2925) and 1 / (1 - contraction_8101) == 2925
    assert 2925 < 8*376 and (Q(7, 10)*2925)**2 < 2**22 <= (Q(7, 10)*2926)**2
    assert UNIT == 2**112
    assert CHILD_TARIFF == Q(8776786640896, 3761479565025) < TARIFF_8101
    assert contraction == Q(2**24 - 1, 2**24) and geometric_sum == RECURSIVE_CLOCK_BUDGET
    assert 2**(ENTRY_CLOCK_BITS - 1) <= (Q(7, 10)*geometric_sum)**2 < 2**ENTRY_CLOCK_BITS
    assert 376 * 2**(TERMINAL_CLOCK_BITS - 1) <= geometric_sum < 376 * 2**TERMINAL_CLOCK_BITS"""),
        ("assert CHILD_TARIFF/paid_tariff == Q(1755000, 1755131)",
         "assert TARIFF_8101/paid_tariff == Q(1755000, 1755131)"),
        ("(CHILD_TARIFF, 1411814)):", "(TARIFF_8101, 1411814), (CHILD_TARIFF, 1411297)):"),
        ("""    assert cost == 1374400932409 and premium == 1936482 and A == 4295020054
    assert early["log2_C"] == 125660246 and late["log2_B"] == 1374389410066""",
         """    assert cost == 1374400932167 and premium == 1936482 and A == 4295020053
    assert early["log2_C"] == 125660271 and late["log2_B"] == 1374389409824
    # Replay the predecessor and the two single-change controls from their own invoices.
    heights_8101 = (16096, 254464, 4023296, 63614464, 2079574939, 2147483647)
    assert TERMINAL.rank_logs == (*heights_8101[:4], heights_8101[4] - 1, heights_8101[5])
    kappa_8101 = Q(".003900866740647")
    cost_cap = 1374400932409
    from dataclasses import replace
    def comparison_cost(heights, rate, entry_bits, terminal_bits):
        profile = replace(TERMINAL, rank_logs=heights, kappa=rate)
        switch = activation(profile)
        surcharge = ceil((rate - ENTRY.kappa) * switch)
        entry_bound = 40 + entry_bits + 16384 * sum(ENTRY.rank_logs) + sum(early["binary_surcharges"])
        terminal_bound = 128 + terminal_bits * len(heights) + 320 * sum(heights)
        entry_cost = max(84500001, 1602 + 220 * ENTRY.complex_log + entry_bound)
        terminal_cost = max(84500001, 1602 + 220 * profile.complex_log + terminal_bound)
        return 1 + max(entry_cost + surcharge, terminal_cost)
    assert activation(replace(TERMINAL, rank_logs=heights_8101, kappa=kappa_8101)) == 4295020054
    assert comparison_cost(heights_8101, kappa_8101, 22, 3) == cost_cap
    height_only_cost = comparison_cost(TERMINAL.rank_logs, kappa_8101, 22, 3)
    tariff_only_cost = comparison_cost(heights_8101, TERMINAL.kappa, ENTRY_CLOCK_BITS, TERMINAL_CLOCK_BITS)
    assert height_only_cost == cost_cap - 320 and tariff_only_cost == cost_cap + 78
    assert comparison_cost(TERMINAL.rank_logs, TERMINAL.kappa, ENTRY_CLOCK_BITS, TERMINAL_CLOCK_BITS) == cost == cost_cap - 242"""),
        ("== (2146006033, 52367)", """== (2146003459, 52367)
    ordinary_8101 = kappa_8101 + Q(5, TERMINAL.positive_stop_denominator)
    assert ceil(DEBIT_8101 / (BINARY_C - ordinary_8101)) == 2146006033
    assert ceil(DEBIT / (GAUSSIAN_C - ordinary_8101)) == 52367"""),
        ("""    gain = TERMINAL.kappa - paid8098
    assert TERMINAL.kappa == Q(".003900866740647")""",
         """    gain = TERMINAL.kappa - kappa_8101
    assert TERMINAL.kappa == Q(".003900866740876")"""),
        ("    assert gain == Q(4391479, 10**15)",
         """    assert kappa_8101 - paid8098 == Q(4391479, 10**15)
    assert gain == Q(229, 10**15)"""),
        ("    same_budget_ceiling = guarded_ordinary(ORDINARY_DEBIT)",
         """    same_budget_ceiling = guarded_ordinary(DEBIT_8101)
    predecessor_ceiling = guarded_ordinary(DEBIT_8101, heights_8101)
    height_only_ceiling = guarded_ordinary(DEBIT_8101, TERMINAL.rank_logs)
    tariff_only_ceiling = guarded_ordinary(ORDINARY_DEBIT, heights_8101)"""),
        ("    assert new_ceiling <= TERMINAL.kappa + grid",
         """    assert same_budget_ceiling < kappa_8101 < height_only_ceiling < predecessor_ceiling <= kappa_8101 + grid
    assert predecessor_ceiling < TERMINAL.kappa < new_ceiling < tariff_only_ceiling <= TERMINAL.kappa + grid
    assert new_ceiling <= TERMINAL.kappa + grid"""),
        ("        previous_rate=str(paid8098),",
         """        previous_rate=str(kappa_8101),
        previous_8101_rate=str(kappa_8101),
        previous_8098_paid_rate=str(paid8098),
        previous_8101_complete_log2_C=cost_cap,
        height_only_complete_log2_C=height_only_cost,
        tariff_only_complete_log2_C=tariff_only_cost,
        height_only_guarded_ceiling=str(height_only_ceiling),
        tariff_only_guarded_ceiling=str(tariff_only_ceiling),
        predecessor_guarded_ceiling=str(predecessor_ceiling),
        guarded_ceiling=str(new_ceiling),"""),
        ("""        ordinary_entry_clock_extra=5,
        ordinary_terminal_clock_extra=3 * len(TERMINAL.rank_logs),""",
         """        ordinary_entry_clock_extra=ENTRY_CLOCK_BITS - 17,
        ordinary_entry_clock_bits=ENTRY_CLOCK_BITS,
        ordinary_terminal_clock_bits_per_stage=TERMINAL_CLOCK_BITS,
        ordinary_terminal_clock_extra=TERMINAL_CLOCK_BITS * len(TERMINAL.rank_logs),"""),
    ),
    "independent_price.py": (
        ("    for candidate, tick in ((tariff, 1412105), (tighter, 1411929), (paid_tariff, 1411927), (wide_tariff, 1411814)):",
         """    clock_sum = 2**24
    new_contraction = Q(clock_sum - 1, clock_sum)
    new_tariff = mean16 / new_contraction
    assert new_tariff == Q(8776786640896, 3761479565025) < wide_tariff
    assert 1 / (1 - new_contraction) == clock_sum
    assert 2**46 <= (Q(7, 10) * clock_sum)**2 < 2**47
    assert 376 * 2**15 <= clock_sum < 376 * 2**16
    for candidate, tick in ((tariff, 1412105), (tighter, 1411929), (paid_tariff, 1411927), (wide_tariff, 1411814), (new_tariff, 1411297)):"""),
        ('"1411927", "1411814", "2^20", flush=True)', '"1411927", "1411814", "1411297", "2^20", flush=True)'),
        ('    assert TERMINAL.kappa == Q(".003900866740647")',
         """    kappa_8101 = Q(".003900866740647")
    assert TERMINAL.kappa == Q(".003900866740876") == kappa_8101 + Q(229, 10**15)
    # Independent directed guard recurrence using integer floor at each intermediate stage.
    def ceiling(tick, heights):
        debit = Q(tick, 2**20)
        previous = Q(0)
        for height in heights:
            cap = min(TERMINAL.eta, (249 * (BINARY_C - debit / height) + previous) / 250)
            previous = Q((cap * 10**21).__floor__() - 1, 10**21)
        return cap - Q(5, TERMINAL.positive_stop_denominator)
    heights = TERMINAL.rank_logs
    previous_heights = (*heights[:4], heights[4] + 1, heights[5])
    grid = Q(1, 10**15)
    assert kappa_8101 < ceiling(1411814, heights) <= ceiling(1411814, previous_heights) <= kappa_8101 + grid
    assert ceiling(1411814, previous_heights) < TERMINAL.kappa
    assert TERMINAL.kappa < ceiling(1411297, heights) <= ceiling(1411297, previous_heights) <= TERMINAL.kappa + grid"""),
    ),
}
