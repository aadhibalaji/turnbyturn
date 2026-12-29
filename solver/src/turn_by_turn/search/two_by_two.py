"""The 2x2 cube as a complete graph of numbered states.

A 2x2 is the corners of a 3x3, so states and moves come from
``turn_by_turn.cube`` and the edge fields are ignored.

Turning a whole 2x2 in your hand does not change how solved it is. To avoid
counting those rotations as separate states, the DBL corner is held still and
only U, R and F turn; none of them touches DBL. (On a 2x2, turning D is the
same as turning U and then rotating the whole cube, so no states are lost.)

That leaves 7 corners to arrange and 6 free twists, since the seventh is
forced by the twist law: 7! * 3**6 = 3,674,160 states.
"""

from itertools import permutations

from turn_by_turn.cube import MOVES, SOLVED, CubieState

MOVE_NAMES = tuple(name for name in MOVES if name[0] in "URF")

_DBL = 6
_SLOTS = tuple(slot for slot in range(8) if slot != _DBL)

_PERMS = tuple(permutations(_SLOTS))
_PERM_RANK = {perm: rank for rank, perm in enumerate(_PERMS)}

NUM_PERMS = len(_PERMS)
NUM_TWISTS = 3**6
NUM_STATES = NUM_PERMS * NUM_TWISTS


def encode(state: CubieState) -> int:
    """Return the number of ``state`` in ``range(NUM_STATES)``. Solved is 0.

    Raises ``ValueError`` if the DBL corner has moved or twisted, because such
    a state must be rotated back into the fixed frame before it has a number.
    """
    if state.cp[_DBL] != _DBL or state.co[_DBL] != 0:
        raise ValueError("DBL corner is not in its solved position")
    twist = 0
    for slot in _SLOTS[:-1]:
        twist = twist * 3 + state.co[slot]
    return _PERM_RANK[tuple(state.cp[slot] for slot in _SLOTS)] * NUM_TWISTS + twist


def decode(index: int) -> CubieState:
    """Return the state numbered ``index``, with the unused edges left solved."""
    if not 0 <= index < NUM_STATES:
        raise ValueError(f"not a 2x2 state number: {index}")
    rank, twist = divmod(index, NUM_TWISTS)
    cp, co = [_DBL] * 8, [0] * 8
    for slot, cubie in zip(_SLOTS, _PERMS[rank], strict=True):
        cp[slot] = cubie
    for slot in reversed(_SLOTS[:-1]):
        twist, co[slot] = divmod(twist, 3)
    co[_SLOTS[-1]] = -sum(co) % 3
    return SOLVED._replace(cp=tuple(cp), co=tuple(co))
