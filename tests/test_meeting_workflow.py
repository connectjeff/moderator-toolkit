import json
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from generate_article_briefs import article_filename
from generate_meeting_reports import rebase_report_links
from meeting_review import disposition_label, evidence_revision, review_statuses
from parse_warrant_articles import parse_lexington_warrant
from search_meeting_archive import search


class DispositionTests(unittest.TestCase):
    def test_long_article_titles_keep_distinct_valid_filenames(self):
        prefix = "A long description of the warrant article " * 20
        left = article_filename({"article": "6", "title": prefix + "with funding"})
        right = article_filename({"article": "6", "title": prefix + "without funding"})
        self.assertLessEqual(len(left.encode()), 255)
        self.assertTrue(left.startswith("article-06-") and left.endswith(".md"))
        self.assertNotEqual(left, right)

    def test_procedural_actions_and_conflicting_sources(self):
        main = {"motion_label": "Main Motion", "source_provenance": "official", "status": "passed"}
        amendment = dict(main, summary="An amendment passed.")
        substitute = dict(main, summary="A substitute motion passed.")
        reconsider = dict(main, summary="The motion to reconsider passed.")
        unofficial = dict(main, source_provenance="accepted_unofficial", status="failed")
        consent = dict(main, motion_label="Consent Agenda", status="passed by consent")
        self.assertIn("Official source", disposition_label([amendment, substitute, main]))
        self.assertIn("passed by consent", disposition_label([consent]))
        for actions in ([amendment], [substitute], [main, reconsider], [unofficial], [main, unofficial]):
            with self.subTest(actions=actions):
                self.assertIn("review", disposition_label(actions).lower())

    def test_signoff_expires_when_a_source_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            meeting = Path(temp)
            source = meeting / "warrant.txt"
            source.write_text("Original warrant", encoding="utf-8")
            (meeting / "manifest.json").write_text(json.dumps({
                "meeting_id": "Fixture", "sources": [{"official": True, "text_path": "warrant.txt"}],
            }), encoding="utf-8")
            review = meeting / "review.json"
            review.write_text(json.dumps({
                "meeting_id": "Fixture",
                "source_revision": evidence_revision(meeting),
                "articles": {"1": {"status": "confirmed", "reviewer": "Moderator",
                                   "reviewed_at": "2026-01-01"}},
            }), encoding="utf-8")
            self.assertEqual(review_statuses(meeting, review)["1"], "Moderator reviewed")
            source.write_text("Revised warrant", encoding="utf-8")
            self.assertIn("Review required", review_statuses(meeting, review)["1"])

    def test_private_report_rebases_article_and_source_links(self):
        report = '<a href="articles/article-01-example.md">Brief</a><a href="warrant.txt">Warrant</a>'
        html = rebase_report_links(report, Path("data/meeting"), Path(".private"),
                                   keep_packaged_briefs=False)
        self.assertIn("../data/meeting/articles/article-01-example.md", html)
        self.assertIn("../data/meeting/warrant.txt", html)

    def test_lexington_inline_heading_and_trailing_sponsor(self):
        articles = parse_lexington_warrant(
            "ARTICLE 2 PARK IMPROVEMENTS .......... 4\n"
            "ARTICLE 2 PARK IMPROVEMENTS\n"
            "To see if the Town will install benches.\n"
            "(Inserted by the Select Board)\nDESCRIPTION: Supporting context.\n"
        )
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["title"], "PARK IMPROVEMENTS")
        self.assertEqual(articles[0]["sponsor"], "the Select Board")
        self.assertEqual(articles[0]["warrant_text"], "To see if the Town will install benches.")


class ReportLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "href" and value:
                url = urlsplit(value)
                if not url.scheme and not url.netloc and url.path:
                    self.targets.append(unquote(url.path))


class TownBuildTests(unittest.TestCase):
    def test_archive_search_includes_legacy_statewide_and_local_public_records(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for year, relative in (
                (2009, "data/meetings/legacy"),
                (2016, "data/towns/sample/meetings/cached"),
                (2026, ".private/town-archives/sample/meetings/local"),
            ):
                meeting = root / relative
                public_text = meeting / "working/extracted-text/warrant.txt"
                public_text.parent.mkdir(parents=True)
                public_text.write_text("Public direction about the harbor project.")
                private_text = meeting / "working/private-notes.txt"
                private_text.write_text("Private details about the harbor project.")
                sources = [
                    {"title": "Warrant", "url": "https://example.gov/warrant", "official": True,
                     "text_path": "working/extracted-text/warrant.txt", "category": "warrant"},
                    {"title": "Working notes", "url": "https://example.gov/notes", "official": True,
                     "text_path": "working/private-notes.txt", "category": "resource"},
                ]
                (meeting / "manifest.json").write_text(json.dumps({
                    "town": "Sample", "meeting_date": f"{year}-04-12", "sources": sources,
                }))
            result = search([root], {"sample"}, ["harbor project"], set(), 3)
            self.assertEqual(result["meetings_examined"], 3)
            self.assertEqual(result["meetings_with_matches"], 3)
            self.assertEqual(result["meetings"][0]["date"], "2009-04-12")
            self.assertEqual(
                [row["sources"][0]["hits"][0]["snippet"] for row in result["meetings"]],
                ["Public direction about the harbor project."] * 3,
            )
            self.assertTrue(all(len(row["sources"]) == 1 for row in result["meetings"]))

    def test_tracked_meetings_rebuild_with_valid_links_and_allowlisted_briefs(self):
        tracked = subprocess.check_output(
            ["git", "ls-files", "-z", "--",
             "data/towns/natick/meetings/2025-04-22-annual/",
             "data/towns/natick/meetings/2025-10-21-annual/",
             "data/towns/natick/meetings/2026-04-28-annual/",
             "data/towns/natick/meetings/2026-10-20-annual/"], cwd=ROOT,
        ).decode().split("\0")
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            shutil.copytree(ROOT / "tools", work / "tools",
                            ignore=shutil.ignore_patterns("__pycache__"))
            for name in filter(None, tracked):
                dest = work / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, dest)
            canary = work / "data/towns/natick/meetings/2025-10-21-annual/articles/local-draft.md"
            canary.write_text("Synthetic draft outside the generated inventory.", encoding="utf-8")
            command = [sys.executable, "tools/build_town_reports.py",
                       "--town-id", "natick", "--town-name", "Natick"]
            result = subprocess.run(command, cwd=work, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            packages = work / "data/towns/natick/reports"
            reports = sorted(packages.glob("*/report.html"))
            self.assertEqual(len(reports), 4)
            self.assertFalse(list(packages.rglob(canary.name)))
            for report in reports:
                with self.subTest(report=report.parent.name):
                    links = ReportLinks()
                    links.feed(report.read_text(encoding="utf-8"))
                    for target in links.targets:
                        self.assertTrue((report.parent / target).exists(), target)
                    self.assertTrue((report.parent / "moderator-packet.md").is_file())

            package = packages / "2025-10-21-annual"
            old_report = (package / "report.html").read_bytes()
            brief = next((canary.parent).glob("article-*.md"))
            brief.unlink()
            result = subprocess.run(
                [*command, "--meeting", "FATM 2025", "--package-only"],
                cwd=work, capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((package / "report.html").read_bytes(), old_report)
