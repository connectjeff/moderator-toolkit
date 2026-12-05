"""Import selected public Massachusetts meeting documents and build moderator reports.

The selection directory contains one JSON record per town. Each record describes
up to two sourced meetings and the verified local paths and checksums of their
downloaded documents. See docs/statewide-meeting-cache.md for the input format.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from build_town_reports import package_meeting, rebuild_meeting, slugify, write_index, write_json


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROLES = {"warrant", "finance_committee", "minutes_or_actions"}
ORIGINAL_FORMATS = {"pdf", "docx", "html"}
NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def validate_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f"Invalid public source URL: {url!r}")
    return url


def safe_input(value: str, cache_root: Path) -> Path:
    path = Path(value).resolve()
    if not path.is_file() or not path.is_relative_to(cache_root):
        raise ValueError(f"Input is outside the selected cache: {value}")
    return path


def archive_document(source: dict, meeting_dir: Path, cache_root: Path) -> dict:
    role, extension = source["document_role"], source["extension"]
    if role not in SOURCE_ROLES or extension not in ORIGINAL_FORMATS:
        raise ValueError(f"Unsupported document role or format: {role}/{extension}")
    original = safe_input(source["cache_file"], cache_root)
    text_path = safe_input(source["cache_text"], cache_root)
    digest = hashlib.sha256(original.read_bytes()).hexdigest()
    if digest != source["sha256"]:
        raise ValueError(f"Source checksum mismatch: {source['url']}")
    source_url = validate_url(source["url"])
    publisher = validate_url(source["parent"])
    source_id = f"{role.replace('_', '-')}-{digest[:10]}"
    document_target = meeting_dir / "sources" / f"{source_id}.{extension}"
    text_target = meeting_dir / "working" / "extracted-text" / f"{source_id}.txt"
    original_text = text_path.read_text(encoding="utf-8")
    if not document_target.exists():
        shutil.copy2(original, document_target)
    normalized_text = "\n".join(line.rstrip() for line in original_text.splitlines()).rstrip()
    text_target.write_text(f"{normalized_text}\n" if normalized_text else "", encoding="utf-8")
    return {
        "id": source_id,
        **({"ocr_status": source["ocr_status"]} if source.get("ocr_status") else {}),
        "title": " ".join(source["label"].split()) or role.replace("_", " ").title(),
        "url": source_url,
        "resolved_url": validate_url(source["final_url"]),
        "publishing_page_url": publisher,
        "category": role,
        "source_type": "document",
        "official": True,
        "verification_basis": source["match"],
        "meeting_date_basis": source["date_status"],
        "retrieved_at": source.get("retrieved_at", NOW.isoformat()),
        "local_path": document_target.relative_to(meeting_dir).as_posix(),
        "text_path": text_target.relative_to(meeting_dir).as_posix(),
        "status": "parsed" if original_text.strip() else "no_extractable_text",
        "source_sha256": digest,
        "size_bytes": original.stat().st_size,
        **({"document_kind": "town_meeting_minutes"} if role == "minutes_or_actions" else {}),
    }


def write_meeting(town: dict, meeting: dict, town_dir: Path, cutoff: dt.date, cache_root: Path) -> tuple[Path, dict]:
    date = dt.date.fromisoformat(meeting["date"])
    kind = meeting["kind"]
    if date > cutoff or kind not in {"annual", "special", "unspecified"}:
        raise ValueError(f"Invalid meeting at cutoff: {date} {kind}")
    if not any(source["document_role"] in {"warrant", "finance_committee"} for source in meeting["sources"]):
        raise ValueError("Meeting requires a qualifying primary source.")
    meeting_id = f"{date.isoformat()} {kind.title()}" if kind != "unspecified" else date.isoformat()
    meeting_dir = town_dir / "meetings" / slugify(meeting_id)
    manifest_path = meeting_dir / "manifest.json"
    if manifest_path.exists() and not json.loads(manifest_path.read_text(encoding="utf-8")).get("statewide_bootstrap"):
        raise ValueError(f"Existing curated meeting cannot be replaced: {meeting_dir}")
    (meeting_dir / "sources").mkdir(parents=True, exist_ok=True)
    (meeting_dir / "working" / "extracted-text").mkdir(parents=True, exist_ok=True)
    (meeting_dir / "articles").mkdir(exist_ok=True)
    sources = [archive_document(s, meeting_dir, cache_root) for s in meeting["sources"]]
    included = {source["category"] for source in sources}
    missing = {
        "warrant": "No separate warrant was downloaded for this instance.",
        "finance_committee": "No separate Finance or Advisory Committee report was matched. Check the warrant for embedded recommendations.",
        "minutes_or_actions": "No clerk minutes or action record was matched in this pass.",
    }
    open_items = ["Verify meeting identity, article boundaries, and source versions against the originals."]
    open_items.extend(message for role, message in missing.items() if role not in included)
    if any(source["status"] == "no_extractable_text" for source in sources):
        open_items.append("At least one document needs OCR or visual inspection.")
    if any(source.get("ocr_status") for source in sources):
        open_items.append("Check automated OCR against the scanned original before relying on the text.")
    manifest = {
        "statewide_bootstrap": True, "meeting_id": meeting_id, "meeting_date": date.isoformat(),
        "meeting_type": kind, "town": town["town"], "state": "MA", "town_meeting_form": town.get("form"),
        "warrant_layout": "generic", "official_page_url": sources[0]["publishing_page_url"],
        "retrieved_at": NOW.isoformat(), "retrieval_date": NOW.date().isoformat(),
        "selection_cutoff": cutoff.isoformat(), "source_policy": "docs/official-source-policy.md",
        "sources": sources, "open_items": open_items,
    }
    write_json(manifest_path, manifest)
    overview = [
        f"# {town['town']} · {meeting_id}", "", "[Meeting report](report.html) · [Source manifest](manifest.json)",
        "", "## Archived sources", "",
        *[f"- [{source['category'].replace('_', ' ').title()}]({source['local_path']})"
          f" · [Published copy](<{source['url']}>)" for source in sources],
        "", "## Review status", "", *[f"- {item}" for item in open_items], "",
    ]
    (meeting_dir / "README.md").write_text("\n".join(overview), encoding="utf-8")
    rebuild_meeting(ROOT, meeting_dir)
    return package_meeting(meeting_dir, town_dir / "reports")


def import_town(record: dict, output: Path, cutoff: dt.date, cache_root: Path) -> dict:
    town = record["town"]
    town_id = slugify(town)
    if not town_id:
        raise ValueError("Missing town name.")
    coverage = {key: record[key] for key in (
        "town", "candidate_count", "eligible_count", "downloaded_unmatched", "publication_pages_checked",
        "publication_page_errors",
    ) if key in record}
    coverage["town_id"] = town_id
    if record.get("existing"):
        return {**coverage, "status": "existing_reference_town", "meetings": []}
    selected = sorted(record["selected"], key=lambda m: (m["date"], m["kind"]), reverse=True)
    if len(selected) > 2 or len({(m["date"], m["kind"]) for m in selected}) != len(selected):
        raise ValueError(f"Invalid selection for {town}")
    coverage["meetings"] = []
    if not selected:
        return {**coverage, "status": "no_qualifying_download"}
    town_dir = output / town_id
    town_dir.mkdir(parents=True, exist_ok=True)
    packages = []
    errors = []
    for meeting in selected:
        try:
            package = write_meeting(record, meeting, town_dir, cutoff, cache_root)
        except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
            errors.append(f"{meeting['date']} {meeting['kind']}: {exc}")
            continue
        packages.append(package)
        _, summary = package
        coverage["meetings"].append({
            "id": summary["meeting_id"], "date": meeting["date"], "kind": meeting["kind"],
            "article_count": summary["article_count"],
            "warrant": any(s["document_role"] == "warrant" for s in meeting["sources"]),
            "finance_report": any(s["document_role"] == "finance_committee" for s in meeting["sources"]),
        })
    if packages:
        write_index(town_dir / "reports", town, packages)
        lines = [
            f"# {town} Town Meeting cache", "", "[Reports and moderator packets](reports/README.md)",
            "", "## Cached meetings", "",
            *[f"- [{m['id']}](meetings/{slugify(m['id'])}/README.md)" for m in coverage["meetings"]],
            "", "Dates reflect the most recent qualifying sources identified in the bootstrap pass.",
            "Each meeting manifest records availability and review gaps.", "",
        ]
        (town_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
    coverage["status"] = "two_meetings" if len(packages) == 2 else "one_meeting" if packages else "build_failed"
    if errors:
        coverage["errors"] = errors
    return coverage


def write_coverage(output: Path, cutoff: dt.date, results: list[dict]) -> None:
    results.sort(key=lambda row: row["town"].casefold())
    write_json(output / "statewide-coverage.json", {"cutoff": cutoff.isoformat(), "towns": results})
    towns = sum(bool(row["meetings"]) for row in results)
    count = sum(len(row["meetings"]) for row in results)
    lines = [
        "# Massachusetts Town Meeting cache", "",
        f"Research cutoff **{cutoff.isoformat()}**. The bootstrap pass cached **{count} meeting instances "
        f"across {towns} towns**, in addition to the existing Natick reference.", "",
        "The table shows the newest qualifying source dates identified during the pass. Site coverage and "
        "source dates vary, and a published meeting can be newer than the newest file successfully matched.",
        "See the [source index](../sources/massachusetts-town-meetings/README.md) and "
        "[cache method](../../docs/statewide-meeting-cache.md).", "",
        "| Town | Cached meeting dates | Warrants | Committee reports | Draft article records |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for row in results:
        meetings = row["meetings"]
        name = row["town"]
        if meetings:
            dates = ", ".join(m["id"] for m in meetings)
            lines.append(
                f"| [{name}]({row['town_id']}/README.md) | {dates} | {sum(m['warrant'] for m in meetings)} "
                f"| {sum(m['finance_report'] for m in meetings)} | {sum(m['article_count'] for m in meetings)} |"
            )
        elif row["status"] == "existing_reference_town":
            lines.append(f"| [{name}]({row['town_id']}/reports/README.md) | Existing reference | — | — | — |")
        else:
            lines.append(f"| {name} | No qualifying download matched during this pass | — | — | — |")
    (output / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection-dir", type=Path, required=True)
    parser.add_argument("--cache-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("data/towns"))
    parser.add_argument("--cutoff", type=dt.date.fromisoformat, required=True)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    paths = sorted(args.selection_dir.glob("*.json"))
    if not paths:
        parser.error("No town selection records were found.")
    records = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    roster = {item["municipality"] for item in json.loads(
        (ROOT / "data/sources/massachusetts-town-meetings/town-sources.json").read_text(encoding="utf-8")
    )["towns"]}
    names = [r["town"] for r in records]
    if len({slugify(n) for n in names}) != len(names) or set(names) - roster:
        parser.error("The selection contains duplicate or unknown towns.")
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(
            lambda row: import_town(row, args.output, args.cutoff, args.cache_root.resolve()), records
        ))
    write_coverage(args.output, args.cutoff, results)
    failures = sum(bool(row.get("errors")) for row in results)
    print(f"Imported {sum(len(row['meetings']) for row in results)} meeting workspaces across "
          f"{sum(bool(row['meetings']) for row in results)} towns. Towns with errors: {failures}.")


if __name__ == "__main__":
    main()
