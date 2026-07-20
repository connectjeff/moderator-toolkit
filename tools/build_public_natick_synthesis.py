#!/usr/bin/env python3
"""Build a public-safe Natick history synthesis from local deep extraction records.

The input directory is intentionally gitignored because it may contain raw
extracted working-file text. This script publishes only aggregate counts,
topic/procedural leads, article-level signals, and local evidence record ids.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from build_natick_history_research import article_sort_key, compact_counter, meeting_sort_key
from deep_extract_natick_history import short_hash


DEFAULT_INPUT_DIR = Path("data/towns/natick/history/deep-extraction")
DEFAULT_OUTPUT_DIR = Path("data/towns/natick/public-synthesis")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def display_meeting_id(slug: str) -> str:
    return slug.upper().replace("-", " ")


def counter_dict(counter: Counter[str], limit: int | None = None) -> dict[str, int]:
    items = counter.most_common(limit) if limit else counter.most_common()
    return {key: value for key, value in items}


def evidence_id(record: dict[str, object]) -> str:
    relative_path = str(record.get("relative_path", ""))
    return short_hash(relative_path)


def load_deep_records(input_dir: Path) -> dict[str, list[dict[str, object]]]:
    records_by_meeting: dict[str, list[dict[str, object]]] = {}
    for path in sorted(input_dir.glob("*/source-records.json")):
        meeting_id = display_meeting_id(path.parent.name)
        records = json.loads(path.read_text(encoding="utf-8"))
        records_by_meeting[meeting_id] = records
    return records_by_meeting


def source_status(records: list[dict[str, object]]) -> Counter[str]:
    return Counter(str(record.get("status", "unknown")) for record in records)


def field_counter(records: list[dict[str, object]], field: str) -> Counter[str]:
    return Counter(str(value) for record in records for value in record.get(field, []))


def article_leads(records: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    by_article: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record in records:
        for article in record.get("articles", []):
            by_article[str(article)].append(record)

    leads = {}
    for article, article_records in sorted(by_article.items(), key=lambda item: article_sort_key(item[0])):
        leads[article] = {
            "source_count": len(article_records),
            "source_categories": counter_dict(field_counter(article_records, "source_kinds"), 8),
            "topics": counter_dict(field_counter(article_records, "topics"), 8),
            "procedural_signals": counter_dict(field_counter(article_records, "procedural_signals"), 8),
            "evidence_record_ids": [evidence_id(record) for record in article_records[:12]],
        }
    return leads


def meeting_summary(meeting_id: str, records: list[dict[str, object]]) -> dict[str, object]:
    extracted_chars = sum(int(record.get("extracted_chars") or 0) for record in records)
    return {
        "meeting_id": meeting_id,
        "source_count": len(records),
        "extracted_chars_local_only": extracted_chars,
        "status_counts": counter_dict(source_status(records)),
        "source_categories": counter_dict(field_counter(records, "source_kinds"), 12),
        "topics": counter_dict(field_counter(records, "topics"), 12),
        "procedural_signals": counter_dict(field_counter(records, "procedural_signals"), 12),
        "article_reference_count": len({article for record in records for article in record.get("articles", [])}),
        "content_article_mention_count": len({article for record in records for article in record.get("content_article_mentions", [])}),
        "article_leads": article_leads(records),
    }


def aggregate_patterns(meetings: dict[str, dict[str, object]], pattern_field: str) -> dict[str, dict[str, object]]:
    patterns: dict[str, dict[str, object]] = {}
    for meeting_id, meeting in meetings.items():
        article_leads_map = meeting.get("article_leads", {})
        if not isinstance(article_leads_map, dict):
            continue
        for article, lead in article_leads_map.items():
            if not isinstance(lead, dict):
                continue
            values = lead.get(pattern_field, {})
            if not isinstance(values, dict):
                continue
            for value, count in values.items():
                entry = patterns.setdefault(
                    value,
                    {
                        "source_count": 0,
                        "meetings": Counter(),
                        "articles": defaultdict(Counter),
                        "example_leads": [],
                    },
                )
                entry["source_count"] += int(count)
                entry["meetings"][meeting_id] += int(count)
                entry["articles"][meeting_id][article] += int(count)
                if len(entry["example_leads"]) < 12:
                    entry["example_leads"].append({"meeting_id": meeting_id, "article": article, "source_count": int(count)})

    public_patterns = {}
    for value, entry in sorted(patterns.items(), key=lambda item: (-item[1]["source_count"], item[0])):
        public_patterns[value] = {
            "source_count": entry["source_count"],
            "meetings": counter_dict(entry["meetings"], 8),
            "articles_by_meeting": {
                meeting_id: counter_dict(counter, 8)
                for meeting_id, counter in sorted(entry["articles"].items(), key=lambda item: meeting_sort_key(item[0]), reverse=True)
            },
            "example_leads": entry["example_leads"],
        }
    return public_patterns


def moderator_use_for_signal(signal: str) -> str:
    mapping = {
        "amendments": "Check whether substitute or amending text is likely, confirm scope before debate, and prepare an order-of-consideration plan.",
        "referrals": "Prepare language and vote handling for referral motions, including what body would receive the matter and what happens to the main motion.",
        "debate and decorum": "Review speaking order, relevance, tone, and point-of-order handling before the article is called.",
        "consent handling": "Treat archived consent materials as prior source examples only; do not infer that a future article belongs on consent.",
        "reconsideration": "Be ready to identify timing, notice, and eligibility requirements before allowing reconsideration to proceed.",
        "indefinite postponement": "Prepare to explain the effect of postponing indefinitely and how it interacts with the pending main motion.",
        "procedural motions": "Review precedence, debate limits, and voting threshold before the session.",
        "substitute motions": "Confirm whether the substitute is in scope and how it will be presented against the main motion.",
    }
    return mapping.get(signal, "Use this pattern as a local-history research lead and verify against governing rules before floor use.")


def moderator_use_for_topic(topic: str) -> str:
    mapping = {
        "zoning and land use": "Expect scope, map/text amendment, referral, and vote-threshold questions; verify the exact motion against the warrant and any planning-board materials.",
        "budget and finance": "Check motion amounts, funding sources, transfers, related articles, and whether the Finance Committee recommendation text matches the floor motion.",
        "schools and education": "Expect budget, capital, regional-school, or enrollment context; verify sponsor materials and likely member questions before the article is called.",
        "community preservation and facilities": "Review eligibility, project scope, funding mechanics, and whether multiple project motions need separate handling.",
        "governance and committees": "Review charter/bylaw authority, appointment mechanics, committee jurisdiction, and whether the motion changes a standing practice.",
        "procedural floor management": "Prepare motion sequence, scope review, debate management, vote threshold, and possible points of order.",
    }
    return mapping.get(topic, "Use this topic as a local-history research lead and verify against source records.")


def build_synthesis(records_by_meeting: dict[str, list[dict[str, object]]]) -> dict[str, object]:
    meetings = {
        meeting_id: meeting_summary(meeting_id, records)
        for meeting_id, records in sorted(records_by_meeting.items(), key=lambda item: meeting_sort_key(item[0]), reverse=True)
    }
    total_status = Counter()
    total_topics = Counter()
    total_signals = Counter()
    total_kinds = Counter()
    total_records = 0
    total_chars = 0
    for records in records_by_meeting.values():
        total_records += len(records)
        total_chars += sum(int(record.get("extracted_chars") or 0) for record in records)
        total_status.update(source_status(records))
        total_topics.update(field_counter(records, "topics"))
        total_signals.update(field_counter(records, "procedural_signals"))
        total_kinds.update(field_counter(records, "source_kinds"))

    topics = aggregate_patterns(meetings, "topics")
    signals = aggregate_patterns(meetings, "procedural_signals")
    for topic, entry in topics.items():
        entry["moderator_use"] = moderator_use_for_topic(topic)
    for signal, entry in signals.items():
        entry["moderator_use"] = moderator_use_for_signal(signal)

    return {
        "metadata": {
            "generated_at": utc_now(),
            "town": "Natick",
            "scope": "public-safe derived synthesis from local historical extraction records",
            "raw_text_policy": "No raw extracted text or source files are included in this synthesis.",
            "use_policy": "Natick examples are local-history leads, not rulings for another town and not substitutes for official law, local rules, bylaws, or moderator judgment.",
        },
        "coverage": {
            "meeting_count": len(records_by_meeting),
            "source_record_count": total_records,
            "local_extracted_character_count_not_published": total_chars,
            "status_counts": counter_dict(total_status),
            "source_categories": counter_dict(total_kinds, 14),
            "topics": counter_dict(total_topics, 12),
            "procedural_signals": counter_dict(total_signals, 12),
        },
        "meetings": meetings,
        "patterns": {
            "topics": topics,
            "procedural_signals": signals,
        },
    }


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def table_counts(counts: dict[str, int], limit: int = 8) -> str:
    if not counts:
        return "None identified"
    return ", ".join(f"{key} ({value})" for key, value in list(counts.items())[:limit])


def write_meeting_md(output_dir: Path, meeting: dict[str, object]) -> None:
    meeting_id = str(meeting["meeting_id"])
    lines = [
        f"# {meeting_id} Public-Safe Historical Synthesis",
        "",
        "This is a derived public-safe summary. It does not include raw extracted text or source files.",
        "",
        "## Coverage",
        "",
        "| Measure | Value |",
        "| --- | --- |",
        f"| Source records | {meeting['source_count']} |",
        f"| Extraction statuses | {table_counts(meeting['status_counts'])} |",
        f"| Source categories | {table_counts(meeting['source_categories'])} |",
        f"| Topic signals | {table_counts(meeting['topics'])} |",
        f"| Procedural signals | {table_counts(meeting['procedural_signals'])} |",
        f"| Article leads | {meeting['article_reference_count']} |",
        "",
        "## Article Leads",
        "",
    ]
    article_leads_map = meeting.get("article_leads", {})
    if isinstance(article_leads_map, dict) and article_leads_map:
        lines.extend(["| Article | Sources | Topics | Procedural Signals | Evidence Record IDs |", "| --- | ---: | --- | --- | --- |"])
        for article, lead in article_leads_map.items():
            if not isinstance(lead, dict):
                continue
            record_ids = ", ".join(lead.get("evidence_record_ids", [])[:6])
            lines.append(
                f"| {article} | {lead.get('source_count', 0)} | {table_counts(lead.get('topics', {}), 5)} | {table_counts(lead.get('procedural_signals', {}), 5)} | `{record_ids}` |"
            )
    else:
        lines.append("No article-specific public-safe leads were inferred.")
    lines.extend(
        [
            "",
            "## Use In The Toolkit",
            "",
            "- Use this meeting summary to identify Natick-specific prior-practice leads for future moderator preparation.",
            "- Verify any lead against local source records and official rules before relying on it during Town Meeting.",
            "- For another town, regenerate this layer from that town's own read-only historical source set.",
            "",
        ]
    )
    write_text(output_dir / "meetings" / f"{meeting_id.lower().replace(' ', '-')}.md", "\n".join(lines))


def write_readme(output_dir: Path, synthesis: dict[str, object]) -> None:
    coverage = synthesis["coverage"]
    patterns = synthesis["patterns"]
    topic_counts = coverage["topics"]
    signal_counts = coverage["procedural_signals"]
    lines = [
        "# Natick Public-Safe Historical Synthesis",
        "",
        "This folder demonstrates what the toolkit can produce for a moderator after a town supplies a read-only body of past Town Meeting working files.",
        "",
        "The synthesis is public-safe by design: it includes aggregate patterns, article leads, procedural signals, and local evidence record IDs, but no raw extracted text and no source files.",
        "",
        "## Coverage",
        "",
        "| Measure | Value |",
        "| --- | --- |",
        f"| Meetings | {coverage['meeting_count']} |",
        f"| Source records reviewed locally | {coverage['source_record_count']} |",
        f"| Extraction statuses | {table_counts(coverage['status_counts'])} |",
        f"| Source categories | {table_counts(coverage['source_categories'], 10)} |",
        f"| Topic signals | {table_counts(topic_counts, 10)} |",
        f"| Procedural signals | {table_counts(signal_counts, 10)} |",
        "",
        "## Pattern Index",
        "",
        "### Topic Patterns",
        "",
    ]
    for topic, data in list(patterns["topics"].items())[:8]:
        lines.append(f"- **{topic}**: {data['source_count']} article-level signal(s). {data['moderator_use']}")
    lines.extend(["", "### Procedural Patterns", ""])
    for signal, data in list(patterns["procedural_signals"].items())[:8]:
        lines.append(f"- **{signal}**: {data['source_count']} article-level signal(s). {data['moderator_use']}")
    lines.extend(
        [
            "",
            "## Prototype Moderator Questions",
            "",
            "Run the local question prototype against the public synthesis:",
            "",
            "```sh",
            "python3 tools/answer_natick_history_question.py \"What prior examples should I review for a zoning article with possible amendments?\"",
            "```",
            "",
            "Example questions this layer can answer:",
            "",
            "- What Natick history should I review before a zoning article?",
            "- Have referrals appeared often, and where should I look?",
            "- What should I watch for if an amendment is expected?",
            "- Are there past examples involving reconsideration?",
            "- Which recent meetings had consent-handling materials?",
            "",
            "The answers are preparation leads. They do not state legal rules or final moderator rulings without reviewer confirmation against official sources.",
            "",
            "## Meeting Files",
            "",
        ]
    )
    for meeting_id in synthesis["meetings"]:
        slug = meeting_id.lower().replace(" ", "-")
        lines.append(f"- [{meeting_id}](meetings/{slug}.md)")
    lines.append("")
    write_text(output_dir / "README.md", "\n".join(lines))


def write_question_examples(output_dir: Path, synthesis: dict[str, object]) -> None:
    examples = [
        ("Zoning article with amendments", "What prior examples should I review for a zoning article with possible amendments?"),
        ("Referral risk", "Have referrals appeared often, and where should I look before Town Meeting?"),
        ("Debate management", "What history helps me prepare for debate and decorum issues?"),
        ("Budget article", "What should I review before a budget or finance article?"),
        ("Reconsideration", "Are there past examples involving reconsideration?"),
    ]
    lines = [
        "# Moderator Question Examples",
        "",
        "These examples show how the public-safe synthesis can support future-meeting preparation without exposing raw historical text.",
        "",
    ]
    for title, question in examples:
        lines.append(f"## {title}")
        lines.append("")
        lines.append("```sh")
        lines.append(f"python3 tools/answer_natick_history_question.py \"{question}\"")
        lines.append("```")
        lines.append("")
    write_text(output_dir / "moderator-question-examples.md", "\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", default=str(DEFAULT_INPUT_DIR))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()

    records_by_meeting = load_deep_records(Path(args.input_dir))
    synthesis = build_synthesis(records_by_meeting)
    output_dir = Path(args.output_dir)
    write_json(output_dir / "history-synthesis.json", synthesis)
    for meeting in synthesis["meetings"].values():
        write_meeting_md(output_dir, meeting)
    write_readme(output_dir, synthesis)
    write_question_examples(output_dir, synthesis)
    print(f"Wrote public-safe synthesis: {output_dir}")
    print(f"Meetings synthesized: {synthesis['coverage']['meeting_count']}")
    print(f"Source records summarized: {synthesis['coverage']['source_record_count']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
