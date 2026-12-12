---
name: azure-devops-repos
description: 'Work with Azure Repos pull requests: create or update PRs, link work items and record their acceptance-criteria progress, review and vote, manage comment threads, and complete or abandon PRs. Use when the user asks to create, update, review, comment on, or merge pull requests in Azure DevOps. Prefers Azure DevOps MCP Server tools and falls back to the REST API.'
compatibility: 'Azure DevOps Services. MCP tools require the Azure DevOps MCP Server (repos toolset).'
---

# Azure Repos Pull Requests

Create, review, comment on, and complete pull requests in Azure Repos. Read [azure-devops-foundation](../azure-devops-foundation/SKILL.md) first for the MCP-first/REST-fallback strategy and authentication.

## When to use

- Creating a pull request (including draft PRs and autocomplete)
- Reviewing: adding reviewers, voting (approve / approve with suggestions / wait for author / reject)
- Creating comment threads, replying, and resolving/closing threads
- Completing, abandoning, or reactivating PRs
- Inspecting branches, files at a commit, or searching code

## MCP tools (preferred)

| Tool | Action | Purpose |
|---|---|---|
| `repo_repository` | `get`, `list` | Repository lookup |
| `repo_branch` | `get`, `list`, `list_mine` | Branch inspection |
| `repo_create_branch` | — | Create a branch |
| `repo_pull_request` | `get`, `list`, `list_by_commits` | Read PRs |
| `repo_pull_request_write` | `create`, `update`, `update_reviewers`, `vote` | Create PR, set title/description/draft/autocomplete, complete or abandon (via `update` status), manage reviewers, cast votes |
| `repo_pull_request_thread` | `list`, `list_comments` | Read comment threads |
| `repo_pull_request_thread_write` | `create`, `reply`, `update_status` | New thread, reply, resolve/close threads |
| `repo_file` | `get_content`, `list_directory` | Read repository content |
| `repo_search_commits` / `search_code` | — | Commit and code search |

Vote values: `10` approve, `5` approve with suggestions, `0` no vote, `-5` wait for author, `-10` reject.
Thread statuses: `active`, `fixed` (resolved), `wontFix`, `closed`, `pending`.

## REST API fallback

Base: `https://dev.azure.com/{organization}/{project}/_apis/git/repositories/{repositoryId}` — verify with `microsoft_docs_search("Azure DevOps REST API pull requests <operation>")` before calling.

| Operation | Method and endpoint | api-version |
|---|---|---|
| Create PR | `POST .../pullrequests` | `7.1` |
| Get / list PRs | `GET .../pullrequests[/{prId}]` (`searchCriteria.status=active` etc.) | `7.1` |
| Update PR (complete/abandon/title) | `PATCH .../pullrequests/{prId}` | `7.1` |
| Add reviewer / vote | `PUT .../pullrequests/{prId}/reviewers/{reviewerId}` | `7.1` |
| List / create threads | `GET/POST .../pullRequests/{prId}/threads` | `7.1` |
| Reply to thread | `POST .../pullRequests/{prId}/threads/{threadId}/comments` | `7.1` |
| Resolve thread | `PATCH .../pullRequests/{prId}/threads/{threadId}` (`{"status": "fixed"}`) | `7.1` |

```bash
# Create a pull request
request_file=$(mktemp)
trap 'rm -f "$request_file"' EXIT
cat > "$request_file" <<'JSON'
{
  "sourceRefName": "refs/heads/feature/login-fix",
  "targetRefName": "refs/heads/main",
  "title": "Fix Safari login failure",
  "description": "Fixes AB#1234.",
  "isDraft": false
}
JSON
curl --fail-with-body -sS -X POST -H "Authorization: Bearer ${ADO_TOKEN}" -H "Content-Type: application/json; charset=utf-8" \
  "https://dev.azure.com/{org}/{project}/_apis/git/repositories/{repo}/pullrequests?api-version=7.1" \
  --data-binary "@$request_file"

# Complete a PR with squash merge and source-branch deletion
cat > "$request_file" <<'JSON'
{
  "status": "completed",
  "lastMergeSourceCommit": {"commitId": "<latest source commit SHA>"},
  "completionOptions": {"mergeStrategy": "squash", "deleteSourceBranch": true}
}
JSON
curl --fail-with-body -sS -X PATCH -H "Authorization: Bearer ${ADO_TOKEN}" -H "Content-Type: application/json; charset=utf-8" \
  "https://dev.azure.com/{org}/{project}/_apis/git/repositories/{repo}/pullrequests/{prId}?api-version=7.1" \
  --data-binary "@$request_file"
```

On Windows, use the PowerShell 7 file-based REST pattern in [azure-devops-foundation](../azure-devops-foundation/SKILL.md) instead of these Bash commands.

## Common workflows

### Plan a reviewable PR stack

Azure Repos does not provide a first-class stacked-PR workflow. Represent the dependency chain with branch targets: the first PR targets the default branch, and each dependent PR targets the source branch of its parent PR.

1. Split a change into reviewable layers. Keep source code and its tests together. Put ADRs and design documents in a design PR, and user-facing or operational documentation in a documentation PR. Omit empty layers and split large implementations further by independent feature or responsibility. Classify skill definitions, runtime configuration, and test fixtures by their role, even when written in Markdown or YAML.
2. Order layers by dependency. A common order is design/ADR, source plus tests, then user-facing documentation. For each PR, record its parent PR, target branch, review order, merge order, and the Work Item it addresses. Verify each PR diff contains only its layer and does not repeat changes already in its parent.
3. Create branches so each child starts from the parent PR's source branch, then create the PR with that parent branch as its target. Use full `refs/heads/` names. Each PR must explicitly link to a Work Item using the Boards skill's `link_to_pull_request` operation, and the link must be read back and verified.
4. Record the stack in the Wiki plan as one row per PR, including layer, source branch, target branch, Work Item, and status. Update the plan and index after PR creation or when a dependency changes.
5. Merge in dependency order only when authorized. After a parent merges, retarget the child to the parent's new target and rebase or update its source as required. Read back the child diff, Work Item relation, and checks before continuing. Keep the Work Item open while any stack layer or criterion remains incomplete.

### Record checklist progress and evidence

Use the Work Item as the progress record. Do not create or update `docs/task.md` unless the user explicitly requests it. The Wiki plan records design, dependency order, and PR mapping; it does not replace the Work Item checklist.

The Work Item must distinguish implementation tasks from acceptance criteria, and acceptance criteria must be split into **Automated tests** and **Manual tests**. Use checkboxes and stable IDs for each item. A task should be independently implementable, verifiable, and committable. Include its corresponding tests in the same task and commit. State how each acceptance criterion is verified. If a type has a dedicated acceptance-criteria field, use it for the criteria and put the task checklist in Description.

For every completed task or newly verified criterion:

1. Verify the change or test and create a commit for the task. Normally make one commit per task checklist item. A manual-only verification does not require an empty commit. Record the commit being verified.
2. Check only the Work Item entries supported by that evidence. Leave blocked, failed, ambiguous, or unperformed checks open and state why.
3. Add a Work Item comment naming the completed task or criterion, commit ID, tests or manual steps performed, results, and the IDs of acceptance criteria verified. For an uncommitted manual check, identify the existing commit under test.
4. Read the Work Item back and verify the checkbox and comment. Avoid duplicate completion comments on retries. If a later change invalidates evidence, clear the affected checkbox, explain the regression and require re-verification. After a rebase or squash, append the old and new commit IDs and recheck the evidence.

Keep the existing PR-time acceptance-criteria reconciliation as a final consistency check. It must not replace per-item progress comments during implementation. A PR that addresses only part of a Work Item does not complete or close it.

### Create or update a PR with work item linkage
1. Resolve every work item this PR is intended to complete or partially address. Read the full item, its type and available fields, and any parent/child items that define scope. Keep reference-only and unfinished parent items separate from completed items.
2. Look for an existing active PR for the source branch (`repo_pull_request` list/get). If one exists, use `repo_pull_request_write` `update` and preserve its description. Otherwise `repo_create_branch` (or confirm the source branch exists with `repo_branch` `get`), then `repo_pull_request_write` `create` with a clear title and a description referencing each relevant work item (`AB#<id>` auto-links on Azure Repos). Stop if the PR was not created; do not touch any Work Item criteria.
3. Call `wit_work_item_link_write` `link_to_pull_request` (see [azure-devops-boards](../azure-devops-boards/SKILL.md)) for explicit linkage where needed. Read the PR and each Work Item's relations back and verify they identify the intended PR and items. The `AB#<id>` mention alone is not proof that the explicit relation exists.
4. Only after the PR exists and is linked, perform the final acceptance-criteria reconciliation as defined in [azure-devops-boards](../azure-devops-boards/SKILL.md#acceptance-criteria-progress-from-a-pull-request). Compare each criterion individually with the implementation and verification evidence and mark it complete only when all of it is satisfied by evidence in this change. Preserve the per-task comments already recorded during implementation. If the PR is later abandoned or rejected, annotate affected entries and comments.
5. Read each changed Work Item back and verify that only evidence-backed criteria changed and all other content is intact. If verification fails, report the item and the failed read-back; do not claim it is synchronized.
6. On PR updates, preserve the existing description, reconcile only criteria whose evidence is new or changed since the last reconciliation, and leave previously completed entries alone unless new evidence shows a regression (then clear the affected check, explain why and verify again). Verify the resulting PR description and Work Item links.
7. Use `repo_pull_request_write` `update_reviewers` to add required reviewers, optionally `update` to enable autocomplete.

Updating acceptance criteria records criterion progress only. It does not transition `System.State`, close the Work Item, or authorize PR completion; handle those as separate operations under [azure-devops-boards](../azure-devops-boards/SKILL.md#guardrails) and this skill's Guardrails.

### Review a PR
1. `repo_pull_request` `get` for metadata; `repo_file` `get_content` / iteration changes for the diff context.
2. `repo_pull_request_thread_write` `create` for each finding — anchor file path and line via thread context so comments land on the diff.
3. `repo_pull_request_write` `vote` with the appropriate value. Reserve `-10` (reject) for cases the user confirmed.

### Resolve review comments
1. `repo_pull_request_thread` `list` and filter `status == "active"`.
2. After addressing each finding, `repo_pull_request_thread_write` `reply` explaining the fix (commit reference), then `update_status` to `fixed`.
3. Do not mark threads `fixed` that you did not actually address; use `wontFix` only with the user's agreement.

## Guardrails

- Completing or abandoning a PR is hard to reverse — confirm with the user first unless they explicitly asked for it.
- Never bypass branch policies (`bypassPolicy` options) unless the user explicitly instructs and has the permission.
- When voting on behalf of the user, state clearly in the thread that the review was AI-assisted, if the team requires it.
- `sourceRefName`/`targetRefName` need the full `refs/heads/` prefix; bare branch names fail.
- Branch deletion on completion is irreversible for unmerged extra commits — check `deleteSourceBranch` intent.

## Learn more

- `microsoft_docs_search("Azure DevOps REST API pull requests create")`
- `microsoft_docs_search("Azure DevOps REST API pull request threads comments")`
- `microsoft_docs_search("Azure Repos branch policies pull request completion")`
- `microsoft_docs_search("link work items to pull requests AB# syntax")`
