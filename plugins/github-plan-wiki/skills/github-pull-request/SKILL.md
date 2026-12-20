---
name: github-pull-request
description: 'Create GitHub pull requests or update their descriptions while following repository PR templates, reconciling issue acceptance criteria and artifacts, and requiring a closing keyword for every completed issue. Use for GitHub PR creation, PR body edits, and correcting missing or grouped issue-closing references. Does not implement code, merge PRs, or close issues manually.'
---

# GitHub Pull Request

Use the repository's existing GitHub tooling and authorization. Apply these requirements to CLI, connector, and browser writes alike. A request to draft a body permits local preparation only; do not publish until authorized.

## Inspect the repository and templates

- Resolve the target repository, default branch, intended base/head, existing PR (if any), and completed tracking issues. Read the actual issue type, labels, acceptance criteria, and implementation evidence before deciding which issues this PR completes. If the issue links to an artifact or its scope has a separate plan, research, design, or other detailed record, read the current Issue Artifacts before assessing the relevant criteria. Keep the issue body's acceptance checklist as the canonical place to record criterion completion; artifacts supply detail and context but do not replace that checklist.
- Read applicable repository instructions and contributing guidance. Inspect templates on the default branch: `PULL_REQUEST_TEMPLATE.*` in the root, `docs/`, and `.github/`, and template directories `PULL_REQUEST_TEMPLATE/` in those locations (case-insensitive). If none exist, check applicable inherited templates in the owner's public `.github` repository. An access failure does not prove templates are absent.
- Select the PR template matching the change. Preserve its sections, required fields, checklist wording, and title conventions; fill fields from evidence and leave unverified checks unchecked. CLI `--body-file` and connector bodies do not automatically apply templates: render the selected template into the submitted file yourself. For a body update, preserve existing useful content and completed template fields.
- If creating a tracking Issue is also authorized, use [github-plan-issues](../github-plan-issues/SKILL.md) and follow the repository's Issue template or form. Do not create extra issues merely to satisfy this skill.

## Review before any PR creation

Before each new PR creation, invoke the `cross-agent-review` skill for the actual base-to-head diff. Wait for the other agent's read-only review, evaluate findings, and verify any fixes before submitting. Record the outcome in the PR verification section. If the skill or reviewer is unavailable, or the review fails, report the reason and ask the user how to proceed. For a description-only update, repeat the review only if the source diff changed.

## Build and submit a stacked PR set

For implementation work, use stacked PRs to keep each review focused. Read [github-plan-issues](../github-plan-issues/SKILL.md) and [github-wiki-plan](../github-wiki-plan/SKILL.md) for the approved layer plan. The normal order is ADR/design, source code with corresponding tests, then user-facing and other documentation. Omit empty layers. Split a large implementation further by dependency. Classify a file by its purpose, so a skill definition, test fixture, or executable configuration that implements or verifies behavior stays with the implementation layer even when it is Markdown or YAML.

Before creating branches, map each layer to one Issue whose scope can be completed by that PR. Use the existing parent/child hierarchy when available. Every PR in the stack must be explicitly associated with its layer Issue, including PRs whose base is another topic branch. A reference in the PR body is useful context, but does not prove the relationship. For a new head, after authorizing publication and before pushing the branch, use the GitHub GraphQL `createLinkedBranch` mutation on that layer's Issue. Set its branch name to the planned head name and its `oid` to the exact commit at the layer's base. Use that linked ref for the local stack branch, then commit and push the layer. When the PR is created, GitHub associates it with the linked branch. This works for non-default bases, where a body keyword alone does not create the relationship. For an existing head, reuse and verify its relationship. Never recreate or overwrite it to establish a link. If a link is missing, use the Development sidebar within scope or report the gap. Do not link a default-target PR to an unfinished parent because the relationship can close it on merge. For a PR targeting the default branch, verify the linked Issue in the PR view as well. Add a closing keyword only when that PR completes the whole linked Issue and should close it after merge.

For multiple layers, create each PR with its validated title and body using the procedure below. Target trunk for the bottom PR and the preceding head for every other PR. After readback, use the gh-stack extension's link operation on the existing PR numbers, bottom to top, and verify the resulting stack and each base/head pair. This preserves template validation before publication. Skip the stack operation for a single PR. If the extension or stack feature is unavailable, report the missing stack and preserve the branch chain.

For every layer, record its PR number, head/base branch, linked Issue, dependency, and expected review/merge order. On a parent merge, rebase or retarget children as appropriate, inspect each resulting diff, and verify their links remain intact. Do not merge or rewrite history unless the request separately authorizes it.

## Reconcile acceptance criteria

For every issue the PR is intended to complete or advance, read its current body and identify the acceptance criteria and task-list checkboxes. Assess each criterion separately against concrete implementation and verification evidence from the PR. A PR reference, a statement that work is done, or an unchecked sibling criterion is not evidence by itself. If a criterion is ambiguous or its evidence is missing, leave it unchecked and identify the gap in the PR description or status report.

Before preparing a closing entry, decide whether the PR completes the issue as a whole. If it delivers only part of the issue, keep the issue reference-only and leave its remaining criteria open; do not use a closing keyword. Keep unfinished parent issues reference-only while any child or acceptance criterion remains incomplete. Use the per-issue closing rules below only for issues whose full scope is evidenced as complete.

Task-by-task progress, commit evidence, and Issue comments are recorded with [github-work-tracking](../github-work-tracking/SKILL.md) during implementation. This PR workflow performs the final reconciliation against the current PR and Issue state.

Update an automated or manual acceptance checkbox only when its stated verification has passed. An open or linked PR by itself is not evidence that its acceptance criteria are met. Keep each unverified criterion unchecked and record the reason. Preserve the issue title, prose, headings, ordering, and unrelated checkboxes. Before editing, re-read the Issue body and reassess if it changed. Use a conditional update when supported. Otherwise read back immediately and reconcile any concurrent change rather than leaving an overwrite. Verify that the persisted body contains only the intended checkbox changes. If the interface cannot safely preserve the body, leave it unchanged and report which verified items need recording. Never close or reopen an Issue through a checklist update. If later changes invalidate a completed criterion, clear its checkbox and explain the renewed verification need.

Right after PR creation or update, verify both sides of the relationship: for default targets confirm the intended Issue in `closingIssuesReferences` or the linked-issue view. For other bases, check the Issue's `linkedBranches.nodes[].ref.associatedPullRequests.nodes[].number` or the explicit Development link. A linked branch can disappear from the Issue when GitHub converts it to a direct PR link. Confirm the returned PR has the planned head and base. A body mention alone is not proof of a relationship. Report completed criteria, unchecked or unverified criteria, and any missing link separately. The PR write and every Issue update must be read back; check an ambiguous write for its persisted result before retrying.

An artifact read as described in the first bullet is supporting context only; its claim alone does not prove a criterion. If required artifact content is unavailable or unreadable, leave dependent criteria unchecked and report the evidence gap. Use [github-issue-artifacts](../github-issue-artifacts/SKILL.md) for artifact discovery, creation, or updates.

## Closing entries: mandatory per completed issue

Put one standalone entry per issue in the template's related-issues section, or append a small related-issues section if it has none. Use plain text or an ordinary Markdown bullet, outside comments, quotes, and code:

- **Bug fixed by this PR:** `Fixed #10`, then `Fixed #11` on another line.
- **Other work completed by this PR:** `Close #20`, then `Close #21` on another line.
- **Mixed work:** select the keyword per issue: `Fixed #10` and `Close #20` on separate lines.
- **Different repository:** use `Fixed owner/repository#10` or `Close owner/repository#20`, with the full reference repeated for every issue.

Never use `Refs #10` as a substitute for a closing entry, or group issues behind a single keyword (`Close #10, #11`, `Fixed #10, #11`). Every completed issue must have its own `Fixed` or `Close` keyword immediately before its reference. Reference-only issues may appear elsewhere as `Refs #30`; never close unfinished work, a prerequisite, or a parent issue whose remaining sub-issues are incomplete. If the PR closes no issues, explicitly select reference-only validation below.

GitHub interprets PR-body closing keywords only when the PR targets the repository's default branch, and closes issues after merge. For another base, retain the entries but report that automatic closure is deferred until a qualifying PR reaches the default branch. Do not change the requested base or close issues manually to compensate.

## Validate before writing

Save the complete template-based body as a real UTF-8 file with actual newlines. Run [scripts/validate_closing_keywords.py](scripts/validate_closing_keywords.py) with **every intended closure target**, derived from the issues and work scope, not extracted from the drafted body. Pass `--issue` for every tracking Issue, including reference-only ones. Repeat `--bug` or `--close` for each target; numeric targets belong to `--repo`, fully qualified targets belong to the specified repository. Fix errors before any write. The same preflight is mandatory for creation and body updates.

GitHub also closes issues from closing keywords in the messages of commits merged into the default branch, and these are not reflected in `closingIssuesReferences`. Save the full messages (headline and body) of every commit in the PR's `base..head` range to a UTF-8 file, for example with `git log --format='%B' '<base>..<head>'` or the PR's `commits` JSON, and pass it with `--commit-messages "$commits_file"`. Any commit-message closing keyword for an issue outside the intended closure set fails validation; reword the commit or rewrite its history only with authorization, otherwise report it.

```bash
set -e
python3 "<skill-dir>/scripts/validate_closing_keywords.py" "$body_file" \
  --repo '<owner>/<repo>' --issue 10 --issue 11 --issue 20 \
  --bug 10 --bug 11 --close 20 --commit-messages "$commits_file"
# For a PR that completes no issue, use --reference-only with --issue <number>
# instead of the --bug/--close options, and include `Refs #<number>` in the body.
gh pr create --repo '<owner>/<repo>' --base '<base>' --head '<head>' \
  --title '<template-compatible title>' --body-file "$body_file"
```

```powershell
python '<skill-dir>/scripts/validate_closing_keywords.py' $bodyFile `
  --repo '<owner>/<repo>' --issue 10 --issue 11 --issue 20 `
  --bug 10 --bug 11 --close 20 --commit-messages $commitsFile
if ($LASTEXITCODE -ne 0) { throw 'PR closing keyword validation failed.' }
# For a PR with no completed issue, replace --bug/--close with --reference-only
# and use --issue <number>. The body must include `Refs #<number>`.
gh pr create --repo '<owner>/<repo>' --base '<base>' --head '<head>' `
  --title '<template-compatible title>' --body-file $bodyFile
if ($LASTEXITCODE -ne 0) { throw 'PR creation failed; inspect existing PRs before retrying.' }
```

In PowerShell, write with `[IO.File]::WriteAllText($bodyFile, $body, [Text.UTF8Encoding]::new($false))`. For updates, use `gh pr edit <number> --repo <owner>/<repo> --body-file <file>` or the equivalent connector operation. Preserve requested draft state and other PR metadata.

The validator requires every associated issue to be listed with `--issue` and visibly referenced by a standalone `Refs #N` line or a planned closing entry. It accepts only standalone `Fixed`/`Close` entries, rejects missing, wrong-type, or unplanned closing entries, and excludes comments, code, and blockquotes; text indented under a list item is treated as visible unless it is indented four or more columns past the item's content. A textual reference does not establish a GitHub relationship. Before pushing each stack branch, call `createLinkedBranch` for its Issue with the planned branch name and base commit OID. After creating the PR, read the Issue's `linkedBranches` and each branch's `associatedPullRequests` to verify the relationship. Verify issue completion and template compliance separately.

## Read back and verify

After a successful write, read the PR's persisted `body`, `baseRefName`, and `headRefName` (for example, `gh pr view <number> --repo <owner>/<repo> --json body,baseRefName,headRefName,closingIssuesReferences`). Compare the body to the submitted file, normalizing CRLF to LF, and run the validator on the persisted body with the same target flags and the current commit messages (`commits` JSON field or `git log`), since commits may have been added after the write. Verify base/head and, when targeting the default branch, confirm every intended target appears in `closingIssuesReferences` or GitHub's linked-issue view. Missing linkage remains an incomplete result even if the text looks correct.

Correct a mismatch within the authorized PR body-edit scope and read back once more. If it persists, stop and report the discrepancy; do not loop or create another PR. A failed or ambiguous creation must first be checked for an already-created PR before retrying. Report the PR link, closure targets, and any non-default-base limitation. Creation does not prove the issues are already closed.

## Sources

- [GitHub: linking a pull request to an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue)

- [GitHub: issue and pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates)
