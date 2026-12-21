# AGENTS.md: rules for every coding agent session

Read this file, `agent-kit/SPEC.md`, and `agent-kit/WORKPLAN.md` before
doing anything.
These rules exist to stop one-shotting: building the whole project, or more
than one approved milestone, in a single session.

## Roles

- **Aadhi** owns the spec, decisions, claims, teach-backs, and merges.
- **Builder agent** implements one approved milestone, then stops.
- **Challenger agent** reviews the PR adversarially and reports findings with
  file references. It does not fix anything.

## Before writing any code

1. Identify the current milestone from `agent-kit/WORKPLAN.md`. Only the next
   unmerged milestone may be worked on.
2. Reply first with **no code**: a microtask checklist, the files each
   microtask touches, the exact commit messages in order, and anything in the
   spec that looks ambiguous or wrong.
3. Wait for Aadhi's approval. Milestone splits are fixed; microtask splits
   are yours to propose, his to approve.

## While building

- One branch per milestone, named as in WORKPLAN
  (`feat/m02-cube-model`, ...). Never commit directly to `main`.
- 2–5 atomic Conventional Commits. Every commit builds and passes tests on
  its own. No WIP commits, no formatting mixed into feature commits, no
  generated binaries.
- If a PR heads past ~600 changed lines (excluding docs and generated
  fixtures), stop and propose a split.
- Update README and docs in the same PR that changes what they describe.
- Open the PR with `.github/pull_request_template.md`, then **stop**. Do not
  start the next milestone, even if there is time left.

## Never

- Work ahead to a later milestone, or add features outside the contract.
- Use any existing cube-solver library. The solver is the project.
- Fake data: every number is measured by a script, every rendered node and
  edge is real solver output. No decorative graphs.
- Hard-code solutions (except disclosed preset demo scrambles).
- Put cube logic in `web/`. Python emits full states; the visualizer only
  draws them.
- Change representation, notation, metric (HTM), trace schema, or claims
  without an ADR in `docs/decisions/` that Aadhi approved.
- Write the teach-back section of a PR. It is Aadhi's.

If the spec seems wrong, stop and flag it. Do not silently change it.

## Commands

```sh
# solver (Python, uv)
cd solver && uv sync && uv run ruff check && uv run ruff format --check \
  && uv run mypy && uv run pytest

# web (TypeScript, Vite)
cd web && npm ci && npm run lint && npm test && npm run build
```
