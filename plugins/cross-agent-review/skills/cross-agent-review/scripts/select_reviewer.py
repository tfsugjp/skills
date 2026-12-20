"""Select the other agent for a pre-PR review using the current session markers."""

import os
import sys
from collections.abc import Mapping


def select_reviewer(environment: Mapping[str, str]) -> str:
    """Return the reviewer name, or raise ValueError when identity is uncertain."""
    if environment.get("CROSS_AGENT_REVIEW_MODE", "").strip() == "1":
        raise ValueError("Nested reviews are disabled in a review session.")
    if environment.get("DOTFILES_CODEX_FROM_CLAUDE", "").strip() == "1":
        raise ValueError("Nested reviews are disabled for Codex started by Claude.")

    claude_marker = environment.get("CLAUDECODE", "").strip()
    codex_thread = environment.get("CODEX_THREAD_ID", "").strip()
    if claude_marker and claude_marker != "1":
        raise ValueError("Unrecognized CLAUDECODE value; cannot identify the active agent.")
    if claude_marker and codex_thread:
        raise ValueError("Both Claude and Codex session markers are set; cannot identify the active agent.")
    if claude_marker:
        return "codex"
    if codex_thread:
        return "claude"
    raise ValueError("No Claude or Codex session marker is available; cannot select a reviewer.")


def main() -> int:
    try:
        reviewer = select_reviewer(os.environ)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    print(reviewer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
