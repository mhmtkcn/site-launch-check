import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

root = Path(__file__).resolve().parent


class Packaging(unittest.TestCase):
    def test_claude_skill(self):
        with tempfile.TemporaryDirectory() as tmp, ZipFile(root / "website-security-check-claude.zip") as z:
            self.assertIsNone(z.testzip())
            expected = {"LICENSE", "SKILL.md", "README.md", "CHECKLIST.md", "example.headers", "scripts/check.py"}
            self.assertCountEqual(z.namelist(), ["site-launch-check/" + f for f in expected])
            z.extractall(tmp)
            skill = Path(tmp) / "site-launch-check"
            for path in expected - {"README.md"}:
                self.assertEqual((skill / path).read_bytes(), (root / path).read_bytes())
            self.assertIn("name: site-launch-check", (skill / "SKILL.md").read_text())
            sample = (skill / "example.headers").read_bytes()
            for extra, code in [(b"", 1), (b"Cache-Control: no-store\n", 0)]:
                run = subprocess.run([sys.executable, "scripts/check.py", "--json", "--sensitive"],
                                     cwd=skill, input=sample + extra, capture_output=True)
                self.assertEqual(run.returncode, code, run.stderr)
                pending = [r for r in json.loads(run.stdout) if r["status"] == "review"]
                self.assertEqual(len(pending), code)
                if pending:
                    self.assertTrue(pending[0]["fix"] and pending[0]["verify"])

    def test_plugin(self):
        with ZipFile(root / "website-security-check.zip") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read("skills/site-launch-check/SKILL.md"), (root / "SKILL.md").read_bytes())

    def test_marketplace(self):
        catalog = json.loads((root / ".agents/plugins/marketplace.json").read_text())
        entry = catalog["plugins"][0]
        directory = root / entry["source"]["path"]
        for filename in ("plugin.json", ".codex-plugin/plugin.json"):
            manifest = json.loads((directory / filename).read_text())
            self.assertEqual(manifest["name"], entry["name"])
        with ZipFile(root / "website-security-check.zip") as archive:
            for name in archive.namelist():
                self.assertEqual((directory / name).read_bytes(), archive.read(name))
