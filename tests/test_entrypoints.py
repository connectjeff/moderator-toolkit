from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


HELPERS = {"pyodide_workaround.py", "tmt4_reviews.py"}


class ScriptEntrypointTests(unittest.TestCase):
    def test_every_tool_exposes_help(self) -> None:
        for script in sorted((REPO_ROOT / "tools").glob("*.py")):
            if script.name in HELPERS or script.name.startswith("test_"):
                continue
            with self.subTest(script=script.name):
                completed = subprocess.run(
                    [sys.executable, str(script), "--help"],
                    cwd=REPO_ROOT,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
