from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


RETIRED = {
    "answer_natick_history_question.py", "build_natick_history_research.py",
    "build_public_natick_synthesis.py", "deep_extract_natick_history.py",
}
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
                if script.name in RETIRED:
                    self.assertNotEqual(completed.returncode, 0)
                    self.assertIn("Legacy private-history export is disabled", completed.stderr)
                else:
                    self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
