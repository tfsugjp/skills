---
name: azure-devops-work-tracking
description: 'Track implementation on Azure Boards at start, resume, task completion and acceptance checks. Record commit IDs and test evidence without creating work items or PRs.'
---

# Azure DevOps Work Tracking

Use `wit_work_item` for reads, `wit_work_item_write` for checkbox updates and `wit_work_item_comment_write` for evidence. For REST fallback, consult [azure-devops-foundation](../azure-devops-foundation/SKILL.md). For work-item creation or structure, load [azure-devops-boards](../azure-devops-boards/SKILL.md). For PR linkage and final acceptance reconciliation, load [azure-devops-repos](../azure-devops-repos/SKILL.md).

## Record a completed task or verification

1. Read the current Work Item, its task list, acceptance criteria, and comments. Identify stable task and criterion IDs. Do not create or update `docs/task.md` unless the user explicitly requests it.
2. Verify the implementation or test. Normally make one commit per completed implementation task, including its corresponding source and tests. For a manual-only check, use the existing commit under test and do not create an empty commit.
3. Check only items supported by the evidence. Automated and manual acceptance criteria are separate. Leave failed, blocked, ambiguous, or unperformed checks open and state why. Do not infer evidence from PR linkage or unrelated passing tests.
4. Add a Work Item comment with the task or criterion ID, result, full commit ID, tests or manual steps performed, outcomes, and the acceptance-criterion IDs verified. If a history rewrite changes a commit ID, record the old and new IDs and reassess the evidence.
5. Read the Work Item and comments back. Confirm the intended checkboxes changed and surrounding content remained intact. On retry, find an existing completion comment before adding another. If later changes invalidate a checked item, clear it, explain why, and require re-verification.

## Preserve the Work Item

- Keep task progress, automated acceptance criteria, and manual acceptance criteria distinct. Use existing checkboxes and preserve the item's format, headings, ordering, prose, and unrelated entries.
- For HTML-backed fields, change only the checked state of the intended task-list item. For Markdown fields, change only the relevant checkbox. Preserve the declared field format.
- If criteria have no checkboxes, leave the field unchanged and comment on each criterion as met, not met, or unverified, with evidence.
- Guard field replacements with a JSON Patch test on `/rev` using the observed `System.Rev`. On conflict, re-read and reconcile before retrying. Report any unverified write as incomplete.
- Checklist updates and comments do not change `System.State` or close a Work Item. State transitions require their own authorized workflow.
