"""Synthetic configuration checks; no MCP executable is run."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

SCRIPT = Path(__file__).with_name("configure.py").resolve()

class PilotTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("-c", "user.name=Pilot", "-c", "user.email=pilot@example.invalid",
                 "commit", "--allow-empty", "-qm", "baseline")
        self.binary = Path(self.temp.name) / "fixture binary"
        self.binary.write_bytes(b"synthetic executable fixture")
        self.binary.chmod(0o700)
        self.digest = hashlib.sha256(self.binary.read_bytes()).hexdigest()
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True)
    def run_config(self, *args, digest=None):
        return subprocess.run([sys.executable, str(SCRIPT), "--binary", str(self.binary),
                               "--sha256", digest or self.digest, *args],
                              cwd=self.root, text=True, capture_output=True)
    def test_dry_run_and_apply(self):
        self.assertEqual(self.run_config().returncode, 0)
        self.assertFalse((self.root / ".mcp.json").exists())
        result = self.run_config("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        claude = json.loads((self.root / ".mcp.json").read_text())
        codex = tomllib.loads((self.root / ".codex/config.toml").read_text())
        expected = {"command": str(self.binary), "args": []}
        self.assertEqual(claude["mcpServers"]["codebase-memory-mcp"], expected)
        self.assertEqual(codex["mcp_servers"]["codebase-memory-mcp"], expected)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertNotEqual(self.run_config("--apply").returncode, 0)
    def test_wrong_digest(self):
        self.assertNotEqual(self.run_config("--apply", digest="0"*64).returncode, 0)
        self.assertFalse((self.root / ".mcp.json").exists())
    def test_dirty_and_ignored(self):
        secret = self.root / ".env"
        secret.write_text("synthetic")
        self.assertNotEqual(self.run_config("--apply").returncode, 0)
        with (self.root / ".git/info/exclude").open("a") as f:
            f.write("\n.env\n")
        self.assertNotEqual(self.run_config("--apply").returncode, 0)
        self.assertEqual(secret.read_text(), "synthetic")
    def test_existing_config(self):
        path = self.root / ".mcp.json"
        path.write_text("{}")
        self.assertNotEqual(self.run_config("--apply").returncode, 0)
        self.assertEqual(path.read_text(), "{}")
if __name__ == "__main__":
    unittest.main()
