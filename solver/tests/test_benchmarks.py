"""The benchmark script, at a size small enough for CI."""

from collections.abc import Sequence
from typing import Any

import numpy as np

from turn_by_turn.benchmarks import benchmark_blind, count_visited, lower_bound_stats
from turn_by_turn.cube import SOLVED, CubieState
from turn_by_turn.search.pattern_db import Ints


def without_measurements(results: dict[str, Any]) -> list[Any]:
    """Everything except time and memory, which vary between runs."""
    deep = results["deep_run"]
    return [
        [(r["depth"], r["scramble"], r["seen"], r["expanded"]) for r in results["solved_runs"]],
        (deep["scramble"], deep["gave_up"], deep["seen"], deep["expanded"]),
        [layer["states"] for layer in deep["layers"]],
    ]


def test_same_seed_gives_same_counts() -> None:
    first = benchmark_blind(max_states=5000, max_depth=2, per_depth=3)
    second = benchmark_blind(max_states=5000, max_depth=2, per_depth=3)
    assert without_measurements(first) == without_measurements(second)
    assert [run["depth"] for run in first["solved_runs"]] == [1, 1, 1, 2, 2, 2]
    assert first["deep_run"]["gave_up"]
    assert first["deep_run"]["seen"] == 5000


def test_lower_bound_stats() -> None:
    stats = lower_bound_stats(np.array([8, 9, 9, 10], dtype=np.uint8))
    assert stats == {"mean": 9.0, "cubes_by_bound": {"8": 1, "9": 2, "10": 1}}


def test_count_visited() -> None:
    def no_help(states: Sequence[CubieState]) -> Ints:
        return np.zeros(len(states), dtype=np.int64)

    useless, hopeless = np.array([0], dtype=np.uint8), np.array([20], dtype=np.uint8)
    # With nothing pruned: 1 start + 18 single moves + 243 non-redundant pairs.
    assert count_visited(SOLVED, 2, [(useless, no_help)]) == [262]
    # Adding a table that rules everything out leaves only the start.
    assert count_visited(SOLVED, 2, [(useless, no_help), (hopeless, no_help)]) == [262, 1]
