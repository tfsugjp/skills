---
name: github-work-tracking
description: 'Record implementation progress on GitHub Issues as each task or acceptance check is verified. Use when starting implementation, completing a checklist item, reporting test evidence, resuming work, or reconciling evidence after a commit rewrite. Does not create planning hierarchies or pull requests.'
---

# GitHub Work Tracking

Use the related GitHub Issue as the progress record. Only create or update `task.md` on explicit request. Load this skill when implementation starts and whenever task or acceptance evidence changes. Use [github-plan-issues](../github-plan-issues/SKILL.md) to create or structure Issues, [github-issue-status](../github-issue-status/SKILL.md) for lifecycle status changes, and [github-pull-request](../github-pull-request/SKILL.md) to create or update PRs.

## Record a verified task

1. Read the current Issue body and comments. Identify the task and the automated or manual acceptance criteria it can verify. Preserve unrelated text, order, and checkbox states.
2. Complete one bounded task with its corresponding source changes and tests. Make one commit for the task. For verification-only work, cite the existing commit under test and do not create an empty commit.
3. Check the task and only the acceptance criteria supported by the completed verification. Keep failed, blocked, ambiguous, and unperformed criteria unchecked, with the reason recorded.
4. Re-read the body and reconcile concurrent edits before writing. Update only the intended checkboxes and add a comment with the task or criterion ID, full commit ID, checks or manual steps performed, results, verified acceptance-criterion IDs, and any outstanding checks. Do this as progress is made, before PR creation.
5. Read the Issue body and comments back. Confirm only supported checkboxes changed and the evidence comment persisted. Before retrying an ambiguous write, check whether it already succeeded and avoid duplicate comments.

Never treat a PR link, a task checkbox, or an unrelated passing test as evidence for an acceptance criterion. Manual and automated criteria are distinct. A passing automated test does not complete a manual criterion.

## Resume or reconcile changed history

When resuming, compare existing checkboxes and comments with the current commit and verification results. Update an existing task record where practical instead of duplicating it.

After rebase, squash, or another history rewrite, record the replacement commit ID alongside the prior ID and verify that the evidence still applies. If later changes invalidate a completed criterion, clear its checkbox, explain why, and leave it open pending verification.

Checklist updates never close or reopen an Issue. Close an Issue only through the authorized issue or PR workflow, after its full scope and required child Issues are complete.
