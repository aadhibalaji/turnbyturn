# Turn by Turn

Shortest-path directions through 43 quintillion cube states.

A Rubik's cube is a graph: every configuration is a node, every twist is an
edge, and solving in the fewest moves is finding the shortest path to the
solved node. This project builds that graph for real, shows why the obvious
shortest-path search drowns on a 3x3, and then shows the smarter search that
survives: a pattern database used as an admissible heuristic inside IDA\*.
The finished piece is a visual demo that travels the graph node by node, a
face turning as each edge is crossed, until it arrives at the solved node.

## Status

Nothing is solved yet. Claims will appear here only once a scripted run backs
them.

| # | Milestone | Status |
|---|---|---|
| 1 | Repo foundation | Done |
| 2 | Cube model and moves | In progress |
| 3 | Scramble, notation, validation | Not started |
| 4 | 2x2 BFS distance table | Not started |
| 5 | 2x2 optimal solver | Not started |
| 6 | 3x3 blind search baseline | Not started |
| 7 | Pattern-database spike | Not started |
| 8 | IDA\* smart search | Not started |
| 9 | Benchmarks and chart | Not started |
| 10 | Trace contract and graph scene | Not started |
| 11 | Search animation | Not started |
| 12 | Solution playback | Not started |
| 13 | Release | Not started |

## Repo map

- `solver/`: Python, the single source of truth for cube logic and search.
- `web/`: TypeScript + Vite + Three.js visualizer that only renders solver
  traces.
- `shared/`: the trace schema and golden fixtures both sides test against.
- `data/`: small committed benchmark results and preset demo traces.
- `agent-kit/`: the spec, workplan, and handoff that agents build against.
- `docs/`: architecture notes and decisions (ADRs).

## Run it

```sh
cd solver && uv sync && uv run pytest
cd web && npm ci && npm run dev
```

## How this is built

The code is written by AI coding agents working under a spec, milestone
contracts, and review by Aadhi, who owns the design, decisions, and claims,
and writes each milestone's teach-back himself. See `AGENTS.md` and the
`agent-kit/` folder (spec, workplan, handoff).
