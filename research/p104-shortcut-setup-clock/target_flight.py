"""Run one fixed #8089 installation phase inside the pinned guest."""

from json import dumps
from pathlib import Path
import sys

ROOT = Path("/machine")
HEIGHTS = [[3000, 3080, 1024], [8192, 106000, 1681001, 85406]]


def prohibit_open(*_args, **_kwargs):
    raise AssertionError("Installation expanded a lazy recipe")


def produce():
    sys.path.insert(0, str(ROOT))
    from compiler_state import construct
    from grades import WeightedRecipe
    from tape_directory import dump
    from transport import Recipe

    for recipe_class in (Recipe, WeightedRecipe):
        recipe_class.open = prohibit_open
        recipe_class.width = property(prohibit_open)

    state = construct()
    heights = [[recipe.rank_log for recipe in layer] for layer in state[0]]
    assert heights == HEIGHTS
    assert all(recipe.level_floor == 18960 for layer in state[0] for recipe in layer[:-1])
    with Path("/tmp/target.dag").open("xb") as output:
        records = dump(output, state)
    print(dumps({"heights": heights, "records": records}), flush=True)


def receive():
    from consumer import install_bindings

    install_bindings(ROOT)
    sys.path.insert(0, str(ROOT))
    from upstream import install

    install()
    from binary_receiver import Receiver
    from fixed_directory import data
    from grades import numerical_recipe, numerical_source
    from installations import PROFILES
    from raw_binary_stage import binary_recipe, binary_word
    from retimed_supplier import Positive
    from strong_binary import caller, fixed_binary_charts, graph

    compiled = data()
    assert [[recipe.rank_log for recipe in row] for row in compiled[0]] == HEIGHTS
    assert graph() is compiled[2] and caller() is compiled[3]
    assert fixed_binary_charts() is compiled[4] and binary_word() is compiled[1]
    assert numerical_source() is compiled[5]
    assert Receiver.__init__.__globals__["binary_recipe"] is binary_recipe
    assert Positive.__init__.__globals__["numerical_source"] is numerical_source
    assert Positive.__init__.__globals__["numerical_recipe"] is numerical_recipe

    ordinary, positive_rows = [], []
    for profile, layer in zip(PROFILES.values(), compiled[0], strict=True):
        for height, recipe in zip(profile.rank_logs, layer[:-1], strict=True):
            assert binary_recipe(height) is recipe and recipe.level_floor == 18960
            receiver = Receiver(1 << height, (0, 2, 1, 1), direct=True, profile=profile)
            owner = receiver.owners
            assert receiver.recipe is recipe and owner.bit_count() == 1
            assert owner.bit_length() == 92 * height + 1
            assert receiver.stock == owner and receiver.low == receiver.high == 1
            ordinary.append([height, owner.bit_length()])
            del receiver, owner

        positive = Positive(profile.complex_log, profile.positive_stop_denominator)
        assert isinstance(positive, Positive) and positive.physical is compiled[5][0]
        assert positive.recipe is layer[-1] and numerical_recipe(profile.complex_log) is layer[-1]
        assert positive.carrier.bit_length() == profile.complex_log + 1
        assert positive.carrier.bit_count() == 1
        assert [row.multiplicity for row in positive.recipe.types()] == [5, 451]
        assert len(positive.recipe.typed_cells()) == 88
        owner = positive.owners
        assert owner.bit_count() == 1 and owner.bit_length() == 92 * profile.complex_log + 1
        positive_rows.append([profile.complex_log, positive.carrier.bit_length(), owner.bit_length()])
        del positive, owner
    print(dumps({"ordinary": ordinary, "positive": positive_rows, "getters": 7}), flush=True)


def run():
    mode = Path("/flight/mode").read_bytes()
    if mode == b"producer":
        produce()
    elif mode == b"receiver":
        receive()
    else:
        raise ValueError("Unknown fixed installation phase")
