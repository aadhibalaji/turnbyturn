# 0001. Drop the devlog

- **Status:** Accepted
- **Date:** 2026-12-21
- **Milestone:** M2

## Context

The workflow asked for one devlog entry per milestone, written by Aadhi, to
feed the final LinkedIn post. After M1 it was extra ceremony on top of the
teach-back, which already asks for the same explanation in his own words.

## Decision

Stop keeping a devlog. `docs/devlog/` is removed; entry 001 stays in git
history. Each milestone PR's teach-back section takes its place, as the
merge gate and as the source for the LinkedIn post.

## Consequences

One less file per milestone. The PR history becomes the record of what was
learned, so teach-backs must actually be written in the PR before merge.
