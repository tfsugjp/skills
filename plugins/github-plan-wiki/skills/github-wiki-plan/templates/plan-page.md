<!--
Template for a single wiki plan page: plan/<yyyy-MM-dd>/<slug>.md
Copy this, fill in the placeholders, and write the paired <slug>_ja.md as a
1:1 translation (same headings, same table rows, same order).
-->

# <Plan Title>

[日本語](https://github.com/<owner>/<repo>/wiki/<slug>_ja)

## Summary

<One paragraph: what this plan implements and why.>

## Tracking

| Type | Issue |
|---|---|
| Parent | [Issue #<n>](https://github.com/<owner>/<repo>/issues/<n>) |
| Sub-issue / PR layer | [Issue #<n>](https://github.com/<owner>/<repo>/issues/<n>) |

### PR stack

| Order | Layer | Head branch | Base branch | Related issue | Depends on |
|---:|---|---|---|---|---|
| 1 | <ADR/design, when applicable> | <branch> | <default branch> | [#<n>](https://github.com/<owner>/<repo>/issues/<n>) | — |
| 2 | <source code and corresponding tests> | <branch> | <previous layer branch> | [#<n>](https://github.com/<owner>/<repo>/issues/<n>) | <PR #> |
| 3 | <user documentation, when applicable> | <branch> | <previous layer branch> | [#<n>](https://github.com/<owner>/<repo>/issues/<n>) | <PR #> |

## Background

<Why this change is needed — the problem or need that prompted it.>

## Design

<Implementation approach, key files/components touched, alternatives considered if relevant.>

## Implementation phases

1. <Phase 1 — corresponds to a sub-issue and PR layer>
2. <Phase 2 — corresponds to a sub-issue and PR layer>
3. <Phase 3 — corresponds to a sub-issue and PR layer>

## Verification

<How this was/will be verified end-to-end — commands run, tests, manual checks.>
