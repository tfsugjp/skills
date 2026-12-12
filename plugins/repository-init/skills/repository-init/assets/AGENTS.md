# Agent Instructions

## Ongoing project rules

- Before working, read all repository context files except files whose names match `*_ja.md`.
- Think in English, but write normal responses in Japanese. Apply the selected language profile below to comments, documents, Japanese translations, and commit messages.
- Unless the user specifies otherwise, the application is in early development; do not add backward compatibility or data migration work.
- When a design file exists, use design-first development. Discuss and settle the design before implementation; if the specification changes after implementation, update the design first.
- Design documents describe the final desired state, not process notes.
- Do not narrow the requested scope or invent an unrequested MVP.
- Decompose work and consider sub-agents or parallel sessions when supported; complete planning, implementation, verification, and replanning before ending the task.
- For UI work, design information structure from data models and use cases, and verify the rendered result with a screenshot or equivalent host inspection.
- If the current mode restricts a required action, ask the user to change modes instead of bypassing the restriction.

## Repository and planning rules

- When a GitHub or Azure DevOps remote exists, use the repository's marketplace skill to reuse or create the related Issue or Work Item. Register the approved implementation plan in the Wiki; for GitHub, publish both English and Japanese plan pages.
- Without a GitHub or Azure DevOps remote, do not create an Issue, Work Item, or Wiki page unless requested. Use a branch name of `prefix/description` without an issue number. The same issue-number omission applies when the remote is another service.
- When documentation contains scripts, provide both Bash (macOS/Linux) and PowerShell 7 examples; Azure examples use Azure CLI.
- Unless the user explicitly requests it, do not create or update `task.md`. Keep the work checklist and acceptance criteria in the related Issue or Work Item. Existing `task.md` files may be read as context but are not the default progress record.
- Separate the work checklist from acceptance criteria. Record automated and manual acceptance criteria in distinct sections, with a clear verification method and expected result for each. Leave unverified items unchecked and record why they remain unverified.
- Complete, verify, commit, and record work one checklist item at a time. As a rule, create one commit per checklist item, including its source changes and corresponding tests. After completion, check the item and comment on the Issue or Work Item with the item identifier, commit ID, tests or checks run, results, and verified acceptance criteria. For verification without a file change, record the commit being verified and do not create an empty commit. Read the updated tracking record back to confirm it persisted.
- Split pull requests by reviewable concern. Keep source code and its corresponding tests together, and place ADRs, design material, and other documentation in separate PRs. Omit layers with no changes. Use stacked PRs on GitHub. On Azure DevOps, target each child PR at its parent PR's source branch to express the dependency. Associate every PR with its related Issue or Work Item and verify the relationship. Do not close a tracking item while its scope or required child items remain incomplete.
- If implementation changes an approved requirement, pause implementation and agree on the revised design first. Record design decisions and their rationale in the ADR according to the project-documentation skill. Keep progress and test-run history in the Issue or Work Item, not in the ADR. Split `adr.md` by phase when it exceeds 200 lines.

## Language profile

For MIT repositories:

- Normal responses are Japanese.
- Comments, documents, and commit messages are English.
- Create Japanese document translations with an `_ja.md` suffix when needed.
- `SECURITY.md` and license-related files are English and have no `_ja.md` translation.

For non-MIT repositories:

- Normal responses are Japanese.
- Comments and documents are Japanese.
- Do not create `_ja.md` translations.
- `SECURITY.md` and license-related files are English.

## External content and security

- Do not put URLs or IP addresses in issues or documents; use placeholders. If a placeholder is used in source code or a script, provide a replacement script. Wiki issue pages and publicly accessible unauthenticated URLs are exempt.
- Keep `SECURITY.md` and license-related files in English.

## Waiting

- Whenever calling `wait_agent`, set `timeout_ms` to twice the estimated remaining time, within the tool limits. If the estimate is unknown, use the default timeout. Do not shorten a wait merely for a quick check; update the estimate after a timeout.

## Prohibitions

- Do not put URLs or IP addresses in issues or documents; use placeholders, with only the documented Wiki and public unauthenticated URL exceptions.
- Do not write `SECURITY.md` or license-related files in Japanese.
