from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import scan_secrets


class SecretScannerTests(unittest.TestCase):
    def test_detects_provider_token_without_returning_value(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            token = "ghp_" + ("Ab3Cd5Ef7Gh9Jk2Lm4Np6Qr8St0Uv1Wx" * 1)
            target = root / "nested" / "config.env"
            target.parent.mkdir()
            target.write_text("GITHUB_TOKEN=" + token + "\n", encoding="utf-8")

            findings = scan_secrets.scan_repository(root)

            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0][0], "nested/config.env")
            self.assertEqual(findings[0][1], "github-personal-access-token")
            self.assertNotIn(token, repr(findings))

    def test_detects_high_entropy_credential_assignment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            value = "A9f3K8p2M7q4R6s1T5v0X9z2"
            (root / "settings.txt").write_text("client_secret=" + value, encoding="utf-8")

            findings = scan_secrets.scan_repository(root)

            self.assertEqual([item[1] for item in findings], ["high-entropy-credential-assignment"])

    def test_scans_nested_repository_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            nested = root / "docs" / "sample.txt"
            nested.parent.mkdir()
            nested.write_text("key = AKIA" + "1234567890ABCDEF", encoding="utf-8")

            findings = scan_secrets.scan_repository(root)

            self.assertEqual(findings[0][0], "docs/sample.txt")
            self.assertEqual(findings[0][1], "aws-access-key-id")

    def test_ignores_binary_files_and_git_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "image.bin").write_bytes(b"\x00AKIA1234567890ABCDEF")
            git_dir = root / ".git"
            git_dir.mkdir()
            (git_dir / "config").write_text("AKIA" + "1234567890ABCDEF", encoding="utf-8")

            self.assertEqual(scan_secrets.scan_repository(root), [])

    def test_skips_file_symlinks_that_point_outside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "outside.env"
            external.write_text("AWS_ACCESS_KEY_ID=" + "AKIA" + "1234567890ABCDEF", encoding="utf-8")
            link = root / "linked.env"
            try:
                link.symlink_to(external)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are not supported in this environment")

            self.assertEqual(scan_secrets.scan_repository(root), [])
            self.assertEqual(scan_secrets.scan_file(link, root), [])

    def test_skips_symlinked_directories(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "credentials.env"
            external.write_text("AWS_ACCESS_KEY_ID=" + "AKIA" + "1234567890ABCDEF", encoding="utf-8")
            link_dir = root / "external"
            try:
                link_dir.symlink_to(Path(outside), target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are not supported in this environment")

            self.assertEqual(scan_secrets.scan_repository(root), [])

    def test_direct_scan_rejects_paths_outside_repository(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            external = Path(outside) / "outside.txt"
            external.write_text("key=AKIA" + "1234567890ABCDEF", encoding="utf-8")

            self.assertEqual(scan_secrets.scan_file(external, root), [])

    def test_direct_scan_rejects_symlinked_parent_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            actual = root / "actual"
            actual.mkdir()
            target = actual / "credentials.env"
            target.write_text("AWS_ACCESS_KEY_ID=" + "AKIA" + "1234567890ABCDEF", encoding="utf-8")
            alias = root / "alias"
            try:
                alias.symlink_to(actual, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("symlinks are not supported in this environment")

            self.assertEqual(scan_secrets.scan_file(alias / "credentials.env", root), [])

    def test_rejects_parent_symlink_swap_after_root_is_opened(self) -> None:
        if (
            not hasattr(os, "O_NOFOLLOW")
            or not hasattr(os, "O_DIRECTORY")
            or os.open not in os.supports_dir_fd
        ):
            self.skipTest("descriptor-relative no-follow opens are unavailable")

        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            nested = root / "nested"
            nested.mkdir()
            target = nested / "credentials.env"
            target.write_text("safe=ordinary-content", encoding="utf-8")
            external = Path(outside) / "credentials.env"
            external.write_text("AWS_ACCESS_KEY_ID=" + "AKIA" + "1234567890ABCDEF", encoding="utf-8")
            displaced = root / "displaced"
            real_open = os.open
            root_opened = False

            def swap_parent_after_root_open(path, flags, *args, **kwargs):
                nonlocal root_opened
                descriptor = real_open(path, flags, *args, **kwargs)
                if not root_opened:
                    root_opened = True
                    nested.rename(displaced)
                    nested.symlink_to(Path(outside), target_is_directory=True)
                return descriptor

            with patch("tools.scan_secrets.os.open", side_effect=swap_parent_after_root_open):
                findings = scan_secrets.scan_file(target, root)

            self.assertEqual(findings, [])

    def test_oversized_files_are_not_read_or_scanned(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "large.txt"
            with target.open("wb") as stream:
                stream.truncate(scan_secrets.MAX_FILE_BYTES + 1)

            self.assertEqual(scan_secrets.scan_repository(root), [])
            self.assertEqual(scan_secrets.scan_file(target, root), [])

    def test_reports_rule_and_location_not_secret_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            token = "xoxb-" + ("A" * 24)
            target = root / "secrets.txt"
            target.write_text(token, encoding="utf-8")

            findings = scan_secrets.scan_repository(root)

            self.assertEqual(findings, [("secrets.txt", "slack-token", 1)])
            self.assertNotIn(token, repr(findings))


if __name__ == "__main__":
    unittest.main()
