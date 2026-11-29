"""Regression tests for learning-note promotion validation."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_learning", ROOT / "tools" / "validate_learning.py"
)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class LearningValidatorTests(unittest.TestCase):
    def test_inbox_candidate_needs_proposal_sections_but_not_approval(self) -> None:
        candidate = """## Context
Observed context.

## Evidence
A reproducible test.

## Proposed reusable lesson
A reusable rule.

## Scope and limitations
Applies only to this case.
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "candidate.md"
            path.write_text(candidate, encoding="utf-8")
            self.assertEqual(VALIDATOR.validate_lesson(path, require_approval=False), [])
            self.assertIn(
                "missing required section: Approval",
                VALIDATOR.validate_lesson(path, require_approval=True),
            )

    def test_inbox_candidate_missing_evidence_is_rejected(self) -> None:
        candidate = """## Context
Context.

## Proposed reusable lesson
Lesson.

## Scope and limitations
Scope.
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "candidate.md"
            path.write_text(candidate, encoding="utf-8")
            self.assertIn(
                "missing required section: Evidence",
                VALIDATOR.validate_lesson(path, require_approval=False),
            )


class WhatsAppApprovalSchemaTests(unittest.TestCase):
    def test_decision_requires_non_null_consumed_at(self) -> None:
        schema_path = ROOT / "schemas" / "whatsapp-approval-request.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        conditional = next(
            item for item in schema["allOf"] if "decision" in item.get("if", {}).get("required", [])
        )
        self.assertEqual(
            conditional["then"]["properties"]["consumed_at"],
            {"type": "string", "format": "date-time"},
        )
        self.assertIn("consumed_at", conditional["then"]["required"])


if __name__ == "__main__":
    unittest.main()
