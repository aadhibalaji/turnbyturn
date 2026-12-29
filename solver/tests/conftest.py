"""Fixtures shared between test files."""

import pytest

from turn_by_turn.search.two_by_two import build_distance_table


@pytest.fixture(scope="session")
def distances() -> bytearray:
    """The complete 2x2 table, built once because it takes a few seconds."""
    return build_distance_table()
