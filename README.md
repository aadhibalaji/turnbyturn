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

The 2x2 is fully mapped: all 3,674,160 states, none more than 11 moves from
solved ([results](docs/benchmarks.md)). The solver is optimal for every 2x2
scramble.

On the 3x3, blind search drowns: each extra move makes it about 13 times bigger,
and it gave up at 10 million states having finished only 6 moves out. The
lookup tables that will guide the smart search are built and measured
([decision](docs/decisions/0003-pattern-databases.md)), but the search itself is
not. Claims appear here only once a scripted run backs them.

| # | Milestone | Status |
|---|---|---|
| 1 | Repo foundation | Done |
| 2 | Cube model and moves | Done |
| 3 | Scramble, notation, validation | Done |
| 4 | 2x2 BFS distance table | Done |
| 5 | 2x2 optimal solver | Done |
| 6 | 3x3 blind search baseline | Done |
| 7 | Pattern-database spike | Done |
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

Solve a 2x2 scramble (the first run builds the distance table, which takes a
few seconds):

```sh
cd solver && uv run python -m turn_by_turn.cli "R U2 F' L D B2 R' U"
# solution: D' B D2 L' B' L D2 B'
# moves: 8 (optimal, half turns count as one)
```

## How this is built

The code is written by AI coding agents working under a spec, milestone
contracts, and review by Aadhi, who owns the design, decisions, and claims,
and writes each milestone's teach-back himself. See `AGENTS.md` and the
`agent-kit/` folder (spec, workplan, handoff).
