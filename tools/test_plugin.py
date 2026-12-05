"""Smoke-test the source plugin launcher in an isolated moderator workspace."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins/moderator-toolkit"


class PluginTests(unittest.TestCase):
    def test_workspace_initialization_and_allowlisted_commands(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            ignores = workspace / ".gitignore"
            ignores.write_text("existing-rule\n", encoding="utf-8")
            launcher = PLUGIN / "scripts/toolkit.py"

            def run(*args):
                return subprocess.run(
                    [sys.executable, str(launcher), "--workspace", str(workspace), *map(str, args)],
                    capture_output=True, text=True, check=False,
                )

            for _ in range(2):
                self.assertEqual(run("init").returncode, 0)
            self.assertEqual(ignores.read_text(encoding="utf-8").count(".private/"), 1)
            self.assertTrue(ignores.read_text(encoding="utf-8").startswith("existing-rule"))
            self.assertNotEqual(run("../anything").returncode, 0)
            self.assertEqual(run("parse_warrant_articles", "--help").returncode, 0)
            (workspace / "tmt4/synthetic.jpg").write_bytes(b"synthetic placeholder")
            self.assertEqual(run("prepare_tmt4_page_map").returncode, 0)
            page_map = workspace / "tmt4/working/page-map.json"
            self.assertFalse(json.loads(page_map.read_text(encoding="utf-8"))["synthetic.jpg"]["research_usable"])
            self.assertNotEqual(run("prepare_tmt4_page_map").returncode, 0)

    def test_command_targets_exist_in_checkout(self):
        commands = json.loads((PLUGIN / "scripts/commands.json").read_text(encoding="utf-8"))
        tools = PLUGIN.parents[1] / "tools"
        for command, filename in commands.items():
            with self.subTest(command=command):
                self.assertEqual(filename, Path(filename).name)
                self.assertTrue((tools / filename).is_file())
