# Changelog

## Unreleased

- Updated GitHub Plan Issues and Azure Boards to 0.5.0. New items use the verified writing identity, and types with both writable date fields receive approval-controlled schedule proposals. GitHub resolves personal and organization field scopes. Added an offline planner and readback checks.

- Updated `github-plan-wiki` to 0.4.0, `azure-devops-toolkit` to 0.4.0, `repository-init` to 0.2.0, and `dotnet-azure-lessons` to 0.2.0 with a shared work-tracking workflow. Issue and Work Item records separate implementation checklist items from automated and manual acceptance criteria. Each completed item is committed and documented with its commit ID and verification evidence. GitHub changes use linked stacked PRs; Azure DevOps PRs use a branch target hierarchy. Source and tests stay together, while ADRs and other documentation use separate review layers. `task.md` is created or updated only when explicitly requested. Moved progress recording to `github-work-tracking` and `azure-devops-work-tracking` to shorten standing instructions.
- Updated `github-plan-wiki` to 0.3.0 with the `github-issue-status` skill. It sets GitHub issue planning statuses through the GraphQL `setIssueStatus` API at creation (`Todo` for assigned, milestoned, or plan-driven issues, otherwise `Backlog`), on start (`In progress`, after assignment so GitHub's assignment automation cannot overwrite it), on reopen, and on completion. A started sub-issue promotes every ancestor to `In progress`, a started parent moves `Backlog` sub-issues to `Todo`, a reopened sub-issue returns a completed parent to `In progress`, and the last completed sub-issue produces a `Done` proposal for the parent. Propagation never moves an issue backwards, closing statuses need confirmation, open `blocked-by` issues produce a warning, and statuses are resolved by category at runtime. The offline planner `plan_transitions.py` turns the context query's JSON into an ordered mutation, so `gh` runs only as standalone commands. `github-plan-issues` now sets initial statuses through the skill.
- Added the `visual-studio-extension` plugin for out-of-process VisualStudio.Extensibility extensions. Its five skills cover project setup and Extensibility SDK build errors (`vs-extensibility-project`), SDK-owned F5, Experimental Instance identity cleanup with approval gates, and packaged-VSIX validation (`vs-extension-deployment`), idempotent disposal and worker shutdown (`vs-extension-lifecycle`), Remote UI theming with Visual Studio 2026 `ShellColors` tokens and paired foreground/background states (`vs-extension-remote-ui-theming`), and public-client OAuth sign-in (`vs-extension-oauth`). A read-only `vs-extension-reviewer` agent routes diffs to these skills. Rules that Microsoft Learn does not document are tagged "observed in practice".
- Added the `wpf-xaml` plugin. Its skill gives WPF rules for MVVM, CommunityToolkit.Mvvm, Dispatcher threading, UI virtualization, freezables, resources, theme colors, and accessibility, and states how each rule changes for Visual Studio Remote UI XAML.
- Updated `dotnet-azure-lessons` to 0.1.2: `vs-extension-remote-ui` adds Remote UI serialization rules (`[DataContract]`, `IAsyncCommand`, public `CanExecute`, data-context binding validation) and states that `CanContentScroll="False"` disables UI virtualization. The `dotnet-lessons-reviewer` agent now lists its read-only tools as `Read`, `Grep`, and `Glob` so Claude Code resolves them.
- Added the `dotnet-mutation-testing` plugin. Its skill runs Stryker.NET mutation testing against existing MSTest unit tests once, right before a pull request is opened, and only on code changed against the PR base branch (`--since:origin/<base>`), leaving the regular `dotnet test` run, pre-commit hooks, and every-build CI unchanged. The single-file C# helper `mutation-run.cs` detects the VSTest or Microsoft.Testing.Platform runner, stops when diff mode falls back to testing every mutant (non-C# changes in a test project) or a time budget expires, and summarizes surviving and uncovered mutants. Bundled templates provide a `stryker-config.json` and optional GitHub Actions (once when a non-draft PR is opened or marked ready, or manual) and Azure Pipelines (manual) workflows. Verified with Stryker.NET 5.1.0, MSTest 4, and .NET SDK 11.
- Updated `dotnet-azure-lessons` to 0.1.1: `dotnet-testing` and `pr-issue-workflow` point to `dotnet-mutation-testing`, when installed.
- Added `dotnet-azure-lessons`: eleven focused skills for .NET, Azure, PowerShell, macOS, and agent-session troubleshooting, plus a read-only reviewer. Rules retain observable checks and concise failure reasons. Cross-workstation history informed safeguards for stale async results, PR-head revalidation, staged environment updates, authentication diagnosis, and source-file encoding. Removed repeated checklists and narrowed rules that could cause unrelated migrations, installations, external writes, or unnecessary permission stops. The reviewer uses read/search tools only; callers provide the diff and verification report, and the agent distinguishes defects from evidence gaps.
- Updated `github-plan-wiki` to 0.2.1 and `azure-devops-toolkit` to 0.3.2: the GitHub PR and Azure DevOps Repos workflows now create and link the PR first, then reconcile evidenced acceptance criteria (re-reading the Issue body before writing, recording progress as a Work Item comment when the field has no checkboxes) and verify PR tracking links, while preserving unfinished criteria and keeping item closure separate.
- Added the `github-issue-artifacts` skill (`github-plan-wiki`) with `gh issue artifact` commands for lengthy supporting material or richer issue records; if artifacts are unavailable the detail goes to the Wiki workflow and the gap is reported instead of being dropped.
- Added the `azure-managed-identity-review` plugin. Its skill reviews a managed identity across every resource, app setting, code path, and federated credential that shares it, because grants made for one consumer (for example a storage account's customer-managed key) neither cover other consumers' audiences nor stay limited to that consumer, and local E2E runs as the developer. `msi_review.py` reads Bicep, ARM, Terraform, app settings, and code (`static`) or the subscription through read-only `az` calls (`live`, with masked app settings and IaC drift), and reports rules MIR000-MIR008.
- Added the `windows-shell-safety` plugin. Its skill keeps agents from losing `|`, `&`, `%VAR%`, double quotes, and inline JSON when `az` (`az.cmd`) and other batch shims run through `cmd.exe` on Windows, and from nesting `-Command` strings across shells. It bundles a pre-execution lint (`Test-NativeCommand.ps1`, rules WSS001-WSS009) and a PowerShell 7 helper (`Invoke-AzJson`, `Invoke-NativeJson`, `Show-NativeArgs`) that sends bodies through UTF-8 `@<file>`. A `windows-latest` CI job reproduces the argument loss and verifies the safe patterns.
- Updated `azure-devops-toolkit` to 0.3.1: the `azure-devops-boards` skill writes body fields as Markdown by switching the field with `/multilineFieldsFormat/<field>` (MCP `format: "Markdown"`) and falls back to HTML only when the server does not support Markdown fields, with format-aware read-back checks. Verified against Azure DevOps Services: `<` is encoded as `&amp;lt;` in prose and `&lt;` in code, because the server strips tag-shaped text and the form preview decodes the value once (a single `&lt;script&gt;`, as the MCP server sends, hid the rest of the body).
- Bugs now record the AI's Root cause and Fix approach, together with Repro steps and Expected vs actual, in Repro Steps, which is the body field the Bug form shows. The Work Item agent follows the same rule.
- Work items of any type whose content is registered in the Azure DevOps Wiki are linked back to the page with a `## Wiki` body section and a `Hyperlink` relation; the `azure-devops-wiki` skill returns the page `remoteUrl` for this. The Windows-native reference adds tested `Write-WorkItemBody` and `Add-WikiBackLink` PowerShell helpers and Linux/macOS equivalents. The `azure-devops-cli` and `azure-devops-security-triage` skills now defer work item bodies to the same rules.
- Updated `azure-devops-toolkit` to 0.3.0: the `azure-devops-wiki` skill now publishes into a repository-rooted hierarchy (`/<repo>` overview and overall design, `/<repo>/plan` and `/<repo>/bug` indexes), with root, index, plan, and bug fix plan templates, required Work Item and pull request references, and an approval-gated migration procedure for non-conforming pages.
- Added `--require-pr` / `-RequirePr` and `--require-page-link` / `-RequirePageLink` checks to the Wiki validators, with unit tests that also verify PowerShell parity.
- The Boards skill and Work Item agent now hand approved Bug fix plans to the Wiki skill and delegate Wiki structure creation to its publish sequence.
- Added the explicitly invoked `repository-init` plugin for one-time repository governance setup with resumable, idempotent state tracking.

## 0.4.0

- Updated the `relaypublisher-manifest` plugin for Relaypublisher v1.1.0: added Windows `Detection.Type: file` (file-system detection) authoring and static validation, alongside the existing `Detection.Type: script`.
- Removed macOS `Detection.PrimaryBundleId` and `IncludedApps[].BundleBuildVersion` guidance and checks — neither field exists in Relaypublisher v1.1.0's manifest model; the bundled checker now rejects both as unsupported fields. The primary bundle is always `IncludedApps[0]`.
- Added macOS `Detection.IgnoreAppVersion` authoring guidance.
- Added and updated bundled-checker fixtures and unit tests to match the v1.1.0 contract.

## 0.3.0

- Added the `relaypublisher-manifest` plugin for manifest authoring and static validation.
- Added multi-bundle macOS PKG and LOB primary detection guidance.
- Added Windows Win32 manifest authoring and validation guidance (Package/Install/Detection, and the source-item shape shared with macOS `Source`).
- Added a bundled, CLI-independent manifest checker covering both platforms, with unit tests and fixtures, and a CI job that runs every plugin's test suite.
- Added `Assignments`, `Categories`, and macOS pre/post-install `Scripts` authoring and validation guidance, shared between Windows and macOS where the target schema shares the field.
- Added synchronized Claude/Copilot, Codex, and bilingual marketplace documentation.
- Fixed GitHub Wiki Home and verification links to use flattened public page routes.
- Added collision guidance and English/Japanese Wiki template-link regression tests.

## 0.2.0

- Hardened Azure Boards Work Item registration for non-English Windows with native PowerShell and UTF-8 read-back verification.
- Added mandatory Azure DevOps Wiki handoff and verification for Feature-equivalent Work Items.
- Synchronized Codex, Claude, and GitHub Copilot plugin metadata and mirrors.

## 0.1.0

- Added the `azure-devops-toolkit` plugin bundle.
- Added the `nuget-validate` plugin bundle.
- Added Claude Code and GitHub Copilot marketplace metadata.
- Added the Codex repository-local marketplace metadata.
- Added marketplace validation and GitHub Actions checks.
