# 0003. Use the corner table and both edge tables

- **Status:** Accepted
- **Date:** 2027-01-01
- **Milestone:** M7

## Context

IDA* needs a lower bound on the distance to solved. Three combinations of
pattern databases were measured (`docs/benchmarks.md`). "States visited" is the
average for a search limited to 10 moves.

| Option | Tables | Size | Average bound | States visited |
|---|---|---:|---:|---:|
| A | corners | 88 MB | 8.76 | 25,555 |
| B | corners + first edges | 131 MB | 8.85 | 240 |
| C | corners + first edges + last edges | 173 MB | 8.88 | 129 |

The average bounds are nearly equal, but the states visited are not. Searches
lose most of their time where the bound is low, and the edge tables raise it there.

## Decision

Use option C: the corners and both sets of 6 edges, taking the largest bound.
The tables are built with NumPy, which becomes the solver's first runtime
dependency.

## Consequences

- C visits about 198 times fewer states than A and about half as many as B.
- It costs 173 MB and about 13 seconds to build. The tables are not committed.
- Each state needs three lookups instead of one. Whether that cancels some of the
  gain is for M8 and M9 to measure.
- Tables of 7 edges (about 511 MB each) were not tried.
