from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
ARCHITECTURE = (ROOT / "docs" / "intelligent-agent-ecosystem-architecture.md").read_text(encoding="utf-8")
PROJECT_STATE = (ROOT / "PROJECT_STATE.md").read_text(encoding="utf-8")


class RepositoryOperatingGovernanceTests(unittest.TestCase):
    def test_toolkit_pr_merge_authority_is_explicit_and_bounded(self):
        for source_name, source in (
            ("AGENTS.md", AGENTS),
            ("architecture", ARCHITECTURE),
            ("PROJECT_STATE.md", PROJECT_STATE),
        ):
            with self.subTest(source=source_name):
                self.assertIn("delegated", source.lower())
                self.assertIn("exact", source.lower())
                self.assertIn("CI", source)
                self.assertIn("critical/high", source)

    def test_review_is_asynchronous_and_weekly_reporting_does_not_pause_work(self):
        self.assertIn("asynchronous", AGENTS.lower())
        self.assertIn("weekly", AGENTS.lower())
        self.assertIn("not a serial", ARCHITECTURE.lower())
        self.assertIn("do not pause implementation", ARCHITECTURE.lower())

    def test_delegation_does_not_extend_to_production_or_external_effects(self):
        for source_name, source in (("AGENTS.md", AGENTS), ("architecture", ARCHITECTURE)):
            with self.subTest(source=source_name):
                self.assertIn("production", source.lower())
                self.assertIn("external", source.lower())


if __name__ == "__main__":
    unittest.main()
