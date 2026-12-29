"""Validation and replay checking."""

import random

import pytest

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply
from turn_by_turn.notation import invert, parse
from turn_by_turn.scramble import (
    check_solution,
    check_solution_2x2,
    is_solved_2x2,
    random_scramble,
    validate,
)


def random_state(rng: random.Random) -> CubieState:
    return apply(SOLVED, [MOVES[rng.choice(list(MOVES))] for _ in range(40)])


def test_reachable_states_are_valid() -> None:
    rng = random.Random(3)
    for _ in range(1000):
        validate(random_state(rng))


# Each impossible state is solved except for one physical-law violation.
IMPOSSIBLE = {
    "twisted corner": (SOLVED._replace(co=(1, 0, 0, 0, 0, 0, 0, 0)), "multiple of 3"),
    "flipped edge": (SOLVED._replace(eo=(1,) + (0,) * 11), "odd number of edges"),
    "swapped edges": (SOLVED._replace(ep=(1, 0, *range(2, 12))), "parities differ"),
    "swapped corners": (SOLVED._replace(cp=(1, 0, *range(2, 8))), "parities differ"),
    "duplicate corner": (SOLVED._replace(cp=(0, 0, *range(2, 8))), "corner permutation"),
    "edge out of range": (SOLVED._replace(ep=(*range(11), 12)), "edge permutation"),
    "twist out of range": (SOLVED._replace(co=(3, 0, 0, 0, 0, 0, 0, 0)), "corner twists"),
    "short flips": (SOLVED._replace(eo=(0,) * 11), "edge flips"),
}


@pytest.mark.parametrize("case", IMPOSSIBLE)
def test_impossible_states_are_rejected(case: str) -> None:
    state, reason = IMPOSSIBLE[case]
    with pytest.raises(ValueError, match=reason):
        validate(state)


@pytest.mark.parametrize("case", ["twisted corner", "flipped edge", "swapped edges"])
def test_broken_law_survives_any_moves(case: str) -> None:
    # Every move preserves the three laws, so no sequence can repair a break.
    state, reason = IMPOSSIBLE[case]
    rng = random.Random(5)
    for _ in range(50):
        with pytest.raises(ValueError, match=reason):
            validate(apply(state, [MOVES[rng.choice(list(MOVES))] for _ in range(30)]))


def test_check_solution_accepts_exact_inverse() -> None:
    names = parse("R U2 F' L D")
    start = apply(SOLVED, [MOVES[n] for n in names])
    assert check_solution(start, invert(names), 5)


def test_check_solution_rejects_wrong_length_claim() -> None:
    names = parse("R U2 F' L D")
    start = apply(SOLVED, [MOVES[n] for n in names])
    assert not check_solution(start, invert(names), 4)
    assert not check_solution(start, invert(names), 6)


def test_check_solution_rejects_non_solution() -> None:
    start = apply(SOLVED, [MOVES["R"], MOVES["U"]])
    assert not check_solution(start, ["U'", "R"], 2)  # right moves, wrong inverse
    assert not check_solution(start, ["X"], 1)


def test_check_solution_on_solved_is_empty() -> None:
    assert check_solution(SOLVED, [], 0)
    assert not check_solution(SOLVED, ["U", "U'"], 0)


# Turning opposite faces the same way in space rotates a whole 2x2.
@pytest.mark.parametrize("text", ["", "U D'", "R L'", "F B'", "U D' R L'", "F2 B2 U' D"])
def test_rotated_2x2_is_solved(text: str) -> None:
    assert is_solved_2x2(apply(SOLVED, [MOVES[n] for n in parse(text)]))


@pytest.mark.parametrize("text", [*MOVES, "U D", "R L", "R2 L2 U2", "R U R' U'"])
def test_unsolved_2x2_is_not_solved(text: str) -> None:
    assert not is_solved_2x2(apply(SOLVED, [MOVES[n] for n in parse(text)]))


def test_check_solution_2x2() -> None:
    start = MOVES["U"]
    assert check_solution_2x2(start, ["U'"], 1)
    assert check_solution_2x2(start, ["D'"], 1)  # solved, but held differently
    assert not check_solution(start, ["D'"], 1)  # a 3x3 is not
    assert not check_solution_2x2(start, ["U'"], 2)
    assert not check_solution_2x2(start, ["U"], 1)
    assert not check_solution_2x2(start, ["X"], 1)


def test_same_seed_gives_same_scramble() -> None:
    assert random_scramble(25, random.Random(42)) == random_scramble(25, random.Random(42))
    assert random_scramble(25, random.Random(42)) != random_scramble(25, random.Random(43))


@pytest.mark.parametrize("length", [0, 1, 5, 20])
def test_scramble_has_requested_length(length: int) -> None:
    assert len(random_scramble(length, random.Random(length))) == length


def test_scramble_plus_inverse_always_solves() -> None:
    for seed in range(500):
        names = random_scramble(20, random.Random(seed))
        start = apply(SOLVED, [MOVES[n] for n in names])
        validate(start)
        assert check_solution(start, invert(names), 20)


def test_scramble_has_no_redundant_neighbours() -> None:
    opposite_pairs_seen = set()
    for seed in range(200):
        names = random_scramble(30, random.Random(seed))
        for a, b in zip(names, names[1:], strict=False):
            assert a[0] != b[0], names
            assert (b[0], a[0]) not in {("U", "D"), ("R", "L"), ("F", "B")}, names
            if a[0] + b[0] in {"UD", "RL", "FB"}:
                opposite_pairs_seen.add(a[0] + b[0])
    # The rule orders opposite faces; it must not ban them outright.
    assert opposite_pairs_seen == {"UD", "RL", "FB"}
