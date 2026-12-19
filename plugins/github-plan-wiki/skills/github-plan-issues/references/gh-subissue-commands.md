# Sub-issue commands: native flags vs. REST/GraphQL fallback

`gh` 2.6x+ (verified against 2.97.0 in this environment) has native sub-issue support, which `SKILL.md` uses by default. This reference is for two cases: an older `gh` binary, or needing to inspect the raw API response directly.

## Verifying which path you need

```bash
gh --version
gh issue create --help | grep parent
```

If `--parent` doesn't appear in the help output, use the REST fallback below.

## Native path (preferred)

```bash
# Create parent
gh issue create --repo <owner>/<repo> --title "..." --body-file body.md --assignee "<login>[,<login>...]"

# Create sub-issue directly under a parent
gh issue create --repo <owner>/<repo> --parent <parent-number> --title "..." --body-file body.md --assignee "<login>[,<login>...]"

# Link an existing issue as a child
gh issue edit <child-number> --repo <owner>/<repo> --parent <parent-number>

# Link from the parent side (comma-separated, multiple at once)
gh issue edit <parent-number> --repo <owner>/<repo> --add-sub-issue <child1>,<child2>

# Remove links
gh issue edit <child-number> --repo <owner>/<repo> --remove-parent
gh issue edit <parent-number> --repo <owner>/<repo> --remove-sub-issue <child-number>

# Read back the hierarchy
gh issue view <parent-number> --repo <owner>/<repo> --json parent,subIssues,subIssuesSummary
```

Verify the account with `gh api user --jq .login` before creating. Check
assignment eligibility with `gh api repos/<owner>/<repo>/assignees/<login> --silent`.
The examples use the verified current account. Preserve template assignees by
including them in the assignment list, and use an explicitly requested assignee
when provided. Read back each issue with `gh issue view <number> --repo <owner>/<repo> --json assignees`.

## Approved issue dates

Inspect the repository owner's types first with the
[owner query](issue-owner-type-fields.graphql). It handles both User and
Organization owners. Then inspect the effective repository types with the
[repository query](issue-type-fields.graphql). Each query returns pinned date
fields and their database IDs when available. Replace the placeholders with the
repository owner, name and local skill directory. The same commands work in
Bash and PowerShell 7.

```text
gh api graphql --paginate -F 'query=@<skill-dir>/references/issue-owner-type-fields.graphql' -f owner=OWNER -f repo=REPO
gh api graphql --paginate -F 'query=@<skill-dir>/references/issue-type-fields.graphql' -f owner=OWNER -f repo=REPO
```

Both queries use `endCursor` and `pageInfo` for pagination. Check each page for
GraphQL errors and confirm the selected type has both date fields. A 403 or an
empty pinned-field list does not establish that the fields are absent. If the
queries do not establish availability, inspect the repository's New issue form
and the selected type in the UI. Open the form without submitting it. On an
existing issue, also check Add a field for dates available for addition.

```text
gh issue create --repo OWNER/REPO --web
```

If only the UI confirms both dates, include them in the proposal and wait for
approval. After creating the approved issue, open it in the UI and set only the
approved dates. Do not guess field IDs. Verify the saved dates in the UI.

```text
gh issue view NUMBER --repo OWNER/REPO --web
```

When both writable date fields have resolved numeric IDs, propose the schedule
and wait for approval before writing any dates. Save the approved values as
`approved-fields.json`. The IDs and dates below are examples and must be
replaced with the resolved `fullDatabaseId` values and approved dates. If the
proposal is declined, leave the dates unset.

```json
{
  "issue_field_values": [
    { "field_id": 123, "value": "2026-12-16" },
    { "field_id": 456, "value": "2026-12-18" }
  ]
}
```

Run the same commands from Bash or PowerShell after substituting the issue
number. POST adds values without replacing other issue fields. Compare the
returned IDs and values with the approved file.

```bash
gh api repos/<owner>/<repo>/issues/<number>/issue-field-values --method POST --input approved-fields.json
gh api repos/<owner>/<repo>/issues/<number>/issue-field-values
```

If the write fails or the values differ, retain the created issue number and
report which fields remain unset before retrying the field update.

## REST fallback (`gh` without `--parent`, or direct API inspection)

The sub-issues REST endpoints take the issue's **database id**, not its number — this is the detail most likely to trip you up.

```bash
# Get the database id for an issue number (NOT the same as the issue number itself)
gh api repos/<owner>/<repo>/issues/<number> --jq '.id'

# List sub-issues of a parent (by parent issue *number*, this one does accept the number)
gh api repos/<owner>/<repo>/issues/<parent-number>/sub_issues

# Add an existing issue as a sub-issue (sub_issue_id is the database id from above)
gh api repos/<owner>/<repo>/issues/<parent-number>/sub_issues \
  --method POST \
  -f sub_issue_id=<child-database-id>

# Remove a sub-issue link
gh api repos/<owner>/<repo>/issues/<parent-number>/sub_issue \
  --method DELETE \
  -f sub_issue_id=<child-database-id>

# Reprioritize/reorder sub-issues under a parent
gh api repos/<owner>/<repo>/issues/<parent-number>/sub_issues/priority \
  --method PATCH \
  -f sub_issue_id=<child-database-id> \
  -f after_id=<other-child-database-id>
```

There is no REST endpoint to create-and-link in one call — always `gh issue create` (without `--parent`) to make the child issue first, then POST it onto the parent's `sub_issues` endpoint using its database id.

## GraphQL (only needed for bulk/paginated reads)

For repos with many sub-issues where the REST list needs pagination handled manually, `gh api graphql` with the `Issue.subIssues` connection works the same way `consolidate-dependabot-prs` uses GraphQL for review threads — prefer the REST/native paths above unless you specifically need cursor-based pagination.
