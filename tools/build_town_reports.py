#!/usr/bin/env python3
"""Rebuild meeting artifacts and package per-town review reports."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

from article_research import build_record
from generate_article_briefs import article_filename
from generate_meeting_reports import rebase_report_links
from parse_fincom_recommendations import parse_fincom, parse_generic_fincom


WORKING_ARTIFACTS = (
    "warrant-articles.json",
    "article-source-index.json",
    "fincom-recommendations.json",
    "motions.json",
    "actions.json",
)


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parsed_text_source(manifest: dict[str, object], category: str) -> str | None:
    candidates = [
        source
        for source in manifest.get("sources", [])
        if isinstance(source, dict)
        and source.get("category") == category
        and source.get("text_path")
        and source.get("status") == "parsed"
        and (source.get("official") or source.get("accepted_unofficial"))
    ]
    if not candidates:
        return None
    official = [source for source in candidates if source.get("official")]
    selected = (official or candidates)[0]
    return str(selected["text_path"])


def run_tool(repo_root: Path, script: str, *arguments: str) -> None:
    if sys.platform == "emscripten":
        raise RuntimeError("Town report builds require native Python.")
    subprocess.run(
        [sys.executable, str(repo_root / "tools" / script), *arguments],
        cwd=repo_root, check=True,
    )


def parse_meeting_input(repo_root: Path, meeting_dir: Path, manifest: dict,
                        category: str, script: str, output: Path) -> None:
    source = parsed_text_source(manifest, category)
    meeting_id = str(manifest.get("meeting_id", meeting_dir.name))
    if source is None or not (meeting_dir / source).is_file():
        message = f"No readable parsed {category} source is available."
        write_json(output, {"meeting_id": meeting_id, "articles": [],
                            "open_items": [message], "warnings": [message]})
        return
    warrant_layout = str(manifest.get("warrant_layout", "natick"))
    layout = ["--layout", warrant_layout] if category == "warrant" else []
    if category == "finance_committee":
        default_layout = "generic" if warrant_layout == "generic" else "natick"
        layout = ["--layout", str(manifest.get("finance_committee_layout", default_layout))]
    run_tool(repo_root, script, "--meeting-id", meeting_id, *layout,
             "--input", str(meeting_dir / source), "--output", str(output))


def index_finance_reports(meeting_dir: Path, manifest: dict) -> None:
    meeting_id = manifest["meeting_id"]
    reports = []
    for source in manifest.get("sources", []):
        if source.get("category") != "finance_committee":
            continue
        text_path = source.get("text_path")
        path = meeting_dir / text_path if text_path else None
        text = path.read_text(encoding="utf-8") if path and path.is_file() else ""
        parsed = max((parse_fincom(text, meeting_id), parse_generic_fincom(text, meeting_id)),
                     key=lambda result: result["article_count"])
        reports.append({
            "source_id": source["id"], "title": source["title"], "url": source["url"],
            "local_path": source.get("local_path"), "text_path": text_path,
            "status": ("draft_article_extract" if parsed["article_count"] else
                       "text_only" if text.strip() else "source_only"),
            "article_count": parsed["article_count"], "articles": parsed["articles"],
        })
    write_json(meeting_dir / "working" / "finance-committee-sources.json", {
        "meeting_id": meeting_id, "reports": reports,
        "open_items": ["Check report versions and recommendations against the originals."],
    })


def rebuild_meeting(repo_root: Path, meeting_dir: Path) -> None:
    manifest_path = meeting_dir / "manifest.json"
    manifest = load_json(manifest_path)
    working = meeting_dir / "working"
    articles = meeting_dir / "articles"
    parse_meeting_input(repo_root, meeting_dir, manifest, "warrant",
                        "parse_warrant_articles.py", working / "warrant-articles.json")
    run_tool(
        repo_root,
        "build_article_source_index.py",
        "--manifest",
        str(manifest_path),
        "--output",
        str(working / "article-source-index.json"),
    )
    parse_meeting_input(repo_root, meeting_dir, manifest, "finance_committee",
                        "parse_fincom_recommendations.py", working / "fincom-recommendations.json")
    if manifest.get("full_archive"):
        index_finance_reports(meeting_dir, manifest)
    run_tool(
        repo_root,
        "parse_motion_documents.py",
        "--manifest",
        str(manifest_path),
        "--output",
        str(working / "motions.json"),
    )
    run_tool(
        repo_root,
        "parse_action_documents.py",
        "--manifest",
        str(manifest_path),
        "--output",
        str(working / "actions.json"),
    )
    run_tool(
        repo_root,
        "generate_article_briefs.py",
        "--warrant-articles",
        str(working / "warrant-articles.json"),
        "--article-source-index",
        str(working / "article-source-index.json"),
        "--fincom-recommendations",
        str(working / "fincom-recommendations.json"),
        "--motions",
        str(working / "motions.json"),
        "--actions",
        str(working / "actions.json"),
        "--output-dir",
        str(articles),
    )
    run_tool(repo_root, "generate_meeting_reports.py", str(meeting_dir))
    write_json(working / "article-decisions.json", build_record(meeting_dir))


def artifact_summary(meeting_dir: Path) -> dict[str, object]:
    manifest = load_json(meeting_dir / "manifest.json")
    warrant = load_json(meeting_dir / "working" / "warrant-articles.json")
    fincom = load_json(meeting_dir / "working" / "fincom-recommendations.json")
    motions = load_json(meeting_dir / "working" / "motions.json")
    actions = load_json(meeting_dir / "working" / "actions.json")
    source_index = load_json(meeting_dir / "working" / "article-source-index.json")
    return {
        "meeting_id": manifest.get("meeting_id", meeting_dir.name),
        "town": manifest.get("town"),
        "state": manifest.get("state"),
        "official_page_url": manifest.get("official_page_url"),
        "source_count": len(manifest.get("sources", [])),
        "article_count": len(warrant.get("articles", [])),
        "fincom_article_count": len(fincom.get("articles", [])),
        "motion_count": motions.get("motion_count", len(motions.get("motions", []))),
        "outcome_count": actions.get("outcome_count", len(actions.get("outcomes", []))),
        "articles_with_outcomes": actions.get("article_count_with_outcomes", len(actions.get("by_article", {}))),
        "article_source_index_count": len(source_index.get("articles", [])),
        "open_items": {
            "manifest": manifest.get("open_items", []),
            "warrant": warrant.get("open_items", []),
            "finance_committee": fincom.get("open_items", []),
            "motions": motions.get("open_items", []),
            "actions": actions.get("open_items", []),
            "article_source_index": source_index.get("open_items", []),
        },
    }


def package_readme(summary: dict[str, object], source_path: str) -> str:
    meeting_id = str(summary["meeting_id"])
    decisions = ("\n- [Article decision records](review-data/article-decisions.json)"
                 if summary.get("has_article_decisions") else "")
    return f"""# {meeting_id} Review Artifacts

This directory is a generated review bundle for the {summary.get('town')} moderator toolkit model.

Source meeting workspace: [{source_path}]({quote(source_path)})

## Artifacts

- [Moderator report](report.html)
- [Article briefs](articles/)
- [Markdown moderator packet](moderator-packet.md)
- [Machine-readable review data](review-data/){decisions}
- [Build summary](build-summary.json)

## Coverage

| Measure | Count |
| --- | ---: |
| Manifest sources | {summary['source_count']} |
| Warrant articles | {summary['article_count']} |
| Finance Committee article records | {summary['fincom_article_count']} |
| Motion/amendment records | {summary['motion_count']} |
| Final-action outcome records | {summary['outcome_count']} |
| Articles with outcomes | {summary['articles_with_outcomes']} |

These artifacts are generated drafts. Review open items, source provenance, parsed text, and article-level interpretations against the official source documents before floor use.
"""


def package_meeting(meeting_dir: Path, reports_root: Path) -> tuple[Path, dict[str, object]]:
    summary = artifact_summary(meeting_dir)
    slug = slugify(str(summary["meeting_id"]))
    if not slug:
        raise ValueError("Meeting ID must contain letters or digits.")
    package_dir = reports_root / slug
    reports_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=reports_root) as staging:
        staged = Path(staging) / "bundle"
        write_package(meeting_dir, staged, package_dir, summary)
        previous = Path(staging) / "previous"
        if package_dir.exists():
            package_dir.rename(previous)
        try:
            staged.rename(package_dir)
        except BaseException:
            if previous.exists():
                previous.rename(package_dir)
            raise
    return package_dir, summary


def write_package(meeting_dir: Path, staged: Path, package_dir: Path, summary: dict) -> None:
    articles_dir = staged / "articles"
    articles_dir.mkdir(parents=True)
    warrant = load_json(meeting_dir / "working" / "warrant-articles.json")
    for article in warrant["articles"]:
        filename = article_filename(article)
        source = meeting_dir / "articles" / filename
        if source.is_symlink():
            raise ValueError(f"Article brief is a symlink: {filename}")
        shutil.copy2(source, articles_dir / filename)
    review_data = staged / "review-data"
    review_data.mkdir()
    shutil.copy2(meeting_dir / "manifest.json", review_data / "manifest.json")
    for name in WORKING_ARTIFACTS:
        shutil.copy2(meeting_dir / "working" / name, review_data / name)
    for optional in ("finance-committee-sources.json", "article-decisions.json"):
        artifact = meeting_dir / "working" / optional
        if artifact.is_file():
            shutil.copy2(artifact, review_data / artifact.name)
    summary["has_article_decisions"] = (review_data / "article-decisions.json").is_file()

    report = (meeting_dir / "report.html").read_text(encoding="utf-8")
    report = rebase_report_links(report, meeting_dir, package_dir)
    (staged / "report.html").write_text(report, encoding="utf-8")
    sections = [f"# {summary['meeting_id']} moderator packet"]
    for article in warrant["articles"]:
        sections.append((articles_dir / article_filename(article)).read_text(encoding="utf-8").rstrip())
    (staged / "moderator-packet.md").write_text("\n\n---\n\n".join(sections) + "\n", encoding="utf-8")

    source_path = os.path.relpath(meeting_dir, package_dir).replace(os.sep, "/")
    summary["generated_at"] = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    summary["source_meeting_path"] = source_path
    summary["artifact_files"] = [
        "README.md",
        "report.html",
        "moderator-packet.md",
        "articles/",
        "review-data/",
        "build-summary.json",
    ]
    write_json(staged / "build-summary.json", summary)
    (staged / "README.md").write_text(package_readme(summary, source_path), encoding="utf-8")


def write_index(reports_root: Path, town_name: str, packages: list[tuple[Path, dict[str, object]]]) -> None:
    lines = [
        f"# {town_name} Meeting Review Artifacts",
        "",
        "This directory is the reference layout for town-specific toolkit output. Each meeting instance has a self-contained review bundle of generated reports, article briefs, and machine-readable derived data; official source documents remain in the source meeting workspace.",
        "",
        "## Meetings",
        "",
    ]
    for package_dir, summary in packages:
        lines.append(
            f"- [{summary['meeting_id']}]({package_dir.name}/): "
            f"{summary['article_count']} articles, {summary['motion_count']} motion records, "
            f"{summary['articles_with_outcomes']} articles with parsed outcomes."
        )
    lines.extend(
        [
            "",
            "## Layout Contract",
            "",
            "- `report.html`: moderator-facing meeting report.",
            "- `articles/`: generated Markdown article briefs.",
            "- `review-data/`: manifest plus normalized parser outputs used by the report.",
            "- `build-summary.json`: coverage counts, open items, provenance pointer, and generation timestamp.",
            "- Official source files are not duplicated into this directory; report links point back to the corresponding source meeting workspace.",
            "",
        ]
    )
    reports_root.mkdir(parents=True, exist_ok=True)
    (reports_root / "README.md").write_text("\n".join(lines), encoding="utf-8")


def meeting_dirs(args: argparse.Namespace) -> list[Path]:
    roots = ([Path(args.meetings_root)] if args.meetings_root is not None else
             [Path("data/meetings"), Path("data/towns") / args.town_id / "meetings"])
    selected = set(args.meeting or [])
    candidates = [
        path for root in roots if root.is_dir()
        for path in sorted(root.iterdir()) if (path / "manifest.json").is_file()
    ]
    result = []
    for path in candidates:
        manifest = load_json(path / "manifest.json")
        meeting_id = str(manifest.get("meeting_id", path.name))
        identifiers = {meeting_id, *manifest.get("meeting_aliases", [])}
        if selected and selected.isdisjoint(identifiers):
            continue
        if str(manifest.get("town", "")).casefold() != args.town_name.casefold():
            continue
        result.append(path)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--town-id", required=True, help="Filesystem-safe town id, such as 'natick'.")
    parser.add_argument("--town-name", required=True, help="Town name as recorded in meeting manifests.")
    parser.add_argument("--meetings-root", help="Defaults to data/meetings and the town's meetings directory.")
    parser.add_argument("--reports-root", help="Defaults to data/towns/<town-id>/reports.")
    parser.add_argument("--meeting", action="append", help="Only build this meeting id; may be repeated.")
    parser.add_argument("--package-only", action="store_true", help="Package existing artifacts without rerunning parsers.")
    args = parser.parse_args()

    repo_root = Path.cwd()
    reports_root = Path(args.reports_root or f"data/towns/{args.town_id}/reports")
    meetings = meeting_dirs(args)
    if not meetings:
        parser.error("no matching meeting manifests found")

    slugs = [slugify(str(load_json(path / "manifest.json").get("meeting_id", path.name))) for path in meetings]
    if not all(slugs) or len(set(slugs)) != len(slugs):
        parser.error("meeting IDs must produce distinct, nonempty report directory names")

    packages = []
    for meeting_dir in meetings:
        if not args.package_only:
            rebuild_meeting(repo_root, meeting_dir)
        package_dir, summary = package_meeting(meeting_dir, reports_root)
        packages.append((package_dir, summary))
        print(f"Packaged {summary['meeting_id']} -> {package_dir}")
    write_index(reports_root, args.town_name, packages)
    print(f"Wrote town report index: {reports_root / 'README.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
