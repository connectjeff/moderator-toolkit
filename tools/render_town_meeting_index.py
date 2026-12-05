"""Render and validate the public Massachusetts Town Meeting source index."""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


REFERENCE_DIR = Path(__file__).resolve().parents[1] / "data/sources/massachusetts-town-meetings"
MEETING_ROLES = {"meeting", "warrant", "supporting", "outcomes"}
FINANCE_LABELS = {
    "meeting_page": "On meeting page",
    "warrant_packet": "In warrant packet",
    "committee_page": "On committee page",
    "separate_report": "Separate report or archive",
}


def markdown_link(label: str, url: str) -> str:
    target = urlsplit(url)
    if target.scheme not in {"http", "https"} or not target.hostname:
        raise ValueError(f"Invalid public source URL: {url!r}")
    label = re.sub(r"[\[\]|]", r"\\\g<0>", " ".join(label.split()))
    href = quote(url, safe=":/?#[]@!$&'*+,;=%-")
    return f"[{label}]({href})"


def source_cell(sources: dict, role: str) -> str:
    source = sources.get(role)
    if not source:
        return "—"
    label = source["description"]
    if role in MEETING_ROLES and source["scope"] in {"document", "dated_page"}:
        years = re.findall(r"\b20[0-3]\d\b", source["title"] + " " + unquote(source["url"]))
        if years and years[0] not in label:
            label += f" ({years[0]})"
    if source["basis"].endswith("direct check unresolved"):
        label += " · check pending"
    return markdown_link(label, source["url"])


def town_row(town: dict) -> str:
    name = town["municipality"]
    sources = town["sources"]
    home = town["home_url"]
    first = markdown_link(name, home) if home else name
    if town["government"] == "representative town meeting":
        first += " (RTM)"
    meeting = source_cell(sources, "meeting" if "meeting" in sources else "clerk")
    if meeting == "—" and home:
        meeting = markdown_link("Town site · locate records", home)
    committee = source_cell(sources, "committee")
    finance_location = town["finance_location"]
    if finance_location in FINANCE_LABELS:
        report = sources["finance_report"]
        finance = markdown_link(FINANCE_LABELS[finance_location], report["url"])
        if "committee" in sources and report["url"] != sources["committee"]["url"]:
            finance += f" · {committee}"
    elif finance_location == "committee_only":
        if committee == "—" or "finance_report" in sources:
            raise ValueError(f"Inconsistent committee-only status for {name}")
        finance = f"{committee} · report unresolved"
    elif finance_location == "unresolved" and "finance_report" not in sources and "committee" not in sources:
        finance = "—"
    else:
        raise ValueError(f"Invalid finance location for {name}: {finance_location}")
    cells = [first, meeting, *(source_cell(sources, role) for role in ("warrant", "supporting", "outcomes")), finance]
    return "| " + " | ".join(cells) + " |"


def render(index: dict) -> str:
    towns = sorted(index["towns"], key=lambda town: town["municipality"].casefold())
    names = [row["municipality"].casefold() for row in [*towns, *index["council_governments_excluded"]]]
    if len(towns) != index["town_meeting_count"] or len(names) != len(set(names)):
        raise ValueError("Municipal roster has a count mismatch or a duplicate town.")
    forms = Counter(town["government"] for town in towns)
    if set(forms) != {"open town meeting", "representative town meeting"}:
        raise ValueError("Unexpected government form in Town Meeting roster.")
    for town in towns:
        for source in town["sources"].values():
            for field in ("url", "example_url", "evidence_url"):
                if field in source:
                    markdown_link("", source[field])
    count = Counter(role for town in towns for role in town["sources"])
    meetings = sum(bool(MEETING_ROLES.intersection(town["sources"])) for town in towns)
    committees = sum(town["finance_location"] == "committee_only" for town in towns)
    researched = date.fromisoformat(index["research_date"])
    when = f"{researched:%B} {researched.day}, {researched.year}"
    roster = index["roster_sources"]
    references = " · ".join([
        markdown_link("Commonwealth municipal website directory", roster["municipal_websites"]),
        markdown_link("MMA government-form directory", roster["government_forms"]),
    ])
    rows = "\n".join(town_row(town) for town in towns)
    notes = []
    for town in towns:
        if "notes" in town:
            citation = f" {markdown_link('Source', town['notes_url'])}" if town.get("notes_url") else ""
            notes.append(f"- **{town['municipality']}**. {town['notes']}{citation}")
    notes_section = "\n\n## Local access notes\n\n" + "\n".join(notes) if notes else ""
    return f"""# Massachusetts Town Meeting source index

**Research date:** {when}. The index includes **{len(towns)} municipalities** with a Town Meeting legislature, including {forms['representative town meeting']} representative Town Meetings (RTM). Start with the meeting or clerk link, then check the locations for individual material types. {references}

| Coverage | Towns |
| --- | ---: |
| At least one meeting-specific page or document located | {meetings} |
| Warrants or warrant articles located | {count['warrant']} |
| Supporting materials located | {count['supporting']} |
| Outcome sources located | {count['outcomes']} |
| Finance or advisory reports or recommendations located | {count['finance_report']} |
| Committee page located, report still unresolved | {committees} |

**—** means a source for that category remains unresolved. A year identifies a dated example where the source gives one. The finance column shows where a report or recommendations were located. See the [research method and verification status](method.md) or the [structured records](town-sources.json).

| Town and municipal site | Meeting or clerk | Warrants | Supporting materials | Outcomes | Finance or advisory reports |
| --- | --- | --- | --- | --- | --- |
{rows}{notes_section}
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the checked-in Markdown matches the source records.")
    args = parser.parse_args()
    data = json.loads((REFERENCE_DIR / "town-sources.json").read_text(encoding="utf-8"))
    markdown = render(data)
    target = REFERENCE_DIR / "README.md"
    if args.check:
        if target.read_text(encoding="utf-8") != markdown:
            parser.error("The Markdown index is stale. Run python tools/render_town_meeting_index.py.")
        print(f"Verified the Markdown index for {data['town_meeting_count']} towns.")
    else:
        target.write_text(markdown, encoding="utf-8")


if __name__ == "__main__":
    main()
