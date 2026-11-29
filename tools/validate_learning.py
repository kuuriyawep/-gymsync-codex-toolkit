#!/usr/bin/env python3
"""Validate approval and verification evidence for promoted learning notes.

This validator does not move files or authenticate a reviewer. Promotion remains
an explicit human-controlled repository change.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = ROOT / "learning" / "approved"
REQUIRED_HEADINGS = (
    "Context",
    "Evidence",
    "Proposed reusable lesson",
    "Scope and limitations",
    "Verification",
    "Approval",
)


def validate_lesson(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    for heading in REQUIRED_HEADINGS:
        match = re.search(
            rf"^##\s+{re.escape(heading)}\s*\n(.*?)(?=^##\s+|\Z)",
            text,
            re.IGNORECASE | re.MULTILINE | re.DOTALL,
        )
        if not match:
            errors.append(f"missing required section: {heading}")
        elif not match.group(1).strip():
            errors.append(f"required section is empty: {heading}")
    verification = re.search(
        r"^##\s+Verification\s*\n(.*?)(?=^##\s+|\Z)",
        text,
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    approval = re.search(
        r"^##\s+Approval\s*\n(.*?)(?=^##\s+|\Z)",
        text,
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    if verification:
        section = verification.group(1)
        for label in ("Status:", "Check:", "Evidence:", "Environment:"):
            if not re.search(rf"^\s*[-*]?\s*{re.escape(label)}\\s*\\S.*$", section, re.IGNORECASE | re.MULTILINE):
                errors.append(f"verification section missing {label}")
        if not re.search(r"^\s*[-*]?\s*Status:\s*PASS\s*$", section, re.IGNORECASE | re.MULTILINE):
            errors.append("verification status must be PASS before promotion")
    if approval:
        section = approval.group(1)
        for label in ("Reviewed by:", "Approved by:", "Approved on:", "Rationale:"):
            if not re.search(rf"^\s*[-*]?\s*{re.escape(label)}\\s*\\S.*$", section, re.IGNORECASE | re.MULTILINE):
                errors.append(f"approval section missing {label}")
    return errors


def main() -> int:
    if not APPROVED.is_dir():
        print("ERROR: learning/approved directory is missing", file=sys.stderr)
        return 2
    lessons = sorted(path for path in APPROVED.rglob("*.md") if path.name.lower() != "readme.md")
    failures = 0
    for path in lessons:
        errors = validate_lesson(path)
        if errors:
            failures += 1
            for error in errors:
                print(f"FAIL {path.relative_to(ROOT)}: {error}")
        else:
            print(f"PASS {path.relative_to(ROOT)}")
    if failures:
        print(f"Learning validation failed: {failures} lesson(s) need remediation.")
        return 1
    print(f"Learning validation passed: {len(lessons)} approved lesson(s) checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
