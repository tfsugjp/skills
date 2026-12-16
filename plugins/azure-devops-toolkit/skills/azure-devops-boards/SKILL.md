---
name: azure-devops-boards
description: 'Manage Azure Boards work items: create, update fields, add comments, link items, and close them. Use when the user asks to create/update/comment on/close bugs, tasks, user stories, features, or other work items in Azure DevOps. Writes body fields as Markdown (switching the field format, with an HTML fallback), records the root cause and fix approach in a Bug''s Repro Steps, and links work items back to their Wiki pages. Prefer Azure DevOps MCP Server tools, then use Windows-native PowerShell Invoke-RestMethod or az boards on Windows, and fall back to REST/CLI on non-Windows systems. Feature-equivalent work items and Bugs with an approved fix approach require a delegated Azure DevOps Wiki registration before completion.'
---

# Azure Boards Work Items

Create, update, comment on, link, and close Azure Boards work items. Read [azure-devops-foundation](../azure-devops-foundation/SKILL.md) first for the MCP-first strategy and authentication.


## Execution policy

Follow this order for every operation:

1. Use Azure DevOps MCP tools when they are available.
2. When MCP is unavailable on Windows, use PowerShell 7 with Invoke-RestMethod and a UTF-8 request file. Use native az boards from PowerShell only as an ASCII-only fallback; it has no file input for titles or descriptions.
3. On Linux and macOS, use the REST/CLI fallback described below.

On Windows, never invoke Azure DevOps operations through MSYS2, Git Bash, WSL, bash, or sh. If only one of those shells is available, stop and report that a native PowerShell path is required. Read [Windows-native execution reference](references/windows-native-execution.md) for the encoding-safe command patterns.

Do not rewrite Japanese or other non-English content because captured az output looks corrupted. Redirected output can be encoded with the Windows ANSI code page even when the server data is intact. Read the stored value back with Invoke-RestMethod before diagnosing data loss.

## Long-text field format

### Body field

The body of a work item is the long-text field its form shows as the main text:

| Work item type | Body field |
|---|---|
| Bug | `Microsoft.VSTS.TCM.ReproSteps` (Repro Steps). The Agile, Scrum, and CMMI Bug forms do not show `System.Description`, so text written there is invisible. |
| Every other type (Feature, Epic, User Story, Product Backlog Item, Requirement, Issue, Task, ...) | `System.Description` |

Confirm with `wit_work_item` `get_type` (or REST `GET .../workitemtypes/{type}`) that the type has the expected field. If a custom process removed it or moved the body to another field, ask instead of guessing.

### Markdown first, HTML fallback

A multiline field is stored as HTML rich text unless its format is switched, and the HTML format takes precedence: Markdown written into an HTML-format field is shown as raw Markdown. Prepare the body in a UTF-8 Markdown source file, reject literal escaped line breaks (backslash-n or backslash-r-backslash-n) in prose and an accidental outer code fence, then write it as follows:

1. **Markdown (preferred).** Submit the Markdown source as the field value and switch the field to Markdown in the same JSON Patch with `{"op":"add","path":"/multilineFieldsFormat/<FieldRef>","value":"Markdown"}`. Encode `<` before submitting: the server strips anything shaped like an HTML tag (`<script>`, `1<2`, `<https://...>` autolinks) and silently drops the text after it, and the form's Markdown preview decodes the stored value once before rendering, so a single `&lt;script&gt;` still becomes a tag that hides the rest of the body and `&lt;b&gt;` turns into bold. Write `<` as `&amp;lt;` in prose and as `&lt;` inside inline code and fenced code blocks, which show entities as text. Leave `>` and `&` unchanged; the server escapes them itself and blockquotes keep working. Write links as Markdown inline links (link text in brackets followed by the URL in parentheses), not as `<url>` autolinks. The Azure DevOps MCP Server's `format: "Markdown"` encodes `<` only once, so always pass it the value encoded by these rules. With MCP, set `format: "Markdown"` on the field in `wit_work_item_write` `create` or `update_batch`; these actions add the format operation. The single-item `update` action passes operations through unchanged, so either use `update_batch` for the item or add the `/multilineFieldsFormat/<FieldRef>` operation yourself.
2. **Read back** with `GET .../workitems/{id}?api-version=7.1` and require `multilineFieldsFormat.<FieldRef>` to equal `Markdown` (compare case-insensitively) and the stored value to equal the submitted value after normalizing CRLF to LF. The server stores `&` as `&amp;`, `>` as `&gt;`, and characters outside the Basic Multilingual Plane, such as emoji, as numeric character references (`&#128027;`), so HTML-decode both the stored and the submitted value once before comparing. It also lowercases percent-encodings in Markdown links (`%2F` becomes `%2f`), so compare percent-encodings case-insensitively.
3. **HTML (fallback).** If the server rejects the `/multilineFieldsFormat` operation or the read-back does not report Markdown (Azure DevOps Server does not support Markdown multiline fields), convert the Markdown to HTML and write it without the format operation. On PowerShell 7, use `ConvertFrom-Markdown -InputObject` and submit its Html property; on Linux/macOS, render the current Markdown source with a Markdown renderer each time the fallback runs, so a body edited after the first render (for example by a Wiki back-link) is never sent as stale HTML. Then require rich-text structure in the stored value and reject a stored literal escaped newline, raw Markdown heading, or accidental outer code fence. Azure Boards may normalize HTML, so compare decoded text and structure rather than exact HTML bytes.

Never leave raw Markdown in an HTML-format field. When updating an item whose body field is still HTML, switch the format and rewrite the whole field in Markdown instead of appending Markdown to HTML. The [Windows-native execution reference](references/windows-native-execution.md) contains complete examples for both paths.

For custom fields, inspect the field metadata first: use Markdown or HTML only for an HTML/rich-text field and preserve the declared format for other field types. Do not silently turn a plain-text custom field into HTML.

Apply the read-back checks after every create or update, including writes made with MCP tools, and check the Unicode title too. If the stored representation differs, report the created item ID and repair the field before reporting success.

## Bug analysis body

Whenever a Bug is created, or its analysis or fix approach is established or changes, the Repro Steps body must contain these sections in this order:

```markdown
## Repro steps
1. ...

## Expected vs actual
- Expected: ...
- Actual: ...

## Root cause
<the analysis of why the defect happens: the faulty code path, condition, or configuration, with file and function names>

## Fix approach
<the planned change, its scope, and how it will be verified>

## Wiki
- [/<repo>/bug/<id>-<slug>](https://dev.azure.com/{org}/{project}/_wiki/wikis/{wiki}/{pageId}/{page-name})
```

- Root cause and Fix approach record the AI's own analysis. Write them in full; do not leave them only in the chat, a comment, or the Wiki page. When the analysis has not been done yet, write `Not yet analyzed` under the heading instead of omitting it, and rewrite the section once it is done.
- When the fix approach is approved or changes later, rewrite the whole body so the sections stay current; keep the earlier reasoning in `System.History` or a comment if it matters.
- Add the `## Wiki` section only after the page is registered (see [Wiki link on work items](#wiki-link-on-work-items)).
- On read-back, require each of the `Repro steps`, `Expected vs actual`, `Root cause`, and `Fix approach` headings with non-empty text before reporting success.

## Wiki link on work items

When the plan, bug fix plan, or other content of a work item of any type — Feature-equivalent item, Bug, Task, or another type — is registered in the Azure DevOps Wiki, link the work item back to the page:

1. Take the page URL from the `remoteUrl` that azure-devops-wiki returns after its read-back. Do not build the URL by hand.
2. Add a `## Wiki` section at the end of the body field (replace the section if it already exists) with one list item per registered page: a Markdown link whose text is the page path and whose target is the page `remoteUrl`. Write the whole body again in the format chosen in [Long-text field format](#long-text-field-format).
3. Add a hyperlink relation in the same JSON Patch: `{"op":"add","path":"/relations/-","value":{"rel":"Hyperlink","url":"<remoteUrl>","attributes":{"comment":"Wiki: <page path>"}}}`. Read the item with `$expand=relations` first and skip the relation when a `Hyperlink` with the same URL already exists.
4. Read the item back and verify both the `## Wiki` section and exactly one matching `Hyperlink` relation before reporting the registration as complete.

Page links point into the team's own authenticated organization and are part of the work item's purpose; write them in full.

## Acceptance criteria progress from a pull request

When a PR creates or updates implementation evidence for a Work Item, the calling [azure-devops-repos](../azure-devops-repos/SKILL.md) workflow owns acceptance-criteria reconciliation. Read the Work Item and identify the field that contains its criteria (for example, a process-defined Acceptance Criteria field or an explicit checklist in the body). Compare every criterion with the change and its verification evidence:

For new or materially revised implementation Work Items, keep three distinct checkbox sections: **Implementation tasks**, **Acceptance criteria — Automated tests**, and **Acceptance criteria — Manual tests**. If the process has a dedicated acceptance-criteria field, keep automated and manual criteria in that field and put implementation tasks in Description. Give items stable IDs so comments and PR evidence can refer to them. State the verification method and expected outcome for each criterion. Do not create `docs/task.md` unless the user requests it.

During implementation, use [azure-devops-work-tracking](../azure-devops-work-tracking/SKILL.md) to record completed task and criterion evidence. This focused skill contains the checkbox, commit, comment, and readback procedure.

PR-time reconciliation below is a final consistency check. It does not replace progress comments as each task is completed.

- Mark only criteria whose full requirement is demonstrated as complete. Partial, blocked, ambiguous, or unverified criteria remain unchanged.
- Do not treat PR linkage, a PR description, or an unrelated passing test as evidence that a criterion is met. Keep references and unfinished parent items distinct from items this PR completes.
- The criteria field is normally `Microsoft.VSTS.Common.AcceptanceCriteria` (Agile, Scrum, CMMI); confirm with `get_type`. Read the field with its current format and write it back with a JSON Patch `replace` on `/fields/<reference name>` that carries the full updated value. Guard against concurrent edits: record `System.Rev` at read time and send a JSON Patch `test` operation on `/rev` with that value before the `replace`. On a conflict failure, re-read, re-assess the criteria against the fresh value, and retry; never overwrite blindly.
- Preserve the existing field's text, format, order, and unrelated entries. Update only existing checkboxes (Markdown `- [ ]`/`- [x]`, or the checked state of an HTML task-list item). Never rewrite prose into a new checklist.
- When the criteria are bullets or prose with no checkboxes (the common case), leave the field unchanged and record per-criterion progress as a `wit_work_item_comment_write` `add` comment: each criterion with met / not met / unverified and its evidence. Report in the result that the field itself was not changed.
- Use the field's declared format and the [Long-text field format](#long-text-field-format) rules for rich-text fields. Do not change a field's Markdown/HTML mode just to update a checkbox.
- Read the Work Item back after writing. Verify completed entries match the evidence and that uncompleted entries and surrounding content are unchanged. If the read-back cannot establish this, report the update as incomplete.

Criterion progress and Work Item state are separate. Do not set a terminal `System.State` as a side effect of checking criteria or linking a PR. State changes follow [Close with traceability](#close-with-traceability) and the confirmation guardrail.

For the PR relation, use `wit_work_item_link_write` `link_to_pull_request` and then read the Work Item with relations expanded to verify the intended pull request is present. Avoid duplicate links. A description's `AB#<id>` mention provides navigation but does not replace verification of the explicit PR relation.

## When to use

- Creating bugs, tasks, user stories, features, or epics
- Updating fields (title, description, assignee, iteration, area, priority, tags)
- Adding or updating comments on a work item
- Closing or transitioning work items (close = state transition)
- Querying work items (saved queries, backlogs, full-text search)
- Linking work items to each other or to pull requests/commits/builds


## Feature-equivalent Wiki gate

Before creating a requirement-level item, query the project process and backlog metadata. Treat these types as Feature-equivalent and require Wiki registration:

- Feature in Agile, Scrum, or CMMI processes
- Issue in the Basic process, which has no separate Feature type
- A custom type assigned to the same portfolio/backlog level as Feature

Do not trigger this gate for a User Story, Product Backlog Item, Requirement, Task, or Bug unless the project metadata explicitly maps that type to the Feature level. If the mapping is ambiguous, ask instead of guessing.

For a Feature-equivalent item, follow this sequence:

1. Read [azure-devops-wiki](../azure-devops-wiki/SKILL.md) and resolve the Wiki and the repository's page hierarchy (`/<repo>`, `/<repo>/plan`, `/<repo>/bug`) using read operations. The plan page destination is `/<repo>/plan/<id>-<slug>`.
2. Confirm that the Wiki and repository can be determined, and run the Wiki skill's conformance check. If the repository's pages are non-conforming, obtain the user's approval of the migration mapping before creating the Work Item; if the Wiki or repository cannot be determined or the migration is declined, do not create the Work Item. Missing root or index pages and the approved migration are carried out by the Wiki skill's publish sequence; do not create or move Wiki structure from this skill.
3. Create the Work Item hierarchy only after the Wiki preflight succeeds.
4. Explicitly load and run azure-devops-wiki, handing it the Work Item ID, title, approved plan, repository name, and child Task IDs. Require a Wiki reference in `#<id>` form; `AB#<id>` does not create a Wiki work item link. Do not duplicate Wiki page-writing logic in this skill or agent.
5. Read the page back and verify that the registration contains the `#<id>` reference and approved plan, with no `AB#<id>` work item reference in prose, and that the `/<repo>/plan` index lists the page.
6. Link the Work Item back to the page as described in [Wiki link on work items](#wiki-link-on-work-items). Report the Feature operation as successful only after this verification. Child Tasks whose content is registered on their own Wiki pages get the same back-link.
7. When the pull request is created, hand the PR number and any design changes found during implementation back to azure-devops-wiki so it updates the plan page, its index row, and the root page's overall design when the specification changed.

If an unexpected Wiki write fails after the Work Item exists, do not delete the Work Item. Report the created ID as a partial failure and identify Wiki registration as the required retry.

### Bug fix plan Wiki registration

When the fix approach for a Bug is approved, hand the Bug ID, title, related Feature ID (when one exists; otherwise the page records None), repository name, and approved fix approach to azure-devops-wiki, which writes `/<repo>/bug/<id>-<slug>` and its index row. Before the handoff, make sure the Bug's Repro Steps carries the approved Root cause and Fix approach (see [Bug analysis body](#bug-analysis-body)); after the Wiki read-back, link the Bug back to the page as described in [Wiki link on work items](#wiki-link-on-work-items). Creating the Bug Work Item itself is not gated; do not report the fix plan as registered until both read-back verifications succeed. Hand the PR number back after the PR is created, together with any specification change the fix introduces so the root page's overall design is updated.

## MCP tools (preferred)

### Identity and schedule before creation

For every new item, resolve the identity used by the actual Azure DevOps writer. With the same credentials, read the organization's `_apis/connectionData` authenticated user, then resolve its storage key through Azure DevOps Graph descriptors and retrieve the user by descriptor. Check the user is an Entra identity and use its principal name as the UPN when confirmed. If needed, resolve its origin ID in the matching tenant through Microsoft Graph and read `userPrincipalName`. Microsoft Graph `/me` is useful only with a delegated session verified to be the same identity. An Azure CLI account can differ from MCP or PAT authentication. Confirm the UPN is assignable in the project. If identity or assignment cannot be verified, explain the problem and ask before creating. Honor an explicit user assignment.

Set `System.AssignedTo` in the create operation for single items, parents, and children. Check the selected work item type's field list for `Microsoft.VSTS.Scheduling.StartDate` and `Microsoft.VSTS.Scheduling.TargetDate`. Check their field definitions for read-only status and applicable rules. If either is unavailable or cannot be written, report why and continue with assignment. Do not change process definitions.

When both dates are available, propose hours, person-days, dates, and assumptions before creation. Prefer the approved plan, deadlines, and known availability. Default to eight hours per day, Monday through Friday, from the first available working day on or after creation. Include design, implementation, testing, review, and documentation as applicable. Respect dependencies and leave, serialize work for the same assignee, and sum child hours once with the earliest start and latest target for the parent. Use the [creation planner](scripts/plan_creation.md) for offline calculations.

Write only dates approved for that item, including approved revisions. Do not set Effort or Story Points automatically. Read back assignment and dates. If a write fails or is ambiguous, inspect the created item and report its ID and missing fields before retrying. Do not create a duplicate.

| Tool | Action | Purpose |
|---|---|---|
| `wit_work_item` | `get`, `get_batch`, `my`, `list_comments`, `list_revisions`, `list_for_iteration`, `get_type` | Read work items, comments, history, and type metadata |
| `wit_query` | `get`, `get_results` | Run saved queries |
| `wit_backlog` | `list`, `list_work_items` | Backlog levels and their items |
| `search_workitem` | — | Full-text work item search |
| `wit_work_item_write` | `create`, `update`, `update_batch`, `add_child` | Create and update work items (state changes included) |
| `wit_work_item_comment_write` | `add`, `update` | Add or edit comments |
| `wit_work_item_link_write` | `link`, `unlink`, `link_to_pull_request`, `add_artifact_link` | Link work items to each other, PRs, branches, commits, builds |
| `wit_work_item_attachment` | — | Download attachments |

Closing a work item is `wit_work_item_write` with action `update`, setting `System.State` to the type's terminal state (`Closed` for Bug/Task in Agile, `Done` for PBI in Scrum). Use `wit_work_item` action `get_type` to discover valid states before transitioning.

## REST API fallback

Base: `https://dev.azure.com/{organization}/{project}/_apis/wit` — verify exact versions with `microsoft_docs_search("Azure DevOps REST API work items <operation>")` before calling.

| Operation | Method and endpoint | api-version |
|---|---|---|
| Create work item | `POST .../workitems/${type}` (note the `$` before the type, URL-encode spaces: `$User%20Story`) | `7.1` |
| Get work item | `GET .../workitems/{id}?$expand=all` | `7.1` |
| Update fields / close | `PATCH .../workitems/{id}` | `7.1` |
| Add comment | `POST .../workItems/{id}/comments` | `7.1-preview.4` |
| Run WIQL query | `POST .../wiql` with `{"query": "SELECT [System.Id] FROM WorkItems WHERE ..."}` | `7.1` |
| Batch get | `POST .../workitemsbatch` | `7.1` |

Work item create/update uses **JSON Patch** (`Content-Type: application/json-patch+json`):

```bash
patch_file="$(mktemp)"
trap 'rm -f "$patch_file"' EXIT

# Create a bug whose Repro Steps holds the analysis sections, stored as Markdown. bug-body.value is
# bug-body.md (UTF-8) encoded with markdown_codec from the Windows-native execution reference.
jq -n --arg title "Login fails on Safari" --rawfile repro bug-body.value --arg tags "regression; auth" \
  '[{"op":"add","path":"/fields/System.Title","value":$title},
    {"op":"add","path":"/fields/Microsoft.VSTS.TCM.ReproSteps","value":$repro},
    {"op":"add","path":"/multilineFieldsFormat/Microsoft.VSTS.TCM.ReproSteps","value":"Markdown"},
    {"op":"add","path":"/fields/System.Tags","value":$tags}]' \
  >"$patch_file"
curl -s -X POST -H "Authorization: Bearer ${ADO_TOKEN}" \
  -H "Content-Type: application/json-patch+json; charset=utf-8" \
  "https://dev.azure.com/{org}/{project}/_apis/wit/workitems/\$Bug?api-version=7.1" \
  --data-binary "@$patch_file"

# Close a work item (state transition + resolution comment). <terminal-state> comes from get_type.
jq -n --arg state "<terminal-state>" \
  '[{"op":"add","path":"/fields/System.State","value":$state},{"op":"add","path":"/fields/System.History","value":"Fixed by PR !123, verified in build 456."}]' \
  >"$patch_file"
curl -s -X PATCH -H "Authorization: Bearer ${ADO_TOKEN}" \
  -H "Content-Type: application/json-patch+json; charset=utf-8" \
  "https://dev.azure.com/{org}/{project}/_apis/wit/workitems/{id}?api-version=7.1" \
  --data-binary "@$patch_file"
```

If the create returns an error for the `/multilineFieldsFormat` operation, or the read-back does not report `Markdown`, follow the HTML fallback in [Long-text field format](#long-text-field-format).

On Windows, use the PowerShell 7 temporary-file pattern in [Windows-native execution reference](references/windows-native-execution.md). It uses `ConvertTo-Json -InputObject` for the top-level patch array, writes UTF-8 without a BOM, sends with `Invoke-RestMethod -InFile` and `charset=utf-8`, and removes the file in `finally`. It covers the Markdown path, the HTML fallback, and the Wiki back-link. Read the work item back with REST and verify non-ASCII fields after every write.

Linking via REST is also a PATCH on `/relations/-`, e.g. relation type `System.LinkTypes.Hierarchy-Reverse` (parent), `ArtifactLink` with a `vstfs:///Git/PullRequestId/...` URL for PRs, and `Hyperlink` for a Wiki page.

## Common workflows

### Create → assign → track
1. Use `get_type` to confirm the required fields, body field, and writable date fields. Resolve the writer and obtain approval for any proposed dates.
2. Use `wit_work_item_write` `create` with the title, Markdown body, area/iteration, verified `System.AssignedTo`, and approved dates. Use Repro Steps with the analysis sections for a Bug.
3. Read back the body, assignment, and dates. Set other requested fields such as priority when needed.
4. `wit_work_item_link_write` `link` to attach parent/related items.
5. For implementation tracking, create stable, independently verifiable task checklist entries and separate automated and manual acceptance criteria, following the progress-record format above. For a Feature-equivalent item, align child Tasks with implementation tasks where the process supports them. Do not create a separate task file by default.

### Close with traceability
1. Verify the fix is merged/deployed (cross-check with [azure-devops-repos](../azure-devops-repos/SKILL.md) / [azure-devops-pipelines](../azure-devops-pipelines/SKILL.md)).
2. `wit_work_item_comment_write` `add` summarizing the resolution with PR/build references.
3. `wit_work_item_write` `update` setting `System.State` to the terminal state.

### Bulk update
Prefer `wit_work_item_write` `update_batch` (or REST `$batch`) over looping single updates; it is atomic per item and far fewer requests.

## Guardrails

- State names are **process-specific** (Agile/Scrum/CMMI/custom). Always check valid states via `get_type` or the project's process before transitioning; never hard-code `Closed`.
- Do not close work items without user confirmation unless the user explicitly asked for closure.
- `System.History` is append-only — use it for audit comments during updates; use the comments API for discussion threads.
- Multi-value tags are a single `; `-separated string, not an array.
- Bulk operations: dry-run first (list the IDs and intended change, get confirmation), then execute.

## Learn more

- `microsoft_docs_search("Azure DevOps REST API work items create update JSON patch")`
- `microsoft_docs_search("Azure DevOps work item comments REST API")`
- `microsoft_docs_search("WIQL syntax work item query language")`
- `microsoft_docs_search("Azure Boards default workflow states process")`
