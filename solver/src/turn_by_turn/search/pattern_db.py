"""Pattern databases: exact distances for a smaller puzzle inside the 3x3.

Ignore some of the cubies and the 3x3 becomes a puzzle small enough to map in
full. Solving the whole cube also solves that smaller puzzle, so its exact
distance is a lower bound on the full distance. It never overestimates.

States are numbered in bulk with NumPy, because these tables are up to 24
times bigger than the 2x2's.
"""

from collections.abc import Callable, Iterator, Sequence
from itertools import permutations

import numpy as np
from numpy.typing import NDArray

from turn_by_turn.cube import MOVES, CubieState

Ints = NDArray[np.int64]
Table = NDArray[np.uint8]

_UNSEEN = 255
_CHUNK = 8_000_000  # table entries scanned at a time, to keep memory near 1 GB

_TWISTS = 3**7  # the eighth corner's twist is forced by the twist law
_TWIST_PLACES = 3 ** np.arange(7)
CORNER_STATES = 40_320 * _TWISTS


def _rank(rows: Ints, n: int) -> Ints:
    """Number each row, a selection of distinct values below ``n``, in sorted order."""
    ranks = np.zeros(len(rows), dtype=np.int64)
    for i in range(rows.shape[1]):
        smaller_used = (rows[:, :i] < rows[:, i : i + 1]).sum(axis=1)
        ranks = ranks * (n - i) + rows[:, i] - smaller_used
    return ranks


def _fill(size: int, start: int, neighbours: Callable[[Ints], Iterator[Ints]]) -> Table:
    """Breadth-first search over numbered states, returning every distance.

    The table doubles as the frontier: layer d is every entry equal to d. That
    avoids holding a separate list of tens of millions of states.
    """
    distances = np.full(size, _UNSEEN, dtype=np.uint8)
    distances[start] = 0
    depth = 0
    grew = True
    while grew:
        grew = False
        for low in range(0, size, _CHUNK):
            layer = np.flatnonzero(distances[low : low + _CHUNK] == depth) + low
            for found in neighbours(layer):
                new = found[distances[found] == _UNSEEN]
                if len(new):
                    distances[new] = depth + 1
                    grew = True
        depth += 1
    return distances


def corner_index(states: Sequence[CubieState]) -> Ints:
    """Number the corners of each state in ``range(CORNER_STATES)``. Solved is 0."""
    cp = np.array([state.cp for state in states], dtype=np.int64)
    co = np.array([state.co for state in states], dtype=np.int64)
    return _rank(cp, 8) * _TWISTS + co[:, :7] @ _TWIST_PLACES


def build_corner_table() -> Table:
    """Return the exact distance of every arrangement of the 8 corners.

    As on the 2x2, a move changes arrangement and twists independently, so two
    small lookups per move are enough.
    """
    perms = np.array(list(permutations(range(8))), dtype=np.int64)
    twists = np.arange(_TWISTS)[:, None] // _TWIST_PLACES % 3
    twists = np.column_stack([twists, -twists.sum(axis=1) % 3])
    lookups = []
    for move in MOVES.values():
        pulled_from = list(move.cp)
        perm_to = _rank(perms[:, pulled_from], 8) * _TWISTS
        twist_to = ((twists[:, pulled_from] + np.array(move.co)) % 3)[:, :7] @ _TWIST_PLACES
        lookups.append((perm_to, twist_to))

    def neighbours(indices: Ints) -> Iterator[Ints]:
        rank, twist = np.divmod(indices, _TWISTS)
        for perm_to, twist_to in lookups:
            yield perm_to[rank] + twist_to[twist]

    return _fill(CORNER_STATES, 0, neighbours)


# The 12 edges split into two halves, each small enough to map.
EDGE_SETS = ((0, 1, 2, 3, 4, 5), (6, 7, 8, 9, 10, 11))
_FLIPS = 2**6
_FLIP_PLACES = 2 ** np.arange(6)
EDGE_STATES = 665_280 * _FLIPS  # 12 * 11 * 10 * 9 * 8 * 7 ways to place 6 edges


def edge_index(states: Sequence[CubieState], tracked: tuple[int, ...]) -> Ints:
    """Number where the ``tracked`` edges are, and their flips, in each state."""
    ep = np.array([state.ep for state in states], dtype=np.int64)
    eo = np.array([state.eo for state in states], dtype=np.int64)
    slots = np.argsort(ep, axis=1)[:, list(tracked)]
    flips = np.take_along_axis(eo, slots, axis=1)
    return _rank(slots, 12) * _FLIPS + flips @ _FLIP_PLACES


def build_edge_table(tracked: tuple[int, ...]) -> Table:
    """Return the exact distance of every placement of 6 ``tracked`` edges.

    Whether a move flips an edge depends on the slot it is in, so the flips a
    move causes are looked up by placement and then toggled.
    """
    placements = np.array(list(permutations(range(12), 6)), dtype=np.int64)
    lookups = []
    for move in MOVES.values():
        # move.ep says where each slot pulls from; inverted, where each goes.
        goes_to = np.argsort(np.array(move.ep))
        flipped = np.array(move.eo)[goes_to]
        place_to = _rank(goes_to[placements], 12) * _FLIPS
        lookups.append((place_to, flipped[placements] @ _FLIP_PLACES))

    def neighbours(indices: Ints) -> Iterator[Ints]:
        rank, flips = np.divmod(indices, _FLIPS)
        for place_to, toggles in lookups:
            yield place_to[rank] + (flips ^ toggles[rank])

    start = int(_rank(np.array([tracked], dtype=np.int64), 12)[0]) * _FLIPS
    return _fill(EDGE_STATES, start, neighbours)
