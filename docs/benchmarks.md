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
