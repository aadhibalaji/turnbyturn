"""Text notation for half-turn-metric move sequences, such as ``"R U2 R'"``.

Only the 18 HTM face moves are accepted: a face letter in ``URFDLB``,
optionally followed by ``2`` or ``'``. Wide moves, slices, rotations and
spellings like ``R2'`` are rejected rather than guessed at, so a sequence
either means exactly one thing or fails loudly.
"""

from collections.abc import Sequence

from turn_by_turn.cube import MOVES

_INVERSE_SUFFIX = {"": "'", "'": "", "2": "2"}


def parse(text: str) -> list[str]:
    """Split ``text`` on whitespace into move names, rejecting unknown tokens."""
    names = text.split()
    for name in names:
        if name not in MOVES:
            raise ValueError(f"not a half-turn-metric move: {name!r}")
    return names


def format_moves(names: Sequence[str]) -> str:
    """Join move names into the canonical space-separated string."""
    return " ".join(names)


def invert(names: Sequence[str]) -> list[str]:
    """Return the sequence that undoes ``names``: reversed, each move inverted."""
    return [name[0] + _INVERSE_SUFFIX[name[1:]] for name in reversed(names)]
