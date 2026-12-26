#!/usr/bin/env python3
"""Validate a Git-backed shared brain repository.

Checks:
  1. INDEX.md exists at the repository root.
  2. Required core files and directories exist.
  3. Every relative Markdown link in every .md file resolves to an existing path.
  4. No text file contains a common credential pattern.

Uses only the Python standard library. Exits 0 when all checks pass, 1 otherwise.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

REQUIRED_PATHS = (
    "INDEX.md",
    "README.md",
    "rules/standing-rules.md",
    "team/bot-roster.md",
    "businesses/example-business.md",
    "projects/active-projects.md",
    "technical/api-notes-template.md",
    "scripts/validate_brain.py",
    "tests/test_validate_brain.py",
    ".github/workflows/validate.yml",
    "LICENSE",
    ".gitignore",
)

REQUIRED_DIRS = (
    "rules",
    "team",
    "businesses",
    "projects",
    "technical",
    "scripts",
    "tests",
)

SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}

TEXT_SUFFIXES = {
    ".md", ".py", ".yml", ".yaml", ".txt", ".json", ".toml", ".cfg", ".ini",
    ".sh", ".html", ".css", ".js", ".ts", ".csv", ".xml", "",
}

# Inline Markdown links and images: [text](target) or ![alt](target "title").
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^\s)>]+)>?(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")

# Fenced code blocks are skipped so example snippets do not count as links.
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")

EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "ftp://", "//")


def _secret_patterns() -> list[tuple[str, re.Pattern[str]]]:
    """Build credential patterns from pieces.

    The pieces are joined at runtime so this source file does not itself
    contain a string that looks like a credential.
    """
    dash5 = "-" * 5
    specs = [
        ("GitHub personal access token", "gh" + "p_" + r"[A-Za-z0-9]{20,}"),
        ("GitHub fine-grained token", "github" + "_pat_" + r"[A-Za-z0-9_]{20,}"),
        ("API secret key", "s" + "k-" + r"[A-Za-z0-9]{20,}"),
        ("Cloud access key ID", "AK" + "IA" + r"[0-9A-Z]{16}"),
        ("Private key block", dash5 + "BEGIN [A-Z ]*" + "PRIVATE" + " KEY" + dash5),
        ("Chat platform token", "xo" + "x" + r"[baprs]-" + r"[A-Za-z0-9-]{10,}"),
    ]
    return [(name, re.compile(pattern)) for name, pattern in specs]


def iter_files(root: Path):
    """Yield files under root, skipping VCS and cache directories."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            yield Path(dirpath) / name


def tracked_files(root: Path) -> list[Path]:
    """Return git-tracked files when root is a git work tree, else all files."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            capture_output=True,
            check=False,
        )
    except OSError:
        result = None
    if result is not None and result.returncode == 0:
        names = [n for n in result.stdout.decode("utf-8", "replace").split("\0") if n]
        existing = [root / n for n in names if (root / n).is_file()]
        if existing:
            return sorted(existing)
    return list(iter_files(root))


def check_required(root: Path) -> list[str]:
    errors: list[str] = []
    if not (root / "INDEX.md").is_file():
        errors.append("Missing INDEX.md at the repository root.")
    for directory in REQUIRED_DIRS:
        if not (root / directory).is_dir():
            errors.append(f"Missing required directory: {directory}/")
    for rel in REQUIRED_PATHS:
        if rel == "INDEX.md":
            continue
        if not (root / rel).is_file():
            errors.append(f"Missing required file: {rel}")
    return errors


def strip_code_fences(text: str) -> str:
    kept: list[str] = []
    in_fence = False
    fence_marker = ""
    for line in text.splitlines():
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
            kept.append("")
            continue
        kept.append("" if in_fence else line)
    return "\n".join(kept)


def is_external(target: str) -> bool:
    lowered = target.lower()
    return lowered.startswith(EXTERNAL_PREFIXES) or "://" in lowered


def check_links(root: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    checked = 0
    for md in iter_files(root):
        if md.suffix.lower() != ".md":
            continue
        text = strip_code_fences(md.read_text(encoding="utf-8", errors="replace"))
        rel_md = md.relative_to(root).as_posix()
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if not target or target.startswith("#") or is_external(target):
                continue
            path_part = unquote(target.split("#", 1)[0].split("?", 1)[0])
            if not path_part:
                continue
            checked += 1
            if path_part.startswith("/"):
                candidate = root / path_part.lstrip("/")
            else:
                candidate = md.parent / path_part
            if not candidate.exists():
                errors.append(f"Broken link in {rel_md}: {target}")
    return errors, checked


def check_secrets(root: Path) -> tuple[list[str], int]:
    errors: list[str] = []
    patterns = _secret_patterns()
    scanned = 0
    for path in tracked_files(root):
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {"LICENSE", ".gitignore"}:
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\0" in data:
            continue
        scanned += 1
        text = data.decode("utf-8", "replace")
        rel = path.relative_to(root).as_posix()
        for lineno, line in enumerate(text.splitlines(), start=1):
            for name, pattern in patterns:
                if pattern.search(line):
                    errors.append(f"Possible secret ({name}) in {rel}:{lineno}")
    return errors, scanned


def validate(root: Path) -> tuple[list[str], dict[str, int]]:
    errors: list[str] = []
    errors.extend(check_required(root))
    link_errors, links_checked = check_links(root)
    errors.extend(link_errors)
    secret_errors, files_scanned = check_secrets(root)
    errors.extend(secret_errors)
    stats = {"links_checked": links_checked, "files_scanned": files_scanned}
    return errors, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a shared brain repository.")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Repository root to validate (default: the repository containing this script).",
    )
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if not root.is_dir():
        print(f"FAIL: root directory does not exist: {root}")
        return 1

    errors, stats = validate(root)
    print(f"Brain validation: {root}")
    print(f"  Relative links checked: {stats['links_checked']}")
    print(f"  Text files scanned for secrets: {stats['files_scanned']}")
    if errors:
        print(f"FAIL: {len(errors)} problem(s) found")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("PASS: required files present, links resolve, no secret patterns found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
