"""Unit tests for scripts/validate_brain.py."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "validate_brain.py"

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import validate_brain  # noqa: E402


def make_minimal_brain(root: Path) -> None:
    """Create a small brain that satisfies the required structure."""
    for rel in validate_brain.REQUIRED_PATHS:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if rel == "INDEX.md":
            path.write_text(
                "# Index\n\n- [Rules](rules/standing-rules.md)\n- [Roster](team/bot-roster.md)\n",
                encoding="utf-8",
            )
        elif rel.endswith(".md"):
            path.write_text(f"# {path.stem}\n\nBack to [index](../INDEX.md).\n", encoding="utf-8")
        else:
            path.write_text("placeholder\n", encoding="utf-8")
    (root / "README.md").write_text("# Readme\n\nSee [index](INDEX.md).\n", encoding="utf-8")


class ValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="brain-test-"))
        make_minimal_brain(self.tmp)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cli(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.tmp)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_valid_brain_passes(self) -> None:
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_repository_itself_passes(self) -> None:
        errors, _ = validate_brain.validate(REPO_ROOT)
        self.assertEqual(errors, [])

    def test_broken_relative_link_fails(self) -> None:
        index = self.tmp / "INDEX.md"
        index.write_text(
            index.read_text(encoding="utf-8") + "- [Missing](rules/does-not-exist.md)\n",
            encoding="utf-8",
        )
        result = self.run_cli()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Broken link in INDEX.md: rules/does-not-exist.md", result.stdout)

    def test_missing_index_fails(self) -> None:
        (self.tmp / "INDEX.md").unlink()
        result = self.run_cli()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Missing INDEX.md", result.stdout)

    def test_secret_patterns_are_detected(self) -> None:
        # Built dynamically so no literal credential-like string is stored in this file.
        samples = {
            "github classic": "gh" + "p_" + "A" * 36,
            "github fine grained": "github" + "_pat_" + "B" * 30,
            "api secret": "s" + "k-" + "C" * 32,
            "cloud key id": "AK" + "IA" + "D" * 16,
            "private key": "-" * 5 + "BEGIN " + "PRIVATE" + " KEY" + "-" * 5,
            "chat token": "xo" + "x" + "b-" + "1234567890-abcdef",
        }
        for label, sample in samples.items():
            with self.subTest(label=label):
                leak = self.tmp / "notes.txt"
                leak.write_text(f"value = {sample}\n", encoding="utf-8")
                errors, _ = validate_brain.check_secrets(self.tmp)
                self.assertTrue(
                    any("notes.txt" in error for error in errors),
                    f"{label} was not detected: {errors}",
                )
                leak.unlink()

    def test_secret_in_file_fails_cli(self) -> None:
        sample = "gh" + "p_" + "E" * 36
        (self.tmp / "leak.md").write_text(f"token {sample}\n", encoding="utf-8")
        result = self.run_cli()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Possible secret", result.stdout)
        self.assertNotIn(sample, result.stdout)


if __name__ == "__main__":
    unittest.main()
