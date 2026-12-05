import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from article_research import build_record, render_changes, render_decisions, render_fiscal, render_follow_up, render_rules


NATICK = ROOT / "data/towns/natick/meetings"


def natick_record(meeting):
    return build_record(NATICK / meeting)


class ResearchViewsTests(unittest.TestCase):
    def test_natick_amended_budget_and_fiscal_comparison(self):
        record = natick_record("2025-04-22-annual")
        decision = render_decisions([record], {"3"})
        self.assertIn("116–7–0", decision)
        self.assertIn("April 29 second session, Article 3 Motion A", decision)
        self.assertIn("unofficial", decision)
        fiscal = render_fiscal([natick_record("2024-04-23-annual"), record,
                                natick_record("2024-10-15-annual")], set())
        self.assertIn("+$10,979,986.00 (+5.8%)", fiscal)
        self.assertIn("rescission", fiscal)
        self.assertNotIn("Grove Park retaining wall borrowing rescissions (rescission), FY", fiscal)

    def test_natick_referral_and_separate_later_approval(self):
        referral = render_decisions([natick_record("2009-10-20-annual")], {"11"})
        self.assertIn("referred the proposal", referral)
        self.assertIn("October 27 third session", referral)
        self.assertIn("postpone", referral.lower())
        record = natick_record("2024-04-23-annual")
        article = next(a for a in record["articles"] if a["article"] == "21")
        self.assertEqual(len(article["reviewed_dispositions"]), 5)
        follow_up = render_follow_up([record], {"21"})
        self.assertIn("2025-04-09", follow_up)
        self.assertIn("Case 11689", follow_up)
        self.assertIn("Effective period unverified", render_rules([record], {"21"}, "2026-10-20"))

    def test_changed_motion_and_explicit_dependency_are_visible(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            working = root / "working"
            working.mkdir()
            original = root / "sources" / "motion.txt"
            original.parent.mkdir()
            original.write_text("Initial text.", encoding="utf-8")
            source = {"id": "motion", "title": "Article 3 Motion A", "official": True,
                      "url": "https://example.gov/motion", "local_path": "sources/motion.txt",
                      "category": "motion_or_amendment"}
            (root / "manifest.json").write_text(json.dumps({
                "town": "Sample", "meeting_id": "2026-10-20 Annual", "sources": [source],
            }))
            motion_file = working / "motions.json"
            motion_file.write_text(json.dumps({"by_article": {"3": [
                {"source_id": "motion", "kind": "main motion", "motion_text": "Move to fund the project."}
            ]}}))
            before = build_record(root)
            original.write_text("Revised source.", encoding="utf-8")
            motion_file.write_text(json.dumps({"by_article": {"3": [
                {"source_id": "motion", "kind": "main motion",
                 "motion_text": "Move to fund the project subject to approval of Article 4."}
            ]}}))
            after = build_record(root)
            report = render_changes(before, after, {"3"})
            self.assertIn("Added dependency · subject to approval of Article 4", report)
            self.assertIn("Removed or superseded motion", report)
            self.assertNotEqual(before["articles"][0]["events"][0]["citation"]["sha256"],
                                after["articles"][0]["events"][0]["citation"]["sha256"])


if __name__ == "__main__":
    unittest.main()
