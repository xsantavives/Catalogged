#!/usr/bin/env python3
"""Opt-in local CBM pilot configuration; never downloads or starts software."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

VERSION = "v0.13.0"
PATHS = (".mcp.json", ".codex/config.toml")

def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path,
                        help="absolute path to binary extracted from verified " + VERSION + " release")
    parser.add_argument("--sha256", required=True,
                        help="SHA256 of that extracted executable, recorded after release verification")
    parser.add_argument("--apply", action="store_true", help="write local config; default is dry run")
    args = parser.parse_args()
    if not args.binary.is_absolute() or not re.fullmatch(r"[a-fA-F0-9]{64}", args.sha256):
        parser.error("absolute binary path and 64 hex SHA256 required")
    binary = args.binary.resolve(strict=True)
    if not binary.is_file() or not os.access(binary, os.X_OK):
        parser.error("binary must be an executable regular file")
    with binary.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != args.sha256.lower():
        parser.error("binary digest mismatch")
    root = Path(git("rev-parse", "--show-toplevel")).resolve()
    if Path.cwd().resolve() != root:
        parser.error("run from repository root")
    if Path(git("rev-parse", "--git-dir")).resolve() != Path(git("rev-parse", "--git-common-dir")).resolve():
        parser.error("use a dedicated clone, not a linked worktree")
    if git("status", "--porcelain", "--ignored", "--untracked-files=all"):
        parser.error("checkout must be clean, including ignored files; use a sanitized dedicated clone")
    if any((root / p).exists() or (root / p).is_symlink() for p in PATHS):
        parser.error("existing client configuration; refusing to overwrite")
    if (root / ".codex").exists() or (root / ".codex").is_symlink():
        parser.error("existing .codex directory; refusing to modify")
    exclude = Path(git("rev-parse", "--git-path", "info/exclude")).resolve()
    if not exclude.is_file() or exclude.is_symlink():
        parser.error("expected a regular local Git exclude file")
    claude = json.dumps({"mcpServers": {"codebase-memory-mcp": {"command": str(binary), "args": []}}}, indent=2) + "\n"
    codex = "[mcp_servers.codebase-memory-mcp]\ncommand = " + json.dumps(str(binary), ensure_ascii=False) + "\nargs = []\n"
    print("Release selection:", VERSION, "(operator verifies archive provenance)")
    print("Binary SHA256:", digest)
    print("Repository HEAD:", git("rev-parse", "HEAD"))
    if not args.apply:
        print("Dry run: no files written; repeat with --apply after safety checks.")
        return
    original = exclude.read_bytes()
    created = []
    made_dir = False
    try:
        exclude.write_bytes(original + b"\n# XSV-362 local-only MCP pilot\n/.mcp.json\n/.codex/config.toml\n")
        (root / ".codex").mkdir()
        made_dir = True
        for path, content in zip(PATHS, (claude, codex)):
            target = root / path
            with target.open("x", encoding="utf-8") as f:
                created.append(target)
                f.write(content)
            subprocess.run(["git", "check-ignore", "--quiet", "--", path], check=True)
    except BaseException:
        for target in created:
            target.unlink()
        if made_dir:
            (root / ".codex").rmdir()
        exclude.write_bytes(original)
        raise
    print("Local configuration written and Git-ignored. No server started.")
    print("Review client MCP entries and approve only in the dedicated pilot checkout.")

if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        sys.exit("Configuration failed: " + str(exc))
