from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
ARCHITECTURE = (ROOT / "docs" / "intelligent-agent-ecosystem-architecture.md").read_text(encoding="utf-8")
PROJECT_STATE = (ROOT / "PROJECT_STATE.md").read_text(encoding="utf-8")
PHASE11 = (ROOT / "docs" / "phase-11-execution-plan.md").read_text(encoding="utf-8")
TOOL_PERMISSIONS = (ROOT / "references" / "tool-permission-matrix.md").read_text(encoding="utf-8")
SPECIALIST_MATRIX = (ROOT / "docs" / "specialist-tool-capability-matrix.md").read_text(encoding="utf-8")
APPROVAL_POLICY = (ROOT / "references" / "permissions-and-approval.md").read_text(encoding="utf-8")


class RepositoryOperatingGovernanceTests(unittest.TestCase):
    def test_toolkit_pr_merge_authority_is_explicit_and_bounded(self):
        for source_name, source in (
            ("AGENTS.md", AGENTS),
            ("architecture", ARCHITECTURE),
            ("PROJECT_STATE.md", PROJECT_STATE),
            ("Phase 11 plan", PHASE11),
            ("tool permissions", TOOL_PERMISSIONS),
            ("specialist matrix", SPECIALIST_MATRIX),
            ("approval policy", APPROVAL_POLICY),
        ):
            with self.subTest(source=source_name):
                self.assertIn("delegated", source.lower())
                self.assertIn("exact", source.lower())
                self.assertIn("CI", source)
                self.assertIn("critical/high", source)

    def test_review_is_asynchronous_and_weekly_reporting_does_not_pause_work(self):
        for source_name, source in (
            ("AGENTS.md", AGENTS),
            ("architecture", ARCHITECTURE),
            ("tool permissions", TOOL_PERMISSIONS),
            ("specialist matrix", SPECIALIST_MATRIX),
            ("approval policy", APPROVAL_POLICY),
            ("Phase 11 plan", PHASE11),
        ):
            with self.subTest(source=source_name):
                self.assertIn("asynchronous", source.lower())
                self.assertIn("weekly", source.lower())

    def test_delegation_does_not_extend_to_production_or_external_effects(self):
        for source_name, source in (
            ("AGENTS.md", AGENTS),
            ("architecture", ARCHITECTURE),
            ("tool permissions", TOOL_PERMISSIONS),
            ("specialist matrix", SPECIALIST_MATRIX),
            ("approval policy", APPROVAL_POLICY),
            ("Phase 11 plan", PHASE11),
        ):
            with self.subTest(source=source_name):
                self.assertIn("production", source.lower())
                self.assertIn("external", source.lower())


if __name__ == "__main__":
    unittest.main()
