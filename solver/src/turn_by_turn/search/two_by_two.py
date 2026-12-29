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

import hashlib
import time
from collections import Counter
from itertools import permutations
from pathlib import Path

from turn_by_turn.cube import MOVES, SOLVED, CubieState, multiply

MOVE_NAMES = tuple(name for name in MOVES if name[0] in "URF")

_DBL = 6
_SLOTS = tuple(slot for slot in range(8) if slot != _DBL)

_PERMS = tuple(permutations(_SLOTS))
_PERM_RANK = {perm: rank for rank, perm in enumerate(_PERMS)}

NUM_PERMS = len(_PERMS)
NUM_TWISTS = 3**6
NUM_STATES = NUM_PERMS * NUM_TWISTS

TABLE_PATH = Path(__file__).resolve().parents[4] / "data" / "tables" / "2x2.bin"
_UNSEEN = 255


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


def move_tables() -> list[tuple[list[int], list[int]]]:
    """Return, for each move in ``MOVE_NAMES``, its (permutation, twist) lookups.

    Where a move sends the corners does not depend on their twists, and the
    twists it produces do not depend on which corners they belong to. So two
    small tables per move replace one with an entry for every state:

        next = perm_to[rank] * NUM_TWISTS + twist_to[twist]
    """
    tables = []
    for name in MOVE_NAMES:
        move = MOVES[name]
        perm_to = [
            encode(multiply(decode(rank * NUM_TWISTS), move)) // NUM_TWISTS
            for rank in range(NUM_PERMS)
        ]
        twist_to = [encode(multiply(decode(t), move)) % NUM_TWISTS for t in range(NUM_TWISTS)]
        tables.append((perm_to, twist_to))
    return tables


def build_distance_table() -> bytearray:
    """Return the exact distance from solved of every state, indexed by number.

    Breadth-first search from solved. Each layer is finished before the next
    begins, so the first time a state is seen is along a shortest route and
    its distance never needs revising. Every move has an inverse that is also
    a move, so distance from solved equals distance to solved.
    """
    tables = move_tables()
    distances = bytearray([_UNSEEN]) * NUM_STATES
    distances[0] = 0
    frontier = [0]
    depth = 0
    while frontier:
        depth += 1
        next_frontier = []
        for index in frontier:
            rank, twist = divmod(index, NUM_TWISTS)
            for perm_to, twist_to in tables:
                neighbour = perm_to[rank] * NUM_TWISTS + twist_to[twist]
                if distances[neighbour] == _UNSEEN:
                    distances[neighbour] = depth
                    next_frontier.append(neighbour)
        frontier = next_frontier
    return distances


def main() -> None:
    """Build the table, save it, and print what was measured."""
    start = time.perf_counter()
    distances = build_distance_table()
    seconds = time.perf_counter() - start
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    TABLE_PATH.write_bytes(distances)

    print("depth  states")
    for depth, count in sorted(Counter(distances).items()):
        print(f"{depth:>5}  {count:,}")
    print(f"total: {len(distances):,} states, max depth {max(distances)}")
    print(f"built in: {seconds:.1f} s")
    print(f"sha256: {hashlib.sha256(distances).hexdigest()}")
    print(f"saved: {TABLE_PATH} ({len(distances):,} bytes)")


if __name__ == "__main__":
    main()
