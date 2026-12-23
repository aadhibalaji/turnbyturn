"""State validation and solution replay checking.

A tuple of numbers is not automatically a cube. A real cube can only reach
states that obey three laws, and ``validate`` rejects anything that breaks
them (see ``docs/architecture.md`` for why each law holds).
"""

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
