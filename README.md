# Massachusetts Town Moderator’s Toolkit

A source repository and agent plugin for preparing Massachusetts Town Meeting sessions. It includes a statewide publication index, a cache of official meeting documents, and tools that turn those documents into draft moderator briefs. Moderators supply their local charter, bylaws, adopted rules, and current motion versions.

The cached records, examples, and workflows apply to Massachusetts Town Meeting only. *Town Meeting Time*, fourth edition (TMT4), also discusses Town Meeting practice outside Massachusetts. This toolkit is designed around Massachusetts law, local rules, and municipal records. [Massachusetts Moderators Association’s overview of TMT4](https://massmoderators.org/tmt4/).

## Who this is for

This toolkit is designed for Massachusetts Town Meeting moderators to facilitate their work before, during and after Town Meeting. Massachusetts has approximately 292 town moderator roles, corresponding to its 292 towns with Town Meeting government, according to the [Massachusetts Municipal Association's 2023 overview](https://www.mma.org/local-government-101/). This is an estimate of roles, not a count of currently serving individuals or association members; a moderator may also be chosen for an individual meeting under [state law](https://malegislature.gov/Laws/GeneralLaws/Parti/Titlevii/Chapter39/Section14).

The plugin includes related skills for session preparation, warrant and motion scope review, procedural research, official document processing, private reference lookup, and post-meeting reconciliation. It produces draft briefs, proposed rulings, speaking notes and follow-up records for moderator review.

Start with [plugin setup and commands](plugins/moderator-toolkit/README.md), [workflow](docs/workflow.md), and [source policy](docs/official-source-policy.md).

## Find a town and its meeting records

- [Public Massachusetts Town Meeting reference library](data/sources/town-meeting-authorities/README.md) includes cached statutes and decisions, page references to public guides, and sources for verifying town-specific rules.
- [Statewide source index](data/sources/massachusetts-town-meetings/README.md) lists all 292 Town Meeting municipalities, links to identified official publication pages and municipal sites, and records where committee reports were found.
- [Public meeting availability](data/sources/massachusetts-town-meetings/meeting-availability.md) shows how many meetings could be identified in each town’s public listings and the earliest and latest dates found.
- [Statewide meeting cache](data/towns/README.md) lists the dated meeting workspaces and reports available in this checkout. Each folder includes a manifest, original documents, extracted text, moderator briefs where article headings were recovered, and a report. The [cache method](docs/statewide-meeting-cache.md) explains how sources were selected and what remains unresolved.

## Plugin skills and examples

Open the repository in Codex and use the [plugin and launcher from the checkout](plugins/moderator-toolkit/README.md). Ask for a skill by name or describe the work you need. Replace `YOURTOWNNAME`, `MEETINGDATE`, and `PEERTOWN1` through `PEERTOWN3` placeholders with the details for your meeting or research.

| Skill | What it does | Example prompt |
| --- | --- | --- |
| [`moderator-toolkit`](plugins/moderator-toolkit/skills/moderator-toolkit/SKILL.md) | Coordinates preparation and selects the source, procedure, or session workflow for your stage of work. | “Use `moderator-toolkit` to prepare for the fall Town Meeting in YOURTOWNNAME. Identify what is ready for review, which sources are missing, and what the chair should say about quorum and speaking under our local rules.” |
| [`refresh-state-caches`](plugins/moderator-toolkit/skills/refresh-state-caches/SKILL.md) | Forces a live check of statewide law, guidance, and municipal publication links. | “Use `$refresh-state-caches` to recache changed sources and report moved links, amended sections, effective dates, and sources you could not verify.” |
| [`refresh-town-caches`](plugins/moderator-toolkit/skills/refresh-town-caches/SKILL.md) | Forces a live check of a town’s governing documents and public meeting records. | “Use `$refresh-town-caches` for YOURTOWNNAME. Check the clerk’s website for bylaw changes and moved links. Preserve prior versions and flag anything that changes quorum, speaking, or voting.” |
| [`massachusetts-town-meeting-index`](plugins/moderator-toolkit/skills/massachusetts-town-meeting-index/SKILL.md) | Finds and refreshes the official publication locations for warrants, supporting materials, outcomes, and committee reports. | “Use `massachusetts-town-meeting-index` to find the current warrant, action archive, and finance or advisory committee reports for YOURTOWNNAME. Check whether the links still resolve.” |
| [`comparative-town-meeting-research`](plugins/moderator-toolkit/skills/comparative-town-meeting-research/SKILL.md) | Compares how other towns proposed, reviewed, amended, and voted on a similar issue. | “Use `comparative-town-meeting-research` to find Massachusetts towns that considered creating a housing trust. Compare the committee recommendations and final votes, and explain any local rules that affect the comparison.” |
| [`town-meeting-archive`](plugins/moderator-toolkit/skills/town-meeting-archive/SKILL.md) | Finds and processes the public meeting history of one town in the moderator’s local workspace. | “Use `$town-meeting-archive` to build a local archive for YOURTOWNNAME. Follow the town’s current and historical listings and show which meetings have warrants, committee reports, votes, and later decisions. Save the bylaws and meeting rules that applied on different dates.” |
| [`town-meeting-history`](plugins/moderator-toolkit/skills/town-meeting-history/SKILL.md) | Writes a shareable Markdown report on a town’s financial decisions, major actions and resolutions, and recurring issues. | “Use `$town-meeting-history` to write a presentation-ready report for YOURTOWNNAME. Compare adopted operating budgets across fiscal years, list borrowing authorizations separately, and flag gaps in the public record.” |
| [`meeting-sources`](plugins/moderator-toolkit/skills/meeting-sources/SKILL.md) | Gathers the official documents for a specific meeting and records their origin, versions, and checksums. | “Use `meeting-sources` to assemble the issued warrant, recommendation book, motions, and clerk minutes for the Town Meeting in YOURTOWNNAME on MEETINGDATE. Mark which records you can verify.” |
| [`article-scope-review`](plugins/moderator-toolkit/skills/article-scope-review/SKILL.md) | Compares a proposed motion or amendment with the actual warrant notice and identifies scope questions. | “Use `article-scope-review` to compare the attached substitute motion with Article 7 as issued. Show what each clause changes and whether a special act or local rule affects how I can take up the motion.” |
| [`article-decision-record`](plugins/moderator-toolkit/skills/article-decision-record/SKILL.md) | Traces what was proposed, recommended, moved, voted, and decided later. | “Use `$article-decision-record` for Article 7 in YOURTOWNNAME on MEETINGDATE. Trace the warrant, committee recommendation, amendments, and final vote. Cite the official record for each and flag any unresolved outcomes.” |
| [`procedural-research`](plugins/moderator-toolkit/skills/procedural-research/SKILL.md) | Researches a floor question against current law, the town’s adopted rules, and authorized local references. | “Use `$procedural-research` to compare how YOURTOWNNAME handled reconsideration on MEETINGDATE with the rule in effect today. Cite the meeting record and the applicable rule for each date. Explain which parts of your answer depend on local bylaws or adopted rules.” |
| [`reasonable-accommodations`](plugins/moderator-toolkit/skills/reasonable-accommodations/SKILL.md) | Helps moderators respond to disability-related requests using the [cached Massachusetts accessibility memo and legal guidance](data/sources/town-meeting-accessibility/README.md). | “Use `$reasonable-accommodations` for Town Meeting in YOURTOWNNAME on MEETINGDATE. An eligible member cannot attend in person because of a disability and asks to participate remotely. How can we support their ability to speak and vote, and what should I confirm with the ADA coordinator and town clerk about our local voting and speaking procedures?” |
| [`prop-2-5-article-review`](plugins/moderator-toolkit/skills/prop-2-5-article-review/SKILL.md) | Traces how a warrant article and proposed motion relate to Proposition 2½, borrowing, and any ballot question. | “Use `prop-2-5-article-review` to review our school construction borrowing article and draft ballot question. Identify what Town Meeting would authorize and which conditions depend on the election. Flag any local charter or bylaw provisions that affect the authorization process.” |
| [`session-preparation`](plugins/moderator-toolkit/skills/session-preparation/SKILL.md) | Produces a session plan, article briefs, floor scripts, and a list of unresolved decisions. | “Use `$session-preparation` to compare the refreshed packet with my last review. Flag changed motions, recommendations, and withdrawals. Use our bylaws and adopted rules for speaker recognition and vote verification in the chair’s notes.” |
| [`meeting-closeout`](plugins/moderator-toolkit/skills/meeting-closeout/SKILL.md) | Reconciles the votes and adopted language with official minutes and records the follow-up. | “Use `$meeting-closeout` to reconcile the clerk’s final minutes with the motion log. Link any later Attorney General decisions or ballot results to the affected articles and flag follow-up that remains unverified.” |
| [`tmt4-reference`](plugins/moderator-toolkit/skills/tmt4-reference/SKILL.md) | Answers terminology and procedure questions from the moderator’s authorized copy of *Town Meeting Time*, fourth edition, with printed page citations. | “Use `$tmt4-reference` to look up ‘point of order’ in my copy of *Town Meeting Time*, fourth edition. Explain what it means and when a member may raise one. Cite the printed page number for each part of the answer. Check whether a local rule changes how the chair handles it in YOURTOWNNAME.” |

## Check which rules apply

Town Meeting answers can differ by town or meeting date. Ask the toolkit to cite the state statute and the applicable charter, special act, bylaw, or adopted rule. Quorum, speaking time, the order of business, and methods of verifying votes are useful points to check. The [public reference library](data/sources/town-meeting-authorities/README.md) gives source links and pinpoints even if you have no local TMT4 copy.

- “Use `$procedural-research` to explain who can challenge a declared vote in YOURTOWNNAME on MEETINGDATE. Cite G.L. c. 39, § 15 and any local rule that changes how the vote is verified. Explain when a count is independently required and draft what I should announce from the chair.”
- “Compare the quorum and speaking rules for YOURTOWNNAME and PEERTOWN1. Cite the local provision for each answer, say whether the meetings use the same form, and flag anything you cannot verify.”

Run **“Refresh state caches”** to recheck statewide authorities and publication URLs. Run **“Refresh town YOURTOWNNAME caches”** to recheck the named town’s charter, bylaws, adopted rules, and public meeting materials. Both requests force a live check. Specify **“bylaws only”** or a date range when you want a narrower town refresh.

## Comparative research

In Codex, ask for `$comparative-town-meeting-research` and give it an issue, proposed motion, or warrant article. Add peer towns, a date range, or a meeting form if those matter to your comparison. The skill searches the local cache and follows up with official municipal sources for missing and newer records. It returns a cited comparison of what was proposed, who recommended what, what reached the floor, and how Town Meeting acted. It flags missing evidence and explains differences that affect how an example applies to your town.

- “Use `$comparative-town-meeting-research` to find how Massachusetts towns handled citizen petitions to add accessory dwelling units. Include withdrawn or referred articles if the official record establishes what happened.”
- “Use `$comparative-town-meeting-research` to compare our proposed land purchase motion with similar articles in PEERTOWN1, PEERTOWN2, and PEERTOWN3 since 2023. Cite the warrant, finance or advisory report, motion as voted, and recorded result for each match.”

## Build a local town archive

Ask `$town-meeting-archive` to collect public records for `YOURTOWNNAME`. You can specify a date range or ask for the available public history. It follows the town’s publication pages and older archives, processes the records, and writes a local meeting index with sources and coverage gaps. The resulting archive can support later procedural and comparative research.

## Historical reports

Use `$town-meeting-history` to turn a town archive into a Markdown report you can share or use to prepare a presentation. The skill uses the full available history unless you specify a date range. See the [Natick example](data/towns/natick/history/README.md) and the [full archive search guide](plugins/moderator-toolkit/references/archive-research.md) for searching older records from the command line.

## Run article research from the checkout

Set `YOURTOWNID` to the town’s archive folder and `MEETINGSLUG` to a dated meeting folder. These examples write an article timeline and a townwide fiscal comparison as Markdown.

```sh
python tools/article_research.py decisions "data/towns/YOURTOWNID/meetings/MEETINGSLUG" --article 7 --output .private/article-7.md
python tools/article_research.py fiscal "data/towns/YOURTOWNID/meetings" --output .private/fiscal-history.md
```

The [article research guide](docs/article-research.md) also shows how to save a packet baseline, compare it after a source refresh, and generate follow-up and rules reports.

## Private references

Each moderator supplies an authorized local copy of *Town Meeting Time*, fourth edition. The copy and its reference files stay in ignored local storage under `tmt4/`. Private working papers stay in `.private/`. See [TMT4 setup](data/sources/tmt4.md).

## Python and dependencies

Use native Python 3.10 or newer for the optional command-line tools. See the [Python downloads](https://www.python.org/downloads/) and [platform setup instructions](docs/setup.md).

Install the base dependency in a virtual environment using `python -m pip install -r requirements.txt`. [requirements.txt](requirements.txt) specifies `pypdf>=6.0,<7.0` for extracting text from PDFs. [pypdf on PyPI](https://pypi.org/project/pypdf/)

Dependencies for optional local tools are documented in the [private reference setup](plugins/moderator-toolkit/references/private-reference.md).

## Run the tools locally

Install dependencies and run the local checks from the repository checkout.

```sh
python -m pip install -r requirements.txt
python tools/check.py
```

### Town report rebuild example

This command rebuilds HTML reports and Markdown moderator packets from a town’s cached meeting files. Replace `YOURTOWNID` with the town’s folder ID and `YOURTOWNNAME` with its display name. Find both in the [statewide meeting cache](data/towns/README.md).

```sh
python tools/build_town_reports.py --town-id "YOURTOWNID" --town-name "YOURTOWNNAME"
```

See the [workflow](docs/workflow.md) for source extraction and local moderator sign-off.

## License

This project is provided as-is for municipal government use. The plugin conveys no rights to third-party source materials.

To use the toolkit’s TMT4 features, you must purchase and provide your own licensed copy of *Town Meeting Time*, fourth edition (TMT4). [Purchase TMT4 from the Massachusetts Moderators Association](https://massmoderators.org/tmt4/).

## Author and maintainer

Jeff Alderson, Town Moderator for the Town of Natick, Massachusetts, originally authored this toolkit and maintains it. [Official Natick Town Moderator page](https://www.natickma.gov/642/Moderator) · [Natick Town Meeting information](https://www.natickma.gov/375/Town-Meeting-Information)
