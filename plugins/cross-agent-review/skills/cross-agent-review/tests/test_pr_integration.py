"""Check the review gate in both PR workflows without creating a PR."""

from pathlib import Path
import unittest

PLUGINS = Path(__file__).resolve().parents[4]


class PrIntegrationTests(unittest.TestCase):
    def assert_review_gate(self, workflow: str, creation: str):
        creation_index = workflow.index(creation)
        gate = next(
            line for line in workflow[:creation_index].splitlines()
            if "cross-agent-review" in line
        )
        self.assertIn("before", gate.lower())
        self.assertIn("read-only", gate.lower())
        self.assertIn("unavailable", gate.lower())
        self.assertIn("fails", gate.lower())
        self.assertIn("ask the user", gate.lower())

    def test_github_review_precedes_creation(self):
        workflow = (PLUGINS / "github-plan-wiki/skills/github-pull-request/SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assert_review_gate(workflow, "gh pr create --repo")
        review_section = workflow.split("## Review before any PR creation", 1)[1].split(
            "## Build and submit a stacked PR set", 1
        )[0]
        self.assertIn("cross-agent-review", review_section)
        self.assertIn("each new PR", review_section)

    def test_azure_review_precedes_creation(self):
        workflow = (PLUGINS / "azure-devops-toolkit/skills/azure-devops-repos/SKILL.md").read_text(
            encoding="utf-8"
        )
        workflow = workflow.split("### Create or update a PR with work item linkage", 1)[1]
        self.assert_review_gate(workflow, "`repo_pull_request_write` `create`")

    def test_azure_cli_review_precedes_creation(self):
        workflow = (PLUGINS / "azure-devops-toolkit/skills/azure-devops-cli/SKILL.md").read_text(
            encoding="utf-8"
        )
        pull_requests = workflow.split("## Pull Requests", 1)[1].split("## Pipelines", 1)[0]
        self.assert_review_gate(pull_requests, "az repos pr create")


if __name__ == "__main__":
    unittest.main()
