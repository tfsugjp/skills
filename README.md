# TFSUG.JP Agent Skills

Personal plugins for Azure DevOps, GitHub, .NET package maintenance, Relaypublisher, Windows shell-safe command execution, Azure managed identity review, native container workflows on Windows and macOS, recurrence-prevention rules for .NET, Azure, and PowerShell work, Visual Studio extension development, and WPF XAML (skills + agents). The repository is structured so the same plugin content can be tested with Claude Code, GitHub Copilot, and Codex.

## Plugins

| Plugin | Included skills and agents |
|---|---|
| `azure-devops-toolkit` | Skills: Azure DevOps Foundation, Boards, Work Tracking, Repos, Pipelines, Artifacts, Test Plans, Wikis, Advanced Security, CLI, security triage. Boards uses native PowerShell on Windows, writes body fields as Markdown, records the root cause and fix approach in a Bug's Repro Steps, links work items back to their Wiki pages, and Feature-equivalent Work Items and approved Bug fix plans require Wiki traceability. Wikis publishes plans and bug fix plans under a repository-rooted hierarchy (`/<repo>` overall design, `/<repo>/plan` and `/<repo>/bug` indexes) with bundled page templates and validators. PRs use branch target hierarchy, link each PR to its Work Item, and separate source/tests from ADR and other documentation layers. Work Items track implementation checklist items and separate manual and automated acceptance criteria, with each completed item recorded alongside commit and test evidence. Agents: Azure DevOps Agent, Azure DevOps Work Item Agent |
| `nuget-validate` | NuGet vulnerability, deprecation, listing, freshness, and project-audit validation |
| `dependabot-safe-merge` | Safe Dependabot refresh, release-age policy, merge gates, and major-upgrade planning |
| `github-plan-wiki` | Skills: GitHub Work Tracking, GitHub Plan Issues (template-aware issue hierarchy), GitHub Issue Artifacts (long or rich issue records), GitHub Wiki Plan (bilingual wiki plans), GitHub Pull Request (stacked PRs, issue linkage, per-item progress evidence, and acceptance tracking) |
| `relaypublisher-manifest` | Relaypublisher manifest creation, updates, and static validation for v1.1.0, including Windows Win32 script/file-system detection and multi-bundle macOS PKG/LOB detection |
| `repository-init` | Explicit repository initialization for license, security, language rules, and `AGENTS.md` guidance |
| `azure-managed-identity-review` | Read-only review of Azure managed identities: finds every resource, app setting, code path, and federated credential that shares an identity, and reports missing grants for each consumer's audience, grants leaked to other consumers, identity selection mistakes, and IaC drift (`msi_review.py`, rules MIR000-MIR008) |
| `windows-shell-safety` | Windows-safe Azure CLI, JSON, and pipe execution: rules against `cmd.exe` argument loss, a pre-execution lint (`Test-NativeCommand.ps1`), and a PowerShell 7 helper that sends JSON through UTF-8 `@<file>` |
| `native-container-cli` | Prefer WSL Containers on Windows and Apple container on macOS; translate supported Docker commands and ask before Docker fallback, including unsupported Compose or Docker API integrations |
| `dotnet-azure-lessons` | Skills: .NET Architecture Design, .NET Coding, VS Extension Remote UI, PowerShell Scripting, .NET Debugging, .NET Testing, .NET Documentation, .NET CI/CD, PR and Issue Workflow, .NET Development on macOS, Agent Sandbox Troubleshooting, each with rules, checks, and reasons learned from past corrections. Agent: .NET Lessons Reviewer (read-only diff review against those checks) |
| `dotnet-mutation-testing` | Stryker.NET mutation testing for MSTest unit tests, run once before opening a PR and limited to code changed against the base branch; stops when diff mode falls back to a full run and summarizes surviving mutants (`mutation-run.cs`), with optional GitHub Actions and Azure Pipelines templates |
| `visual-studio-extension` | Skills: VisualStudio.Extensibility Project, Deployment, Lifecycle, Remote UI Theming, OAuth, for out-of-process Visual Studio extensions. Agent: VS Extension Reviewer (read-only diff review against those checks) |
| `wpf-xaml` | WPF and Visual Studio Remote UI XAML rules for MVVM, binding, threading, virtualization, resources, theme colors, and accessibility, with explicit Remote UI exceptions |

All plugins are distributed under the MIT License. The plugin bundles contain no credentials and do not configure an MCP server automatically. Azure DevOps authentication and permissions remain the responsibility of the user.

## Assignment and scheduling

GitHub Plan Issues and Azure Boards assign new records to the verified writing
user. GitHub retains template assignees, and an explicit assignment takes
precedence. Azure resolves the Entra UPN for the actual Azure DevOps session.
If the identity cannot be assigned, the workflow asks before creating.

When the selected type has writable Start date and Target date fields, the
workflow proposes hours, person-days and dates for approval. It defaults to
eight hours per weekday and accounts for dependencies and known leave. Only
approved dates are written. Effort and Story Points are never set automatically.

GitHub checks the repository owner and the type's pinned fields. Organization
settings and personal settings have different API scopes. Repository-scoped
metadata can be used for a collaborator's personal repository. When API access
cannot establish availability, the workflow checks the issue UI, including
fields available through Add a field. See the
[creation planner](plugins/github-plan-wiki/skills/github-plan-issues/scripts/plan_creation.md)
and [Azure Boards planner](plugins/azure-devops-toolkit/skills/azure-devops-boards/scripts/plan_creation.md)
for inputs and readback checks.

## Install from the Claude Code marketplace

Add the repository as a marketplace, then install the plugin you need:

```text
claude plugin marketplace add tfsugjp/skills
claude plugin install azure-devops-toolkit@tfsugjp-agent-skills
claude plugin install nuget-validate@tfsugjp-agent-skills
claude plugin install dependabot-safe-merge@tfsugjp-agent-skills
claude plugin install github-plan-wiki@tfsugjp-agent-skills
claude plugin install relaypublisher-manifest@tfsugjp-agent-skills
claude plugin install repository-init@tfsugjp-agent-skills
claude plugin install windows-shell-safety@tfsugjp-agent-skills
claude plugin install azure-managed-identity-review@tfsugjp-agent-skills
claude plugin install native-container-cli@tfsugjp-agent-skills
claude plugin install dotnet-azure-lessons@tfsugjp-agent-skills
claude plugin install dotnet-mutation-testing@tfsugjp-agent-skills
claude plugin install visual-studio-extension@tfsugjp-agent-skills
claude plugin install wpf-xaml@tfsugjp-agent-skills
```

## Install from the GitHub Copilot marketplace

The Copilot CLI reads the shared Claude marketplace catalog in this repository:

```text
copilot plugin marketplace add tfsugjp/skills
copilot plugin install azure-devops-toolkit@tfsugjp-agent-skills
copilot plugin install nuget-validate@tfsugjp-agent-skills
copilot plugin install dependabot-safe-merge@tfsugjp-agent-skills
copilot plugin install github-plan-wiki@tfsugjp-agent-skills
copilot plugin install relaypublisher-manifest@tfsugjp-agent-skills
copilot plugin install repository-init@tfsugjp-agent-skills
copilot plugin install windows-shell-safety@tfsugjp-agent-skills
copilot plugin install azure-managed-identity-review@tfsugjp-agent-skills
copilot plugin install native-container-cli@tfsugjp-agent-skills
copilot plugin install dotnet-azure-lessons@tfsugjp-agent-skills
copilot plugin install dotnet-mutation-testing@tfsugjp-agent-skills
copilot plugin install visual-studio-extension@tfsugjp-agent-skills
copilot plugin install wpf-xaml@tfsugjp-agent-skills
```

## Install from the Codex repository-local marketplace

Set `REPO_ROOT` to the checked-out repository directory. Codex uses the repository-local catalog under `.agents/plugins/`:

```text
codex plugin marketplace add "$REPO_ROOT"
codex plugin add azure-devops-toolkit@tfsugjp-agent-skills
codex plugin add nuget-validate@tfsugjp-agent-skills
codex plugin add dependabot-safe-merge@tfsugjp-agent-skills
codex plugin add github-plan-wiki@tfsugjp-agent-skills
codex plugin add relaypublisher-manifest@tfsugjp-agent-skills
codex plugin add repository-init@tfsugjp-agent-skills
codex plugin add windows-shell-safety@tfsugjp-agent-skills
codex plugin add azure-managed-identity-review@tfsugjp-agent-skills
codex plugin add native-container-cli@tfsugjp-agent-skills
codex plugin add dotnet-azure-lessons@tfsugjp-agent-skills
codex plugin add dotnet-mutation-testing@tfsugjp-agent-skills
codex plugin add visual-studio-extension@tfsugjp-agent-skills
codex plugin add wpf-xaml@tfsugjp-agent-skills
```

Use `repository-init` only with an explicit `$repository-init` request. It initializes missing governance files in a new or existing repository, records the resolved license and language profile in `.repository-init.json`, and leaves a completed repository unchanged on later invocations. It does not initialize Git, create remotes, create issues or work items, publish Wiki pages, commit, or push.

The Codex local marketplace is intended for development and team distribution. Public Codex listing submission is a separate release step after the plugins pass validation.

## Record implementation progress

When starting or resuming implementation and recording verified tasks, use [github-work-tracking](plugins/github-plan-wiki/skills/github-work-tracking/SKILL.md) for GitHub or [azure-devops-work-tracking](plugins/azure-devops-toolkit/skills/azure-devops-work-tracking/SKILL.md) for Azure Boards. Each skill covers commits, checkboxes and evidence comments. Load planning, Wiki and PR skills only for those operations.

## GitHub Pull Requests and Issue Templates

Use [github-pull-request](plugins/github-plan-wiki/skills/github-pull-request/SKILL.md) to create a GitHub PR or update its description. It follows the repository's PR template, uses stacked PRs for dependent changes, and requires each PR to have a verified linked Issue. Source code and its tests stay together, with ADRs and other documentation in separate review layers. Work checklists and manual and automated acceptance criteria live in the Issue. Each completed checklist item is committed and recorded in an Issue comment with its commit ID and verification evidence. A PR only closes an Issue whose full scope it completes, using a separate `Fixed #number` or `Close #number` line. Partial layers reference the Issue without closing it. Automatic closure occurs after a merge into the default branch; a PR targeting another branch reports that limitation.

The [github-plan-issues](plugins/github-plan-wiki/skills/github-plan-issues/SKILL.md) skill also follows repository Issue templates and required form fields. Both workflows preserve template requirements before submitting a UTF-8 body and verify the stored body after writing. Use `$github-pull-request` explicitly when needed; installing the plugin makes the skill available for automatic discovery, but the client controls invocation. The validator is a required skill step, not a GitHub server-side enforcement rule.

When creating or updating PRs, the GitHub and Azure Repos workflows assess related acceptance criteria against implementation and verification evidence, update supported checklist items only when verified, and verify the resulting tracking links. Unverified criteria stay open; updating a checklist does not itself close the tracked item. Unless the user explicitly requests it, these workflows do not create or update `task.md`. Issue and Work Item checklists, acceptance criteria, and comments are the progress record.

For lengthy GitHub Issue details or richer records, [github-issue-artifacts](plugins/github-plan-wiki/skills/github-issue-artifacts/SKILL.md) requires an Issue Artifact for supporting material while keeping the summary and acceptance criteria in the Issue. The approved Wiki plan remains part of the workflow. Artifact operations are in public preview; if an artifact cannot be created or verified, the workflow reports the outstanding work.

[github-issue-status](plugins/github-plan-wiki/skills/github-issue-status/SKILL.md) keeps GitHub issue planning statuses current through the GraphQL `setIssueStatus` API, because `gh` has no status flag. New issues go to `Todo` when they are assigned, have a milestone, or come from an approved plan; otherwise they stay in `Backlog`. Starting work sets `In progress` and promotes every parent issue. Starting a parent moves its `Backlog` sub-issues to `Todo`. Reopening a sub-issue returns a completed parent to `In progress`. When the last sub-issue completes, the skill proposes `Done` for the parent. Statuses that close an issue are applied only after confirmation, and statuses are resolved by category at runtime. Issue statuses are in public preview; where they are unavailable, the skill skips the step and says so.

## Windows Shell Safety

`windows-shell-safety` is for agents (and people) running Azure CLI and other native commands on Windows. `az` is the batch file `az.cmd`, so its arguments are parsed by PowerShell and then by `cmd.exe`: unquoted `|`, `&`, `<`, `>`, `^` are consumed, `%VAR%` is expanded, and double quotes inside inline JSON are stripped. Retrying with different escaping wastes time; the skill prescribes one safe path instead.

- Rules: use `pwsh` only, run scripts with `pwsh -File` instead of `-Command` strings, pass JSON through a UTF-8 file as `'@<file>'`, filter `az` output with `ConvertFrom-Json` (or load `--query` from `'@<file>'`), and set UTF-8 console encoding before parsing native output.
- Lint before running: `Test-NativeCommand.ps1` reports rules WSS001-WSS009 (for example `cmd.exe`, nested `-Command`, `cmd` metacharacters or inline JSON passed to `az`, unquoted `@file`) with the reason and the safe rewrite, and exits with 1 when it finds anything.
- Helper: dot-source `Invoke-NativeJson.ps1` for `Invoke-AzJson` / `Invoke-NativeJson` (UTF-8 body file, parsed JSON output, `-Raw` for text output, refusal of arguments `cmd.exe` would rewrite) and `-EchoArgs` / `Show-NativeArgs` to see the argv a `.cmd` target actually receives.

```powershell
$skill = 'plugins/windows-shell-safety/skills/windows-shell-safety'
pwsh -NoProfile -File "$skill/scripts/Test-NativeCommand.ps1" -Command 'az version --query "keys(@)|[0]" -o tsv'
. "$skill/scripts/Invoke-NativeJson.ps1"
(Invoke-AzJson -Arguments 'version').'azure-cli'
```

The skill is advisory: it ships no hook, so lint findings never block a tool call on their own.

## Native Container CLI

[native-container-cli](plugins/native-container-cli/skills/native-container-cli/SKILL.md) selects `wslc.exe` on Windows and Apple's `container` on macOS for local Linux-container operations. It adapts Docker examples using the installed CLI's supported commands and flags, preserving mounts, ports, platforms, lifecycle, and output parsing. Linux and remote execution targets retain their selected runtime.

When a faithful native equivalent is unavailable, the skill asks before invoking Docker, including Compose, diagnostic probes, and integrations that call Docker internally. Installing the plugin enables normal skill discovery; it does not install container software or enforce a shell hook. See the [Japanese guide](docs/skill-guides/native-container-cli_ja.md).

## Azure Managed Identity Review

`azure-managed-identity-review` is for changes that give a resource a managed identity. A user-assigned identity created for one resource (for example a storage account's customer-managed key) is often reused by others (a Function App, a GitHub Actions workflow through a federated credential). Grants made for the first purpose then miss the other consumers' audiences (Service Bus, SQL, Cosmos DB data plane, custom APIs), or leak to consumers that should not have them. Local E2E runs as the developer, so missing grants only appear after deployment.

- `msi_review.py static` reads Bicep (compiled with the Bicep CLI), ARM JSON, Terraform (`*.tf` or `terraform show -json`), app settings, and source code; `--resource <name>` reviews the identities that resource uses and every other consumer of them.
- `msi_review.py live` reads the subscription with read-only `az` calls (Resource Graph, role assignments, federated credentials, masked app settings); with `--static` it also reports drift from IaC.
- The report shows, per identity, its consumers and what each uses it for, its grants and which consumer needs each one, and its federated credentials, followed by findings MIR000-MIR008 with fixes. The skill never creates role assignments or credentials.

```bash
python3 plugins/azure-managed-identity-review/skills/azure-managed-identity-review/scripts/msi_review.py static plugins/azure-managed-identity-review/skills/azure-managed-identity-review/tests/fixtures/terraform-canonical --resource stshared001
```

```powershell
$skill = 'plugins/azure-managed-identity-review/skills/azure-managed-identity-review'
python3 "$skill/scripts/msi_review.py" static "$skill/tests/fixtures/terraform-canonical" --resource stshared001
```

On Windows, run the same script with `python`.

## .NET / Azure Lessons

`dotnet-azure-lessons` provides eleven focused skills drawn from recurring corrections in agent sessions. Each non-obvious rule has a check and a reason. Apply only the rules relevant to the request; the skills do not grant permission for unrelated changes, external writes, installations, or settings changes. Shared procedures have one owner, with references to specialized skills when needed.

| Skill | Loads when |
|---|---|
| [dotnet-architecture-design](plugins/dotnet-azure-lessons/skills/dotnet-architecture-design/SKILL.md) | Designing or revising .NET / Azure architecture, ADRs, or version support |
| [dotnet-coding](plugins/dotnet-azure-lessons/skills/dotnet-coding/SKILL.md) | Writing C# for async RPC, notifications, collections, parsing, or CLIs |
| [vs-extension-remote-ui](plugins/dotnet-azure-lessons/skills/vs-extension-remote-ui/SKILL.md) | Editing VisualStudio.Extensibility Remote UI view models or XAML |
| [powershell-scripting](plugins/dotnet-azure-lessons/skills/powershell-scripting/SKILL.md) | Writing PowerShell scripts that filter, write files, or locate tools |
| [dotnet-debugging](plugins/dotnet-azure-lessons/skills/dotnet-debugging/SKILL.md) | Investigating a failure, a CI break, or behavior that differs from tests |
| [dotnet-testing](plugins/dotnet-azure-lessons/skills/dotnet-testing/SKILL.md) | Writing tests or deciding whether a change is verified |
| [dotnet-documentation](plugins/dotnet-azure-lessons/skills/dotnet-documentation/SKILL.md) | Editing README, setup guides, XML docs, or Wiki content alongside code |
| [dotnet-ci-cd](plugins/dotnet-azure-lessons/skills/dotnet-ci-cd/SKILL.md) | Editing GitHub Actions or Azure Pipelines definitions and packaging |
| [pr-issue-workflow](plugins/dotnet-azure-lessons/skills/pr-issue-workflow/SKILL.md) | Handling review threads, commits, pushes, merges, and issue closure |
| [dotnet-macos-development](plugins/dotnet-azure-lessons/skills/dotnet-macos-development/SKILL.md) | Building, testing, packaging, or debugging .NET and Azure projects on macOS or Apple silicon |
| [agent-sandbox-troubleshooting](plugins/dotnet-azure-lessons/skills/agent-sandbox-troubleshooting/SKILL.md) | A command fails inside the agent session with a permission, sandbox, or credential error |

Use `dotnet-lessons-reviewer` for an independent read-only review when appropriate. Supply the in-scope diff and verification report; the agent has read/search tools but no shell or Git-state access. It selects applicable checks and separates actionable defects from missing verification evidence. Actual skill discovery in each client must be verified separately.

## .NET Mutation Testing

[dotnet-mutation-testing](plugins/dotnet-mutation-testing/skills/dotnet-mutation-testing/SKILL.md) runs Stryker.NET against existing MSTest unit tests to find assertions that miss behavior changes. A mutation run is much slower than `dotnet test`, so the skill runs it once, right before a pull request is opened, and only on code changed against the PR base branch. The regular unit test run stays unchanged; nothing is added to `dotnet test`, pre-commit hooks, or every-build CI.

- Setup (asked before changing the repository): pin `dotnet-stryker` as a local tool, copy the bundled `stryker-config.json` (thresholds, generated-code excludes), and ignore `StrykerOutput/`.
- Run: `mutation-run.cs run --repo <repo> --base <branch>` detects the VSTest or Microsoft.Testing.Platform runner, runs Stryker with `--since:origin/<branch>`, stops when diff mode falls back to testing every mutant or the time budget expires, and lists surviving mutants with file, line, mutator, and replacement.
- Optional CI: GitHub Actions (once when a non-draft PR is opened or marked ready, or manual) and Azure Pipelines (manual) templates.

```text
git -C <repo> fetch origin main
dotnet run <skill-dir>/scripts/mutation-run.cs -- run --repo <repo> --base main
```

All commands take absolute paths (`<repo>`, `<skill-dir>`); the skill never changes the current directory with `cd`, `env -C`, or similar wrappers.

## Visual Studio Extension and WPF XAML

`visual-studio-extension` collects rules for out-of-process extensions built with VisualStudio.Extensibility and Remote UI. Rules that Microsoft Learn does not document are tagged "observed in practice" so they can be rechecked against the SDK version a repository pins.

| Skill | Loads when |
|---|---|
| [vs-extensibility-project](plugins/visual-studio-extension/skills/vs-extensibility-project/SKILL.md) | Configuring the project, `Extension` class, commands, or settings, or fixing Extensibility SDK build errors |
| [vs-extension-deployment](plugins/visual-studio-extension/skills/vs-extension-deployment/SKILL.md) | F5 does not deploy, the Experimental Instance runs old code, or a change needs end-to-end validation |
| [vs-extension-lifecycle](plugins/visual-studio-extension/skills/vs-extension-lifecycle/SKILL.md) | Exceptions at shutdown, or code that starts and stops worker processes |
| [vs-extension-remote-ui-theming](plugins/visual-studio-extension/skills/vs-extension-remote-ui-theming/SKILL.md) | Remote UI colors, styles, hover and selection states, or High Contrast |
| [vs-extension-oauth](plugins/visual-studio-extension/skills/vs-extension-oauth/SKILL.md) | The extension signs users in or calls a protected API |

Theming follows the Visual Studio 2026 `ShellColors` tokens and keeps legacy `EnvironmentColors` only for older supported versions. Cleaning up a stale Experimental Instance identity requires approval for the exact targets, and a full reset requires separate approval. Use `vs-extension-reviewer` for a read-only review; it names any referenced skill from another plugin that is not installed.

[wpf-xaml](plugins/wpf-xaml/skills/wpf-xaml/SKILL.md) is a separate plugin so WPF-only projects can install it alone. It first confirms that the project is WPF (not .NET MAUI, WinUI 3, or UWP) and then applies MVVM, threading, virtualization, resource, theme color, and accessibility rules, each with its Remote UI exception. Remote UI binding and serialization rules stay in `vs-extension-remote-ui` (`dotnet-azure-lessons`).

## Project Documentation

The [project-documentation skill](.github/skills/project-documentation/SKILL.md) creates English project records organized under `docs/adr/`, `docs/architecture/`, `docs/infra/`, `docs/test/e2e/`, and `docs/setup/`. It requires explicit approval before changing existing records, retains reasons and history for in-place decision updates, and records architecture rationale URLs and actual E2E evidence.

### Installation and Use

This repository already places the English skill in the project discovery directory. To use it in another repository, copy the entire `.github/skills/project-documentation/` folder, including its MIT license and templates, into that repository's `.github/skills/` directory. Use a compatible agent client and request project documentation; the client determines discovery and activation.

Example requests:

- “Document the current architecture and its decision rationale under docs/.”
- “Draft an update to ADR 0001, show the exact diff and reason, and wait for my approval.”
- “Document the checkout E2E scenario, distinguishing the test plan from actual run evidence.”

### Resources

- [English skill](.github/skills/project-documentation/SKILL.md)
- [ADR template](.github/skills/project-documentation/templates/adr/decision.md)
- [Architecture template](.github/skills/project-documentation/templates/architecture/design.md)
- [Infrastructure template](.github/skills/project-documentation/templates/infra/runbook.md)
- [Test strategy template](.github/skills/project-documentation/templates/test/strategy.md)
- [E2E template](.github/skills/project-documentation/templates/test/e2e/scenario.md)
- [Setup template](.github/skills/project-documentation/templates/setup/guide.md)

The [Japanese reference translation](docs/skill-guides/project-documentation_ja.md) is for human readers only. It has no skill frontmatter, is not registered, and must not be copied into any skill discovery directory or used as authoritative agent input. English instructions are authoritative. Templates are scaffolds, not evidence that project decisions or tests already exist.

## Development validation

Run the repository validator from the repository root:

```text
python scripts/validate_marketplaces.py
python -m unittest discover -s plugins/github-plan-wiki/skills/github-wiki-plan/tests -p 'test_*.py'
```

The validators check JSON syntax, matching plugin names and versions, skill frontmatter, source paths, relative links, plugin-root boundaries, and flattened GitHub Wiki template routes. The same checks run in GitHub Actions for pushes to `main` and pull requests. The `tests` job also runs every plugin's `tests/test_*.py` (the `windows-shell-safety` tests need `pwsh`), and the `windows-shell-safety` job on `windows-latest` reproduces the `cmd.exe` argument loss and verifies the safe patterns.

When editing a plugin during local Codex development, refresh the local installation after changing the manifest and start a new conversation to pick up the updated skills.

## License

MIT. See [LICENSE](LICENSE) and the copy included in each plugin bundle.

The project-documentation skill includes its own [MIT license copy](.github/skills/project-documentation/LICENSE.txt). See [SECURITY.md](SECURITY.md) for vulnerability reporting guidance.

[Japanese overview](README_ja.md)
