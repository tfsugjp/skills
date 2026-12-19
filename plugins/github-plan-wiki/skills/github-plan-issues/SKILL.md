---
name: github-plan-issues
description: 'Break an approved implementation plan into a GitHub issue hierarchy — one parent issue plus sub-issues — using the gh CLI''s native sub-issue support, instead of a pile of unrelated flat issues, and set their initial planning status through github-issue-status. Use when a plan has been approved and needs tracking issues, when a single feature needs multiple issues (always parent + sub-issues, never flat), when a task has 3+ subtasks or touches 5+ files, or when the user asks to "create issues for this plan", "break this down into issues", "issueを作って", "サブイシューに分割して". Hands off to github-wiki-plan for feature/refactor/perf work, and for bug fixes that involve an architectural problem, once issues exist.'
---

# GitHub Plan Issues

Turn an approved plan into a GitHub issue hierarchy with the `gh` CLI (2.6x+ for native sub-issues). The core rule: **when a piece of work needs more than one issue, it is always a parent issue with sub-issues — never a set of independent flat issues.**

## Phase 0 — Preconditions and work-type classification

1. Confirm the remote is GitHub:
   ```bash
   git remote -v
   ```
   If it isn't (GitLab, Azure DevOps, no remote), stop — this skill only covers GitHub. Azure DevOps work items are a different workflow.

2. Confirm `gh` supports sub-issues:
   ```bash
   gh --version
   gh auth status
   gh issue create --help | grep -E "parent|type|blocked-by"
   ```
   `--parent`, `--type`, `--blocked-by`/`--blocking` should appear. If `--parent` is missing, `gh` predates native sub-issue support — use the REST/GraphQL fallback in [references/gh-subissue-commands.md](references/gh-subissue-commands.md) instead.

3. **Classify the work** — this decision drives Phase 4's wiki handoff:
   - `feature`, `refactor`, `perf` → plan gets published to the wiki after issues are created.
   - bug fix whose cause or fix involves the architecture → plan gets published to the wiki after issues are created.
   - any other bug fix, patch, CI/CD fix, typo, dependency bump → no wiki publishing.
   - If it's genuinely ambiguous, ask the user — don't default to "no wiki" just because it's easier.

4. **Read repository Issue templates before proposing titles or bodies.** Inspect `.github/ISSUE_TEMPLATE/` Markdown templates and YAML forms on the default branch, its `config.yml`, and legacy `ISSUE_TEMPLATE.*` files in `.github/`, the root, or `docs/` (case-insensitive). If the repository supplies none, check applicable defaults in the owner's public `.github` repository; an access failure is not proof of absence. Choose the template appropriate to each parent/child's work type and preserve required sections, title prefixes, fields, and applicable labels/assignees. For forms, include each required input and option/checkbox response in the rendered Markdown, or use the form UI if its constraints cannot be represented faithfully. Do not invent evidence or check unverified items. `--body-file` and connector writes do not apply templates automatically: render the template yourself and verify its requirements before validation. If a required answer is unknown, ask for it before creating the issue.

5. **Choose where detailed content belongs.** Keep each issue body focused on its summary, task checklist, acceptance criteria, and parent/child checklist. When supporting detail would make the body long or should be a separately maintained record, hand it to [github-issue-artifacts](../github-issue-artifacts/SKILL.md) and follow that skill's required artifact workflow.

6. **Design the work and PR layers together.** For implementation work, plan separate review layers for (a) ADR/design material when applicable, (b) source code with its corresponding tests, and (c) README, user guides, and other documentation. Omit empty layers. Split a large source/test layer further by independently reviewable dependency order. A skill definition, executable configuration, or test fixture that implements or verifies behavior belongs with the implementation layer, even when its file is Markdown or YAML. Create or reuse an Issue per independently completable layer, using parent/sub-issues for a multi-layer effort. The parent records the overall goal and links the children. Each PR must have a specific related Issue; do not use an unrelated tracking issue merely to satisfy the association requirement.

## Phase 1 — Decide parent vs. sub-issues

### Creation identity and scheduling

Before proposing any new issue, resolve the writer with `gh api user` and the repository's `owner.type` and `owner.login` from `gh api repos/<owner>/<repo>`. Use the same authenticated host and credentials for creation. Check that the login can be assigned in this repository. Include it with the template's assignees for single, parent, and child issues. Honor an explicit user assignment. If identity or assignability cannot be confirmed, explain the failure and ask before creating.

Resolve the enabled types and their pinned fields for the selected repository and type. Inspect the repository's owner type and login first. For an organization, read `orgs/<org>/issue-types` and `orgs/<org>/issue-fields`. For a personal repository, use `user/issue-types` and `user/issue-fields` only when the authenticated login matches the owner. The `repos/<owner>/<repo>/issue-types` endpoint lists inherited enabled types for either owner. For a different personal owner, do not substitute the writer's settings. The personal endpoints may require `read:user` or the corresponding fine-grained permissions.

Inspect the selected type's GraphQL `pinnedFields` through the [owner query](references/issue-owner-type-fields.graphql). If owner access is denied, check [repository type metadata](references/issue-type-fields.graphql). An empty repository `pinnedFields` result can occur even when a personal issue shows pinned fields in the sidebar. In that case, verify the selected type and editable Start date and Target date fields in the target repository's issue creation UI or an existing issue's sidebar without changing it. Check **Add a field** for an available field that is not pinned. Record whether the field is pinned or available for addition. Report access errors and uncertainty. Never treat a denied query as proof that fields do not exist.

Match date field names case-insensitively. Retain the resolved field IDs when available and resolve ambiguous names before writing. Field existence alone does not establish that they are pinned or writable. Keep GitHub Projects fields separate. If both issue date fields are available for the type and writable, propose hours, person-days, dates, and assumptions for each issue. When only the UI establishes the fields, a proposal is still possible. After approval, use the UI if the field IDs cannot be obtained. If availability or write access cannot be confirmed, explain the limitation and continue assignment.

Prefer the approved plan, deadlines, and known availability. Default to eight hours per day, Monday through Friday, starting on the first available working day on or after creation. Include design, implementation, testing, review, and documentation as applicable. Respect dependencies, leave, and sequential work by the same assignee. Sum child hours once and use the earliest start and latest target for the parent. Use the [creation planner](scripts/plan_creation.md) for offline calculations.

Include the proposed dates in the creation confirmation. Apply only dates explicitly approved for each issue, including any revisions. Never write effort or points automatically. Read back the assignees and approved dates. If a write fails or is ambiguous, inspect the created issue and report its ID and missing fields before retrying. Do not create a duplicate.

Apply these rules in order:

- **A single feature needing 2+ issues → always one parent issue + sub-issues.** Do not create independent flat issues that reference each other loosely; use real parent/child linkage.
- **Even a single-issue feature gets split into sub-issues if it has 3+ distinct tasks, or the plan touches more than 5 files.**
- Otherwise, one issue is enough — skip straight to `gh issue create` with no `--parent`.

Present the planned breakdown (parent title, each sub-issue title, each issue's task checklist and manual/automated acceptance criteria, PR layer and dependency order, labels, issue type) to the user and **wait for confirmation before creating anything**. Creating issues is visible to every collaborator and awkward to cleanly undo — don't skip this even if the plan itself was already approved, since the exact titles/numbers here are new.

## Phase 2 — Create the parent issue

Check what labels and issue types actually exist before using them — passing a nonexistent `--type` fails the call:

Before every parent or child issue write, save the intended Markdown as a real UTF-8 body file. Do not pass a shell-escaped string such as `### Heading\\n\\nBody` or paste an outer `shell` code fence around the issue body. Run [scripts/validate_body.py](scripts/validate_body.py) on that file. It rejects literal `\\n` / `\\r\\n` in prose (while allowing fenced and inline code), an unclosed fence, an all-code-fence body, invalid UTF-8, and a UTF-8 BOM. Backslash sequences inside Windows paths such as `C:\Users\name` are not treated as escaped newlines. Fix the source file and rerun validation; do not replace failed content with a shorter summary. The same preflight applies to connector or browser issue creation: validate the body file first, then submit its exact text. Read the created issue back and compare its body to the source after normalizing CRLF to LF. Treat a mismatch as an incomplete write and correct the issue before reporting success.

```bash
python3 "<skill-dir>/scripts/validate_body.py" "$body_file" || exit 1
readback_file=$(mktemp)
trap 'rm -f "$readback_file"' EXIT
assignees="<login>[,<login>...]"   # template assignees + verified writer, or the explicit assignee
created_url=$(gh issue create --repo <owner>/<repo> --title "<title>" --body-file "$body_file" --assignee "$assignees")
issue_number=${created_url##*/}
gh issue view "$issue_number" --repo <owner>/<repo> --json body,assignees >"$readback_file"
python3 - "$body_file" "$readback_file" "$assignees" <<'PY'
import json, pathlib, sys
source = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
issue = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
if source.replace("\r\n", "\n") != issue["body"].replace("\r\n", "\n"):
    raise SystemExit("Issue body readback differs from the submitted file")
planned = {value.strip().casefold() for value in sys.argv[3].split(",") if value.strip()}
if planned != {value["login"].casefold() for value in issue["assignees"]}:
    raise SystemExit("Issue assignees differ from the planned list")
PY
```

```powershell
python '<skill-dir>/scripts/validate_body.py' $bodyFile
if ($LASTEXITCODE -ne 0) { throw 'Issue body validation failed.' }
$assignees = @('<login>')   # template assignees + verified writer, or the explicit assignee
$createdUrl = gh issue create --repo '<owner>/<repo>' --title '<title>' --body-file $bodyFile --assignee ($assignees -join ',')
if ($LASTEXITCODE -ne 0) { throw 'Issue creation failed.' }
$issueNumber = ($createdUrl.TrimEnd('/') -split '/')[-1]
$readBack = gh issue view $issueNumber --repo '<owner>/<repo>' --json body,assignees | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Issue readback failed.' }
$source = [IO.File]::ReadAllText($bodyFile, [Text.Encoding]::UTF8)
$normalize = { param($value) $value.Replace("`r`n", "`n") }
if ((& $normalize $source) -cne (& $normalize $readBack.body)) {
    throw 'Issue body readback differs from the submitted file.'
}
$actualAssignees = @($readBack.assignees.login | ForEach-Object { $_.ToLowerInvariant() } | Sort-Object)
$plannedAssignees = @($assignees | ForEach-Object { $_.ToLowerInvariant() } | Sort-Object -Unique)
if (($actualAssignees -join ',') -cne ($plannedAssignees -join ',')) {
    throw 'Issue assignees differ from the planned list.'
}
```

When creating a body file in PowerShell, use `[IO.File]::WriteAllText($bodyFile, $body, [Text.UTF8Encoding]::new($false))`. Keep actual line breaks in `$body`; PowerShell single-quoted strings and Bash double-quoted strings do not expand `\\n` into a newline. In Bash, a quoted here-document or `printf '%s\n'` writes actual lines.

```bash
gh api user --jq .login
gh label list --repo <owner>/<repo>
```

```bash
gh issue create --repo <owner>/<repo> \
  --title "<feature title>" \
  --body-file <path-to-body.md> \
  --assignee "<login>[,<login>...]" \
  --type Enhancement \
  --label enhancement
```

Fit a concise summary, a task checklist, separately labeled automated and manual acceptance criteria, and a checklist of sub-issues into the selected template (fill in numbers after Phase 3). Use this structure when the selected template has no equivalent fields:

```markdown
## Tasks
- [ ] T01 Implement <bounded work item>

## Acceptance criteria — automated tests
- [ ] A01 <observable result and automated verification>

## Acceptance criteria — manual tests
- [ ] M01 <observable result and manual verification>
```

Each task gets a stable identifier and is small enough to implement, verify, and commit as one change. Describe test steps and expected results. Keep a criterion unchecked until its stated verification has passed. If a category has no applicable criteria, state why. The Issue checklist is the source of truth. Do not create or update `task.md` unless the user explicitly requests it. Hand off detailed plan content to [github-issue-artifacts](../github-issue-artifacts/SKILL.md) when it belongs in an artifact. If no template applies, use the concise body structure. Do not replace the repository template with a generic plan body. When implementation starts, use [github-work-tracking](../github-work-tracking/SKILL.md) to record progress and evidence as each task is verified.

## Phase 3 — Create sub-issues

```bash
gh issue create --repo <owner>/<repo> --parent <parent-number> \
  --title "<task title>" \
  --body-file <path-to-body.md> \
  --assignee "<login>[,<login>...]" \
  --type Task
```

`--parent` accepts either the issue number or full URL and links the child at creation time — no separate linking step needed.

- To link an **existing** issue as a child instead: `gh issue edit <child> --parent <parent>`, or from the parent side `gh issue edit <parent> --add-sub-issue <a>,<b>`.
- To express ordering/dependencies between sub-issues: `gh issue create ... --blocked-by <n> --blocking <m>`.
- **Verify the hierarchy before reporting done:**
  ```bash
  gh issue view <parent> --repo <owner>/<repo> --json subIssues,subIssuesSummary
  ```
  Confirm `subIssuesSummary.total` matches the number of sub-issues you created.

## Phase 3b — Initial statuses

Issues created from an approved plan are planned work. New issues start in `Backlog`, so load [github-issue-status](../github-issue-status/SKILL.md) and run its `create` event with `--from-plan` for the parent and every sub-issue. Report each issue's final status. If issue statuses are unavailable for the repository, that skill skips the step and says so; continue with Phase 4.

When work on one of these issues starts, use that skill's `start` event instead of setting statuses by hand. The event also promotes the parent.

## Phase 4 — Branch and wiki handoff

- Create the topic branch per the team's branch naming convention (e.g. `feature/<issue-number>-<short-description>`); reuse `git-flow-branch-creator` if available.
- If Phase 0 classified this as `feature`/`refactor`/`perf`, **load and run the `github-wiki-plan` skill** (`../github-wiki-plan/SKILL.md`), passing it: parent issue number + URL, plan body, slug, and approval date.
- If it was classified as work-type (bugfix/patch/CI), skip the wiki step and say so explicitly — don't silently omit it.

## PR handoff

When the user later asks to create a GitHub PR or update its body, load [github-pull-request](../github-pull-request/SKILL.md). Pass the tracking hierarchy, layer order, exact base/head branch for each PR, associated issue for each layer, work-item checklist evidence, and issues fully completed by each PR. Use `gh-stack` to create a dependent branch chain and submit its PRs. Every PR must be linked to the Issue for its layer and the persisted relationship must be verified. Keep unfinished parent issues as references. Do not add a closing keyword to a PR that completes only one layer of a broader Issue. Issue creation does not authorize PR creation.

## Pitfalls

- Running `gh` from outside the repo directory fails with "could not determine current branch" — always pass `--repo <owner>/<repo>` explicitly, especially in scripts.
- `--parent` requires `gh` 2.6x+. Older versions need the REST fallback, which takes the issue's **database id** (`gh api repos/{owner}/{repo}/issues/{number} --jq .id`), not the issue number — see [references/gh-subissue-commands.md](references/gh-subissue-commands.md).
- Issue types are defined by the repository's organization or personal owner. Check the appropriate owner or repository endpoint before passing `--type`. If access is denied, verify the available types in the repository UI before falling back to labels.
- Do not combine a task checklist and acceptance criteria into one list. Task completion records implementation checkpoints. Automated and manual criteria record distinct verification evidence.
- Never put raw URLs, IP addresses, or email addresses in issue bodies — use placeholders. Exceptions: links to issues within the same repository, and public, unauthenticated URLs actually referenced while designing the plan (e.g. a reference implementation cited in the plan).

## Reference

- [references/gh-subissue-commands.md](references/gh-subissue-commands.md) — REST/GraphQL fallback for `gh` versions without native `--parent`/`--add-sub-issue` support.
