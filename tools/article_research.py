#!/usr/bin/env python3
"""Build article decision records and source-backed research views from meeting archives."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

from meeting_review import disposition_label


KINDS = {"disposition", "follow_up", "fiscal", "rule", "dependency", "withdrawal"}
FISCAL_TYPES = {"operating appropriation", "capital appropriation", "borrowing authorization",
                "transfer", "rescission", "actual expenditure"}
DEPENDENCY = re.compile(
    r"\b(?:if|subject to|contingent (?:on|upon)|conditional on)\s+"
    r"(?:(?:the )?(?:passage|approval|adoption|defeat) of\s+)?(?:warrant\s+)?article\s+(\d+[A-Z]?)\b",
    re.I,
)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def optional_json(path: Path) -> dict:
    return load(path) if path.is_file() else {}


def citation(source: dict, pinpoint: str = "") -> dict:
    return {
        "source_id": source["id"], "title": source.get("title", source["id"]),
        "url": source["url"], "pinpoint": pinpoint, "sha256": source.get("source_sha256"),
        "authority": "official" if source.get("official") else "unofficial",
    }


def reviewed_entries(path: Path, sources: dict) -> list[dict]:
    entries = optional_json(path).get("entries", [])
    result = []
    for entry in entries:
        kind = entry["kind"]
        reference = sources.get(entry["source_id"])
        pinpoint = entry.get("pinpoint")
        if (kind not in KINDS or not re.fullmatch(r"\d+[A-Z]?", str(entry.get("article", "")))
                or reference is None or not reference.get("official")
                or not pinpoint or not entry.get("summary")):
            raise ValueError(f"{path}: reviewed entries require a valid kind, official source, pinpoint, and summary")
        url = urlsplit(reference.get("url", ""))
        if url.scheme not in {"http", "https"} or not url.hostname or url.username:
            raise ValueError(f"{path}: source must have a public URL")
        expected = entry.get("source_sha256")
        verification = "needs review" if expected and expected != reference.get("source_sha256") else "reviewed"
        entry = dict(entry, citation=citation(reference, pinpoint), verification=verification)
        if kind == "fiscal":
            amount = Decimal(str(entry["amount"]))
            if (not amount.is_finite() or entry["category"] not in FISCAL_TYPES
                    or not re.fullmatch(r"\d{4}", str(entry["fiscal_year"])) or not entry.get("series")):
                raise ValueError(f"{path}: fiscal entries require an amount, category, fiscal year, and series")
            entry["amount"] = str(amount)
        if kind == "follow_up" and (not entry.get("event_type") or not entry.get("status")):
            raise ValueError(f"{path}: follow-up entries require an event_type and status")
        if kind == "rule" and not entry.get("provision"):
            raise ValueError(f"{path}: rule entries require a provision")
        if kind == "disposition" and not entry.get("status"):
            raise ValueError(f"{path}: disposition entries require a status")
        for field in ("event_date", "effective_from", "effective_through"):
            if entry.get(field):
                date.fromisoformat(entry[field])
        if entry.get("effective_from") and entry.get("effective_through"):
            if entry["effective_from"] >= entry["effective_through"]:
                raise ValueError(f"{path}: effective_through must follow effective_from")
        result.append(entry)
    return result


def article_key(value: str) -> tuple[int, str]:
    match = re.fullmatch(r"(\d+)([A-Z]?)", value)
    return (int(match[1]), match[2]) if match else (10**9, value)


def build_record(meeting_dir: Path) -> dict:
    manifest = load(meeting_dir / "manifest.json")
    working = meeting_dir / "working"
    sources = {source["id"]: source for source in manifest.get("sources", [])}
    source_root = (meeting_dir / "sources").resolve()
    for source in sources.values():
        if (source.get("source_sha256") or not source.get("local_path") or not source.get("official")
                or source.get("category") not in {"warrant", "motion_or_amendment", "finance_committee"}):
            continue
        original = (meeting_dir / source["local_path"]).resolve()
        if original.is_relative_to(source_root) and original.is_file():
            with original.open("rb") as stream:
                sha = hashlib.sha256()
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    sha.update(chunk)
            source["source_sha256"] = sha.hexdigest()
    proposals = optional_json(working / "warrant-articles.json")
    committee = optional_json(working / "fincom-recommendations.json")
    finance_sources = optional_json(working / "finance-committee-sources.json")
    motions = optional_json(working / "motions.json").get("by_article", {})
    actions = optional_json(working / "actions.json").get("by_article", {})
    indexed = optional_json(working / "article-source-index.json").get("articles", [])
    reviewed = reviewed_entries(meeting_dir / "research" / "article-evidence.json", sources)
    articles: dict[str, dict] = defaultdict(lambda: {"events": [], "references": []})

    def add(number: str, kind: str, summary: str, reference: dict | None, **fields) -> None:
        if not summary:
            return
        articles[str(number)]["events"].append({
            "kind": kind, "summary": summary, "citation": citation(reference) if reference else None,
            "verification": "parsed", **fields,
        })

    warrants = [s for s in sources.values() if s.get("category") == "warrant" and s.get("official")]
    warrant = next((s for s in warrants if s.get("text_path")
                    and (str(proposals.get("source_text_path", "")) == s["text_path"]
                         or str(proposals.get("source_text_path", "")).endswith("/" + s["text_path"]))),
                   warrants[0] if len(warrants) == 1 else None)
    for proposal in proposals.get("articles", []):
        number = proposal["article"]
        articles[number]["title"] = proposal["title"]
        add(number, "proposal", proposal.get("warrant_text") or proposal["title"], warrant)

    for item in indexed:
        for source in item.get("sources", []):
            original = sources.get(source["id"])
            if original and (original.get("official") or original.get("listed_on_official_page")):
                articles[item["article"]]["references"].append({
                    **citation(original), "category": original.get("category"),
                    "sha256": original.get("source_sha256"),
                })

    reports = finance_sources.get("reports", [])
    if reports:
        for report in reports:
            for item in report.get("articles", []):
                add(item["article"], "recommendation", item.get("recommendation", ""),
                    sources.get(report["source_id"]), vote=item.get("quantum_of_vote"))
    else:
        candidates = [s for s in sources.values() if s.get("category") == "finance_committee"
                      and s.get("official") and s.get("text_path") and s.get("status") == "parsed"]
        for item in committee.get("articles", []):
            add(item["article"], "recommendation", item.get("recommendation", ""),
                candidates[0] if candidates else None, vote=item.get("quantum_of_vote"))

    for number, entries in motions.items():
        for motion in entries:
            source = sources.get(motion.get("source_id"))
            text = motion.get("motion_text") or motion.get("excerpt", "")
            add(number, "motion", text, source, motion_kind=motion.get("kind"))
            for match in DEPENDENCY.finditer(text):
                if match[1].upper() != number:
                    add(number, "dependency", match[0], source, related_article=match[1].upper())

    for number, entries in actions.items():
        for outcome in entries:
            source = sources.get(outcome.get("source_id"))
            add(number, "action", outcome.get("summary", ""), source, status=outcome.get("status"),
                stage=outcome.get("action_kind"), vote=outcome.get("vote_count"),
                motion_label=outcome.get("motion_label"), sequence=outcome.get("source_sequence"))

    for entry in reviewed:
        articles[str(entry["article"])]["events"].append(entry)

    output = []
    for number, article in sorted(articles.items(), key=lambda item: article_key(item[0])):
        final = [event for event in article["events"]
                 if event["kind"] == "disposition" and event["verification"] == "reviewed"]
        output.append({
            "article": number, "title": article.get("title") or f"Article {number}", **article,
            "reviewed_dispositions": final,
            "outcome_status": ("Reviewed motion disposition" if final
                               else disposition_label(actions.get(number, []))),
        })
    post_vote = [
        {**citation(source), "category": source["category"]}
        for source in sources.values()
        if source.get("category") in {"attorney_general", "ballot_result"} and source.get("official")
    ]
    tallies = [
        citation(source) for source in sources.values()
        if source.get("category") == "vote_counts"
        and (source.get("official") or source.get("listed_on_official_page") or source.get("accepted_unofficial"))
    ]
    return {"schema_version": 1, "town": manifest.get("town"), "meeting_id": manifest["meeting_id"],
            "meeting_date": manifest.get("meeting_date"), "post_vote_sources": post_vote,
            "meeting_vote_files": tallies, "articles": output}


def markdown_cell(value: object) -> str:
    return " ".join(str(value or "—").split()).replace("|", "\\|")


def source_link(event: dict) -> str:
    ref = event.get("citation")
    if not ref:
        return "Source unresolved"
    return f"[Source](<{ref['url']}>)" + (f", {ref['pinpoint']}" if ref["pinpoint"] else "")


def selected_events(records: list[dict], kinds: set[str]):
    for record in records:
        for article in record["articles"]:
            for event in article["events"]:
                if event["kind"] in kinds and event["verification"] == "reviewed":
                    yield record, article, event


def render_decisions(records: list[dict], numbers: set[str]) -> str:
    output = ["# Article decision records"]
    for record in records:
        output.extend(["", f"## {record['town']} · {record['meeting_id']}"])
        for source in record.get("meeting_vote_files", []):
            output.append(f"- Meeting-wide {source['authority']} vote file: {source['title']}. "
                          f"{source_link({'citation': source})}")
        for article in record["articles"]:
            if numbers and article["article"] not in numbers:
                continue
            output.extend(["", f"### Article {article['article']} · {article['title']}",
                           "", f"**Outcome status:** {article['outcome_status']}", ""])
            for e in article["events"]:
                vote = f" (vote {e['vote']})" if e.get("vote") else ""
                when = f" · {e['event_date']}" if e.get("event_date") else ""
                authority = (e.get("citation") or {}).get("authority", "unverified source")
                output.append(f"- **{e['kind'].replace('_', ' ').title()}**{when} · {e['verification']} · {authority} · "
                              f"{markdown_cell(e['summary'])}{vote}. {source_link(e)}")
            for reference in article["references"]:
                output.append(f"- Related {reference['category']}: {reference['title']}. "
                              f"{source_link({'citation': reference})}")
    return "\n".join(output) + "\n"


def render_follow_up(records: list[dict], numbers: set[str]) -> str:
    lines = ["# Post-vote follow-through", "",
             "An empty follow-up record means the archive leaves the later status unverified.", "",
             "| Meeting | Article | Event | Event date | Status | Evidence |",
             "| --- | --- | --- | --- | --- | --- |"]
    for record in records:
        for article in record["articles"]:
            if numbers and article["article"] not in numbers:
                continue
            follow_up = [e for e in article["events"]
                         if e["kind"] == "follow_up" and e["verification"] == "reviewed"]
            for event in follow_up:
                lines.append(f"| {record['meeting_id']} | {article['article']} | "
                             f"{markdown_cell(event['event_type'])} | {markdown_cell(event.get('event_date'))} | "
                             f"{markdown_cell(event['status'])} · {markdown_cell(event['summary'])} | "
                             f"{source_link(event)} |")
            if not follow_up and (numbers or article["reviewed_dispositions"]):
                lines.append(f"| {record['meeting_id']} | {article['article']} | — | — | Unverified | — |")
    lines.extend(["", "## Published decisions and ballot records to check", ""])
    for record in records:
        matched = {event["source_id"] for _, _, event in selected_events([record], {"follow_up"})}
        for source in record.get("post_vote_sources", []):
            if source["source_id"] not in matched:
                lines.append(f"- {record['meeting_id']} · {source['title']}. {source_link({'citation': source})}")
    return "\n".join(lines) + "\n"


def render_fiscal(records: list[dict], numbers: set[str]) -> str:
    lines = ["# Fiscal history", "", "Amounts are nominal dollars. Each row states its financial category.", "",
             "| Town | Fiscal year | Category | Series | Amount | Evidence |",
             "| --- | --- | --- | --- | ---: | --- |"]
    series = defaultdict(dict)
    for record, article, e in selected_events(records, {"fiscal"}):
        if numbers and article["article"] not in numbers:
            continue
        amount = Decimal(e["amount"])
        lines.append(f"| {record['town']} | {e['fiscal_year']} | {e['category']} | "
                     f"{markdown_cell(e['series'])} | ${amount:,.2f} | "
                     f"{record['meeting_id']}, Article {article['article']}. {source_link(e)} |")
        key = (record["town"], e["category"], e["series"])
        series[key].setdefault(str(e["fiscal_year"]), set()).add(amount)
    lines.extend(["", "## Comparable changes", ""])
    for (town, category, name), years in sorted(series.items()):
        ordered = sorted(years)
        for previous, current in zip(ordered, ordered[1:]):
            if len(years[previous]) == len(years[current]) == 1:
                before, after = next(iter(years[previous])), next(iter(years[current]))
                percent = f" ({(after-before)/before:+.1%})" if before else ""
                delta = after - before
                sign = "+" if delta >= 0 else "−"
                lines.append(f"- {town}, {name} ({category}), FY{previous} to FY{current} · "
                             f"{sign}${abs(delta):,.2f}{percent}.")
    lines.extend(["", "Missing or conflicting observations remain gaps."])
    return "\n".join(lines) + "\n"


def render_rules(records: list[dict], numbers: set[str], as_of: str | None) -> str:
    lines = ["# Rules and precedent", "",
             f"Effective-date check: {as_of or 'no target date supplied'}. Verify current published rules before reliance.", "",
             "| Meeting | Event date | Provision | Recorded action | Effective-date evidence | Source |",
             "| --- | --- | --- | --- | --- | --- |"]
    for record, article, event in selected_events(records, {"rule"}):
        if numbers and article["article"] not in numbers:
            continue
        start, end = event.get("effective_from"), event.get("effective_through")
        status = "Effective period unverified"
        if start:
            status = f"From {start}" + (f" before {end}" if end else "")
        if as_of and start:
            status += " · Dates cover target" if start <= as_of and (not end or as_of < end) else " · Outside target"
        lines.append(f"| {record['meeting_id']} | {markdown_cell(event.get('event_date'))} | "
                     f"{markdown_cell(event['provision'])} | "
                     f"{markdown_cell(event['summary'])} | {status} | {source_link(event)} |")
    return "\n".join(lines) + "\n"


def change_items(article: dict) -> dict:
    events = [event for event in article["events"]
              if event["kind"] in {"proposal", "motion", "recommendation", "dependency", "withdrawal"}]
    refs = [reference for reference in article["references"]
            if reference["category"] in {"motion_or_amendment", "warrant", "finance_committee"}]
    return {"title": article["title"],
            "events": sorted(events, key=lambda e: json.dumps(e, sort_keys=True)),
            "references": sorted(refs, key=lambda e: json.dumps(e, sort_keys=True))}


def render_changes(previous: dict, current: dict, numbers: set[str]) -> str:
    if (previous["town"], previous["meeting_id"]) != (current["town"], current["meeting_id"]):
        raise ValueError("The baseline and current records must be for the same meeting")
    before = {r["article"]: r for r in previous["articles"]}
    after = {r["article"]: r for r in current["articles"]}
    lines = [f"# Warrant-to-floor changes · {current['meeting_id']}", ""]
    for number in sorted(set(before) | set(after), key=article_key):
        if numbers and number not in numbers:
            continue
        old = change_items(before[number]) if number in before else None
        new = change_items(after[number]) if number in after else None
        if old == new:
            continue
        lines.append(f"## Article {number} · {(new or old)['title']}")
        lines.append("")
        if not old or not new:
            lines.extend(["Appeared in the current record." if new else
                          "Absent from the current record. Verify whether it was withdrawn.", ""])
        for direction, left, right in (("Added", new, old), ("Removed or superseded", old, new)):
            for key in ("events", "references"):
                for item in (left or {}).get(key, []):
                    if item in (right or {}).get(key, []):
                        continue
                    if key == "events":
                        summary = markdown_cell(item["summary"]).rstrip(".")
                        lines.append(f"- {direction} {item['kind']} · {summary}. {source_link(item)}")
                    else:
                        lines.append(f"- {direction} source: {item['title']}. {source_link({'citation': item})}")
        lines.append("")
    if len(lines) == 2:
        lines.append("No changes identified in the compared fields.")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("view", choices=("record", "decisions", "follow-up", "fiscal", "rules", "changes"))
    parser.add_argument("meetings", type=Path, nargs="+", help="Meeting workspaces or a town's meetings directory.")
    parser.add_argument("--article", action="append", default=[])
    parser.add_argument("--baseline", type=Path, help="Earlier JSON record for the changes view.")
    parser.add_argument("--as-of", type=date.fromisoformat, help="Target date for the rules view.")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    paths = set()
    for path in args.meetings:
        paths.update([path.resolve()] if (path / "manifest.json").is_file() else
                     (manifest.parent.resolve() for manifest in path.glob("*/manifest.json")))
    if not paths:
        parser.error("No meeting manifests found")
    if args.view in {"record", "changes"} and len(paths) != 1:
        parser.error(f"{args.view} requires one meeting")
    if args.view == "changes" and not args.baseline:
        parser.error("changes requires --baseline")
    records = [build_record(path) for path in sorted(paths)]
    numbers = {number.upper() for number in args.article}
    render = {"decisions": render_decisions, "follow-up": render_follow_up, "fiscal": render_fiscal}
    if args.view == "record":
        text = json.dumps(records[0], indent=2, ensure_ascii=False) + "\n"
    elif args.view == "changes":
        text = render_changes(load(args.baseline), records[0], numbers)
    elif args.view == "rules":
        text = render_rules(records, numbers, args.as_of.isoformat() if args.as_of else None)
    else:
        text = render[args.view](records, numbers)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
