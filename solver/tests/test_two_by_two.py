"""2x2 state numbering and the complete distance table."""

import hashlib
import random
from pathlib import Path

import pytest

from turn_by_turn.cube import MOVES, SOLVED, apply, multiply
from turn_by_turn.scramble import check_solution_2x2, is_solved_2x2, random_scramble
from turn_by_turn.search import two_by_two
from turn_by_turn.search.two_by_two import (
    MOVE_NAMES,
    NUM_STATES,
    NUM_TWISTS,
    ROTATIONS,
    TABLE_SHA256,
    decode,
    encode,
    load_distance_table,
    move_tables,
    solve,
)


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
    assert hashlib.sha256(distances).hexdigest() == TABLE_SHA256


def test_there_are_24_rotations_and_all_look_solved() -> None:
    assert len(set(ROTATIONS)) == 24
    assert all(is_solved_2x2(rotation) for rotation in ROTATIONS)


def test_random_scrambles_solve_optimally(distances: bytearray) -> None:
    rng = random.Random(6)
    for _ in range(2000):
        scramble = random_scramble(rng.randrange(31), rng)
        start = apply(SOLVED, [MOVES[name] for name in scramble])
        solution = solve(start, distances)
        assert check_solution_2x2(start, solution, len(solution))
        assert len(solution) <= min(len(scramble), 11)


def test_solution_length_is_the_table_distance_however_held(distances: bytearray) -> None:
    rng = random.Random(7)
    hardest = [i for i, d in enumerate(distances) if d == 11]
    for index in rng.sample(hardest, 50) + rng.sample(range(NUM_STATES), 200):
        start = multiply(decode(index), rng.choice(ROTATIONS))
        solution = solve(start, distances)
        assert len(solution) == distances[index]
        assert check_solution_2x2(start, solution, distances[index])


def test_solved_in_any_orientation_needs_no_moves(distances: bytearray) -> None:
    assert all(solve(rotation, distances) == [] for rotation in ROTATIONS)


def test_solve_rejects_a_twisted_corner(distances: bytearray) -> None:
    with pytest.raises(ValueError, match="twisted corner"):
        solve(SOLVED._replace(co=(1, 0, 0, 0, 0, 0, 0, 0)), distances)


@pytest.mark.parametrize("saved", [None, b"damaged"])
def test_missing_or_damaged_table_is_rebuilt(
    saved: bytes | None, distances: bytearray, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "tables" / "2x2.bin"
    if saved is not None:
        path.parent.mkdir()
        path.write_bytes(saved)
    monkeypatch.setattr(two_by_two, "TABLE_PATH", path)
    monkeypatch.setattr(two_by_two, "build_distance_table", lambda: distances)
    assert load_distance_table() == distances
    assert path.read_bytes() == distances
