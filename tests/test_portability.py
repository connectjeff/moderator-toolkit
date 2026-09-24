from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from build_natick_history_research import load_source_config  # noqa: E402
from build_town_reports import parsed_text_source, rebase_report_links  # noqa: E402


class PortabilityTests(unittest.TestCase):
    def test_history_paths_come_from_json_config(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config = Path(temp_dir) / "sources.json"
            config.write_text(
                json.dumps(
                    {
                        "source_roots": ["C:/Town Sources"],
                        "meetings": {"2026 SATM": "C:/Town Sources/Spring 2026"},
                    }
                ),
                encoding="utf-8",
            )
            roots, meetings = load_source_config(config)
        self.assertEqual([str(path) for path in roots], [str(Path("C:/Town Sources"))])
        self.assertEqual(meetings["2026 SATM"], Path("C:/Town Sources/Spring 2026"))

    def test_parsed_source_prefers_official_source(self) -> None:
        manifest = {
            "sources": [
                {
                    "category": "warrant",
                    "text_path": "working/unofficial.txt",
                    "status": "parsed",
                    "accepted_unofficial": True,
                },
                {
                    "category": "warrant",
                    "text_path": "working/official.txt",
                    "status": "parsed",
                    "official": True,
                },
            ]
        }
        self.assertEqual(parsed_text_source(manifest, "warrant"), "working/official.txt")

    def test_packaged_report_rebases_source_links(self) -> None:
        report = '<a href="sources/a.pdf">source</a><a href="working/extracted-text/a.txt">text</a>'
        meeting_dir = Path("data/meetings/SATM 2026")
        package_dir = Path("data/towns/natick/reports/satm-2026")
        rebased = rebase_report_links(report, meeting_dir, package_dir)
        self.assertIn("../../../../meetings/SATM%202026/sources/a.pdf", rebased)
        self.assertIn("../../../../meetings/SATM%202026/working/extracted-text/a.txt", rebased)


if __name__ == "__main__":
    unittest.main()
