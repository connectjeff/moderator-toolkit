#!/usr/bin/env python3
"""Parse article records from extracted warrant text."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ARTICLE_HEADING = re.compile(
    r"^A?\s*rtic\s*le\s+([0-9](?:\s*[0-9]){0,2}[A-Z]?)\s*$",
    re.IGNORECASE,
)
PAGE_MARKER = re.compile(r"^--- Page [0-9]+ ---$")
SPONSOR_LINE = re.compile(r"^\(([^()]*)\)$")


def normalize_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip()


def normalize_text(text: str) -> str:
    text = text.replace("\ufb01", "fi").replace("\ufb00", "ff")
    text = re.sub(r"Fiscal Y ear", "Fiscal Year", text)
    return text


def body_start_index(lines: list[str]) -> int:
    matches = [index for index, line in enumerate(lines) if ARTICLE_HEADING.match(line)]
    for index in range(1, len(matches)):
        previous = ARTICLE_HEADING.match(lines[matches[index - 1]])
        current = ARTICLE_HEADING.match(lines[matches[index]])
        if previous and current and article_id(previous) == article_id(current):
            return matches[index]
    return matches[0] if matches else 0


def heading_indices(lines: list[str], start: int) -> list[tuple[int, str]]:
    result: list[tuple[int, str]] = []
    for index in range(start, len(lines)):
        match = ARTICLE_HEADING.match(lines[index])
        if match:
            result.append((index, article_id(match)))
    return result


def article_id(match: re.Match[str]) -> str:
    return re.sub(r"\s+", "", match.group(1)).upper()


def parse_article(article_id: str, raw_lines: list[str]) -> dict[str, object]:
    lines = [
        normalize_line(line)
        for line in raw_lines
        if normalize_line(line) and not PAGE_MARKER.match(normalize_line(line))
    ]
    title_lines: list[str] = []
    sponsor = ""
    body_start = 0

    for index, line in enumerate(lines):
        sponsor_match = SPONSOR_LINE.match(line)
        if sponsor_match:
            sponsor = sponsor_match.group(1)
            body_start = index + 1
            break
        title_lines.append(line)
    else:
        body_start = len(title_lines)

    title = normalize_line(" ".join(title_lines))
    warrant_text = normalize_line(" ".join(lines[body_start:]))
    return {
        "article": article_id,
        "title": title,
        "sponsor": sponsor,
        "warrant_text": warrant_text,
        "status": "parsed_from_warrant",
        "open_items": [
            "Confirm article title, sponsor, and text against the official warrant PDF.",
            "Attach article-specific motions, amendments, recommendations, and final action sources.",
        ],
    }


def parse_warrant(text: str) -> list[dict[str, object]]:
    lines = [normalize_line(line) for line in normalize_text(text).splitlines()]
    start = body_start_index(lines)
    headings = heading_indices(lines, start)
    articles: list[dict[str, object]] = []

    for position, (line_index, article_id) in enumerate(headings):
        next_index = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        raw_article_lines = lines[line_index + 1 : next_index]
        article = parse_article(article_id, raw_article_lines)
        if article["title"] or article["warrant_text"]:
            articles.append(article)
    return articles


LEXINGTON_HEADING = re.compile(r"^ARTICLE ([0-9]+[A-Z]?) (.+)$")
LEXINGTON_BODY = re.compile(r"^(?:To |Two |One |Three |Four |Five |Six |Seven |Eight |Nine )", re.I)


def parse_lexington_warrant(text: str) -> list[dict[str, object]]:
    """Parse the inline headings and trailing sponsor of the 2025 Lexington warrant."""
    lines = [normalize_line(line) for line in normalize_text(text).splitlines()]
    headings = []
    for index, line in enumerate(lines):
        match = LEXINGTON_HEADING.fullmatch(line)
        if match and not re.search(r"\.{3,}", line):
            headings.append((index, match.group(1), match.group(2)))
    articles = []
    for position, (start, number, title) in enumerate(headings):
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        section = [line for line in lines[start + 1:end] if line and not
                   (PAGE_MARKER.fullmatch(line) or line.isdecimal())]
        body_start = next((i for i, line in enumerate(section) if LEXINGTON_BODY.match(line)), None)
        if body_start is None:
            continue
        body = []
        sponsor = ""
        for line in section[body_start:]:
            if line.startswith("(Inserted by ") and line.endswith(")"):
                sponsor = line[len("(Inserted by "):-1]
                break
            if line.startswith(("DESCRIPTION:", "You are also to notify", "And you are directed")):
                break
            body.append(line)
        article = parse_article(number, [])
        article.update(title=" ".join([title, *section[:body_start]]), sponsor=sponsor,
                       warrant_text=" ".join(body))
        articles.append(article)
    if len({article["article"] for article in articles}) != len(articles):
        raise ValueError("Duplicate Lexington article headings require source review.")
    return articles


GENERIC_HEADING = re.compile(
    r"^ARTICLE(?:\s*:\s*|\s+)(?:NO\.\s*)?(\d{1,3}[A-Z]?)(?:\s*[:.\-–—]\s*|\s+|$)(.*)$",
    re.IGNORECASE,
)
ARTICLE_WORDS = {
    word: str(i) for i, word in enumerate(
        ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
         "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
         "eighteen", "nineteen", "twenty"), start=1,
    )
}
WORD_HEADING = re.compile(r"^ARTICLE\s+(" + "|".join(ARTICLE_WORDS) + r")(?=\s*[:.]|\s*$)\s*[:.]?", re.I)
GENERIC_BODY = re.compile(r"^(?:to (?:see|hear|elect|choose|determine|act|consider|take|receive|authorize|amend|raise|accept|vote)|"
                          r"(?:i|we) move|shall the town|the town (?:will|vote))\b", re.IGNORECASE)
GENERIC_END = re.compile(r"^(?:hereof fail not|and you are (?:hereby )?directed to serve|"
                         r"given under our hands|return of service|signed under our hands)\b", re.IGNORECASE)
GENERIC_SPONSOR = re.compile(r"^\(?(?:inserted|submitted|sponsored|requested) by[: ]+(.+?)\)?$", re.IGNORECASE)


def generic_article_sections(text: str) -> list[tuple[str, str, list[str]]]:
    """Find the most complete increasing run of explicit article headings."""
    lines = [normalize_line(line) for line in normalize_text(text).splitlines()]
    runs: list[list[tuple[int, str, str]]] = []
    for index, line in enumerate(lines):
        line = WORD_HEADING.sub(lambda match: f"Article {ARTICLE_WORDS[match[1].lower()]}:", line)
        match = GENERIC_HEADING.fullmatch(line)
        if not match or re.search(r"\.{3,}|\b(?:appears?|was|were|of the warrant|as amended)\s", match[2], re.I):
            continue
        article, heading = match[1].upper(), match[2]
        key = (int(re.match(r"\d+", article)[0]), article.lstrip("0123456789"))
        if not runs:
            runs.append([])
        if runs[-1]:
            previous = runs[-1][-1][1]
            previous_key = (int(re.match(r"\d+", previous)[0]), previous.lstrip("0123456789"))
            if key <= previous_key:
                if key[0] <= 2:
                    runs.append([])
                else:
                    continue
        runs[-1].append((index, article, heading))
    if not runs:
        return []
    def run_score(run):
        start, number, _ = run[0]
        end = run[-1][0]
        body_hits = sum(bool(GENERIC_BODY.match(line)) for line in lines[start:end+15])
        return (int(number.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")) == 1, len(run) + min(body_hits, len(run)),
                min(body_hits, len(run)), end)
    selected = max(runs, key=run_score)
    sections = []
    for position, (index, article, heading) in enumerate(selected):
        end = selected[position + 1][0] if position + 1 < len(selected) else len(lines)
        body = []
        for line in lines[index + 1:end]:
            if GENERIC_END.match(line):
                break
            if line and not (PAGE_MARKER.fullmatch(line) or line.isdecimal()):
                body.append(line)
        sections.append((article, heading, body))
    return sections


def parse_generic_warrant(text: str) -> list[dict[str, object]]:
    articles = []
    for number, heading, lines in generic_article_sections(text):
        if not lines and not heading:
            continue
        body_starts_in_heading = bool(GENERIC_BODY.match(heading))
        title = "" if body_starts_in_heading else heading
        body = [heading, *lines] if body_starts_in_heading else lines
        if not title and not body_starts_in_heading and lines and not GENERIC_BODY.match(lines[0]):
            title, body = lines[0], lines[1:]
        sponsor = next((m[1] for line in body if (m := GENERIC_SPONSOR.fullmatch(line))), "")
        articles.append({
            "article": number,
            "title": title[:150].strip() or f"Article {number}",
            "sponsor": sponsor,
            "warrant_text": " ".join(body),
            "status": "draft",
            "open_items": ["Check the article boundaries, title, and text against the original warrant."],
        })
    return articles


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--meeting-id", required=True)
    parser.add_argument("--layout", choices=("natick", "lexington", "generic"), default="natick")
    args = parser.parse_args()

    source_text = Path(args.input).read_text(encoding="utf-8")
    parsers = {"natick": parse_warrant, "lexington": parse_lexington_warrant, "generic": parse_generic_warrant}
    articles = parsers[args.layout](source_text)
    output = {
        "meeting_id": args.meeting_id,
        "source_text_path": Path(args.input).as_posix(),
        "article_count": len(articles),
        "articles": articles,
        "open_items": [
            "This parser uses extracted PDF text and should be reviewer-checked.",
            "The next feature should merge these article records with the manifest article-source index.",
        ],
    }
    if args.layout == "generic":
        output["open_items"] = ["Generic extraction requires comparison with the archived warrant across page breaks."]
        if not articles:
            output["open_items"].append("No reliable article headings were extracted. Consult the source or OCR the scan.")
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")
    print(f"Articles parsed: {len(articles)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
