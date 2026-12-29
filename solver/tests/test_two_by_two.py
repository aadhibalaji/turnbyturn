"""2x2 state numbering and the complete distance table."""

import random

import pytest

from turn_by_turn.cube import MOVES, SOLVED, apply
from turn_by_turn.search.two_by_two import (
    MOVE_NAMES,
    NUM_STATES,
    build_distance_table,
    decode,
    encode,
)


@pytest.fixture(scope="module")
def distances() -> bytearray:
    return build_distance_table()


def test_state_count_and_solved_number() -> None:
    assert NUM_STATES == 3_674_160
    assert encode(SOLVED) == 0


def test_every_number_round_trips_on_a_sample() -> None:
    rng = random.Random(4)
    for index in [0, NUM_STATES - 1, *rng.sample(range(NUM_STATES), 5000)]:
        assert encode(decode(index)) == index


def test_reached_states_round_trip() -> None:
    rng = random.Random(4)
    for _ in range(1000):
        state = apply(SOLVED, [MOVES[rng.choice(MOVE_NAMES)] for _ in range(30)])
        decoded = decode(encode(state))
        assert (decoded.cp, decoded.co) == (state.cp, state.co)


@pytest.mark.parametrize("name", ["D", "L", "B"])
def test_encode_rejects_a_moved_dbl_corner(name: str) -> None:
    with pytest.raises(ValueError, match="DBL"):
        encode(MOVES[name])


@pytest.mark.parametrize("index", [-1, NUM_STATES])
def test_decode_rejects_out_of_range(index: int) -> None:
    with pytest.raises(ValueError, match="state number"):
        decode(index)


def test_every_state_is_reached_within_11_moves(distances: bytearray) -> None:
    # An unreached state would still hold 255, so the maximum covers both claims.
    assert len(distances) == 3_674_160
    assert max(distances) == 11
    assert distances.count(0) == 1
