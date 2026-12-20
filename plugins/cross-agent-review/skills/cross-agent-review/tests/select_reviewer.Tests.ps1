#Requires -Version 7.0

BeforeAll {
    $script:SelectorPath = Join-Path $PSScriptRoot '../scripts/select_reviewer.ps1'
    $script:PwshPath = Join-Path $PSHOME $(if ($IsWindows) { 'pwsh.exe' } else { 'pwsh' })

    function Invoke-ReviewerSelector {
        param([hashtable]$Markers)

        # Set the child's environment so the test process retains its own markers.
        $startInfo = [System.Diagnostics.ProcessStartInfo]::new($script:PwshPath)
        $startInfo.UseShellExecute = $false
        $startInfo.RedirectStandardOutput = $true
        $startInfo.RedirectStandardError = $true
        foreach ($argument in @('-NoProfile', '-NonInteractive', '-File', $script:SelectorPath)) {
            $startInfo.ArgumentList.Add($argument)
        }
        foreach ($name in @('CLAUDECODE', 'CODEX_THREAD_ID', 'CROSS_AGENT_REVIEW_MODE', 'DOTFILES_CODEX_FROM_CLAUDE')) {
            [void]$startInfo.Environment.Remove($name)
        }
        foreach ($name in $Markers.Keys) {
            $startInfo.Environment[$name] = $Markers[$name]
        }

        $process = [System.Diagnostics.Process]::new()
        $process.StartInfo = $startInfo
        try {
            [void]$process.Start()
            $stdout = $process.StandardOutput.ReadToEndAsync()
            $stderr = $process.StandardError.ReadToEndAsync()
            if (-not $process.WaitForExit(15000)) {
                $process.Kill($true)
                throw 'Reviewer selector timed out.'
            }
            [pscustomobject]@{
                ExitCode = $process.ExitCode
                Stdout = $stdout.GetAwaiter().GetResult().Trim()
                Stderr = $stderr.GetAwaiter().GetResult().Trim()
            }
        } finally {
            $process.Dispose()
        }
    }
}

Describe 'Reviewer selector' {
    It 'selects <Reviewer> for <Name>' -ForEach @(
        @{ Name = 'Claude'; Markers = @{ CLAUDECODE = '1' }; Reviewer = 'codex' }
        @{ Name = 'Codex'; Markers = @{ CODEX_THREAD_ID = 'test-thread' }; Reviewer = 'claude' }
        @{ Name = 'Claude with whitespace'; Markers = @{ CLAUDECODE = ' 1 ' }; Reviewer = 'codex' }
    ) {
        $result = Invoke-ReviewerSelector -Markers $Markers
        $result.ExitCode | Should -Be 0
        $result.Stdout | Should -BeExactly $Reviewer
        $result.Stderr | Should -BeNullOrEmpty
    }

    It 'rejects <Name>' -ForEach @(
        @{ Name = 'missing markers'; Markers = @{}; ErrorText = 'No Claude or Codex' }
        @{ Name = 'empty Codex marker'; Markers = @{ CODEX_THREAD_ID = '  ' }; ErrorText = 'No Claude or Codex' }
        @{ Name = 'ambiguous markers'; Markers = @{ CLAUDECODE = '1'; CODEX_THREAD_ID = 'thread' }; ErrorText = 'Both Claude and Codex' }
        @{ Name = 'invalid Claude marker'; Markers = @{ CLAUDECODE = 'unexpected' }; ErrorText = 'Unrecognized CLAUDECODE' }
        @{ Name = 'generic review marker'; Markers = @{ CODEX_THREAD_ID = 'thread'; CROSS_AGENT_REVIEW_MODE = '1' }; ErrorText = 'Nested reviews' }
        @{ Name = 'legacy review marker'; Markers = @{ CODEX_THREAD_ID = 'thread'; DOTFILES_CODEX_FROM_CLAUDE = '1' }; ErrorText = 'Nested reviews' }
    ) {
        $result = Invoke-ReviewerSelector -Markers $Markers
        $result.ExitCode | Should -Be 2
        $result.Stdout | Should -BeNullOrEmpty
        $result.Stderr | Should -Match $ErrorText
    }
}
