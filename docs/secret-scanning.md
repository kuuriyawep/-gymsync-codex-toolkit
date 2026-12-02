# Secret Scanning — Scope and Limitations

The repository quality workflow runs `python tools/scan_secrets.py` on pull requests and pushes to `main`.

## Scan boundary

- Walk only regular files rooted inside the selected repository directory.
- Skip symbolic-link files and symbolic-link directories; do not follow links to targets inside or outside the repository.
- Direct file scans must resolve beneath the configured root.
- Read no more than `MAX_FILE_BYTES` plus one sentinel byte; files above the size limit are skipped.
- Skip binary files containing NUL bytes and files that cannot be decoded as UTF-8.
- Exclude repository metadata and common generated/dependency directories listed in `tools/scan_secrets.py`.
- Report only relative path, line number, and detector name. Never print matched values or surrounding source text.

## Detection and limitations

The scanner uses narrow provider-specific patterns and a high-entropy assignment heuristic. It is a lightweight repository guard, not a comprehensive secret-management or DLP product. It can miss unknown formats, encoded values, secrets split across lines, binary/large files, and files in excluded directories. A clean result means no configured pattern was detected within the scan boundary; it does not prove that the repository contains no secrets.

Keep the scanner read-only. It must not resolve, read, upload, redact in place, or delete external targets. Credential rotation and repository-history cleanup are separate incident-response actions requiring their own authorization.
