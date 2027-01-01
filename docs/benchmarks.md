# Benchmarks

Every number here comes from a scripted run. Large generated files are not
committed; the command that rebuilds them is.

## 2x2 distance table (M4)

```sh
cd solver && uv run python -m turn_by_turn.search.two_by_two
```

The metric is HTM, so a half turn counts as one move.

| Depth | States |
|---:|---:|
| 0 | 1 |
| 1 | 9 |
| 2 | 54 |
| 3 | 321 |
| 4 | 1,847 |
| 5 | 9,992 |
| 6 | 50,136 |
| 7 | 227,536 |
| 8 | 870,072 |
| 9 | 1,887,748 |
| 10 | 623,800 |
| 11 | 2,644 |
| **Total** | **3,674,160** |

Every 2x2 state is at most 11 moves from solved. About half (51.4%) are
exactly 9 moves away, and only 2,644 (0.07%) need all 11.

| Output | Value |
|---|---|
| File | `data/tables/2x2.bin` (gitignored) |
| Size | 3,674,160 bytes, one per state |
| Build time | 2.4 s (Apple M3, Python 3.11.6, single run) |
| SHA-256 | `5ea057297093be58ae3cbb36ef471415e30eb6b600356c2c0237f5174fb1e6c2` |

The tests rebuild the table and check it against this checksum.

## 3x3 blind search (M6)

```sh
cd solver && uv run python -m turn_by_turn.benchmarks
```

Single run on an Apple M3 with 16 GB of memory, Python 3.11.6, seed 2026, HTM.
Raw results: `data/benchmarks/blind_3x3.json`. The counts are the same on every
run; the times are not.

### A well-scrambled cube: it gives up

Breadth-first search from a 30-move scramble, stopped at 10 million states:

| Moves from the scramble | New states | Growth | Finished after |
|---:|---:|---:|---:|
| 0 | 1 | – | 0 s |
| 1 | 18 | 18.0× | 0 s |
| 2 | 243 | 13.5× | 0.001 s |
| 3 | 3,240 | 13.3× | 0.019 s |
| 4 | 43,239 | 13.3× | 0.244 s |
| 5 | 574,908 | 13.3× | 3.53 s |
| 6 | 7,618,438 | 13.3× | 50.1 s |

It gave up after 61.9 s, 1,759,913 states into layer 7, without finding
solved. All it proved is that this scramble is more than 6 moves from solved.

Peak resident memory was 4.0 GB. That understates what the search
needed: macOS swapped part of it to disk during the run, which may also have
slowed the last layers.

### Easy scrambles: it works, at a growing price

Average over 5 random scrambles at each true distance:

| Distance | States seen | States expanded | Time |
|---:|---:|---:|---:|
| 1 | 12 | 1 | 4e-05 s |
| 2 | 145 | 10 | 0.0007 s |
| 3 | 2,342 | 176 | 0.012 s |
| 4 | 21,945 | 1,643 | 0.11 s |
| 5 | 452,621 | 34,012 | 2.6 s |

The cost varies a lot within a distance, because it depends on how early in the
last layer solved turns up.

### What this does and does not show

- Each layer is about 13 times bigger than the one before. At that rate layer 7
  would hold about 100 million states. That is a projection, not a measurement.
- A faster implementation would reach another layer or two. It would not change
  the growth, and some 3x3 states are 20 moves from solved.

## Pattern database candidates (M7)

```sh
cd solver && uv run python -m turn_by_turn.benchmarks patterns
```

Single run on an Apple M3 with 16 GB of memory, Python 3.11.6, seed 2026, HTM.
Raw results and full checksums: `data/benchmarks/pattern_databases.json`. Peak
resident memory was 1.7 GB.

| Table | Bytes | Build time | Deepest entry | SHA-256 |
|---|---:|---:|---:|---|
| corners | 88,179,840 | 5.6 s | 11 | `a8f48d1e8dcc87e9…` |
| first edges | 42,577,920 | 3.7 s | 10 | `ccddd101d94b8564…` |
| last edges | 42,577,920 | 3.6 s | 10 | `6dce8d1a6ab26379…` |

Each entry is one byte. The tables are rebuilt by the script and not committed.

Tables combine by taking the largest lower bound. On the same 20,000 cubes, each
scrambled with 30 random moves:

| Option | Tables | Size | Average lower bound | Cubes with a bound of 6 or less |
|---|---|---:|---:|---:|
| A | corners | 88 MB | 8.76 | 1.69% |
| B | corners + first edges | 131 MB | 8.85 | 0.11% |
| C | corners + first edges + last edges | 173 MB | 8.88 | 0.00% |

The averages are close. The edge tables mostly help by removing the low bounds,
which are the cubes a search would fail to prune.

### States a search would visit

This counts the move sequences left after pruning, in a search for solutions of
up to 10 moves, averaged over 20 of the same cubes:

| Option | States visited |
|---|---:|
| A | 25,555 |
| B | 240 |
| C | 129 |

This is a count, not a speed. C looks up three tables per state where A looks up
one, and the time that takes is not measured here. Option C was chosen (ADR 0003).
