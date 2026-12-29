"""2x2 state numbering and the complete distance table."""

import hashlib
import random

import pytest

from turn_by_turn.cube import MOVES, SOLVED, apply, multiply
from turn_by_turn.search.two_by_two import (
    MOVE_NAMES,
    NUM_STATES,
    NUM_TWISTS,
    build_distance_table,
    decode,
    encode,
    move_tables,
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


def test_move_tables_match_the_move_engine() -> None:
    rng = random.Random(4)
    tables = move_tables()
    for index in rng.sample(range(NUM_STATES), 2000):
        rank, twist = divmod(index, NUM_TWISTS)
        for name, (perm_to, twist_to) in zip(MOVE_NAMES, tables, strict=True):
            expected = encode(multiply(decode(index), MOVES[name]))
            assert perm_to[rank] * NUM_TWISTS + twist_to[twist] == expected


def test_distances_are_locally_exact(distances: bytearray) -> None:
    """Check distances using the move engine, not the tables BFS ran on.

    One move changes the distance by at most 1, and every unsolved state has
    a move that brings it exactly 1 closer. Wrong distances break one of these.
    """
    rng = random.Random(5)
    for index in [0, *rng.sample(range(NUM_STATES), 5000)]:
        state = decode(index)
        here = distances[index]
        nearby = [distances[encode(multiply(state, MOVES[name]))] for name in MOVE_NAMES]
        assert all(abs(d - here) <= 1 for d in nearby)
        assert index == 0 or min(nearby) == here - 1


def test_table_matches_the_recorded_checksum(distances: bytearray) -> None:
    # Recorded in docs/benchmarks.md. Changing the state numbering changes it.
    assert hashlib.sha256(distances).hexdigest() == (
        "5ea057297093be58ae3cbb36ef471415e30eb6b600356c2c0237f5174fb1e6c2"
    )
