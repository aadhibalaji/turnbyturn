"""Measure blind search on the 3x3: ``python -m turn_by_turn.benchmarks``.

Uses several GB of memory at the default limit. Results are written to
``data/benchmarks/blind_3x3.json`` and quoted in ``docs/benchmarks.md``.
"""

import json
import platform
import random
import resource
import sys
from pathlib import Path
from typing import Any

from turn_by_turn.cube import MOVES, SOLVED, CubieState, apply
from turn_by_turn.notation import format_moves
from turn_by_turn.scramble import check_solution, random_scramble
from turn_by_turn.search.blind import solve_blind

RESULTS_PATH = Path(__file__).resolve().parents[3] / "data" / "benchmarks" / "blind_3x3.json"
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


def main() -> None:
    """Run the full benchmark and save it."""
    results = benchmark_blind()
    RESULTS_PATH.write_text(json.dumps(results, indent=2) + "\n")
    print(f"saved: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
