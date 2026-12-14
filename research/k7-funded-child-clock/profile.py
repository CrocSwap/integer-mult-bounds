"""Single selector change and matching dispatch controls on the #8101 image."""

OLD = "2079574939"
NEW = "2079574938"
OLD_K = ".003900866740647"
NEW_K = ".003900866740876"
OLD_IMAGE = "0cfb91c5370244bcb7a0781a8f19ab7da878f545caebe695d64aa5d540506821"
NEW_IMAGE = "23c8a77033c8e8ab44f961c6c5012a6d791488a28262f591cd9890210b157b6e"
SELECTOR = ((OLD, NEW), (OLD_K, NEW_K))
CENSUS = (*SELECTOR, (OLD_IMAGE, NEW_IMAGE), ('"wide":', '"funded":'),
          ('overhead == 137606729728 < 2**41', 'overhead == 137606729728 < 2**40'))

SEAM = (
    *SELECTOR,
    ("ORDINARY = Q(1411814, 2**20)  # N>=16, paid 2925 child sum and full reserve",
     "WIDE = Q(1411814, 2**20)\n    ORDINARY = Q(1411297, 2**20)"),
    ("TOTAL = 1374400932409", "TOTAL = 1374400932167"),
    ("same_budget = ordinary_upper(OLD_RANKS)", "same_budget = ordinary_upper(OLD_RANKS, debit=WIDE)"),
    ("128 + 3 * len(ranks)", "128 + 16 * len(ranks)"),
    ("logB == 1374389410066", "logB == 1374389409824"),
    ("125660246 + conversion, late) == TOTAL", "125660271 + conversion, late) == TOTAL"),
    ("125660246 + conversion, late) > cap", "125660271 + conversion, late) > cap"),
    ("(None, 15776, 16748, 16814, 71886, 307)", "(None, 97760, 152711, 158344, 678326, 2895)"),
    # The cap is now tighter than the prefix constraint by exactly one unit.
    ("    controls = [", """    wide_ranks = at(4, 1)
    assert ordinary_upper(wide_ranks, debit=WIDE) - 5*STOP < TERMINAL.kappa
    assert ordinary_upper(wide_ranks, debit=WIDE) - 5*STOP > Q(".003900866740647")
    assert TOTAL + 320 == 1374400932409 + 78
    require_funding(ranks, TERMINAL.complex_log, debit=ORDINARY + Q(1, 2**20))
    def funded_prefix(proposed):
        resource_receipt(replace(TERMINAL, rank_logs=proposed))
        if 1 + 1602 + 220 * TERMINAL.complex_log + 128 + 16 * len(proposed) + 320 * sum(proposed) > 1374400932409:
            raise ArithmeticError("Exceeds the #8101 recurring cap")
    funded_prefix(ranks)
    controls = ["""),
    ('resource_receipt(replace(TERMINAL, rank_logs=at(i, 1))), f"ordinary-height-{i}-plus-one-breaks-prefix"',
     'funded_prefix(at(i, 1)), f"ordinary-height-{i}-plus-one-breaks-budget"'),
    ('debit=ORDINARY + Q(1, 2**20)),\n                 "next-debit-tick-at-new-rate"),',
     '''debit=ORDINARY + Q(2, 2**20)),
                 "second-higher-debit-tick-at-new-rate"),
        rejected(lambda: require_funding(ranks, TERMINAL.complex_log, debit=WIDE), "old-debit-at-new-rate"),
        rejected(lambda: resource_receipt(replace(TERMINAL, rank_logs=at(4, 2))), "prefix-two-higher"),'''),
    ("resource_receipt(replace(TERMINAL, rank_logs=(*prefix, mid, TOP)))",
     "funded_prefix((*prefix, mid, TOP))"),
    ("except AssertionError:\n                hi = mid", "except (AssertionError, ArithmeticError):\n                hi = mid"),
    ("    # Local optimality of free prefix with h5 pinned at 2^31 - 1 and h4 pinned by cut prefix rule.",
     "    # Re-maximize H5 against the prefix AND total recurring budget at fixed H6."),
    ("PASS_K7_31BIT_WIDE_DATUM_6STAGE_SEAM", "PASS_K7_FUNDED_CHILD_SEAM"),
)
