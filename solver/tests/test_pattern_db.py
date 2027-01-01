"""Pattern databases: complete, exact, and never an overestimate."""

import random
from collections.abc import Callable, Sequence

import numpy as np
import pytest

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply, multiply
from turn_by_turn.scramble import random_scramble
from turn_by_turn.search.pattern_db import (
    EDGE_SETS,
    Ints,
    Table,
    build_corner_table,
    build_edge_table,
    corner_index,
    edge_index,
)

Index = Callable[[Sequence[CubieState]], Ints]


@pytest.fixture(scope="module", params=["corners", "first edges", "last edges"])
def database(request: pytest.FixtureRequest) -> tuple[Table, Index]:
    if request.param == "corners":
        return build_corner_table(), corner_index
    tracked = EDGE_SETS[request.param == "last edges"]
    return build_edge_table(tracked), lambda states: edge_index(states, tracked)


def test_every_entry_is_filled(database: tuple[Table, Index]) -> None:
    table, index = database
    assert table.max() < 20  # 255 marks an unreached entry
    assert np.count_nonzero(table == 0) == 1
    assert table[index([SOLVED])] == 0


def test_distances_are_locally_exact(database: tuple[Table, Index]) -> None:
    """One move changes a distance by at most 1, and some move lowers it by 1.

    Neighbours come from the move engine, not from the lookups BFS ran on.
    """
    table, index = database
    rng = random.Random(10)
    states = [apply(SOLVED, [MOVES[n] for n in random_scramble(30, rng)]) for _ in range(3000)]
    here = table[index(states)].astype(int)
    nearby = np.array(
        [table[index([multiply(state, move) for state in states])] for move in MOVES.values()],
        dtype=int,
    )
    assert (abs(nearby - here) <= 1).all()
    assert (nearby.min(axis=0) == here - 1).all()


def test_never_overestimates(
    database: tuple[Table, Index], true_distances: dict[CubieState, int]
) -> None:
    table, index = database
    bound = table[index(list(true_distances))]
    assert (bound <= np.array(list(true_distances.values()))).all()
