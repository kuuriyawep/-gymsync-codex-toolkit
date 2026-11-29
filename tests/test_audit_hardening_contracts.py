from __future__ import annotations

import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAMES = (
    "systematic-debugging",
    "documentation-and-decisions",
    "change-impact-analysis",
    "risk-aware-tdd",
    "skill-authoring-and-evaluation",
    "code-review",
    "requirements-clarification",
    "clear-technical-communication",
    "workflow-orchestration",
    "implementation-planning",
    "verification-gate",
    "security-review",
    "project-intelligence",
)
AGENT_NAMES = ("implementer", "planner", "repo_explorer", "reviewer", "security_auditor", "test_engineer")
READ_ONLY_AGENTS = ("planner", "repo_explorer", "reviewer", "security_auditor")


class AuditHardeningContractTests(unittest.TestCase):
    def test_all_skill_descriptions_have_explicit_activation_triggers_and_synced_mirrors(self):
        for name in SKILL_NAMES:
            with self.subTest(skill=name):
                native = (ROOT / ".agents" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                mirror = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                match = re.search(r"^description:\s*(.+)$", native, re.MULTILINE)
                self.assertIsNotNone(match, "YAML description must exist")
                self.assertRegex(match.group(1), r"\bUse when\b")
                self.assertEqual(native, mirror, "portable mirror must match native source")

    def test_agent_definitions_reference_shared_standard_without_copying_global_boilerplate(self):
        for name in AGENT_NAMES:
            with self.subTest(agent=name):
                path = ROOT / ".codex" / "agents" / f"{name}.toml"
                config = tomllib.loads(path.read_text(encoding="utf-8"))
                instructions = config["developer_instructions"]
                self.assertIn("AGENTS.md", instructions)
                self.assertIn("docs/agent-intelligence-standard.md", instructions)
                self.assertNotIn("Apply the shared Agent Intelligence Standard", instructions)
                self.assertNotIn("parent session's sandbox, tools, and approval settings remain authoritative", instructions.lower())

    def test_read_only_agents_disable_supported_mutation_capabilities(self):
        for name in READ_ONLY_AGENTS:
            with self.subTest(agent=name):
                path = ROOT / ".codex" / "agents" / f"{name}.toml"
                config = tomllib.loads(path.read_text(encoding="utf-8"))
                features = config.get("features", {})
                for feature in ("shell_tool", "apps", "plugins", "request_permissions_tool"):
                    self.assertIs(features.get(feature), False, f"{feature} must be disabled")
                self.assertNotIn("sandbox_mode", config)
                self.assertNotIn("approval_policy", config)

    def test_portable_agent_briefs_match_native_role_identifiers(self):
        pairs = {
            "repo_explorer": "agents/repo_explorer.md",
            "security_auditor": "agents/security_auditor.md",
        }
        for role, relative_path in pairs.items():
            with self.subTest(role=role):
                config = tomllib.loads((ROOT / ".codex" / "agents" / f"{role}.toml").read_text(encoding="utf-8"))
                brief = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertEqual(config["name"], role)
                self.assertIn(f".codex/agents/{role}.toml", brief)
        self.assertIn("agents/repo_explorer.md", (ROOT / "agents" / "explore.md").read_text(encoding="utf-8"))
        self.assertIn("agents/security_auditor.md", (ROOT / "agents" / "security.md").read_text(encoding="utf-8"))

    def test_canonical_state_and_learning_promotion_gates_are_documented(self):
        state = (ROOT / "PROJECT_STATE.md").read_text(encoding="utf-8")
        audit = (ROOT / "AUDIT_REPORT.md").read_text(encoding="utf-8")
        learning = (ROOT / "learning" / "README.md").read_text(encoding="utf-8")
        self.assertIn("canonical project checkpoint", state.lower())
        self.assertIn("PROJECT_STATE.md", audit)
        self.assertIn("python tools/validate_learning.py", learning)
        self.assertIn("Approved by:", learning)
        self.assertIn("Status: PASS", learning)
        self.assertTrue((ROOT / "tools" / "validate_learning.py").is_file())


if __name__ == "__main__":
    unittest.main()
