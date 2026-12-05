from __future__ import annotations

import sys
import unittest
from pathlib import Path


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from build_town_reports import parsed_text_source, rebase_report_links  # noqa: E402


class PortabilityTests(unittest.TestCase):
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
        meeting_dir = Path("data/towns/natick/meetings/2026-04-28-annual")
        package_dir = Path("data/towns/natick/reports/2026-04-28-annual")
        rebased = rebase_report_links(report, meeting_dir, package_dir)
        self.assertIn("../../meetings/2026-04-28-annual/sources/a.pdf", rebased)
        self.assertIn("../../meetings/2026-04-28-annual/working/extracted-text/a.txt", rebased)


if __name__ == "__main__":
    unittest.main()
