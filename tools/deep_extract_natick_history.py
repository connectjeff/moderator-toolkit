#!/usr/bin/env python3
"""Deep extract Natick historical Town Meeting working files.

The job treats the synced Google Drive source tree as read-only. It writes
derived text, source records, meeting notes, and a resumable status file under
the repository.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import time
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree

from build_natick_history_research import (
    DEFAULT_SOURCE_CONFIG,
    PROCEDURAL_PATTERNS,
    SOURCE_KIND_PATTERNS,
    SUPPORTED_EXTENSIONS,
    TOPIC_PATTERNS,
    article_ids,
    article_sort_key,
    classify_kinds,
    classify_procedural,
    classify_topics,
    compact_counter,
    meeting_sort_key,
    load_source_config,
    normalize_space,
    slugify,
)


DEFAULT_OUTPUT_DIR = Path("data/towns/natick/history/deep-extraction")

PATH_ARTICLE_PAIR_RE = re.compile(
    r"\barticles?\s*#?\s*([0-9]{1,3}[A-Za-z]?)\s*(?:&|and)\s*([0-9]{1,3}[A-Za-z]?)\b",
    re.IGNORECASE,
)
PATH_ARTICLE_SINGLE_RE = re.compile(r"\barticles?\s*#?\s*([0-9]{1,3}[A-Za-z]?)\b", re.IGNORECASE)


@dataclass
class ExtractionResult:
    status: str
    text: str
    method: str
    notes: list[str]


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def short_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]


def article_ids_from_source_path(relative_path: str) -> list[str]:
    """Infer warrant article ids from path components, avoiding bylaw article refs."""
    found: set[str] = set()
    for raw_part in Path(relative_path).parts:
        part = raw_part.replace("_", " ").replace("-", " ")
        lowered = part.casefold()
        for match in PATH_ARTICLE_PAIR_RE.finditer(part):
            found.add(match.group(1).upper())
            found.add(match.group(2).upper())
        single_matches = list(PATH_ARTICLE_SINGLE_RE.finditer(part))
        if not single_matches:
            continue
        if "bylaw article" in lowered and len(single_matches) > 1:
            found.add(single_matches[0].group(1).upper())
            continue
        for match in single_matches:
            found.add(match.group(1).upper())
    return sorted(found, key=article_sort_key)


def safe_read_text(path: Path, limit: int | None = None) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""
    if limit is not None:
        return text[:limit]
    return text


def xml_texts(root: ElementTree.Element) -> list[str]:
    texts: list[str] = []
    for node in root.iter():
        if node.tag.endswith("}t") and node.text:
            texts.append(node.text)
    return texts


def extract_docx(path: Path) -> ExtractionResult:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
        root = ElementTree.fromstring(xml)
    except Exception as exc:
        return ExtractionResult("error", "", "docx-xml", [f"DOCX extraction failed: {exc}"])
    text = normalize_space(" ".join(xml_texts(root)))
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "docx-xml", [])


def extract_pptx(path: Path) -> ExtractionResult:
    try:
        with zipfile.ZipFile(path) as archive:
            slide_names = sorted(name for name in archive.namelist() if name.startswith("ppt/slides/slide") and name.endswith(".xml"))
            chunks = []
            for name in slide_names:
                root = ElementTree.fromstring(archive.read(name))
                text = normalize_space(" ".join(xml_texts(root)))
                if text:
                    chunks.append(f"{Path(name).stem}: {text}")
    except Exception as exc:
        return ExtractionResult("error", "", "pptx-xml", [f"PPTX extraction failed: {exc}"])
    text = "\n\n".join(chunks)
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "pptx-xml", [])


def extract_xlsx(path: Path) -> ExtractionResult:
    try:
        with zipfile.ZipFile(path) as archive:
            shared_strings = read_xlsx_shared_strings(archive)
            sheet_names = sorted(name for name in archive.namelist() if name.startswith("xl/worksheets/sheet") and name.endswith(".xml"))
            chunks = []
            for sheet_name in sheet_names:
                rows = read_xlsx_sheet(archive, sheet_name, shared_strings)
                if not rows:
                    continue
                chunks.append(f"{Path(sheet_name).stem}")
                for row in rows[:2000]:
                    chunks.append("\t".join(row))
    except Exception as exc:
        return ExtractionResult("error", "", "xlsx-xml", [f"XLSX extraction failed: {exc}"])
    text = normalize_space("\n".join(chunks))
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "xlsx-xml", [])


def read_xlsx_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    try:
        root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
    except Exception:
        return []
    return [normalize_space(" ".join(xml_texts(item))) for item in root]


def read_xlsx_sheet(archive: zipfile.ZipFile, sheet_name: str, shared_strings: list[str]) -> list[list[str]]:
    root = ElementTree.fromstring(archive.read(sheet_name))
    rows: list[list[str]] = []
    for row in root.iter():
        if not row.tag.endswith("}row"):
            continue
        values = []
        for cell in row:
            if not cell.tag.endswith("}c"):
                continue
            cell_type = cell.attrib.get("t", "")
            value = ""
            for child in cell:
                if child.tag.endswith("}v") and child.text is not None:
                    value = child.text
                    break
                if child.tag.endswith("}is"):
                    value = normalize_space(" ".join(xml_texts(child)))
                    break
            if cell_type == "s" and value.isdigit():
                index = int(value)
                value = shared_strings[index] if 0 <= index < len(shared_strings) else value
            values.append(value)
        if any(values):
            rows.append(values)
    return rows


def extract_csv(path: Path) -> ExtractionResult:
    try:
        with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
            reader = csv.reader(handle)
            rows = ["\t".join(row) for _, row in zip(range(2000), reader)]
    except Exception as exc:
        return ExtractionResult("error", "", "csv", [f"CSV extraction failed: {exc}"])
    text = normalize_space("\n".join(rows))
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "csv", [])


def extract_google_stub(path: Path) -> ExtractionResult:
    text = safe_read_text(path)
    notes = ["Google Workspace shortcut/stub; full document export may require authenticated Google Drive access."]
    try:
        payload = json.loads(text)
    except Exception:
        payload = None
    if isinstance(payload, dict):
        values = []
        for key in ("name", "url", "doc_id", "resource_key", "email"):
            if payload.get(key):
                values.append(f"{key}: {payload[key]}")
        text = "\n".join(values) or text
    status = "metadata_only" if text else "no_extractable_text"
    return ExtractionResult(status, text, "google-workspace-stub", notes)


def extract_pdf_with_pypdf(path: Path) -> ExtractionResult:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:
        return ExtractionResult("unavailable", "", "pypdf", [f"pypdf unavailable: {exc}"])
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        return ExtractionResult("error", "", "pypdf", [f"PDF open failed: {exc}"])
    chunks = []
    errors = []
    for index, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:
            errors.append(f"Page {index} extraction failed: {exc}")
            text = ""
        if text.strip():
            chunks.append(f"[Page {index}]\n{normalize_space(text)}")
    text = "\n\n".join(chunks)
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "pypdf", errors)


def extract_pdf_with_pdftotext(path: Path) -> ExtractionResult:
    try:
        completed = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            check=False,
            capture_output=True,
            text=True,
            timeout=180,
        )
    except FileNotFoundError:
        return ExtractionResult("unavailable", "", "pdftotext", ["pdftotext unavailable."])
    except Exception as exc:
        return ExtractionResult("error", "", "pdftotext", [f"pdftotext failed: {exc}"])
    text = normalize_space(completed.stdout)
    notes = []
    if completed.stderr.strip():
        notes.append(completed.stderr.strip()[:1000])
    if completed.returncode != 0 and not text:
        return ExtractionResult("error", "", "pdftotext", notes or [f"pdftotext exited {completed.returncode}."])
    status = "extracted" if text else "no_extractable_text"
    return ExtractionResult(status, text, "pdftotext", notes)


def extract_pdf(path: Path) -> ExtractionResult:
    first = extract_pdf_with_pypdf(path)
    if first.text:
        return first
    second = extract_pdf_with_pdftotext(path)
    if second.text:
        second.notes = first.notes + second.notes
        return second
    notes = first.notes + second.notes
    status = "no_extractable_text" if "no_extractable_text" in {first.status, second.status} else first.status
    return ExtractionResult(status, "", "pypdf;pdftotext", notes)


def extract_file(path: Path) -> ExtractionResult:
    suffix = path.suffix.casefold()
    if suffix == ".pdf":
        return extract_pdf(path)
    if suffix == ".docx":
        return extract_docx(path)
    if suffix == ".pptx":
        return extract_pptx(path)
    if suffix == ".xlsx":
        return extract_xlsx(path)
    if suffix == ".csv":
        return extract_csv(path)
    if suffix == ".txt":
        text = safe_read_text(path)
        return ExtractionResult("extracted" if text else "no_extractable_text", normalize_space(text), "text", [])
    if suffix in {".gdoc", ".gsheet", ".gslides"}:
        return extract_google_stub(path)
    return ExtractionResult("unsupported", "", "unsupported", [])


def discover_sources(meeting_dir: Path) -> list[Path]:
    paths = []
    for path in sorted(meeting_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part.startswith(".") for part in path.relative_to(meeting_dir).parts):
            continue
        if path.suffix.casefold() not in SUPPORTED_EXTENSIONS:
            continue
        paths.append(path)
    return paths


def leading_sentences(text: str, limit: int = 5) -> list[str]:
    cleaned = normalize_space(text)
    if not cleaned:
        return []
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    useful = [sentence for sentence in sentences if len(sentence) >= 40]
    return useful[:limit]


def matching_excerpts(text: str, patterns: dict[str, tuple[str, ...]], limit: int = 6) -> dict[str, list[str]]:
    excerpts: dict[str, list[str]] = defaultdict(list)
    if not text:
        return excerpts
    sentences = re.split(r"(?<=[.!?])\s+", normalize_space(text))
    for sentence in sentences:
        lowered = sentence.casefold()
        for label, terms in patterns.items():
            if len(excerpts[label]) >= limit:
                continue
            if any(term in lowered for term in terms):
                excerpts[label].append(sentence[:500])
    return dict(excerpts)


def source_meaning(relative_path: str, text: str, kinds: list[str], topics: list[str], signals: list[str]) -> list[str]:
    notes = []
    if "warrant" in kinds:
        notes.append("Likely warrant or warrant-support source; use to confirm the article language placed before Town Meeting.")
    if "recommendation_book" in kinds:
        notes.append("Likely Finance Committee recommendation material; use to confirm committee vote, discussion, and stated rationale.")
    if "motion" in kinds or "amendment" in kinds:
        notes.append("Likely floor motion or amendment material; use to confirm exact motion text and procedural posture.")
    if "presentation" in kinds:
        notes.append("Likely sponsor or committee presentation material; use as context for what was presented to members.")
    if "minutes_or_transcript" in kinds or "vote_or_action" in kinds:
        notes.append("Likely outcome record; use to confirm final action, vote result, or debate chronology.")
    if signals:
        notes.append(f"Procedural review lead: {', '.join(signals)}.")
    if topics:
        notes.append(f"Topic review lead: {', '.join(topics)}.")
    if not notes:
        notes.append("General working-file source; reviewer should inspect before assigning procedural significance.")
    if not text and relative_path:
        notes.append("No full text was extracted; conclusions are limited to file and folder metadata.")
    return notes


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_status(path: Path) -> dict[str, object]:
    if not path.exists():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return loaded if isinstance(loaded, dict) else {}


def relative_source_path(path: Path, meeting_dir: Path) -> str:
    return str(path.relative_to(meeting_dir))


def process_source(path: Path, meeting_id: str, meeting_dir: Path, meeting_output_dir: Path, force: bool) -> dict[str, object]:
    relative_path = relative_source_path(path, meeting_dir)
    source_hash = sha256_file(path)
    text_name = f"{short_hash(relative_path)}-{slugify(Path(relative_path).stem)[:80]}.txt"
    text_path = meeting_output_dir / "extracted-text" / text_name
    record_path = meeting_output_dir / "source-records" / f"{short_hash(relative_path)}.json"
    existing = load_status(record_path)
    if existing and existing.get("sha256") == source_hash and not force:
        return existing

    result = extract_file(path)
    combined = f"{relative_path} {result.text}"
    kinds = classify_kinds(relative_path)
    topics = classify_topics(combined)
    signals = classify_procedural(combined)
    articles = article_ids_from_source_path(relative_path)
    content_article_mentions = article_ids(result.text)

    if result.text:
        write_text(text_path, result.text)
        text_output = str(text_path)
    else:
        text_output = ""

    record = {
        "meeting_id": meeting_id,
        "source_path": str(path),
        "relative_path": relative_path,
        "suffix": path.suffix.casefold(),
        "size": path.stat().st_size,
        "sha256": source_hash,
        "status": result.status,
        "extraction_method": result.method,
        "extracted_chars": len(result.text),
        "extracted_text": text_output,
        "articles": articles,
        "content_article_mentions": content_article_mentions,
        "source_kinds": kinds,
        "topics": topics,
        "procedural_signals": signals,
        "meaning_notes": source_meaning(relative_path, result.text, kinds, topics, signals),
        "opening_excerpt": leading_sentences(result.text, 4),
        "topic_excerpts": matching_excerpts(result.text, TOPIC_PATTERNS, 3),
        "procedural_excerpts": matching_excerpts(result.text, PROCEDURAL_PATTERNS, 3),
        "extractor_notes": result.notes,
        "processed_at": utc_now(),
    }
    write_json(record_path, record)
    return record


def meeting_readme(meeting_id: str, source_dir: Path, records: list[dict[str, object]]) -> str:
    kind_counts = Counter(kind for record in records for kind in record.get("source_kinds", []))
    topic_counts = Counter(topic for record in records for topic in record.get("topics", []))
    signal_counts = Counter(signal for record in records for signal in record.get("procedural_signals", []))
    status_counts = Counter(str(record.get("status", "unknown")) for record in records)
    article_records: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record in records:
        for article in record.get("articles", []):
            article_records[str(article)].append(record)

    lines = [
        f"# {meeting_id} Deep Historical Extraction",
        "",
        f"Source folder: `{source_dir}`",
        "",
        "Read-only source status: source files stay in the synced Google Drive folder and are not copied into this repository.",
        "",
        "Confidence: `research draft` until checked against the source records and official final actions.",
        "",
        "## Extraction Coverage",
        "",
        "| Measure | Value |",
        "| --- | --- |",
        f"| Sources processed | {len(records)} |",
        f"| Extraction statuses | {compact_counter(status_counts, 10)} |",
        f"| Source categories | {compact_counter(kind_counts, 12)} |",
        f"| Topic signals | {compact_counter(topic_counts, 12)} |",
        f"| Procedural signals | {compact_counter(signal_counts, 12)} |",
        "",
        "## Article Record",
        "",
    ]
    if article_records:
        lines.extend(
            [
                "| Article | Sources | Topic Signals | Procedural Signals | Key Source Records |",
                "| --- | ---: | --- | --- | --- |",
            ]
        )
        for article in sorted(article_records, key=article_sort_key):
            article_set = article_records[article]
            topics = Counter(topic for record in article_set for topic in record.get("topics", []))
            signals = Counter(signal for record in article_set for signal in record.get("procedural_signals", []))
            key_records = "<br>".join(
                f"[{Path(str(record.get('relative_path'))).name}](source-records/{short_hash(str(record.get('relative_path')))}.json)"
                for record in sorted(article_set, key=lambda item: int(item.get("extracted_chars", 0)), reverse=True)[:5]
            )
            lines.append(f"| {article} | {len(article_set)} | {compact_counter(topics, 5)} | {compact_counter(signals, 5)} | {key_records} |")
    else:
        lines.append("No article-numbered records were inferred from extracted text or source paths.")

    lines.extend(
        [
            "",
            "## Procedural And Decorum Leads",
            "",
        ]
    )
    if signal_counts:
        for signal, _ in signal_counts.most_common():
            lines.append(f"### {signal.title()}")
            lines.append("")
            for record in records:
                if signal not in record.get("procedural_signals", []):
                    continue
                relative_path = str(record.get("relative_path", ""))
                articles = ", ".join(str(article) for article in record.get("articles", [])) or "not article-numbered"
                lines.append(f"- `{relative_path}`; articles: {articles}; status: `{record.get('status')}`.")
            lines.append("")
    else:
        lines.append("No procedural or decorum signals were identified in this meeting's extracted records.")
        lines.append("")

    lines.extend(
        [
            "## Review Notes",
            "",
            "- Treat these notes as an extraction record, not a final historical finding.",
            "- `metadata_only`, `no_extractable_text`, and `error` records require manual review, authenticated export, OCR, or source replacement.",
            "- Use exact source record JSON and extracted text paths for traceability before relying on a prior-practice example.",
            "",
        ]
    )
    return "\n".join(lines)


def write_meeting_outputs(output_dir: Path, meeting_id: str, source_dir: Path, records: list[dict[str, object]]) -> None:
    meeting_output_dir = output_dir / slugify(meeting_id)
    write_json(meeting_output_dir / "source-records.json", records)
    write_text(meeting_output_dir / "README.md", meeting_readme(meeting_id, source_dir, records))


def write_status(status_path: Path, status: dict[str, object]) -> None:
    status["updated_at"] = utc_now()
    write_json(status_path, status)


def reverse_chronological_meetings(meeting_folders: dict[str, Path]) -> list[tuple[str, Path]]:
    return sorted(meeting_folders.items(), key=lambda item: meeting_sort_key(item[0]), reverse=True)


def run(args: argparse.Namespace) -> int:
    output_dir = Path(args.output_dir)
    status_path = output_dir / "status.json"
    output_dir.mkdir(parents=True, exist_ok=True)

    _, meeting_folders = load_source_config(Path(args.source_config))
    meetings = reverse_chronological_meetings(meeting_folders)
    if args.meeting:
        requested = set(args.meeting)
        meetings = [(meeting_id, path) for meeting_id, path in meetings if meeting_id in requested]
    if args.meeting_limit:
        meetings = meetings[: args.meeting_limit]

    total_files = 0
    meeting_sources: dict[str, list[Path]] = {}
    for meeting_id, source_dir in meetings:
        if not source_dir.exists():
            meeting_sources[meeting_id] = []
            continue
        sources = discover_sources(source_dir)
        meeting_sources[meeting_id] = sources
        total_files += len(sources)

    status: dict[str, object] = {
        "job": "deep_extract_natick_history",
        "source_policy": "read-only synced Google Drive source; derived artifacts only",
        "order": "reverse chronological",
        "started_at": utc_now(),
        "state": "running",
        "meetings_requested": [meeting_id for meeting_id, _ in meetings],
        "total_files": total_files,
        "processed_files": 0,
        "current_meeting": "",
        "current_source": "",
        "output_dir": str(output_dir),
    }
    write_status(status_path, status)

    processed = 0
    for meeting_id, source_dir in meetings:
        meeting_output_dir = output_dir / slugify(meeting_id)
        source_paths = meeting_sources[meeting_id]
        records: list[dict[str, object]] = []
        status["current_meeting"] = meeting_id
        status["current_source"] = ""
        status["meeting_file_count"] = len(source_paths)
        write_status(status_path, status)

        for source_path in source_paths:
            relative_path = relative_source_path(source_path, source_dir)
            status["current_source"] = relative_path
            write_status(status_path, status)
            try:
                record = process_source(source_path, meeting_id, source_dir, meeting_output_dir, args.force)
            except Exception as exc:
                record = {
                    "meeting_id": meeting_id,
                    "source_path": str(source_path),
                    "relative_path": relative_path,
                    "status": "error",
                    "extractor_notes": [f"Unhandled extraction error: {exc}"],
                    "processed_at": utc_now(),
                }
                write_json(meeting_output_dir / "source-records" / f"{short_hash(relative_path)}.json", record)
            records.append(record)
            processed += 1
            status["processed_files"] = processed
            status["last_completed_source"] = relative_path
            status["last_completed_meeting"] = meeting_id
            write_status(status_path, status)
            if args.sleep_between_files:
                time.sleep(args.sleep_between_files)

        write_meeting_outputs(output_dir, meeting_id, source_dir, records)
        status.setdefault("completed_meetings", [])
        if isinstance(status["completed_meetings"], list):
            status["completed_meetings"].append(meeting_id)
        write_status(status_path, status)

    status["state"] = "complete"
    status["current_source"] = ""
    write_status(status_path, status)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument(
        "--source-config",
        default=str(DEFAULT_SOURCE_CONFIG),
        help="Local JSON file mapping meeting ids to read-only source folders.",
    )
    parser.add_argument("--meeting", action="append", help="Only process a specific normalized meeting id, e.g. '2026 SATM'. May be repeated.")
    parser.add_argument("--meeting-limit", type=int, default=0, help="Limit number of reverse-chronological meetings to process.")
    parser.add_argument("--sleep-between-files", type=float, default=0.0, help="Optional pause between files for lower-impact background runs.")
    parser.add_argument("--force", action="store_true", help="Re-extract sources even when a matching source hash was already processed.")
    args = parser.parse_args()
    try:
        return run(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
