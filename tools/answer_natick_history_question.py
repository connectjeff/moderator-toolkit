#!/usr/bin/env python3
"""Answer prototype moderator questions from the public-safe Natick synthesis."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


DEFAULT_SYNTHESIS = Path("data/towns/natick/public-synthesis/history-synthesis.json")

TOPIC_KEYWORDS = {
    "zoning and land use": ("zoning", "land", "bylaw", "map", "planning", "site", "district", "adu", "accessory"),
    "budget and finance": ("budget", "finance", "appropriation", "tax", "debt", "capital", "transfer", "revolving", "fund"),
    "schools and education": ("school", "education", "keefe", "student", "library"),
    "community preservation and facilities": ("cpa", "community preservation", "facility", "facilities", "historic", "open space", "recreation", "field"),
    "governance and committees": ("charter", "committee", "appointment", "select board", "governance", "hybrid"),
    "procedural floor management": ("procedure", "floor", "motion", "order", "scope", "threshold", "point of order"),
}

SIGNAL_KEYWORDS = {
    "amendments": ("amend", "amendment", "amended"),
    "referrals": ("refer", "referral"),
    "debate and decorum": ("debate", "decorum", "civility", "speaker", "speaking", "point of order"),
    "consent handling": ("consent",),
    "reconsideration": ("reconsider", "reconsideration"),
    "indefinite postponement": ("postpone", "postponement", "indefinite"),
    "procedural motions": ("procedural motion", "move article", "take out of order"),
    "substitute motions": ("substitute",),
}


def meeting_sort_key(meeting_id: str) -> tuple[int, int, str]:
    year_text, _, session = meeting_id.partition(" ")
    session_order = {"SATM": 0, "FATM": 1, "STM": 2}
    try:
        year = int(year_text)
    except ValueError:
        year = 0
    return (year, session_order.get(session, 99), session)


def article_sort_key(article: str) -> tuple[int, str]:
    match = re.fullmatch(r"([0-9]+)([A-Za-z]?)", article)
    if not match:
        return (9999, article)
    return (int(match.group(1)), match.group(2).casefold())


def load_synthesis(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def matched_labels(question: str, mapping: dict[str, tuple[str, ...]]) -> list[str]:
    lowered = question.casefold()
    matches = []
    for label, keywords in mapping.items():
        if any(keyword in lowered for keyword in keywords):
            matches.append(label)
    return matches


def article_from_question(question: str) -> str:
    match = re.search(r"\barticle\s+([0-9]{1,3}[A-Za-z]?)\b", question, re.IGNORECASE)
    return match.group(1).upper() if match else ""


def top_article_examples(pattern: dict[str, object], limit: int = 6) -> list[str]:
    articles_by_meeting = pattern.get("articles_by_meeting", {})
    if not isinstance(articles_by_meeting, dict):
        return []
    examples = []
    for meeting_id, articles in sorted(articles_by_meeting.items(), key=lambda item: meeting_sort_key(item[0]), reverse=True):
        if not isinstance(articles, dict):
            continue
        top_articles = ", ".join(f"Article {article}" for article in sorted(articles, key=article_sort_key)[:4])
        if top_articles:
            examples.append(f"{meeting_id}: {top_articles}")
        if len(examples) >= limit:
            break
    return examples


def article_specific_examples(synthesis: dict[str, object], article: str) -> list[str]:
    examples = []
    meetings = synthesis.get("meetings", {})
    if not isinstance(meetings, dict):
        return examples
    for meeting_id, meeting in sorted(meetings.items(), key=lambda item: meeting_sort_key(item[0]), reverse=True):
        if not isinstance(meeting, dict):
            continue
        article_leads = meeting.get("article_leads", {})
        if isinstance(article_leads, dict) and article in article_leads:
            lead = article_leads[article]
            if isinstance(lead, dict):
                signals = ", ".join(list((lead.get("procedural_signals") or {}).keys())[:4]) or "no procedural signal"
                topics = ", ".join(list((lead.get("topics") or {}).keys())[:4]) or "no topic signal"
                examples.append(f"{meeting_id} Article {article}: {lead.get('source_count', 0)} source lead(s); topics: {topics}; procedural: {signals}.")
    return examples


def answer(question: str, synthesis: dict[str, object]) -> str:
    topic_matches = matched_labels(question, TOPIC_KEYWORDS)
    signal_matches = matched_labels(question, SIGNAL_KEYWORDS)
    article = article_from_question(question)
    if not topic_matches and not signal_matches and not article:
        topic_matches = ["procedural floor management"]

    lines = [
        "# Natick History Question Prototype",
        "",
        f"Question: {question}",
        "",
        "Scope: public-safe Natick synthesis only. This provides preparation leads, not legal advice or final rulings.",
        "",
    ]

    if article:
        lines.append(f"## Article {article} Leads")
        lines.append("")
        article_examples = article_specific_examples(synthesis, article)
        if article_examples:
            for example in article_examples[:8]:
                lines.append(f"- {example}")
        else:
            lines.append("- No public-safe article-specific leads were found for that article number.")
        lines.append("")

    patterns = synthesis.get("patterns", {})
    topic_patterns = patterns.get("topics", {}) if isinstance(patterns, dict) else {}
    signal_patterns = patterns.get("procedural_signals", {}) if isinstance(patterns, dict) else {}

    if topic_matches:
        lines.append("## Topic Matches")
        lines.append("")
        for topic in topic_matches:
            pattern = topic_patterns.get(topic, {}) if isinstance(topic_patterns, dict) else {}
            lines.append(f"### {topic.title()}")
            lines.append("")
            lines.append(f"- Historical signal count: {pattern.get('source_count', 0)}")
            if pattern.get("moderator_use"):
                lines.append(f"- Moderator preparation use: {pattern['moderator_use']}")
            examples = top_article_examples(pattern)
            if examples:
                lines.append("- Natick examples to review:")
                for example in examples:
                    lines.append(f"  - {example}")
            lines.append("")

    if signal_matches:
        lines.append("## Procedural Matches")
        lines.append("")
        for signal in signal_matches:
            pattern = signal_patterns.get(signal, {}) if isinstance(signal_patterns, dict) else {}
            lines.append(f"### {signal.title()}")
            lines.append("")
            lines.append(f"- Historical signal count: {pattern.get('source_count', 0)}")
            if pattern.get("moderator_use"):
                lines.append(f"- Moderator preparation use: {pattern['moderator_use']}")
            examples = top_article_examples(pattern)
            if examples:
                lines.append("- Natick examples to review:")
                for example in examples:
                    lines.append(f"  - {example}")
            lines.append("")

    lines.extend(
        [
            "## Suggested Next Checks",
            "",
            "- Open the relevant meeting synthesis files under `data/towns/natick/public-synthesis/meetings/`.",
            "- Use evidence record IDs to trace back to local deep-extraction records when exact source review is needed.",
            "- Confirm any procedural conclusion against official law, local bylaws/rules, TMT4 where licensed, and the actual warrant/motion for the upcoming meeting.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="+")
    parser.add_argument("--synthesis", default=str(DEFAULT_SYNTHESIS))
    args = parser.parse_args()
    question = " ".join(args.question)
    print(answer(question, load_synthesis(Path(args.synthesis))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
