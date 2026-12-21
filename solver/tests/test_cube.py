"""Ground-truth invariants for the cubie model (SPEC section 9)."""

import random

import pytest

from turn_by_turn.cube import (
    D_PRIME,
    MOVES,
    R_PRIME,
    SOLVED,
    U2,
    U_PRIME,
    B,
    CubieState,
    F,
    R,
    U,
    apply,
)

FACES = "URFDLB"


def inverse_name(name: str) -> str:
    face, suffix = name[0], name[1:]
    return face + {"": "'", "'": "", "2": "2"}[suffix]


def permutation_parity(perm: tuple[int, ...]) -> int:
    """0 if ``perm`` is an even permutation, 1 if odd (counted by cycles)."""
    seen = [False] * len(perm)
    parity = 0
    for start in range(len(perm)):
        length = 0
        i = start
        while not seen[i]:
            seen[i] = True
            i = perm[i]
            length += 1
        if length:
            parity ^= (length - 1) & 1
    return parity


def order(sequence: list[CubieState]) -> int:
    """How many times ``sequence`` must repeat to return to solved."""
    state = apply(SOLVED, sequence)
    n = 1
    while state != SOLVED:
        state = apply(state, sequence)
        n += 1
    return n


Vec = tuple[int, int, int]

# Outward normal of each face: x points to R, y to U, z to F.
NORMALS: dict[str, Vec] = {
    "U": (0, 1, 0),
    "D": (0, -1, 0),
    "R": (1, 0, 0),
    "L": (-1, 0, 0),
    "F": (0, 0, 1),
    "B": (0, 0, -1),
}
FACE_OF = {n: f for f, n in NORMALS.items()}
CORNER_SLOTS = ["URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB"]
EDGE_SLOTS = ["UR", "UF", "UL", "UB", "DR", "DF", "DL", "DB", "FR", "FL", "BL", "BR"]


def slot_position(slot: str) -> Vec:
    x, y, z = (sum(NORMALS[f][axis] for f in slot) for axis in range(3))
    return (x, y, z)


def rotate_clockwise(v: Vec, face: str) -> Vec:
    """Quarter turn of vector ``v`` clockwise as seen looking at ``face``."""
    n = NORMALS[face]
    # Clockwise seen from outside is -90 degrees about the outward normal n:
    # the part of v along n stays, the rest becomes v x n.
    along = v[0] * n[0] + v[1] * n[1] + v[2] * n[2]
    return (
        along * n[0] + v[1] * n[2] - v[2] * n[1],
        along * n[1] + v[2] * n[0] - v[0] * n[2],
        along * n[2] + v[0] * n[1] - v[1] * n[0],
    )


def geometric_quarter_turn(face: str) -> CubieState:
    """Build a quarter-turn table from 3D rotation alone, as an independent oracle.

    Each cubie's reference sticker (its U/D sticker, or for edges its first
    named face) is rotated; its orientation is which face of the destination
    slot that sticker ends up on, in the slot's naming order.
    """

    def track(slots: list[str]) -> tuple[list[int], list[int]]:
        perm, ori = [0] * len(slots), [0] * len(slots)
        for cubie, name in enumerate(slots):
            pos, ref = slot_position(name), NORMALS[name[0]]
            if sum(p * n for p, n in zip(pos, NORMALS[face], strict=True)) == 1:
                pos, ref = rotate_clockwise(pos, face), rotate_clockwise(ref, face)
            dest = [slot_position(s) for s in slots].index(pos)
            perm[dest] = cubie
            ori[dest] = slots[dest].index(FACE_OF[ref])
        return perm, ori

    cp, co = track(CORNER_SLOTS)
    ep, eo = track(EDGE_SLOTS)
    return CubieState(tuple(cp), tuple(co), tuple(ep), tuple(eo))


@pytest.mark.parametrize("face", FACES)
def test_move_table_matches_3d_geometry(face: str) -> None:
    assert MOVES[face] == geometric_quarter_turn(face)


def test_there_are_18_distinct_moves() -> None:
    assert len(MOVES) == 18
    assert len(set(MOVES.values())) == 18
    assert SOLVED not in MOVES.values()


@pytest.mark.parametrize("name", MOVES)
def test_move_applied_four_times_is_identity(name: str) -> None:
    assert apply(SOLVED, [MOVES[name]] * 4) == SOLVED


@pytest.mark.parametrize("name", MOVES)
def test_move_then_inverse_is_identity(name: str) -> None:
    assert apply(SOLVED, [MOVES[name], MOVES[inverse_name(name)]]) == SOLVED


@pytest.mark.parametrize("face", FACES)
def test_quarter_turn_has_order_four(face: str) -> None:
    assert order([MOVES[face]]) == 4
    assert order([MOVES[face + "2"]]) == 2


def test_sexy_move_six_times_is_identity() -> None:
    assert order([R, U, R_PRIME, U_PRIME]) == 6


def test_r_u_has_order_105() -> None:
    assert order([R, U]) == 105


def test_r_f_has_order_105() -> None:
    # Turning the whole cube about the R axis carries U onto F, so R F must
    # behave exactly like R U. Inverting R's corner twists passes every test
    # above but gives 35 here.
    assert order([R, F]) == 105


def test_r_u2_d_prime_b_d_prime_has_order_1260() -> None:
    # 1260 is the largest order any 3x3 sequence has; this is the textbook
    # example. Wrong twist entries change it.
    assert order([R, U2, D_PRIME, B, D_PRIME]) == 1260


def test_random_sequences_keep_physical_invariants() -> None:
    rng = random.Random(2026)
    names = list(MOVES)
    for _ in range(200):
        state = apply(SOLVED, [MOVES[rng.choice(names)] for _ in range(50)])
        assert sorted(state.cp) == list(range(8))
        assert sorted(state.ep) == list(range(12))
        assert sum(state.co) % 3 == 0
        assert sum(state.eo) % 2 == 0
        assert permutation_parity(state.cp) == permutation_parity(state.ep)


def test_scramble_then_reverse_inverse_solves() -> None:
    rng = random.Random(7)
    names = [rng.choice(list(MOVES)) for _ in range(30)]
    state = apply(SOLVED, [MOVES[n] for n in names])
    undo = [MOVES[inverse_name(n)] for n in reversed(names)]
    assert apply(state, undo) == SOLVED
