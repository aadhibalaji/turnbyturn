"""Scripted measurements: ``python -m turn_by_turn.benchmarks [blind|patterns]``.

``blind`` (the default) runs blind search on the 3x3 and uses several GB of
memory. ``patterns`` builds the candidate pattern databases and measures how
strong a lower bound each combination gives. Results are written to
``data/benchmarks/`` and quoted in ``docs/benchmarks.md``.
"""

import argparse
import hashlib
import json
import platform
import random
import resource
import sys
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply
from turn_by_turn.notation import format_moves
from turn_by_turn.scramble import check_solution, random_scramble
from turn_by_turn.search.blind import solve_blind
from turn_by_turn.search.pattern_db import (
    EDGE_SETS,
    Ints,
    Table,
    build_corner_table,
    build_edge_table,
    corner_index,
    edge_index,
)

RESULTS_DIR = Path(__file__).resolve().parents[3] / "data" / "benchmarks"
SEED = 2026
MAX_STATES = 10_000_000


def _scrambled(names: list[str]) -> CubieState:
    return apply(SOLVED, [MOVES[name] for name in names])


def _peak_resident_bytes() -> int:
    """Most RAM held at once. Memory the system swapped out or compressed is not counted."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else peak * 1024  # Linux reports KB


def benchmark_blind(
    max_states: int = MAX_STATES, max_depth: int = 5, per_depth: int = 5
) -> dict[str, Any]:
    """Run blind search on easy scrambles of known depth, then on a hard one.

    A scramble of n moves can be closer than n from solved, so each is filed
    under the length of the shortest solution found, and only kept if that
    is the depth being measured.
    """
    rng = random.Random(SEED)
    solved_runs = []
    for depth in range(1, max_depth + 1):
        kept = 0
        while kept < per_depth:
            scramble = random_scramble(depth, rng)
            start = _scrambled(scramble)
            found = solve_blind(start, max_states)
            if found.solution is None:
                raise RuntimeError(f"state limit is too low for depth {depth}")
            if not check_solution(start, found.solution, len(found.solution)):
                raise RuntimeError(f"solver bug on scramble {format_moves(scramble)!r}")
            if len(found.solution) != depth:
                continue
            kept += 1
            solved_runs.append(
                {
                    "depth": depth,
                    "scramble": format_moves(scramble),
                    "seen": found.seen,
                    "expanded": found.expanded,
                    "seconds": round(found.seconds, 4),
                }
            )

    scramble = random_scramble(30, rng)
    deep = solve_blind(_scrambled(scramble), max_states)
    return {
        "seed": SEED,
        "max_states": max_states,
        "machine": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}",
        "solved_runs": solved_runs,
        "deep_run": {
            "scramble": format_moves(scramble),
            "gave_up": deep.solution is None,
            "seen": deep.seen,
            "expanded": deep.expanded,
            "seconds": round(deep.seconds, 1),
            "peak_resident_bytes": _peak_resident_bytes(),
            "layers": [
                {"depth": depth, "states": layer.states, "seconds": round(layer.seconds, 3)}
                for depth, layer in enumerate(deep.layers)
            ],
        },
    }


def lower_bound_stats(bounds: Table) -> dict[str, Any]:
    """Summarise the lower bounds a heuristic gave on a sample of cubes."""
    counts = np.bincount(bounds)
    return {
        "mean": round(float(bounds.mean()), 3),
        "cubes_by_bound": {str(b): int(n) for b, n in enumerate(counts) if n},
    }


def benchmark_patterns(cubes: int = 20_000) -> dict[str, Any]:
    """Build each candidate table, then compare combinations on the same cubes.

    Several tables combine by taking the largest bound, because each one is a
    lower bound on its own.
    """
    rng = random.Random(SEED)
    sample = [_scrambled(random_scramble(30, rng)) for _ in range(cubes)]

    first, last = EDGE_SETS
    builders: dict[str, tuple[Callable[[], Table], Callable[[Sequence[CubieState]], Ints]]] = {
        "corners": (build_corner_table, corner_index),
        "first edges": (lambda: build_edge_table(first), lambda s: edge_index(s, first)),
        "last edges": (lambda: build_edge_table(last), lambda s: edge_index(s, last)),
    }
    tables, bounds = {}, {}
    for name, (build, index) in builders.items():
        began = time.perf_counter()
        table = build()
        seconds = time.perf_counter() - began
        tables[name] = {
            "bytes": table.nbytes,
            "build_seconds": round(seconds, 1),
            "deepest": int(table.max()),
            "sha256": hashlib.sha256(table.tobytes()).hexdigest(),
        }
        bounds[name] = table[index(sample)]

    options = {
        "A": ["corners"],
        "B": ["corners", "first edges"],
        "C": ["corners", "first edges", "last edges"],
    }
    return {
        "seed": SEED,
        "cubes": cubes,
        "machine": f"{platform.system()} {platform.machine()}, Python {platform.python_version()}",
        "peak_resident_bytes": _peak_resident_bytes(),
        "tables": tables,
        "options": {
            option: {
                "tables": names,
                "bytes": sum(tables[name]["bytes"] for name in names),
                **lower_bound_stats(np.maximum.reduce([bounds[name] for name in names])),
            }
            for option, names in options.items()
        },
    }


def main() -> None:
    """Run the chosen benchmark at full size and save it."""
    parser = argparse.ArgumentParser(prog="turn_by_turn.benchmarks")
    parser.add_argument("name", nargs="?", choices=["blind", "patterns"], default="blind")
    if parser.parse_args().name == "blind":
        results, path = benchmark_blind(), RESULTS_DIR / "blind_3x3.json"
    else:
        results, path = benchmark_patterns(), RESULTS_DIR / "pattern_databases.json"
    path.write_text(json.dumps(results, indent=2) + "\n")
    print(f"saved: {path}")


if __name__ == "__main__":
    main()
