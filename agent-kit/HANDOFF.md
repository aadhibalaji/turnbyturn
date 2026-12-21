# Turn by Turn — Coding Agent Handoff

Prepared Dec 18, 2026. Spec and workplan approved as the working version.

## When to switch

Now. Planning has done its job: name, stack, look, camera, scope, claims,
milestone splits, and repo conventions are all decided. The two open items
(demo scramble depth, deploy target) are deliberately decided later from
benchmarks and the finished demo. Waiting on them would just be stalling.

The switch does not mean "tell an agent to build the project." It means
starting Milestone 1, foundation only, under the contract below. One
milestone per session. If Milestone 1 finishes early, stop, write the
teach-back, and end the session. That restraint is the anti-one-shot system
working, not wasted time.

## Aadhi's setup steps (about 10 minutes)

1. Create an empty GitHub repo named `turn-by-turn`. Public from the start is
   recommended: the consistent commit history is part of the story. Do not
   let GitHub generate a README, license, or .gitignore; an empty repo keeps
   the first commit clean and yours.
2. Clone it locally.
3. Copy `SPEC.md`, `WORKPLAN.md`, and `HANDOFF.md` into `agent-kit/`.
4. Make the initial commit yourself:
   `docs: add project spec and workplan`
5. Open your coding agent in the repo and paste the kickoff prompt below.
6. The agent's first reply must be a microtask checklist and commit plan,
   with no code written. Approve or edit it before anything is built.

## Milestone 1 contract

**Goal:** a clean, empty-but-real repo that builds, tests, and enforces the
workflow. No solver code.

**Branch:** `chore/m01-repo-foundation` · **PR:** one, merge commit, no squash.

**In scope**

- Repo layout from `WORKPLAN.md` (solver/, web/, shared/, data/, docs/).
- Python tooling: `pyproject.toml`, package skeleton, pytest wired up with
  one trivial passing test.
- Web tooling: Vite + TypeScript + Three.js skeleton that builds and shows a
  placeholder cream page. No graph scene yet.
- `AGENTS.md` with the agent rules from the spec and workplan.
- PR template, ADR template, devlog template and first devlog entry stub.
- CI workflow running Python and web checks; `.gitignore`, `.editorconfig`.
- README v0: name, tagline, idea paragraph, status table of milestones,
  honest agent-built-under-spec note.

**Out of scope**

- Any cube model, move logic, search code, or graph rendering.
- Deploy setup, license choice beyond a placeholder decision, demo assets.

**Acceptance checks**

- Fresh clone: Python tests pass, web build passes, CI green on the PR.
- `AGENTS.md` alone would stop a new agent session from one-shotting.
- Commit history on the branch reads as 3–5 atomic Conventional Commits.

**Teach-back before merge:** explain, in your own words, how the
milestone/branch/PR system prevents one-shotting, and what each top-level
folder is for. (Done as devlog entry 001; the devlog was dropped after M1,
see ADR 0001.)

## Kickoff prompt for the coding agent (paste as-is)

```text
You are the builder agent for Turn by Turn. Read agent-kit/SPEC.md
and agent-kit/WORKPLAN.md in full before doing anything.

Rules you must follow:
- Work only on Milestone 1 (repo foundation). Do not start Milestone 2 or
  write any cube/solver/graph code, even if it seems easy or helpful.
- Milestone splits are fixed. Microtask splits are yours to propose.
- One branch: chore/m01-repo-foundation. Atomic Conventional Commits.
  Every commit must build and pass tests on its own.
- No solver libraries, no fake data, no scope additions. If something in
  the spec seems wrong, stop and flag it instead of silently changing it.

Your first reply must contain NO code. Give me:
1. A microtask checklist for Milestone 1, in order.
2. The files you will create or modify for each microtask.
3. A commit plan: the exact commit messages, in order.
4. Anything in the spec/workplan you think is ambiguous or wrong.

Wait for my approval of that plan before writing any code.
```

## Challenger prompt (after the builder opens the PR)

```text
You are the challenger agent for Turn by Turn Milestone 1. Read
agent-kit/SPEC.md, agent-kit/WORKPLAN.md, and the open PR diff. Your job is
to break it, not praise it.

Check specifically:
- Did anything from later milestones sneak in?
- Does a fresh clone actually build and pass tests and CI?
- Would AGENTS.md stop a future agent from one-shotting or faking data?
- Are commits atomic, messages conventional, and docs updated in the same PR?
- Is anything in the README a claim we have not earned yet?

Report findings as a list with file references. Do not fix anything yourself;
the builder fixes, I judge.
```

## When to come back to Muse

Muse stays your spec and learning coach; the coding agent is the builder.
Come back at the gates, not for routine implementation:

- After the Milestone 1 PR: review and teach-back.
- Before Milestone 7: pattern-database decision from measured tradeoffs.
- After Milestone 9: benchmark claims check before they enter the README.
- At Milestone 12: visual review against the storyboard.
- Milestone 13: LinkedIn post from the PR teach-backs.

## Pacing reminder

Roughly 3–4 sessions per week, one milestone per session, alongside DSA,
OpScribe, and Cloud Closet. Consistent, readable commits beat a heroic
weekend. The commit graph is part of the final post's evidence.
