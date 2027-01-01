"""Fixtures shared between test files, built once because they take seconds."""

import pytest

from turn_by_turn.cube import MOVES, SOLVED, CubieState, multiply
from turn_by_turn.search.two_by_two import build_distance_table


@pytest.fixture(scope="session")
def distances() -> bytearray:
    """The complete 2x2 table."""
    return build_distance_table()


@pytest.fixture(scope="session")
def true_distances() -> dict[CubieState, int]:
    """Every 3x3 state up to 4 moves from solved, found by searching outward."""
    distances = {SOLVED: 0}
    queue = [SOLVED]
    for state in queue:  # grows while we walk it
        if distances[state] == 4:
            break
        for move in MOVES.values():
            neighbour = multiply(state, move)
            if neighbour not in distances:
                distances[neighbour] = distances[state] + 1
                queue.append(neighbour)
    return distances
