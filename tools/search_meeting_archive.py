"""Inventory meeting manifests and search their public source text across all archived years."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from build_town_reports import slugify


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_TEXT_DIRS = (Path("working/extracted-text"), Path("sources"))


def meeting_manifests(root: Path) -> set[Path]:
    patterns = (
        "manifest.json", "*/manifest.json", "meetings/*/manifest.json",
        "*/meetings/*/manifest.json", "data/meetings/*/manifest.json",
        "data/towns/*/meetings/*/manifest.json", ".private/town-archives/*/meetings/*/manifest.json",
    )
    manifests = set()
    for pattern in patterns:
        for path in root.glob(pattern):
            if path.is_file() and path.resolve() == path and "tmt4" not in (
                part.casefold() for part in path.parts
            ):
                manifests.add(path)
    return manifests


def public_source(source: dict) -> bool:
    url = urlsplit(str(source.get("url") or ""))
    return bool(
        url.scheme in {"http", "https"} and url.hostname and not url.username and not url.password
        and (source.get("official") or source.get("listed_on_official_page")
             or source.get("accepted_unofficial"))
    )


def text_file(folder: Path, source: dict) -> Path | None:
    for key in ("text_path", "local_path"):
        name = Path(str(source.get(key) or ""))
        if name.suffix.casefold() not in {".txt", ".csv", ".md"}:
            continue
        path = folder / name
        if any(path.resolve().is_relative_to(folder / parent) for parent in PUBLIC_TEXT_DIRS):
            if path.resolve() == path and path.is_file():
                return path
    return None


def source_hits(path: Path, pattern: re.Pattern, maximum: int) -> list[dict]:
    hits = []
    with path.open(encoding="utf-8", errors="replace") as lines:
        for number, line in enumerate(lines, 1):
            if match := pattern.search(line):
                snippet = line[max(0, match.start() - 85):match.end() + 125]
                hits.append({"line": number, "snippet": " ".join(snippet.split())})
                if len(hits) == maximum:
                    break
    return hits


def search(roots: list[Path], towns: set[str], terms: list[str],
           roles: set[str], hits_per_source: int) -> dict:
    pattern = re.compile("|".join(re.escape(term) for term in terms), re.IGNORECASE) if terms else None
    manifests = {manifest for root in roots for manifest in meeting_manifests(root)}
    meetings = []
    warnings = []
    for path in sorted(manifests):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
            town = str(manifest.get("town") or "")
            if not town or (towns and slugify(town) not in towns):
                continue
            public = [source for source in manifest.get("sources", []) if public_source(source)]
            matching = []
            available = 0
            for source in public:
                role = str(source.get("category") or "")
                if roles and role not in roles:
                    continue
                cached_text = text_file(path.parent, source)
                available += cached_text is not None
                title = str(source.get("title") or "")
                hits = source_hits(cached_text, pattern, hits_per_source) if cached_text and pattern else []
                title_match = bool(pattern and pattern.search(title))
                if pattern and not (hits or title_match):
                    continue
                matching.append({
                    "title": title, "category": role, "url": source["url"],
                    "official": bool(source.get("official")),
                    "text_file": str(cached_text) if cached_text else None, "hits": hits,
                })
            meetings.append({
                "town": town, "meeting_id": str(manifest.get("meeting_id") or path.parent.name),
                "meeting_aliases": manifest.get("meeting_aliases", []),
                "date": manifest.get("meeting_date"), "manifest": str(path),
                "public_source_count": len(public), "searchable_source_count": available, "sources": matching,
            })
        except (OSError, ValueError, TypeError) as error:
            warnings.append({"manifest": str(path), "error": str(error)})
    meetings.sort(key=lambda row: (row["town"].casefold(), row["date"] or "", row["meeting_id"].casefold()))
    return {"meetings_examined": len(meetings), "meetings_with_matches": sum(bool(r["sources"]) for r in meetings),
            "meetings": meetings, "warnings": warnings}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--town", action="append", default=[], help="Town name. Repeat to search several towns.")
    parser.add_argument("--term", action="append", default=[], help="Case-insensitive search phrase. Repeat for alternatives.")
    parser.add_argument("--role", action="append", default=[], help="Filter by manifest source category.")
    parser.add_argument("--archive-root", action="append", type=Path, default=[],
                        help="Include a moderator workspace or local public archive directory.")
    parser.add_argument("--hits-per-source", type=int, default=3)
    args = parser.parse_args()
    if args.hits_per_source < 1 or any(not term.strip() for term in args.term):
        parser.error("Use a positive hit limit and nonempty search terms.")
    roots = list(dict.fromkeys([ROOT, Path.cwd(), *(p.resolve() for p in args.archive_root)]))
    if any(not path.is_dir() for path in roots):
        parser.error("Each archive root must be an existing directory.")
    result = search(roots, {slugify(town) for town in args.town}, args.term, set(args.role), args.hits_per_source)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
