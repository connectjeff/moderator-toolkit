#!/usr/bin/env python3
"""Build derived Natick Town Meeting history notes from read-only working files."""

from __future__ import annotations

import argparse
import json
import os
import re
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree


DEFAULT_SOURCE_CONFIG = Path(
    os.environ.get(
        "MODERATOR_TOOLKIT_NATICK_HISTORY_CONFIG",
        "config/natick-history-sources.local.json",
    )
)

SUPPORTED_EXTENSIONS = {
    ".csv",
    ".docx",
    ".gdoc",
    ".gsheet",
    ".gslides",
    ".pdf",
    ".pptx",
    ".txt",
    ".xlsx",
}

SOURCE_KIND_PATTERNS = {
    "warrant": ("warrant",),
    "recommendation_book": ("recommendation book", "recommendation_book", "rec book"),
    "article_writeup": ("writeup", "write-up", "article_writeup", "article write"),
    "motion": ("motion",),
    "amendment": ("amendment",),
    "presentation": ("presentation", "slides", "powerpoint", "ppt"),
    "agenda": ("agenda",),
    "minutes_or_transcript": ("minute", "transcript"),
    "questionnaire": ("questionnaire", "questions", "response"),
    "vote_or_action": ("vote", "voting", "action", "result"),
    "rules_or_decorum": ("rule", "decorum", "policy", "norm", "orientation", "handbook"),
    "financial_material": ("budget", "capital", "debt", "tax", "appropriation", "finance"),
}

TOPIC_PATTERNS = {
    "budget and finance": (
        "budget",
        "capital",
        "stabilization",
        "opeb",
        "debt",
        "appropriation",
        "unpaid bill",
        "collective bargaining",
        "revolving",
        "enterprise fund",
        "tax",
    ),
    "zoning and land use": (
        "zoning",
        "bylaw",
        "site plan",
        "flood",
        "street acceptance",
        "accessory dwelling",
        "sign",
        "corridor",
        "district",
        "earth",
    ),
    "schools and education": (
        "school",
        "education",
        "keefe",
        "nps",
        "memorial elementary",
        "bus",
    ),
    "community preservation and facilities": (
        "community preservation",
        "cpa",
        "open space",
        "historic",
        "recreation",
        "field",
        "facility",
    ),
    "governance and committees": (
        "committee",
        "charter",
        "select board",
        "personnel",
        "hybrid town meeting",
        "town meeting time",
        "appointment",
    ),
    "procedural floor management": (
        "motion",
        "amendment",
        "substitute",
        "referral",
        "reconsider",
        "postpone",
        "consent",
        "procedural",
    ),
}

PROCEDURAL_PATTERNS = {
    "amendments": ("amendment", "amended"),
    "substitute motions": ("substitute motion",),
    "referrals": ("referral", "refer to", "refer"),
    "procedural motions": ("procedural motion", "move article", "take out of order"),
    "reconsideration": ("reconsider", "reconsideration"),
    "indefinite postponement": ("indefinite postponement", "postpone indefinitely"),
    "consent handling": ("consent agenda", "passed by consent", "consent"),
    "debate and decorum": ("debate", "decorum", "out of order", "point of order", "scope"),
}

ARTICLE_RE = re.compile(r"\barticles?\s*#?\s*([0-9]{1,3}[A-Za-z]?)\b", re.IGNORECASE)
ARTICLE_SHORT_RE = re.compile(r"\bart\.?\s*#?\s*([0-9]{1,3}[A-Za-z]?)\b", re.IGNORECASE)


def load_source_config(config_path: Path) -> tuple[list[Path], dict[str, Path]]:
    """Load machine-local, read-only Natick history source paths."""
    if not config_path.exists():
        raise FileNotFoundError(
            f"history source configuration not found: {config_path}. "
            "Copy config/natick-history-sources.example.json to a local config file "
            "and set paths for this computer."
        )
    payload = json.loads(config_path.read_text(encoding="utf-8"))
    raw_meetings = payload.get("meetings")
    if not isinstance(raw_meetings, dict) or not raw_meetings:
        raise ValueError(f"{config_path} must contain a non-empty 'meetings' object")
    meetings = {
        str(meeting_id): Path(str(source_path)).expanduser()
        for meeting_id, source_path in raw_meetings.items()
        if str(source_path).strip()
    }
    roots = [Path(str(path)).expanduser() for path in payload.get("source_roots", [])]
    return roots, meetings


@dataclass
class SourceRecord:
    path: Path
    relative_path: str
    suffix: str
    size: int
    kinds: list[str]
    articles: list[str]
    topics: list[str]
    procedural_signals: list[str]
    extracted_chars: int
    text_available: bool


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")


def article_sort_key(article_id: str) -> tuple[int, str]:
    match = re.fullmatch(r"([0-9]+)([A-Za-z]?)", article_id)
    if not match:
        return (9999, article_id)
    return (int(match.group(1)), match.group(2).casefold())


def meeting_sort_key(meeting_id: str) -> tuple[int, int, str]:
    year_text, _, session = meeting_id.partition(" ")
    session_order = {"SATM": 0, "FATM": 1, "STM": 2}
    try:
        year = int(year_text)
    except ValueError:
        year = 9999
    return (year, session_order.get(session, 99), session)


def read_docx_text(path: Path, limit: int) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except Exception:
        return ""
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError:
        return ""
    texts = []
    for node in root.iter():
        if node.tag.endswith("}t") and node.text:
            texts.append(node.text)
            if sum(len(part) for part in texts) > limit:
                break
    return normalize_space(" ".join(texts))[:limit]


def read_pdf_text(path: Path, limit: int) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        return ""
    try:
        reader = PdfReader(str(path))
    except Exception:
        return ""
    chunks = []
    total = 0
    for page in reader.pages[:8]:
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        if text:
            chunks.append(text)
            total += len(text)
        if total >= limit:
            break
    return normalize_space(" ".join(chunks))[:limit]


def read_google_stub(path: Path, limit: int) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except Exception:
        return ""


def extract_text(path: Path, limit: int) -> str:
    if limit <= 0:
        return ""
    suffix = path.suffix.casefold()
    if suffix == ".docx":
        return read_docx_text(path, limit)
    if suffix == ".pdf":
        return read_pdf_text(path, limit)
    if suffix in {".gdoc", ".gsheet", ".gslides", ".txt", ".csv"}:
        return read_google_stub(path, limit)
    return ""


def classify_kinds(value: str) -> list[str]:
    lowered = value.casefold()
    kinds = [kind for kind, patterns in SOURCE_KIND_PATTERNS.items() if any(pattern in lowered for pattern in patterns)]
    return kinds or ["other"]


def classify_topics(value: str) -> list[str]:
    lowered = value.casefold()
    return [topic for topic, patterns in TOPIC_PATTERNS.items() if any(pattern in lowered for pattern in patterns)]


def classify_procedural(value: str) -> list[str]:
    lowered = value.casefold()
    return [signal for signal, patterns in PROCEDURAL_PATTERNS.items() if any(pattern in lowered for pattern in patterns)]


def article_ids(value: str) -> list[str]:
    found = {match.group(1).upper() for match in ARTICLE_RE.finditer(value)}
    found.update(match.group(1).upper() for match in ARTICLE_SHORT_RE.finditer(value))
    return sorted(found, key=article_sort_key)


def discover_sources(meeting_dir: Path, text_limit: int) -> list[SourceRecord]:
    records = []
    for path in sorted(meeting_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part.startswith(".") for part in path.parts):
            continue
        suffix = path.suffix.casefold()
        if suffix not in SUPPORTED_EXTENSIONS:
            continue
        try:
            size = path.stat().st_size
        except OSError:
            size = 0
        relative = str(path.relative_to(meeting_dir))
        file_text = extract_text(path, text_limit)
        combined = f"{relative} {file_text}"
        records.append(
            SourceRecord(
                path=path,
                relative_path=relative,
                suffix=suffix,
                size=size,
                kinds=classify_kinds(combined),
                articles=article_ids(combined),
                topics=classify_topics(combined),
                procedural_signals=classify_procedural(combined),
                extracted_chars=len(file_text),
                text_available=bool(file_text),
            )
        )
    return records


def compact_counter(counter: Counter[str], limit: int = 8) -> str:
    if not counter:
        return "None identified"
    return ", ".join(f"{key} ({value})" for key, value in counter.most_common(limit))


def top_records(records: list[SourceRecord], limit: int = 8) -> list[SourceRecord]:
    return sorted(records, key=lambda record: (len(record.kinds), record.size), reverse=True)[:limit]


def source_label(record: SourceRecord) -> str:
    return f"`{record.relative_path}`"


def meeting_summary(meeting_id: str, records: list[SourceRecord]) -> str:
    kind_counts = Counter(kind for record in records for kind in record.kinds)
    topic_counts = Counter(topic for record in records for topic in record.topics)
    procedural_counts = Counter(signal for record in records for signal in record.procedural_signals)
    article_count = len({article for record in records for article in record.articles})
    article_phrase = "article-number reference" if article_count == 1 else "article-number references"
    pieces = [
        f"{meeting_id} has {len(records)} indexed working-file sources, with {article_count} {article_phrase} inferred from file names, folder names, or optional extracted text.",
    ]
    if topic_counts:
        pieces.append(f"Dominant topics: {compact_counter(topic_counts, 4)}.")
    if procedural_counts:
        pieces.append(f"Procedural signals: {compact_counter(procedural_counts, 4)}.")
    if kind_counts:
        pieces.append(f"Source types: {compact_counter(kind_counts, 5)}.")
    return " ".join(pieces)


def article_table(records: list[SourceRecord]) -> str:
    by_article: dict[str, list[SourceRecord]] = defaultdict(list)
    for record in records:
        for article in record.articles:
            by_article[article].append(record)
    if not by_article:
        return "No article-numbered source records were inferred from this folder.\n"
    lines = [
        "| Article | Source Count | Topics | Procedural Signals | Representative Sources |",
        "| --- | ---: | --- | --- | --- |",
    ]
    for article in sorted(by_article, key=article_sort_key):
        article_records = by_article[article]
        topics = Counter(topic for record in article_records for topic in record.topics)
        signals = Counter(signal for record in article_records for signal in record.procedural_signals)
        reps = "<br>".join(source_label(record) for record in top_records(article_records, 4))
        lines.append(
            f"| {article} | {len(article_records)} | {compact_counter(topics, 4)} | {compact_counter(signals, 4)} | {reps} |"
        )
    return "\n".join(lines) + "\n"


def source_inventory_table(records: list[SourceRecord]) -> str:
    kind_counts = Counter(kind for record in records for kind in record.kinds)
    suffix_counts = Counter(record.suffix or "[none]" for record in records)
    lines = [
        "| Measure | Value |",
        "| --- | --- |",
        f"| Indexed files | {len(records)} |",
        f"| Files with extractable local text | {sum(1 for record in records if record.text_available)} |",
        f"| File extensions | {compact_counter(suffix_counts, 10)} |",
        f"| Source categories | {compact_counter(kind_counts, 12)} |",
    ]
    return "\n".join(lines) + "\n"


def procedural_section(records: list[SourceRecord]) -> str:
    signals: dict[str, list[SourceRecord]] = defaultdict(list)
    for record in records:
        for signal in record.procedural_signals:
            signals[signal].append(record)
    if not signals:
        return "No procedural or decorum signals were identified by keyword in this meeting folder.\n"
    lines = []
    for signal in sorted(signals):
        signal_records = signals[signal]
        lines.append(f"### {signal.title()}")
        lines.append("")
        lines.append(f"Evidence count: {len(signal_records)} source record(s).")
        lines.append("")
        for record in top_records(signal_records, 6):
            article_text = f" Articles: {', '.join(record.articles)}." if record.articles else ""
            lines.append(f"- {source_label(record)}.{article_text}")
        lines.append("")
    return "\n".join(lines)


def theme_section(records: list[SourceRecord]) -> str:
    topics: dict[str, list[SourceRecord]] = defaultdict(list)
    for record in records:
        for topic in record.topics:
            topics[topic].append(record)
    if not topics:
        return "No topic themes were identified by keyword in this meeting folder.\n"
    lines = []
    for topic, topic_records in sorted(topics.items(), key=lambda item: (-len(item[1]), item[0])):
        article_refs = sorted({article for record in topic_records for article in record.articles}, key=article_sort_key)
        article_text = ", ".join(article_refs[:12]) if article_refs else "not article-numbered"
        lines.append(f"- **{topic.title()}**: {len(topic_records)} source record(s); article references: {article_text}.")
    return "\n".join(lines) + "\n"


def write_meeting_markdown(output_dir: Path, meeting_id: str, source_dir: Path, records: list[SourceRecord]) -> None:
    out = output_dir / f"{slugify(meeting_id)}.md"
    md = f"""# {meeting_id} Historical Research Notes

Source folder: `{source_dir}`

Read-only status: The source folder is treated as read-only. This file is a derived research note generated from file names, folder structure, and optional local text extraction where enabled. It does not copy source files into the toolkit.

Confidence: `research draft`

Extraction mode: `filename and folder analysis` unless the manifest reports files with extractable local text.

## Meeting-Level Summary

{meeting_summary(meeting_id, records)}

## Evidence Coverage

{source_inventory_table(records)}

## Major Themes

{theme_section(records)}

## Article And Motion Map

{article_table(records)}

## Procedural, Tradition, And Decorum Signals

{procedural_section(records)}
## Moderator Toolkit Uses

- Use these notes as Natick-specific examples of past article handling, source organization, procedural motion patterns, and amendment/referral history.
- Treat each signal as a research lead until reviewed against the underlying source file and any official final action.
- Do not generalize Natick practices to another town unless that town supplies its own historical evidence and local rules.
- When adapting the toolkit for another town, prompt the moderator to provide a comparable read-only body of past warrants, motions, presentations, minutes, debate materials, and action reports.

## Review Gaps

- Google Docs/Sheets/Slides shortcut files may require authenticated export before their full contents can be summarized.
- Some PDFs may not have extractable text and may require OCR or manual review.
- This pass infers article links from file names and text mentions; reviewer confirmation is required before treating the article map as complete.
"""
    out.write_text(md, encoding="utf-8")


def write_index(output_dir: Path, manifest: dict[str, object], summaries: dict[str, str]) -> None:
    lines = [
        "# Natick Historical Town Meeting Research Set",
        "",
        "This folder contains derived Markdown research notes from the Natick Moderator / Finance Committee working-file history. Source folders are treated as read-only and are not copied into this repository.",
        "",
        "Scope: Natick only. Other towns adopting the toolkit should provide their own read-only body of past meeting files so the toolkit can build a comparable local history.",
        "",
        "## Source Policy",
        "",
        "- Source folders remain outside the repository.",
        "- Generated notes are research drafts and should be checked against source files before floor use.",
        "- Natick traditions and moderator expectations should not be applied to another town without that town's own historical evidence and rules.",
        "",
        "## Meetings",
        "",
    ]
    for meeting_id in sorted(summaries, key=meeting_sort_key):
        lines.append(f"- [{meeting_id}]({slugify(meeting_id)}.md): {summaries[meeting_id]}")
    lines.extend(
        [
            "",
            "## Manifest",
            "",
            "A machine-readable source manifest is available at `source-manifest.json`.",
            "",
        ]
    )
    (output_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
    (output_dir / "source-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def build(
    output_dir: Path,
    text_limit: int,
    source_roots: list[Path],
    meeting_folders: dict[str, Path],
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, object] = {
        "source_roots": sorted({str(path) for path in source_roots}),
        "read_only": True,
        "scope": "Natick historical example only",
        "meetings": [],
    }
    summaries = {}
    for meeting_id, source_dir in meeting_folders.items():
        if not source_dir.exists():
            continue
        records = discover_sources(source_dir, text_limit)
        write_meeting_markdown(output_dir, meeting_id, source_dir, records)
        summaries[meeting_id] = meeting_summary(meeting_id, records)
        manifest["meetings"].append(
            {
                "meeting_id": meeting_id,
                "source_dir": str(source_dir),
                "indexed_files": len(records),
                "files_with_extractable_text": sum(1 for record in records if record.text_available),
                "article_reference_count": len({article for record in records for article in record.articles}),
                "output": f"{slugify(meeting_id)}.md",
            }
        )
    write_index(output_dir, manifest, summaries)
    print(f"Wrote Natick history research set: {output_dir}")
    print(f"Meetings indexed: {len(summaries)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="data/towns/natick/history")
    parser.add_argument(
        "--source-config",
        default=str(DEFAULT_SOURCE_CONFIG),
        help="Local JSON file mapping meeting ids to read-only source folders.",
    )
    parser.add_argument(
        "--text-limit",
        type=int,
        default=0,
        help="Optional per-file extraction character limit. Defaults to 0 so synced Drive source files remain lightweight to scan.",
    )
    args = parser.parse_args()
    try:
        source_roots, meeting_folders = load_source_config(Path(args.source_config))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    build(Path(args.output_dir), args.text_limit, source_roots, meeting_folders)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
