from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_tool_registry", ROOT / "tools" / "validate_tool_registry.py"
)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ToolRegistryTests(unittest.TestCase):
    def test_committed_registry_manifest_is_valid(self) -> None:
        self.assertEqual(validator.validate_files(), [])

    def test_graphify_candidate_is_not_misreported_as_verified(self) -> None:
        import json
        data = json.loads((ROOT / "registry" / "tools.json").read_text(encoding="utf-8"))
        self.assertEqual(data["default_policy"], "deny")
        self.assertEqual(len(data["tools"]), 1)
        candidate = data["tools"][0]
        self.assertEqual(candidate["id"], "graphify-local")
        self.assertEqual(candidate["availability"], "planned")
        self.assertEqual(candidate["evidence"]["status"], "static-reviewed")
        self.assertNotEqual(candidate["availability"], "verified")

    def test_graphify_rejects_caller_supplied_project_path(self) -> None:
        import json
        data = json.loads((ROOT / "registry" / "tools.json").read_text(encoding="utf-8"))
        candidate = data["tools"][0]
        candidate["operations"][0]["input_schema"]["properties"]["project_path"] = {
            "type": "string"
        }
        errors = validator.validate_registry(data)
        self.assertTrue(any("graphify project_path is forbidden" in e for e in errors))

    def valid_tool(self) -> dict:
        return {
            "id": "repo.read",
            "name": "Repository Read",
            "description": "Read repository files through an explicitly exposed host tool.",
            "provider": "codex-host",
            "transport": "codex-native",
            "capabilities": ["filesystem.read"],
            "operations": [{
                "id": "read-file",
                "description": "Read a file within the approved repository scope.",
                "resource_scope": ["repo:approved-root"],
                "action": "read",
                "effect": "remote-read",
                "risk": "read",
                "idempotent": True,
                "approval": "none",
                "input_schema": {"type": "object"},
                "output_schema": {"type": "object"}
            }],
            "availability": "configured",
            "permission_profile": "repo-readonly",
            "credential_ref": None,
            "evidence": {
                "status": "static-reviewed",
                "references": ["docs/phase-7-tool-ecosystem.md"]
            }
        }

    def valid_profile(self) -> dict:
        return {
            "id": "repo-readonly",
            "description": "Read-only repository access for bounded analysis roles.",
            "allowed_roles": ["codex", "repo_explorer", "planner", "implementer", "reviewer", "security_auditor", "test_engineer"],
            "allowed_capabilities": ["filesystem.read"],
            "allowed_resource_scopes": ["repo:approved-root"],
            "allowed_actions": ["read"],
            "allowed_effects": ["none", "remote-read"],
            "max_risk": "read"
        }

    def registry(self, tool: dict) -> dict:
        return {"schema_version": "1.0.0", "registry_id": "codex-toolkit",
                "default_policy": "deny", "permission_profiles": [self.valid_profile()], "tools": [tool]}

    def test_valid_declared_tool_is_accepted(self) -> None:
        self.assertEqual(validator.validate_registry(self.registry(self.valid_tool())), [])

    def test_duplicate_tool_id_is_rejected(self) -> None:
        tool = self.valid_tool()
        data = self.registry(tool)
        data["tools"].append(dict(tool))
        self.assertTrue(any("duplicate tool id" in e for e in validator.validate_registry(data)))

    def test_raw_credential_is_rejected(self) -> None:
        tool = self.valid_tool()
        tool["credential_ref"] = "sk-live-secret-value"
        self.assertTrue(any("raw credentials are forbidden" in e for e in validator.validate_registry(self.registry(tool))))

    def test_verified_tool_requires_runtime_evidence(self) -> None:
        tool = self.valid_tool()
        tool["availability"] = "verified"
        self.assertTrue(any("verified availability requires runtime-verified evidence" in e for e in validator.validate_registry(self.registry(tool))))

    def test_malformed_risk_type_is_rejected_without_crashing(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["risk"] = {"unexpected": "object"}
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any(".risk is unsupported" in e for e in errors))

    def test_secret_reference_rejects_path_traversal(self) -> None:
        tool = self.valid_tool()
        tool["credential_ref"] = "secret://provider/../token"
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("raw credentials are forbidden" in e for e in errors))

    def test_write_action_requires_side_effect_and_approval(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["action"] = "update"
        tool["operations"][0]["effect"] = "remote-read"
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("write action cannot declare a read-only effect" in e for e in errors))

    def test_missing_output_schema_is_rejected(self) -> None:
        tool = self.valid_tool()
        del tool["operations"][0]["output_schema"]
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("missing properties" in e and "output_schema" in e for e in errors))

    def test_malformed_input_schema_is_rejected(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["input_schema"] = {"type": "object", "required": ["missing"]}
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("required references undefined properties" in e for e in errors))

    def test_resource_scope_is_required(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["resource_scope"] = []
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("resource_scope must be a non-empty array" in e for e in errors))

    def test_destructive_operation_requires_explicit_approval(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["risk"] = "destructive"
        tool["operations"][0]["approval"] = "none"
        tool["operations"][0]["effect"] = "remote-state-change"
        tool["operations"][0]["action"] = "delete"
        self.assertTrue(any("destructive/external operations must require approval" in e for e in validator.validate_registry(self.registry(tool))))

    def test_unknown_permission_profile_reference_is_rejected(self) -> None:
        tool = self.valid_tool()
        tool["permission_profile"] = "missing-profile"
        self.assertTrue(any("must reference a declared permission profile" in e for e in validator.validate_registry(self.registry(tool))))

    def test_permission_profile_rejects_unknown_agent_role(self) -> None:
        tool = self.valid_tool()
        data = self.registry(tool)
        data["permission_profiles"][0]["allowed_roles"].append("super_admin")
        self.assertTrue(any("unknown agent role" in e for e in validator.validate_registry(data)))

    def test_malformed_permission_profile_risk_is_rejected_without_crashing(self) -> None:
        tool = self.valid_tool()
        data = self.registry(tool)
        data["permission_profiles"][0]["max_risk"] = {"unexpected": "object"}
        errors = validator.validate_registry(data)
        self.assertTrue(any("max_risk is unsupported" in e for e in errors))

    def test_tool_capabilities_must_fit_permission_profile(self) -> None:
        tool = self.valid_tool()
        tool["capabilities"].append("filesystem.write")
        self.assertTrue(any("capabilities exceed the referenced permission profile" in e for e in validator.validate_registry(self.registry(tool))))

    def test_operation_resource_scope_must_fit_permission_profile(self) -> None:
        tool = self.valid_tool()
        tool["operations"][0]["resource_scope"] = ["repo:other-root"]
        self.assertTrue(any("resource_scope exceeds the referenced permission profile" in e for e in validator.validate_registry(self.registry(tool))))

    def test_duplicate_permission_profile_id_is_rejected(self) -> None:
        tool = self.valid_tool()
        data = self.registry(tool)
        data["permission_profiles"].append(self.valid_profile())
        self.assertTrue(any("duplicate permission profile id" in e for e in validator.validate_registry(data)))

    def test_destructive_risk_exceeds_external_profile_ceiling(self) -> None:
        tool = self.valid_tool()
        profile = self.valid_profile()
        profile["max_risk"] = "external"
        profile["allowed_actions"].append("delete")
        profile["allowed_effects"].append("remote-state-change")
        tool["operations"][0]["action"] = "delete"
        tool["operations"][0]["effect"] = "remote-state-change"
        tool["operations"][0]["risk"] = "destructive"
        tool["operations"][0]["approval"] = "required"
        errors = validator.validate_registry({
            "schema_version": "1.0.0",
            "registry_id": "codex-toolkit",
            "default_policy": "deny",
            "permission_profiles": [profile],
            "tools": [tool],
        })
        self.assertTrue(any("risk exceeds the referenced permission profile ceiling" in e for e in errors))

    def test_operation_must_fit_permission_profile(self) -> None:
        tool = self.valid_tool()
        op = tool["operations"][0]
        op["action"] = "update"
        op["effect"] = "local-write"
        op["risk"] = "write"
        op["approval"] = "required"
        errors = validator.validate_registry(self.registry(tool))
        self.assertTrue(any("action is outside the referenced permission profile" in e for e in errors))
        self.assertTrue(any("effect is outside the referenced permission profile" in e for e in errors))
        self.assertTrue(any("risk exceeds the referenced permission profile ceiling" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
