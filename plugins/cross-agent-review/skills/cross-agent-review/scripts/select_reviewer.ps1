#Requires -Version 7.0

function Select-Reviewer {
    if (([string]$env:CROSS_AGENT_REVIEW_MODE).Trim() -ceq '1') {
        throw 'Nested reviews are disabled in a review session.'
    }
    if (([string]$env:DOTFILES_CODEX_FROM_CLAUDE).Trim() -ceq '1') {
        throw 'Nested reviews are disabled for Codex started by Claude.'
    }

    $claudeMarker = ([string]$env:CLAUDECODE).Trim()
    $codexThread = ([string]$env:CODEX_THREAD_ID).Trim()
    if ($claudeMarker -and $claudeMarker -cne '1') {
        throw 'Unrecognized CLAUDECODE value; cannot identify the active agent.'
    }
    if ($claudeMarker -and $codexThread) {
        throw 'Both Claude and Codex session markers are set; cannot identify the active agent.'
    }
    if ($claudeMarker) {
        return 'codex'
    }
    if ($codexThread) {
        return 'claude'
    }
    throw 'No Claude or Codex session marker is available; cannot select a reviewer.'
}

try {
    [Console]::Out.WriteLine((Select-Reviewer))
    exit 0
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 2
}
