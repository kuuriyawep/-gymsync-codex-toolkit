#!/usr/bin/env python3
"""Static, database-free validation for immutable SQL migration files."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "db" / "migrations"
MANIFEST = MIGRATIONS / "manifest.json"
NAME_RE = re.compile(r"^(?P<version>[0-9]{4})_[a-z0-9_]+\.sql$")
SHA_RE = re.compile(r"^[a-f0-9]{64}$")


def validate(directory: Path = MIGRATIONS) -> list[str]:
    errors: list[str] = []
    manifest_path = directory / "manifest.json"
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"manifest.json: cannot read valid UTF-8 JSON ({exc})"]

    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["manifest.json: schema_version must be integer 1"]
    entries = data.get("migrations")
    if not isinstance(entries, list):
        return ["manifest.json: migrations must be an array"]

    seen_versions: set[str] = set()
    seen_files: set[str] = set()
    listed_files: set[str] = set()
    previous_version = ""
    for index, entry in enumerate(entries):
        label = f"manifest.json migrations[{index}]"
        if not isinstance(entry, dict):
            errors.append(f"{label}: entry must be an object")
            continue
        version, filename, expected = entry.get("version"), entry.get("file"), entry.get("sha256")
        if not isinstance(version, str) or not re.fullmatch(r"[0-9]{4}", version):
            errors.append(f"{label}: version must be four digits")
            continue
        if not isinstance(filename, str) or not NAME_RE.fullmatch(filename):
            errors.append(f"{label}: invalid migration filename")
            continue
        match = NAME_RE.fullmatch(filename)
        assert match is not None
        if match.group("version") != version:
            errors.append(f"{label}: version does not match filename")
        if version in seen_versions or filename in seen_files:
            errors.append(f"{label}: duplicate migration version or filename")
        if previous_version and version <= previous_version:
            errors.append(f"{label}: migrations must be strictly ordered")
        seen_versions.add(version)
        seen_files.add(filename)
        listed_files.add(filename)
        previous_version = version
        if not isinstance(expected, str) or not SHA_RE.fullmatch(expected):
            errors.append(f"{label}: sha256 must be 64 lowercase hexadecimal characters")
            continue
        path = directory / filename
        try:
            raw = path.read_bytes()
            raw.decode("utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{filename}: cannot read UTF-8 migration ({exc})")
            continue
        if not raw.strip() or not raw.rstrip().endswith(b";"):
            errors.append(f"{filename}: migration must be non-empty and end with a semicolon")
        actual = hashlib.sha256(raw).hexdigest()
        if actual != expected:
            errors.append(f"{filename}: SHA-256 does not match manifest")
        lowered = raw.decode("utf-8").lower()
        for forbidden in ("drop table", "drop schema", "truncate table", "delete from"):
            if forbidden in lowered:
                errors.append(f"{filename}: destructive SQL token is not allowed in initial additive migrations: {forbidden}")

    actual_files = {
        path.name for path in directory.glob("*.sql")
        if path.is_file()
    }
    for missing in sorted(actual_files - listed_files):
        errors.append(f"{missing}: SQL migration is not registered in manifest.json")
    for missing in sorted(listed_files - actual_files):
        errors.append(f"{missing}: manifest entry has no SQL migration file")
    return errors


def main() -> int:
    errors = validate()
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"Migration validation failed: {len(errors)} error(s).")
        return 1
    print("Migration validation passed: ordered files and SHA-256 manifest are consistent (no database connection performed).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
