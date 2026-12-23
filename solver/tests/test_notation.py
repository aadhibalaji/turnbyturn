"""Notation parsing, formatting and inversion."""

import re

import pytest

from turn_by_turn.cube import MOVES, SOLVED, apply
from turn_by_turn.notation import format_moves, invert, parse


def test_parse_and_format_round_trip() -> None:
    text = "R U2 R' D' F2 L B'"
    assert format_moves(parse(text)) == text


def test_parse_accepts_every_move_and_extra_whitespace() -> None:
    assert parse("  ".join(MOVES) + "\n") == list(MOVES)


def test_parse_empty_string_is_empty_sequence() -> None:
    assert parse("") == []


@pytest.mark.parametrize("bad", ["r", "Rw", "M", "x", "R2'", "R3", "U''", "R,U", "Q"])
def test_parse_rejects_non_htm_tokens(bad: str) -> None:
    with pytest.raises(ValueError, match=re.escape(repr(bad))):
        parse(f"R {bad} U")


def test_invert_undoes_sequence() -> None:
    names = parse("R U2 F' L D B2 U'")
    assert invert(names) == parse("U B2 D' L' F U2 R'")
    assert apply(SOLVED, [MOVES[n] for n in names + invert(names)]) == SOLVED


def test_invert_twice_is_original() -> None:
    names = list(MOVES)
    assert invert(invert(names)) == names
