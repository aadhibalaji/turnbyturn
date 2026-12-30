"""Command line: ``python -m turn_by_turn.cli "R U2 F'"`` solves a 2x2 scramble."""

import argparse
from collections.abc import Sequence

from turn_by_turn.cube import MOVES, SOLVED, apply
from turn_by_turn.notation import format_moves, parse
from turn_by_turn.scramble import check_solution_2x2
from turn_by_turn.search.two_by_two import load_distance_table, solve


def main(argv: Sequence[str] | None = None) -> None:
    """Solve the scramble given on the command line and print the result."""
    parser = argparse.ArgumentParser(
        prog="turn_by_turn.cli", description="Find a shortest solution to a 2x2 scramble."
    )
    parser.add_argument("scramble", help="""moves in quotes, such as "R U2 F'" """)
    args = parser.parse_args(argv)
    try:
        scramble = parse(args.scramble)
    except ValueError as error:
        parser.error(str(error))

    start = apply(SOLVED, [MOVES[name] for name in scramble])
    solution = solve(start, load_distance_table())
    if not check_solution_2x2(start, solution, len(solution)):
        raise RuntimeError(f"solver bug: {format_moves(solution)!r} does not solve the scramble")

    print(f"solution: {format_moves(solution) or '(already solved)'}")
    print(f"moves: {len(solution)} (optimal, half turns count as one)")


if __name__ == "__main__":
    main()
