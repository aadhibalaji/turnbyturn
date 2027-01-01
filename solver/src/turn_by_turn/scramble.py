"""Random scrambles, state validation and solution replay checking.

A tuple of numbers is not automatically a cube. A real cube can only reach
states that obey three laws, and ``validate`` rejects anything that breaks
them (see ``docs/architecture.md`` for why each law holds).
"""

import random
from collections.abc import Sequence

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply


def permutation_parity(perm: Sequence[int]) -> int:
    """0 if ``perm`` is an even permutation, 1 if odd.

    A cycle of length k is k - 1 swaps, so the parity is the sum of
    (k - 1) over all cycles, mod 2.
    """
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


def validate(state: CubieState) -> None:
    """Raise ``ValueError`` naming the first law ``state`` breaks.

    Checks shape and ranges, then the three laws every reachable state obeys:
    corner twists sum to 0 mod 3, edge flips sum to 0 mod 2, and the corner
    and edge permutations have the same parity.
    """
    if sorted(state.cp) != list(range(8)):
        raise ValueError(f"corner permutation is not a permutation of 0..7: {state.cp}")
    if sorted(state.ep) != list(range(12)):
        raise ValueError(f"edge permutation is not a permutation of 0..11: {state.ep}")
    if len(state.co) != 8 or any(t not in (0, 1, 2) for t in state.co):
        raise ValueError(f"corner twists must be 8 values in 0..2: {state.co}")
    if len(state.eo) != 12 or any(f not in (0, 1) for f in state.eo):
        raise ValueError(f"edge flips must be 12 values in 0..1: {state.eo}")
    if sum(state.co) % 3:
        raise ValueError("corner twists do not sum to a multiple of 3 (a twisted corner)")
    if sum(state.eo) % 2:
        raise ValueError("an odd number of edges are flipped (a flipped edge)")
    if permutation_parity(state.cp) != permutation_parity(state.ep):
        raise ValueError("corner and edge permutation parities differ (a swapped pair)")


def check_solution(start: CubieState, moves: Sequence[str], claimed_length: int) -> bool:
    """True only if ``moves`` take ``start`` to solved in exactly ``claimed_length`` moves.

    This replays the moves from scratch, independent of whatever search found
    them, so a solver bug cannot vouch for its own output.
    """
    if len(moves) != claimed_length or any(m not in MOVES for m in moves):
        return False
    return apply(start, [MOVES[m] for m in moves]) == SOLVED


# The faces each corner slot touches, clockwise from its U/D face. Slots and
# cubies share these names, so they also list each corner cubie's colours.
_CORNER_FACES = ("URF", "UFL", "ULB", "UBR", "DFR", "DLF", "DBL", "DRB")


def is_solved_2x2(state: CubieState) -> bool:
    """True if every face of the 2x2 is one colour, however the cube is held.

    Only the corners are looked at. A cubie with twist t has its colours
    shifted t places clockwise around the slot it sits in.
    """
    colours: dict[str, set[str]] = {face: set() for face in "URFDLB"}
    for slot, cubie, twist in zip(_CORNER_FACES, state.cp, state.co, strict=True):
        for place, face in enumerate(slot):
            colours[face].add(_CORNER_FACES[cubie][(place - twist) % 3])
    return all(len(seen) == 1 for seen in colours.values())


def check_solution_2x2(start: CubieState, moves: Sequence[str], claimed_length: int) -> bool:
    """Like ``check_solution``, for the corners alone and any final orientation.

    It works from sticker colours, not from the solver's table or rotations.
    """
    if len(moves) != claimed_length or any(m not in MOVES for m in moves):
        return False
    return is_solved_2x2(apply(start, [MOVES[m] for m in moves]))


# Opposite faces commute (U D == D U), so a scramble only ever lists the
# earlier face of each pair first. That also rules out U D U, which is U2 D.
_FIRST_OF_PAIR = {"U": True, "D": False, "R": True, "L": False, "F": True, "B": False}
_AXIS = {"U": "UD", "D": "UD", "R": "RL", "L": "RL", "F": "FB", "B": "FB"}


def is_redundant_after(previous: str, name: str) -> bool:
    """True if doing ``name`` right after ``previous`` can be skipped.

    Either both turn the same face, so one move would do, or they turn
    opposite faces in the order that is not used.
    """
    before, face = previous[0], name[0]
    return face == before or (_AXIS[face] == _AXIS[before] and _FIRST_OF_PAIR[face])


def random_scramble(length: int, rng: random.Random) -> list[str]:
    """Return ``length`` random move names with no redundant neighbours.

    No face is turned twice in a row, and opposite faces appear in a fixed
    order, so the sequence never collapses trivially. The result is still
    only *at most* ``length`` moves from solved: its true distance can be
    shorter and must be measured by a search, not assumed.

    Pass a seeded ``random.Random`` for a reproducible scramble.
    """
    names: list[str] = []
    while len(names) < length:
        name = rng.choice(list(MOVES))
        if names and is_redundant_after(names[-1], name):
            continue
        names.append(name)
    return names
