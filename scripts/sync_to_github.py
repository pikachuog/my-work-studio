#!/usr/bin/env python3
"""
My Work Studio — Automated Secret-Safe GitHub Sync Script

Cross-platform utility (Windows / Linux / Android Remote Agents) to audit,
stage, commit, rebase, and push workspace workflow updates to
`origin/main` (`pikachuog/my-work-studio`) without interactive prompts.

Usage:
    python scripts/sync_to_github.py
    python scripts/sync_to_github.py --message "Update studio workflow"
    python scripts/sync_to_github.py --dry-run
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# High-confidence secret patterns that must NEVER be committed.
SECRET_PATTERNS = [
    ("OpenAI / ElevenLabs style key", re.compile(r"\bsk[-_][A-Za-z0-9]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b")),
    ("GitHub classic PAT", re.compile(r"\bghp_[0-9A-Za-z]{30,}\b")),
    ("GitHub fine-grained PAT", re.compile(r"\bgithub_pat_[0-9A-Za-z_]{30,}\b")),
    ("xAI key", re.compile(r"\bxai-[A-Za-z0-9]{20,}\b")),
    (
        "Hardcoded env secret assignment",
        re.compile(
            r"(?:ELEVENLABS_API_KEY|GEMINI_API_KEY|GOOGLE_API_KEY|OPENAI_API_KEY|"
            r"FAL_KEY|HEYGEN_API_KEY|ATLASCLOUD_API_KEY|AZURE_SPEECH_KEY)"
            r"\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}"
        ),
    ),
]

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp",
    ".mp4", ".mov", ".mkv", ".wav", ".mp3", ".zip", ".7z", ".glb", ".blend", ".pdf",
}

MAX_FILE_BYTES = 45 * 1024 * 1024  # 45 MB safety ceiling (well under GitHub 100 MB limit)


def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    proc = subprocess.run(
        ["git", *args],
        cwd=str(REPO_ROOT),
        env=env,
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} failed (code {proc.returncode}):\n"
            f"{proc.stdout}\n{proc.stderr}"
        )
    return proc


def get_changed_files() -> list[Path]:
    modified = run_git("diff", "--name-only").stdout.splitlines()
    staged = run_git("diff", "--cached", "--name-only").stdout.splitlines()
    untracked = run_git("ls-files", "--others", "--exclude-standard").stdout.splitlines()
    unique = sorted({line.strip() for line in (*modified, *staged, *untracked) if line.strip()})
    return [REPO_ROOT / rel for rel in unique]


def audit_files(files: list[Path]) -> tuple[list[str], list[str]]:
    secret_hits: list[str] = []
    oversized: list[str] = []

    for path in files:
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if path.name == ".env" or path.name.startswith(".env.") and path.name != ".env.example":
            secret_hits.append(f"{rel}: forbidden .env file")
            continue

        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            oversized.append(f"{rel} ({size / (1024 * 1024):.1f} MB)")

        if path.suffix.lower() in BINARY_EXTS:
            continue

        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    secret_hits.append(f"{rel}:{lineno}: {label}")
    return secret_hits, oversized


def main() -> int:
    parser = argparse.ArgumentParser(description="Secret-safe automated GitHub sync for My Work Studio.")
    parser.add_argument("-m", "--message", default="", help="Custom commit message.")
    parser.add_argument("--branch", default="main", help="Target branch (default: main).")
    parser.add_argument("--remote", default="origin", help="Git remote (default: origin).")
    parser.add_argument("--dry-run", action="store_true", help="Audit and show summary without committing or pushing.")
    args = parser.parse_args()

    files = get_changed_files()
    print(f"[sync] Found {len(files)} modified/untracked files.")

    secret_hits, oversized = audit_files(files)
    if secret_hits:
        print("[sync] ABORTED — potential secrets detected:", file=sys.stderr)
        for hit in secret_hits[:30]:
            print(f"  - {hit}", file=sys.stderr)
        return 2
    if oversized:
        print("[sync] ABORTED — oversized files (>45 MB) detected:", file=sys.stderr)
        for item in oversized:
            print(f"  - {item}", file=sys.stderr)
        return 3

    print("[sync] Security & size audit: PASS (0 secrets, 0 oversized files).")
    if args.dry_run:
        print("[sync] Dry-run complete. No commit or push performed.")
        return 0

    if files:
        run_git("add", "-A")
        staged_check = run_git("diff", "--cached", "--name-only").stdout.splitlines()
        if staged_check:
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            msg = args.message.strip() or f"Auto-sync My Work Studio workflow & projects ({stamp})"
            run_git("commit", "-m", msg)
            print(f"[sync] Committed {len(staged_check)} file(s): {msg}")
        else:
            print("[sync] Nothing staged after git add -A.")
    else:
        print("[sync] Working tree already clean; checking remote sync.")

    run_git("fetch", args.remote, args.branch)
    run_git("pull", "--rebase", args.remote, args.branch)
    run_git("push", args.remote, args.branch)

    local_sha = run_git("rev-parse", "HEAD").stdout.strip()
    remote_line = run_git("ls-remote", args.remote, f"refs/heads/{args.branch}").stdout.strip()
    remote_sha = remote_line.split()[0] if remote_line else ""
    if local_sha != remote_sha:
        print(f"[sync] WARNING: local {local_sha[:8]} != remote {remote_sha[:8]}", file=sys.stderr)
        return 4

    print(f"[sync] Verified remote {args.remote}/{args.branch} == {local_sha[:10]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
