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



def validate_sql_shape(sql: str) -> list[str]:
    """Catch common truncation/concatenation defects without claiming SQL parsing."""
    errors: list[str] = []
    depth = 0
    quote: str | None = None
    line_comment = False
    block_comment = False
    statements: list[str] = []
    current: list[str] = []
    i = 0
    while i < len(sql):
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < len(sql) else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
                current.append(" ")
            i += 1
            continue
        if block_comment:
            if ch == "*" and nxt == "/":
                block_comment = False
                i += 2
            else:
                i += 1
            continue
        if quote:
            current.append(ch)
            if ch == quote:
                if nxt == quote:
                    current.append(nxt)
                    i += 2
                    continue
                quote = None
            i += 1
            continue
        if ch == "-" and nxt == "-":
            line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            block_comment = True
            i += 2
            continue
        if ch in ("'", '"'):
            quote = ch
            current.append(ch)
        elif ch == "(":
            depth += 1
            current.append(ch)
        elif ch == ")":
            depth -= 1
            if depth < 0:
                errors.append("SQL structure: closing parenthesis has no matching opening parenthesis")
                depth = 0
            current.append(ch)
        elif ch == ";":
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current = []
        else:
            current.append(ch)
        i += 1
    if quote:
        errors.append("SQL structure: unterminated quoted string or identifier")
    if block_comment:
        errors.append("SQL structure: unterminated block comment")
    if depth:
        errors.append("SQL structure: unbalanced parentheses")
    if "".join(current).strip():
        errors.append("SQL structure: final SQL statement is missing a semicolon")
    if not statements:
        errors.append("SQL structure: no complete SQL statements found")
    for number, statement in enumerate(statements, start=1):
        if not re.match(r"^(CREATE\s+TABLE|CREATE\s+INDEX)\b", statement, re.IGNORECASE):
            errors.append(f"SQL structure: statement {number} is not an allowed CREATE TABLE/INDEX statement")
    return errors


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
        sql_text = raw.decode("utf-8")
        errors.extend(f"{filename}: {issue}" for issue in validate_sql_shape(sql_text))
        lowered = sql_text.lower()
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
