# Town Moderator’s Toolkit

A source repository and agent plugin for preparing Massachusetts Town Meeting sessions. It includes a statewide publication index, a cache of official meeting documents, and tools that turn those documents into draft moderator briefs. Moderators supply their local charter, bylaws, adopted rules, and current motion versions.

## Who this is for

This toolkit is designed for Massachusetts Town Meeting moderators to facilitate their work before, during and after Town Meeting. Massachusetts has approximately 292 town moderator roles, corresponding to its 292 towns with Town Meeting government, according to the [Massachusetts Municipal Association's 2023 overview](https://www.mma.org/local-government-101/). This is an estimate of roles, not a count of currently serving individuals or association members; a moderator may also be chosen for an individual meeting under [state law](https://malegislature.gov/Laws/GeneralLaws/Parti/Titlevii/Chapter39/Section14).

The plugin includes related skills for session preparation, warrant and motion scope review, procedural research, official document processing, private OCR reference maintenance, and post-meeting reconciliation. It produces draft briefs, proposed rulings, speaking notes and follow-up records for moderator review.

Start with [plugin setup and commands](plugins/moderator-toolkit/README.md), [workflow](docs/workflow.md), and [source policy](docs/official-source-policy.md).

## Find a town and its meeting records

- [Statewide source index](data/sources/massachusetts-town-meetings/README.md) lists all 292 Town Meeting municipalities, links to identified official publication pages and municipal sites, and records where committee reports were found.
- [Statewide meeting cache](data/towns/README.md) lists the dated meeting workspaces and reports available in this checkout. Each folder includes a manifest, original documents, extracted text, moderator briefs where article headings were recovered, and a report. The [cache method](docs/statewide-meeting-cache.md) explains how sources were selected and what remains unresolved.

## Plugin skills and examples

Open the repository in Codex and use the [plugin and launcher from the checkout](plugins/moderator-toolkit/README.md). Ask for a skill by name or describe the work you need. Substitute your town, meeting, and article information in these examples.

| Skill | What it does | Example prompt |
| --- | --- | --- |
| [`moderator-toolkit`](plugins/moderator-toolkit/skills/moderator-toolkit/SKILL.md) | Coordinates preparation and selects the source, procedure, or session workflow for your stage of work. | “Use `moderator-toolkit` to prepare for my town’s fall Town Meeting. Identify what is ready for review, which sources are missing, and what to put in the chair’s session file.” |
| [`massachusetts-town-meeting-index`](plugins/moderator-toolkit/skills/massachusetts-town-meeting-index/SKILL.md) | Finds and refreshes the official publication locations for warrants, supporting materials, outcomes, and committee reports. | “Use `massachusetts-town-meeting-index` to find Lexington’s current warrant, action archive, and Appropriation Committee reports. Check whether the links still resolve.” |
| [`comparative-town-meeting-research`](plugins/moderator-toolkit/skills/comparative-town-meeting-research/SKILL.md) | Compares how other towns proposed, reviewed, amended, and voted on a similar issue. | “Use `comparative-town-meeting-research` to find Massachusetts towns that considered creating a housing trust. Compare the committee recommendations and the final vote.” |
| [`meeting-sources`](plugins/moderator-toolkit/skills/meeting-sources/SKILL.md) | Gathers the official documents for a specific meeting and records their origin, versions, and checksums. | “Use `meeting-sources` to assemble the issued warrant, recommendation book, motions, and clerk minutes for Acushnet’s June 29, 2026 meeting. Mark which records you can verify.” |
| [`article-scope-review`](plugins/moderator-toolkit/skills/article-scope-review/SKILL.md) | Compares a proposed motion or amendment with the actual warrant notice and identifies scope questions. | “Use `article-scope-review` to compare the attached substitute motion with Article 7 as issued. Show what each clause changes and identify the questions I should resolve before accepting the motion.” |
| [`procedural-research`](plugins/moderator-toolkit/skills/procedural-research/SKILL.md) | Researches a floor question against current law, the town’s adopted rules, and authorized local references. | “Use `procedural-research` to research a motion to reconsider after the original vote was announced. Use our adopted rules and cite the authorities that control the timing.” |
| [`prop-2-5-article-review`](plugins/moderator-toolkit/skills/prop-2-5-article-review/SKILL.md) | Traces how a warrant article and proposed motion relate to Proposition 2½, borrowing, and any ballot question. | “Use `prop-2-5-article-review` to review our school construction borrowing article and draft ballot question. Identify what Town Meeting would authorize and which conditions depend on the election.” |
| [`session-preparation`](plugins/moderator-toolkit/skills/session-preparation/SKILL.md) | Produces a session plan, article briefs, floor scripts, and a list of unresolved decisions. | “Use `session-preparation` to draft the first night’s agenda and chair notes from the reviewed warrant and motions. Flag consent items and decisions that need procedural review.” |
| [`meeting-closeout`](plugins/moderator-toolkit/skills/meeting-closeout/SKILL.md) | Reconciles the votes and adopted language with official minutes and records the follow-up. | “Use `meeting-closeout` to compare the clerk’s final minutes with the motion log. Record the adopted text, amendments, vote count, and any follow-up for each article.” |
| [`tmt4-reference`](plugins/moderator-toolkit/skills/tmt4-reference/SKILL.md) | Audits and searches the moderator’s authorized local TMT4 OCR with page-level review status. | “Use `tmt4-reference` to find the discussion of reconsideration in my local copy. Cite the printed page and tell me whether the passage was checked against the scan.” |

## Comparative research

In Codex, ask for `$comparative-town-meeting-research` and give it an issue, proposed motion, or warrant article. Add peer towns, a date range, or a meeting form if those matter to your comparison. The skill searches the local cache and follows up with official municipal sources for missing and newer records. It returns a cited comparison of what was proposed, who recommended what, what reached the floor, and how Town Meeting acted. It flags missing evidence and explains differences that affect how an example applies to your town.

- “Use `$comparative-town-meeting-research` to find how Massachusetts towns handled citizen petitions to add accessory dwelling units. Include withdrawn or referred articles if the official record establishes what happened.”
- “Use `$comparative-town-meeting-research` to compare our proposed land purchase motion with similar articles in Acton, Lexington, and Wellesley since 2023. Cite the warrant, finance or advisory report, motion as voted, and recorded result for each match.”

## Private references

Each moderator supplies an authorized local copy of Town Meeting Time. Root `tmt4/` and `.private/` are ignored local storage. No scans, book text, corrections, indexes, personal provenance, or private working papers are included in the plugin. See [TMT4 setup](data/sources/tmt4.md).

The former automatic private-history export pipeline is retired. Historical public claims must be supported independently by official published evidence. Existing local legacy artifacts have been preserved in ignored storage; do not run legacy scripts as an export workflow.

## Python and dependencies

Use native Python 3.10 or newer for the optional command-line tools. See the [Python downloads](https://www.python.org/downloads/) and [platform setup instructions](docs/setup.md).

Install the base dependency in a virtual environment using `python -m pip install -r requirements.txt`. [requirements.txt](requirements.txt) specifies `pypdf>=6.0,<7.0` for extracting text from PDFs. [pypdf on PyPI](https://pypi.org/project/pypdf/)

Private image OCR is optional:

- Install `Pillow` and `pillow-heif` with `python -m pip install Pillow pillow-heif` for the comparison OCR command. [Pillow](https://pypi.org/project/Pillow/) · [pillow-heif](https://pypi.org/project/pillow-heif/)
- Install the `tesseract` executable and its English language data and make the executable available on `PATH`. [Tesseract installation](https://tesseract-ocr.github.io/tessdoc/Installation.html)
- The primary macOS OCR script uses the Swift toolchain and Apple Vision. [Apple Vision text recognition](https://developer.apple.com/documentation/vision/recognizing-text-in-images)

## Run the tools locally

Install dependencies and run the local checks from the repository checkout.

```sh
python -m pip install -r requirements.txt
python tools/check.py
```

### Acushnet report rebuild example

This example uses Acushnet’s cached meeting files to rebuild its HTML reports and Markdown moderator packets. To use another town’s cache, choose its folder ID and town name from the [statewide meeting cache](data/towns/README.md).

```sh
python tools/build_town_reports.py --town-id acushnet --town-name Acushnet
```

See the [workflow](docs/workflow.md) for source extraction and local moderator sign-off.

## License

This project is provided as-is for municipal government use. The plugin conveys no rights to third-party source materials.

## Author and maintainer

Jeff Alderson, Town Moderator for the Town of Natick, Massachusetts, originally authored this toolkit and maintains it. [Official Natick Town Moderator page](https://www.natickma.gov/642/Moderator) · [Natick Town Meeting information](https://www.natickma.gov/375/Town-Meeting-Information)
