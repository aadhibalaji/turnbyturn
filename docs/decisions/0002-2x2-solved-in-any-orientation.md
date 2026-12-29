# 0002. A 2x2 is solved in any orientation

- **Status:** Accepted
- **Date:** 2026-12-29
- **Milestone:** M5

## Context

A 3x3 has fixed centres that say which colour belongs on which face. A 2x2 has
none, so "solved" needs a definition. The same cube can be held 24 ways, and
the M4 table (3,674,160 states, at most 11 moves) counts those as one state.

## Decision

A 2x2 is solved when every face is a single colour, however the cube is held.
`check_solution_2x2` tests exactly that. The 3x3 `check_solution` is unchanged.

## Consequences

The solver's lengths agree with the M4 table and the known maximum of 11.
A solution may finish with the cube held differently from how it started, so
the visualizer must not assume white ends on top.
