"""Blind 3x3 search: shortest answers, honest counters, clean surrender."""

import random

import pytest

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply, multiply
from turn_by_turn.scramble import check_solution, random_scramble
from turn_by_turn.search.blind import solve_blind


@pytest.fixture(scope="module")
def true_distances() -> dict[CubieState, int]:
    """Distances up to 4, found separately by searching outward from solved."""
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


def test_solutions_are_shortest_and_replay(true_distances: dict[CubieState, int]) -> None:
    rng = random.Random(8)
    for depth in range(5):
        at_depth = [state for state, d in true_distances.items() if d == depth]
        for start in rng.sample(at_depth, min(5, len(at_depth))):
            found = solve_blind(start, max_states=100_000)
            assert found.solution is not None
            assert check_solution(start, found.solution, depth)
            assert len(found.layers) == max(depth, 1)


def test_gives_up_at_the_limit_with_honest_counters() -> None:
    start = apply(SOLVED, [MOVES[name] for name in random_scramble(30, random.Random(9))])
    found = solve_blind(start, max_states=1000)
    assert found.solution is None
    assert found.seen == 1000
    # Published counts for the 3x3 in the half-turn metric.
    assert [layer.states for layer in found.layers] == [1, 18, 243]
    assert found.expanded > 1 + 18


def test_rejects_an_impossible_cube() -> None:
    with pytest.raises(ValueError, match="flipped edge"):
        solve_blind(SOLVED._replace(eo=(1,) + (0,) * 11), max_states=1000)
