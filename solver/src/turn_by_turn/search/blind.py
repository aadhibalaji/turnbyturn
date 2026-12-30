"""Blind breadth-first search on the 3x3: the baseline that drowns.

It knows nothing about which states are closer to solved, so it tries all of
them, nearest first. The answer is a shortest solution, but every state seen
has to be remembered, and that is what runs out.

Dijkstra's algorithm would gain nothing here. Every move costs 1, so its
priority queue would hand states back in the same layer order as BFS.
"""

import time
from typing import NamedTuple

from turn_by_turn.cube import MOVES, SOLVED, CubieState, multiply
from turn_by_turn.notation import invert
from turn_by_turn.scramble import validate


class Layer(NamedTuple):
    """One finished layer: every state exactly this many moves from the start."""

    states: int
    seconds: float  # since the search began


class BlindResult(NamedTuple):
    """What a search found and what it cost."""

    solution: list[str] | None  # None means it hit the state limit and gave up
    seen: int  # distinct states held in memory, including the start
    expanded: int  # states whose moves were tried
    layers: list[Layer]  # finished layers only; index 0 is the start itself
    seconds: float


def solve_blind(start: CubieState, max_states: int) -> BlindResult:
    """Return a shortest solution to ``start``, or give up at ``max_states`` seen.

    States are checked as they are discovered. Layers are discovered in order,
    so the first route found to solved is a shortest one.
    """
    validate(start)
    began = time.perf_counter()
    arrived_by = {start: ""}  # state -> the move that first reached it
    layers = [Layer(1, 0.0)]
    expanded = 0

    def result(solution: list[str] | None) -> BlindResult:
        seconds = time.perf_counter() - began
        return BlindResult(solution, len(arrived_by), expanded, layers, seconds)

    if start == SOLVED:
        return result([])
    frontier = [start]
    while True:
        next_frontier = []
        for state in frontier:
            expanded += 1
            for name, move in MOVES.items():
                neighbour = multiply(state, move)
                if neighbour in arrived_by:
                    continue
                if len(arrived_by) >= max_states:
                    return result(None)
                arrived_by[neighbour] = name
                if neighbour == SOLVED:
                    return result(_path_to_solved(arrived_by))
                next_frontier.append(neighbour)
        frontier = next_frontier
        layers.append(Layer(len(frontier), time.perf_counter() - began))


def _path_to_solved(arrived_by: dict[CubieState, str]) -> list[str]:
    """Walk back from solved to the start, then return the moves in order."""
    path = []
    state = SOLVED
    while name := arrived_by[state]:
        path.append(name)
        state = multiply(state, MOVES[invert([name])[0]])
    return path[::-1]
