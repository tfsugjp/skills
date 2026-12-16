# TFSUG.JP Agent Skills

Azure DevOps、GitHub、.NET のパッケージメンテナンス、Relaypublisher、Windows での安全なコマンド実行、Azure マネージド ID レビュー、Windows と macOS のネイティブコンテナー操作、.NET・Azure・PowerShell 開発の再発防止ルール、Visual Studio 拡張機能開発、WPF XAML のワークフロー向け plugin（skills + agents）です。Claude Code、GitHub Copilot、Codex で同じ plugin 内容を検証・利用できる構成にしています。

## Plugin

| Plugin | 含まれるスキルとエージェント |
|---|---|
| `azure-devops-toolkit` | スキル: Azure DevOps Foundation、Boards、Work Tracking、Repos、Pipelines、Artifacts、Test Plans、Wikis、Advanced Security、CLI、security triage。Boards は Windows でネイティブ PowerShell を使い、本文を Markdown で書き込み、Bug の Repro Steps に根本原因と修正方針を記録し、Work Item から Wiki ページへ逆リンクします。また、Feature 相当の Work Item と承認済みのバグ修正方針は Wiki への登録を必須とします。Wikis は計画とバグ修正方針を、リポジトリをルートとする階層（`/<repo>` の全体設計、`/<repo>/plan` と `/<repo>/bug` の一覧）に、同梱のページテンプレートと検証スクリプトを使って登録します。PR はブランチの target で階層を構成し、各 PR を Work Item に関連付けます。ソース・テストと ADR・その他のドキュメントを別の層に分けます。Work Item では作業チェック項目と手動・自動の受け入れ条件を分け、完了項目ごとにコミットとテストの証拠を記録します。エージェント: Azure DevOps Agent、Azure DevOps Work Item Agent |
| `nuget-validate` | NuGet の脆弱性、非推奨、掲載状態、公開からの経過日数、プロジェクト監査 |
| `dependabot-safe-merge` | Dependabot pull request の安全な更新、公開経過時間ポリシー、マージゲート、メジャーアップグレード計画 |
| `github-plan-wiki` | スキル: GitHub Work Tracking、GitHub Plan Issues（テンプレートに従った Issue 階層）、GitHub Issue Artifacts（長文やリッチな Issue 記録）、GitHub Wiki Plan（日英 Wiki 計画）、GitHub Pull Request（stacked PR、Issue 関連付け、項目ごとの進捗証跡、受け入れ条件） |
| `relaypublisher-manifest` | Relaypublisher manifest (v1.1.0) の作成・更新・静的検証。Windows Win32 の script/file-system detection と、複数 bundle を含む macOS PKG/LOB の detection に対応 |
| `repository-init` | ライセンス、セキュリティ、言語方針、`AGENTS.md` をリポジトリ作成時に一度だけ初期化 |
| `azure-managed-identity-review` | Azure のマネージド ID を読み取り専用でレビューします。同じ ID を共有するリソース・アプリ設定・コード・フェデレーション資格情報（FIC）をすべて洗い出し、各利用者の audience に対する権限漏れ、他の利用者への権限の漏洩、ID 選択の誤り、IaC とのドリフトを報告します（`msi_review.py`、規則 MIR000-MIR008） |
| `windows-shell-safety` | Windows で Azure CLI・JSON・パイプを安全に実行するための規則、`cmd.exe` による引数欠落を実行前に検出する lint（`Test-NativeCommand.ps1`）、JSON を UTF-8 の `@<file>` で渡す PowerShell 7 ヘルパー |
| `native-container-cli` | WindowsではWSL Containers、macOSではApple containerを優先。対応するDockerコマンドを変換し、ComposeやDocker API連携などでDockerへの切り替えが必要な場合は実行前に確認 |
| `dotnet-azure-lessons` | スキル: .NET Architecture Design、.NET Coding、VS Extension Remote UI、PowerShell Scripting、.NET Debugging、.NET Testing、.NET Documentation、.NET CI/CD、PR and Issue Workflow、.NET Development on macOS、Agent Sandbox Troubleshooting。いずれも過去の訂正から得たルール、確認方法、理由を持ちます。エージェント: .NET Lessons Reviewer（これらの確認方法で差分を読み取り専用でレビュー） |
| `dotnet-mutation-testing` | MSTest の単体テストに対する Stryker.NET のミューテーションテスト。PR を作成する前に 1 回だけ、ベースブランチからの変更コードに限って実行し、差分モードが全件実行に切り替わったときは停止して、生存ミュータントを要約（`mutation-run.cs`）。任意の GitHub Actions と Azure Pipelines のテンプレート付き |
| `visual-studio-extension` | スキル: VisualStudio.Extensibility Project、Deployment、Lifecycle、Remote UI Theming、OAuth。out-of-process の Visual Studio 拡張機能向け。エージェント: VS Extension Reviewer（これらの確認方法で差分を読み取り専用でレビュー） |
| `wpf-xaml` | MVVM、バインド、スレッド、仮想化、リソース、テーマカラー、アクセシビリティについての WPF と Visual Studio Remote UI XAML の規則。Remote UI での例外を明記 |

すべて MIT License で配布します。認証情報は含めず、MCP server も自動構成しません。Azure DevOps の認証と権限は利用者が設定してください。

## 担当者と日程の提案

GitHub Plan Issues と Azure Boards は、新規作成時に書き込みに使用する本人を
確認して担当者に設定します。GitHub ではテンプレートの担当者も保持し、明示指定を
優先します。Azure では実際の Azure DevOps セッションの Entra UPN を確認します。
割り当てを確認できない場合は、作成前に確認します。

選択した型で Start date と Target date を書き込める場合、時間、人日、日付を
提案します。既定は平日8時間で、依存関係と既知の休暇を考慮します。承認された
日付だけを設定し、Effort と Story Points は自動設定しません。

GitHub はリポジトリ所有者の種別と型の pinned fields を確認します。組織設定と
個人設定では API の取得先が異なります。他ユーザーの個人リポジトリでは、
リポジトリ単位のメタデータを利用できます。API で確認できない場合は、Issue 画面で
「Add a field」から追加できる項目も確認します。入力と再取得の確認方法は
[GitHub の作成プランナー](plugins/github-plan-wiki/skills/github-plan-issues/scripts/plan_creation.md)
と [Azure Boards のプランナー](plugins/azure-devops-toolkit/skills/azure-devops-boards/scripts/plan_creation.md)
を参照してください。

## Claude Code からインストール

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

## GitHub Copilot からインストール

Copilot CLI はこのリポジトリの Claude 共通 marketplace catalog を読み取ります。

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

## Codex の repository-local marketplace からインストール

チェックアウトしたリポジトリの絶対パスを `REPO_ROOT` に設定します。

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

Codex の local marketplace は開発・チーム配布用です。公開 listing への申請は、検証完了後の別リリース作業とします。

`repository-init` は `$repository-init` を明示的に呼び出したときだけ使用します。新規または既存リポジトリの不足するガバナンスファイルを整備し、確定したライセンスと言語プロファイルを `.repository-init.json` に保存します。完了後に再度呼び出してもファイルを変更しません。Git の初期化、リモート作成、Issue／Work Item 作成、Wiki 公開、コミット、プッシュは行いません。

## 作業項目の進捗記録

実装の開始・再開時と検証結果の記録時には、GitHub なら [github-work-tracking](plugins/github-plan-wiki/skills/github-work-tracking/SKILL.md)、Azure Boards なら [azure-devops-work-tracking](plugins/azure-devops-toolkit/skills/azure-devops-work-tracking/SKILL.md) を読みます。作業項目ごとのコミット、チェック、証跡の記録はこのスキルで完結します。計画、Wiki、PR の各スキルは該当する操作時に読みます。

## GitHub PR と Issue テンプレート

[github-pull-request](plugins/github-plan-wiki/skills/github-pull-request/SKILL.md) は GitHub PR の作成と本文更新に使います。リポジトリの PR テンプレートに従い、依存する変更には stacked PR を使い、各 PR に Issue の関連付けを確認します。ソースコードと対応するテストを同じ PR に含め、ADR やその他のドキュメントは別のレビュー層に分けます。作業チェックリストと手動・自動の受け入れ条件は Issue に記録します。完了したチェック項目ごとにコミットし、コミット ID と検証証拠を Issue コメントに記録します。全範囲を完了する PR のみ、Bug には `Fixed #番号`、その他には `Close #番号` を独立した行で指定して Issue を閉じます。部分的な PR は Issue を参照しますが閉じません。自動閉鎖はデフォルトブランチへのマージ後に働き、それ以外のブランチを対象とする PR では制約を報告します。

[github-plan-issues](plugins/github-plan-wiki/skills/github-plan-issues/SKILL.md) もリポジトリの Issue テンプレートとフォームの必須項目に従います。両ワークフローはテンプレートの要件を保った UTF-8 本文を送信し、書き込み後に保存された本文を確認します。必要に応じて `$github-pull-request` を明示的に指定してください。プラグインをインストールすると自動検出の対象になりますが、呼び出しはクライアントが制御します。検証スクリプトはスキル手順として必須であり、GitHub サーバー側の強制ルールではありません。

GitHub と Azure Repos の PR 作成・更新時には、関連する受け入れ基準を実装と検証の証拠に照合し、確認できたチェック項目だけを更新して追跡リンクを確認します。未確認の基準は未完了のままとし、チェックの更新だけで追跡項目自体をクローズすることはありません。ユーザーが明示的に依頼しない限り `task.md` は作成・更新せず、Issue と Work Item のチェックリスト、受け入れ条件、コメントを進捗記録に使います。

GitHub Issue の詳細が長い場合や、よりリッチな記録が必要な場合、[github-issue-artifacts](plugins/github-plan-wiki/skills/github-issue-artifacts/SKILL.md) は補足資料を Issue Artifact に記録し、要約と受け入れ基準を Issue 本文に残します。承認済みの Wiki 計画も従来どおり登録します。Artifact 機能はパブリックプレビュー中のため、作成や検証ができない場合は未完了の作業として報告します。

[github-issue-status](plugins/github-plan-wiki/skills/github-issue-status/SKILL.md) は、GitHub Issue の計画ステータスを GraphQL の `setIssueStatus` API で最新に保ちます。`gh` にはステータスのフラグがないためです。新しい Issue は、担当者またはマイルストーンがある場合や承認済み plan から作る場合は `Todo`、それ以外は `Backlog` のままにします。着手すると `In progress` にして、すべての親 Issue を昇格します。親に着手すると、`Backlog` のサブ Issue を `Todo` にします。サブ Issue を再オープンすると、完了済みの親を `In progress` に戻します。最後のサブ Issue が完了すると、親を `Done` にすることを提案します。Issue をクローズするステータスは確認を得てから設定し、ステータスは実行時にカテゴリで解決します。Issue ステータスはパブリックプレビュー中のため、利用できない場合はその手順を省略したことを報告します。

## Windows Shell Safety

`windows-shell-safety` は、Windows で Azure CLI などのネイティブコマンドを実行するエージェント（と人）のためのプラグインです。`az` の実体はバッチファイル `az.cmd` のため、引数は PowerShell の後に `cmd.exe` でも解釈されます。その結果、引用符外の `|`、`&`、`<`、`>`、`^` が消費され、`%VAR%` が展開され、インライン JSON の二重引用符が失われます。エスケープを変えて再試行するのではなく、スキルが定める一つの安全な手順に従います。

- 規則: `pwsh` だけを使う、スクリプトは `-Command` 文字列ではなく `pwsh -File` で実行する、JSON は UTF-8 ファイルを `'@<file>'` で渡す、`az` の出力は `ConvertFrom-Json` で絞り込む（または `--query` を `'@<file>'` から読み込む）、ネイティブ出力を解析する前にコンソールを UTF-8 にする。
- 実行前の lint: `Test-NativeCommand.ps1` は規則 WSS001-WSS009（`cmd.exe`、入れ子の `-Command`、`az` に渡す `cmd` メタ文字やインライン JSON、引用符なしの `@file` など）を理由と安全な書き換えつきで報告し、指摘があれば終了コード 1 を返します。
- ヘルパー: `Invoke-NativeJson.ps1` をドットソースすると、`Invoke-AzJson` / `Invoke-NativeJson`（UTF-8 の本文ファイル、JSON 出力の解析、テキスト出力用の `-Raw`、`cmd.exe` に書き換えられる引数の拒否）と、`.cmd` 対象が実際に受け取る argv を表示する `-EchoArgs` / `Show-NativeArgs` を使えます。

```powershell
$skill = 'plugins/windows-shell-safety/skills/windows-shell-safety'
pwsh -NoProfile -File "$skill/scripts/Test-NativeCommand.ps1" -Command 'az version --query "keys(@)|[0]" -o tsv'
. "$skill/scripts/Invoke-NativeJson.ps1"
(Invoke-AzJson -Arguments 'version').'azure-cli'
```

このスキルは助言用です。フックを同梱しないため、lint の指摘だけでツール呼び出しが止まることはありません。

## Native Container CLI

[native-container-cli](plugins/native-container-cli/skills/native-container-cli/SKILL.md) は、ローカルのLinuxコンテナー操作でWindowsの`wslc.exe`、macOSのApple `container`を選択します。利用中のCLIが対応するコマンドとオプションを確認し、マウント・ポート・プラットフォーム・終了処理・出力解析の意味を保ってDockerの例を変換します。Linuxやリモートの実行先については、選択済みのランタイムを維持します。

忠実な変換ができない場合は、Compose、診断用の確認コマンド、内部でDockerを起動する連携ツールも含め、Dockerを実行する前に確認します。プラグインのインストールで通常のスキル検出が有効になりますが、コンテナーソフトウェアの導入やシェルフックによる強制は行いません。詳細は[日本語ガイド](docs/skill-guides/native-container-cli_ja.md)を参照してください。

## Azure Managed Identity Review

`azure-managed-identity-review` は、リソースにマネージド ID を設定する変更のためのプラグインです。あるリソース用に作ったユーザー割り当て ID（たとえばストレージのカスタマーマネージドキー用）は、ほかのリソース（Function App や、フェデレーション資格情報経由の GitHub Actions など）でも使い回されがちです。最初の用途で付けた権限は、ほかの利用者が使う audience（Service Bus、SQL、Cosmos DB データプレーン、独自 API）をカバーせず、逆に不要な利用者にまで権限が漏れます。ローカル E2E は開発者本人の権限で動くため、権限漏れはデプロイ後まで分かりません。

- `msi_review.py static` は Bicep（Bicep CLI でコンパイル）、ARM JSON、Terraform（`*.tf` または `terraform show -json`）、アプリ設定、ソースコードを読み取ります。`--resource <name>` を指定すると、そのリソースが使う ID と、その ID を使うほかのすべての利用者をレビューします。
- `msi_review.py live` は読み取り専用の `az` 呼び出し（Resource Graph、ロール割り当て、フェデレーション資格情報、マスクしたアプリ設定）でサブスクリプションを読み取ります。`--static` を付けると IaC とのドリフトも報告します。
- レポートには ID ごとに、利用者とその用途、権限とそれを必要とする利用者、フェデレーション資格情報を示し、続けて修正方法つきの指摘 MIR000-MIR008 を出力します。ロール割り当てや資格情報を作成することはありません。

```bash
python3 plugins/azure-managed-identity-review/skills/azure-managed-identity-review/scripts/msi_review.py static plugins/azure-managed-identity-review/skills/azure-managed-identity-review/tests/fixtures/terraform-canonical --resource stshared001
```

```powershell
$skill = 'plugins/azure-managed-identity-review/skills/azure-managed-identity-review'
python3 "$skill/scripts/msi_review.py" static "$skill/tests/fixtures/terraform-canonical" --resource stshared001
```

Windows では同じスクリプトを `python` で実行します。

## .NET / Azure Lessons

`dotnet-azure-lessons` は、エージェントセッションで繰り返された訂正から、適用場面を絞った11個のスキルを提供します。自明でないルールには確認方法と理由を付けています。依頼に関係するルールだけを適用し、無関係な変更、外部更新、インストール、設定変更の許可として扱いません。共通手順の所有先は一つにし、必要に応じて専門スキルを参照します。

| スキル | 読み込まれる場面 |
|---|---|
| [dotnet-architecture-design](plugins/dotnet-azure-lessons/skills/dotnet-architecture-design/SKILL.md) | .NET / Azure のアーキテクチャ、ADR、対応バージョンを設計・改定するとき |
| [dotnet-coding](plugins/dotnet-azure-lessons/skills/dotnet-coding/SKILL.md) | 非同期 RPC、通知、コレクション、解析、CLI の C# を書くとき |
| [vs-extension-remote-ui](plugins/dotnet-azure-lessons/skills/vs-extension-remote-ui/SKILL.md) | VisualStudio.Extensibility の Remote UI の ViewModel や XAML を編集するとき |
| [powershell-scripting](plugins/dotnet-azure-lessons/skills/powershell-scripting/SKILL.md) | フィルター、ファイル出力、ツール検出を行う PowerShell スクリプトを書くとき |
| [dotnet-debugging](plugins/dotnet-azure-lessons/skills/dotnet-debugging/SKILL.md) | 障害、CI の失敗、テストと異なる挙動を調査するとき |
| [dotnet-testing](plugins/dotnet-azure-lessons/skills/dotnet-testing/SKILL.md) | テストを書くとき、または変更が検証済みかを判断するとき |
| [dotnet-documentation](plugins/dotnet-azure-lessons/skills/dotnet-documentation/SKILL.md) | コードに合わせて README、セットアップ手順、XML ドキュメント、Wiki を編集するとき |
| [dotnet-ci-cd](plugins/dotnet-azure-lessons/skills/dotnet-ci-cd/SKILL.md) | GitHub Actions や Azure Pipelines の定義とパッケージングを編集するとき |
| [pr-issue-workflow](plugins/dotnet-azure-lessons/skills/pr-issue-workflow/SKILL.md) | レビュースレッド、コミット、push、マージ、Issue のクローズを扱うとき |
| [dotnet-macos-development](plugins/dotnet-azure-lessons/skills/dotnet-macos-development/SKILL.md) | macOS や Apple silicon で .NET / Azure プロジェクトをビルド、テスト、パッケージング、デバッグするとき |
| [agent-sandbox-troubleshooting](plugins/dotnet-azure-lessons/skills/agent-sandbox-troubleshooting/SKILL.md) | エージェントセッション内のコマンドが、権限、sandbox、資格情報のエラーで失敗したとき |

独立した読み取り専用レビューが適切な場合は `dotnet-lessons-reviewer` を使います。対象の差分と検証報告を渡してください。エージェントは読み取りと検索のみ可能で、shell と Git の状態にはアクセスしません。該当する確認方法を選び、修正可能な欠陥と検証証拠の不足を分けて報告します。各クライアントでの実際のスキル選択は別途確認が必要です。

## .NET Mutation Testing

[dotnet-mutation-testing](plugins/dotnet-mutation-testing/skills/dotnet-mutation-testing/SKILL.md) は、既存の MSTest 単体テストに対して Stryker.NET を実行し、振る舞いの変化を見逃すアサーションを見つけます。ミューテーションテストは `dotnet test` よりはるかに遅いため、プルリクエストを作成する直前に 1 回だけ、PR のベースブランチからの変更コードに限って実行します。通常の単体テストの実行は変えず、`dotnet test`、pre-commit フック、毎回のビルドを行う CI には組み込みません。

- セットアップ（リポジトリを変更する前に確認します）: `dotnet-stryker` をローカルツールとして固定し、同梱の `stryker-config.json`（しきい値と生成コードの除外）をコピーして、`StrykerOutput/` を無視対象にします。
- 実行: `mutation-run.cs run --repo <repo> --base <branch>` は VSTest か Microsoft.Testing.Platform かを判定し、`--since:origin/<branch>` を付けて Stryker を実行します。差分モードが全件実行に切り替わったときや実行時間の上限を超えたときは停止し、生存ミュータントをファイル・行・変異の種類・置換内容とともに一覧にします。
- 任意の CI: GitHub Actions（ドラフトでない PR の作成時または ready for review への変更時に 1 回、または手動実行）と Azure Pipelines（手動実行）のテンプレート。

```text
git -C <repo> fetch origin main
dotnet run <skill-dir>/scripts/mutation-run.cs -- run --repo <repo> --base main
```

コマンドはすべて絶対パス（`<repo>`、`<skill-dir>`）で指定します。このスキルは `cd` や `env -C` などでカレントディレクトリを変えません。

## Visual Studio 拡張機能と WPF XAML

`visual-studio-extension` は、VisualStudio.Extensibility と Remote UI で作る out-of-process の拡張機能の規則をまとめたものです。Microsoft Learn に記載のない規則には「observed in practice」と付けており、リポジトリが固定している SDK バージョンで改めて確認できます。

| スキル | 読み込まれる場面 |
|---|---|
| [vs-extensibility-project](plugins/visual-studio-extension/skills/vs-extensibility-project/SKILL.md) | プロジェクト、`Extension` クラス、コマンド、設定を構成するとき、または Extensibility SDK のビルドエラーを直すとき |
| [vs-extension-deployment](plugins/visual-studio-extension/skills/vs-extension-deployment/SKILL.md) | F5 でデプロイされない、Experimental Instance で古いコードが動く、または変更を End-to-End で検証するとき |
| [vs-extension-lifecycle](plugins/visual-studio-extension/skills/vs-extension-lifecycle/SKILL.md) | 終了時に例外が出るとき、またはワーカープロセスを起動・停止するコードを書くとき |
| [vs-extension-remote-ui-theming](plugins/visual-studio-extension/skills/vs-extension-remote-ui-theming/SKILL.md) | Remote UI の色、スタイル、ホバーや選択の状態、ハイコントラストを扱うとき |
| [vs-extension-oauth](plugins/visual-studio-extension/skills/vs-extension-oauth/SKILL.md) | 拡張機能がユーザーをサインインさせる、または保護された API を呼ぶとき |

テーマ対応は Visual Studio 2026 の `ShellColors` トークンに従い、旧来の `EnvironmentColors` はサポート対象に古いバージョンが含まれる場合だけ残します。Experimental Instance に残った古い ID の掃除には対象を特定したうえでの承認が必要で、全体のリセットにはさらに別の承認が必要です。読み取り専用のレビューには `vs-extension-reviewer` を使います。他のプラグインのスキルが導入されていなければ、そのことを報告します。

[wpf-xaml](plugins/wpf-xaml/skills/wpf-xaml/SKILL.md) は、WPF だけのプロジェクトでも単体で導入できるよう別プラグインにしています。まずプロジェクトが WPF であること（.NET MAUI、WinUI 3、UWP ではないこと）を確認し、MVVM、スレッド、仮想化、リソース、テーマカラー、アクセシビリティの規則を、それぞれの Remote UI での例外とあわせて適用します。Remote UI のバインドとシリアライズの規則は `vs-extension-remote-ui`（`dotnet-azure-lessons`）に残しています。

## プロジェクト文書管理

[project-documentation](.github/skills/project-documentation/SKILL.md) は英語の文書を `docs/adr/`、`docs/architecture/`、`docs/infra/`、`docs/test/e2e/`、`docs/setup/` に整理します。既存記録の変更には明示承認が必要です。判断は同じ項目を更新し、旧判断の要約・更新理由・承認情報を履歴に残します。選定根拠URLと実際のE2E実行証跡も記録します。

### 導入・利用

このリポジトリには英語スキルが検出ディレクトリに配置されています。別リポジトリで利用する場合は `.github/skills/project-documentation/` 全体を、ライセンス・テンプレートも含めて対象の `.github/skills/` にコピーしてください。対応クライアントで文書作成を依頼します。検出・起動の動作はクライアントに依存します。

依頼例:

- 「現在の構成と判断根拠を docs 配下に文書化してください」
- 「ADR 0001 の更新案・差分・理由を提示し、承認まで待ってください」
- 「購入フローのE2Eシナリオを、計画と実際の実行証跡を区別して記録してください」

### リソース

- [英語スキル](.github/skills/project-documentation/SKILL.md)
- [ADR](.github/skills/project-documentation/templates/adr/decision.md)
- [アーキテクチャ](.github/skills/project-documentation/templates/architecture/design.md)
- [インフラ](.github/skills/project-documentation/templates/infra/runbook.md)
- [テスト戦略](.github/skills/project-documentation/templates/test/strategy.md)
- [E2E](.github/skills/project-documentation/templates/test/e2e/scenario.md)
- [セットアップ](.github/skills/project-documentation/templates/setup/guide.md)
- [人間向け日本語参考訳](docs/skill-guides/project-documentation_ja.md)

日本語参考訳はスキルとして登録しません。検出ディレクトリへのコピー、スキル用フロントマターの付与、エージェントの正本入力としての利用は禁止です。テンプレートはひな型であり、判断やテスト実行済みの証拠ではありません。

## 開発時の検証

リポジトリのルートで次を実行します。

```text
python scripts/validate_marketplaces.py
python -m unittest discover -s plugins/github-plan-wiki/skills/github-wiki-plan/tests -p 'test_*.py'
```

JSON、plugin 名とバージョン、skill frontmatter、source path、相対リンク、plugin root 外参照、GitHub Wiki template の平坦化された公開 route を検証します。GitHub Actions でも `main` への push と pull request に対して同じ検証を実行します。`tests` ジョブは各 plugin の `tests/test_*.py` も実行し（`windows-shell-safety` のテストには `pwsh` が必要）、`windows-latest` の `windows-shell-safety` ジョブは `cmd.exe` による引数の欠落を再現して安全なパターンを検証します。

## ライセンス

MIT License です。ルートの [LICENSE](LICENSE) と各 plugin bundle 内の LICENSE を参照してください。

project-documentation スキルには [MIT ライセンスのコピー](.github/skills/project-documentation/LICENSE.txt) を同梱しています。脆弱性の報告方法は [SECURITY.md](SECURITY.md) を参照してください。

[English overview](README.md)
