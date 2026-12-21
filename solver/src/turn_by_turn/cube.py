"""Cubie model of the 3x3 cube and its 18 half-turn-metric moves.

A state records, for each of the 8 corner slots and 12 edge slots, which
cubie sits there and how it is oriented. Slots are numbered:

    corners: URF UFL ULB UBR DFR DLF DBL DRB         (0..7)
    edges:   UR UF UL UB DR DF DL DB FR FL BL BR      (0..11)

Orientation conventions:

- Corner twist (0, 1, 2): 0 when the cubie's U/D sticker faces U or D,
  otherwise 1 or 2 depending on which way it is twisted. These are
  Kociemba's standard conventions and move tables.
- Edge flip (0, 1): F and B quarter turns flip the four edges they move;
  U, D, R and L quarter turns never flip edges.

The six clockwise quarter turns are written out by hand below; half turns
and counter-clockwise turns are built by composing them, so they cannot
disagree with the quarter turns.
"""

from collections.abc import Iterable
from typing import NamedTuple


class CubieState(NamedTuple):
    """A cube configuration. Immutable and hashable, so it can be a dict key.

    ``cp[i]`` is the corner cubie in slot ``i`` and ``co[i]`` its twist;
    ``ep[i]`` is the edge cubie in slot ``i`` and ``eo[i]`` its flip.
    """

    cp: tuple[int, ...]
    co: tuple[int, ...]
    ep: tuple[int, ...]
    eo: tuple[int, ...]


SOLVED = CubieState(
    cp=tuple(range(8)),
    co=(0,) * 8,
    ep=tuple(range(12)),
    eo=(0,) * 12,
)


def multiply(a: CubieState, b: CubieState) -> CubieState:
    """Return state ``a`` followed by the move (or state) ``b``.

    Slot ``i`` after ``b`` holds whatever ``b`` pulls in from slot ``b.cp[i]``,
    so its twist is the twist it already had plus the twist ``b`` adds there.
    """
    return CubieState(
        cp=tuple(a.cp[j] for j in b.cp),
        co=tuple((a.co[j] + t) % 3 for j, t in zip(b.cp, b.co, strict=True)),
        ep=tuple(a.ep[j] for j in b.ep),
        eo=tuple((a.eo[j] + f) % 2 for j, f in zip(b.ep, b.eo, strict=True)),
    )


def apply(state: CubieState, moves: Iterable[CubieState]) -> CubieState:
    """Apply ``moves`` to ``state`` in order and return the result."""
    for move in moves:
        state = multiply(state, move)
    return state


# Clockwise quarter turns, as "which slot does each slot pull its cubie from".
_QUARTER_TURNS = {
    "U": CubieState(
        cp=(3, 0, 1, 2, 4, 5, 6, 7),
        co=(0, 0, 0, 0, 0, 0, 0, 0),
        ep=(3, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11),
        eo=(0,) * 12,
    ),
    "R": CubieState(
        cp=(4, 1, 2, 0, 7, 5, 6, 3),
        co=(2, 0, 0, 1, 1, 0, 0, 2),
        ep=(8, 1, 2, 3, 11, 5, 6, 7, 4, 9, 10, 0),
        eo=(0,) * 12,
    ),
    "F": CubieState(
        cp=(1, 5, 2, 3, 0, 4, 6, 7),
        co=(1, 2, 0, 0, 2, 1, 0, 0),
        ep=(0, 9, 2, 3, 4, 8, 6, 7, 1, 5, 10, 11),
        eo=(0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0),
    ),
    "D": CubieState(
        cp=(0, 1, 2, 3, 5, 6, 7, 4),
        co=(0, 0, 0, 0, 0, 0, 0, 0),
        ep=(0, 1, 2, 3, 5, 6, 7, 4, 8, 9, 10, 11),
        eo=(0,) * 12,
    ),
    "L": CubieState(
        cp=(0, 2, 6, 3, 4, 1, 5, 7),
        co=(0, 1, 2, 0, 0, 2, 1, 0),
        ep=(0, 1, 10, 3, 4, 5, 9, 7, 8, 2, 6, 11),
        eo=(0,) * 12,
    ),
    "B": CubieState(
        cp=(0, 1, 3, 7, 4, 5, 2, 6),
        co=(0, 0, 1, 2, 0, 0, 2, 1),
        ep=(0, 1, 2, 11, 4, 5, 6, 10, 8, 9, 3, 7),
        eo=(0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1),
    ),
}


def _power(move: CubieState, n: int) -> CubieState:
    return apply(SOLVED, [move] * n)


# All 18 moves in half-turn metric: X (quarter), X2 (half), X' (counter-clockwise).
MOVES: dict[str, CubieState] = {}
for _face, _turn in _QUARTER_TURNS.items():
    MOVES[_face] = _turn
    MOVES[_face + "2"] = _power(_turn, 2)
    MOVES[_face + "'"] = _power(_turn, 3)

U, U2, U_PRIME = MOVES["U"], MOVES["U2"], MOVES["U'"]
R, R2, R_PRIME = MOVES["R"], MOVES["R2"], MOVES["R'"]
F, F2, F_PRIME = MOVES["F"], MOVES["F2"], MOVES["F'"]
D, D2, D_PRIME = MOVES["D"], MOVES["D2"], MOVES["D'"]
L, L2, L_PRIME = MOVES["L"], MOVES["L2"], MOVES["L'"]
B, B2, B_PRIME = MOVES["B"], MOVES["B2"], MOVES["B'"]
