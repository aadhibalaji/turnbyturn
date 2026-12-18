# Turn by Turn — Work Plan and Repo Workflow

Status: approved as the working version, Dec 18, 2026.
Companion to `SPEC.md`. The spec says what we are building and why; this
document says how the work is split so the GitHub history tells the story.

## The split rule (who decides what)

Two levels of splitting, deliberately owned by different people:

1. **Milestone splits are ours, not the coding agent's.** Each milestone below
   is one branch and one pull request, with its goal, scope, acceptance tests,
   and teach-back question fixed in advance. If the agent defined its own
   splits, it would optimize for finishing fast, and the project would quietly
   become one giant PR. That is the one-shot failure mode in a trench coat.
2. **Microtask splits are the coding agent's.** Inside an approved milestone,
   the builder agent proposes a checklist of small tasks, the files it will
   touch, and a commit plan, before writing any code. Aadhi approves or edits
   that checklist. Then the agent implements it commit by commit and stops at
   the PR. The challenger agent reviews adversarially; Aadhi judges, writes
   the devlog entry, teaches back the concept, and merges.

Nothing starts until the previous milestone is merged. No branch lives longer
than a few days. If a PR is heading past roughly 600 changed lines (excluding
docs and generated fixtures), it gets split before it gets merged.

## Repo layout

```text
turn-by-turn/
├── README.md                  # what it is, demo link, results, how to run
├── AGENTS.md                  # rules every coding agent session must follow
├── agent-kit/                 # SPEC.md (the contract), WORKPLAN.md, HANDOFF.md
├── docs/
│   ├── architecture.md        # solver / trace / visualizer boundaries
│   ├── trace-format.md        # the Python-to-TypeScript contract
│   ├── benchmarks.md          # method, commands, and measured results
│   ├── decisions/             # one short ADR per real decision
│   └── devlog/                # one entry per milestone, written by Aadhi
├── solver/                    # Python: the single source of truth
│   ├── pyproject.toml
│   ├── src/turn_by_turn/
│   │   ├── cube.py            # cubie state and moves
│   │   ├── notation.py        # move notation parsing/formatting
│   │   ├── scramble.py        # scrambles, validation, replay checking
│   │   ├── search/            # BFS baseline, IDA*, pattern database
│   │   ├── benchmarks.py
│   │   ├── trace.py           # emits traces for the visualizer
│   │   └── cli.py
│   └── tests/
├── web/                       # TypeScript + Vite + Three.js visualizer
│   ├── package.json
│   ├── index.html
│   └── src/                   # scene, graph, cube rendering, UI, trace types
├── shared/
│   ├── trace-schema.json      # versioned schema both sides validate
│   └── fixtures/              # golden trace tested in Python and TypeScript
├── data/
│   ├── benchmarks/            # small measured results, committed
│   └── traces/                # preset demo traces, committed
└── .github/
    ├── workflows/ci.yml
    └── pull_request_template.md
```

Large generated files (pattern databases, BFS tables) are gitignored. What
gets committed is the script that generates them, plus their size, generation
command, and checksum in `docs/benchmarks.md`, so anyone can reproduce them.

## Branch, commit, and PR conventions

- `main` is always working. No direct commits to `main` after the initial
  commit; everything lands through a milestone PR.
- Branch names: `chore/m01-repo-foundation`, `feat/m02-cube-model`,
  `experiment/m07-pattern-db-spike`, `docs/m13-release`, `fix/<short-name>`.
- Merge with a merge commit, not squash. Squashing would erase the atomic
  commits we deliberately made; a merge commit keeps them and still gives a
  clean first-parent history where each merge is one milestone.
- Commit messages use Conventional Commits, imperative mood, short subject:
  `feat(solver): add cubie move engine`, `test(solver): verify move
  invariants`, `docs: record pattern-database decision`, `ci: run solver and
  web checks`. Body explains why when it is not obvious.
- One logical change per commit. Every commit builds and passes tests on its
  own. No WIP commits, no formatting mixed into feature commits, no generated
  binaries.
- Tags mark the story beats: `v0.1` when the 2x2 solver works, `v0.2` when
  IDA* beats the blind baseline, `v1.0` when the demo ships.
- Attribution stays honest: PR descriptions note the work was agent-built
  under Aadhi's spec and supervision, and the README says the same. The
  devlog is Aadhi's own writing.

### PR template (every milestone)

- Milestone contract: goal, in scope, out of scope.
- What changed, in plain language.
- How it was verified: exact commands and results, not "tests pass."
- Screenshot or short recording for anything visual.
- Claims check: does this change any number or claim in the README/spec?
- Teach-back: Aadhi's explanation of the milestone concept, plus devlog link.

### Quality gates (CI on every PR)

- Python: `ruff` (lint/format), `pytest`. Type checking with `mypy` on the
  solver package if it stays painless; drop it if it becomes ceremony.
- Web: `tsc --noEmit`, ESLint + Prettier, `vitest`, production build.
- Lockfiles committed. `.editorconfig` and `.gitignore` from day one.

## Milestone splits

Each milestone: one branch, one PR, 2–5 atomic commits, one devlog entry,
one teach-back. Commit lists below are the expected shape; the builder agent
proposes the exact microtasks inside the milestone for Aadhi's approval.

### Phase 0 — Foundation

**M1. Repo foundation** — `chore/m01-repo-foundation`
Commits: initial README + spec; repo layout and tooling config; CI workflow;
`AGENTS.md`, PR template, ADR and devlog templates.
Done when: empty project builds, CI is green, and an agent session reading
`AGENTS.md` knows the rules. No solver code.
Teach-back: how the milestone/branch/PR system prevents one-shotting.

### Phase 1 — Cube core (Python)

**M2. Cube model and moves** — `feat/m02-cube-model`
Commits: cubie state and move tables; invariant tests (move^4, inverses,
sexy move x6); docs on the representation.
Done when: ground-truth invariant tests pass.
Teach-back: why a cubie model instead of stickers.

**M3. Scramble, notation, validation** — `feat/m03-scramble-validation`
Commits: notation parser/formatter; scramble generation; validator and
solution replay checker; tests.
Done when: scramble + inverse always solves, invalid states are rejected.
Teach-back: what makes a cube state physically impossible (parity).

### Phase 2 — The 2x2 proof

**M4. 2x2 BFS distance table** — `feat/m04-2x2-bfs`
Commits: state encoding; BFS table generation script; verification of layer
counts (sum 3,674,160, max depth 11); results documented.
Done when: the full graph is mapped and the numbers match known results.
Teach-back: why BFS layers are exact distances, and why Dijkstra = BFS here.

**M5. 2x2 optimal solver** — `feat/m05-2x2-solver` — tag `v0.1`
Commits: solver by descending the distance table; small CLI; tests against
the table on random scrambles.
Done when: any 2x2 scramble solves optimally and replay-verifies.
Teach-back: how a distance table turns solving into downhill walking.

### Phase 3 — The 3x3 search story

**M6. Blind search baseline** — `feat/m06-blind-baseline`
Commits: 3x3 BFS/Dijkstra with node counters; benchmark script; measured
explosion results committed; docs explaining the failure.
Done when: we have honest numbers for where blind search dies.
Teach-back: branching factor and why the frontier explodes.

**M7. Pattern-database spike** — `experiment/m07-pattern-db-spike`
Commits: candidate table generation (starting with corners); measurement
report (size, generation time, heuristic strength); ADR recording the choice.
Done when: Aadhi picks the table based on measured tradeoffs. Spike code that
does not survive is deleted in the same PR; the report and decision merge.
Teach-back: why an exact answer to an easier puzzle is a safe lower bound.

**M8. IDA\* smart search** — `feat/m08-ida-star` — tag `v0.2`
Commits: heuristic lookup; IDA* with move pruning; optimality tests against
BFS on shallow scrambles; pruning-safety tests.
Done when: IDA* matches BFS solution lengths everywhere BFS can check.
Teach-back: admissibility, and why pruning never removes the optimal path.

**M9. Benchmarks and chart** — `feat/m09-benchmarks`
Commits: benchmark harness (blind vs smart by scramble depth); measured
results data; chart generation; README results section with honest limits.
Done when: every number in the README comes from a scripted run.
Teach-back: what the chart proves and what it does not.

### Phase 4 — The visual demo (TypeScript)

**M10. Trace contract and graph scene** — `feat/m10-trace-and-scene`
Commits: trace schema + Python emitter; TypeScript trace types and loader;
static graph-world scene rendering a real golden trace; cross-language
fixture tests.
Done when: the cream graph world renders real solver data, nothing faked.
Teach-back: why the visualizer holds no cube logic.

**M11. Search animation** — `feat/m11-search-animation`
Commits: overview branching animation; pruning cuts; live counters and
playback controls.
Done when: blind explosion vs smart pruning is readable on a phone screen.
Teach-back: what the counters mean in algorithm terms.

**M12. Solution playback** — `feat/m12-solution-playback`
Commits: traveling camera along the path; synchronized face turns; path
gradient and whimsical polish; preset demo traces generated by Python.
Done when: the 30–45 second storyboard plays end to end.
Teach-back: how a solution path in the graph becomes directions.

### Phase 5 — Ship

**M13. Release** — `docs/m13-release` — tag `v1.0`
Commits: final README (demo link, results, honest limits, how to run);
deploy configuration; final preset traces; devlog wrap-up and LinkedIn post
draft from the devlog.
Done when: a stranger can open the demo, read the README, and reproduce the
benchmarks. Video recorded from the deployed demo.

## Documentation standards

- README is updated in the same PR that changes what it describes. It always
  has: one-paragraph idea, demo link/GIF, measured results with limits, how
  to run solver and web, repo map, and the honest agent-built note.
- Every real decision gets a short ADR in `docs/decisions/` in the PR that
  implements it. No decision lives only in chat history.
- Public Python functions get docstrings; algorithm code comments explain
  invariants and why, not what the next line does.
- The devlog entry is part of the milestone PR, written by Aadhi before merge.
