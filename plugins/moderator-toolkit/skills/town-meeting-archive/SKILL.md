---
name: town-meeting-archive
description: Build or refresh a local public Town Meeting archive for a named Massachusetts town. Discover meeting instances, archive official records and supporting materials, and process them for moderator research.
---

# Town Meeting archive

Identify the town and any requested date range. When no dates are given, inventory the public history that official sources expose. Put downloads, manifests, and generated artifacts in the moderator’s separate working folder. For a repository checkout, use ignored local storage for the new archive unless the user explicitly requests publication of that collection. Use only public sources for this workflow.

Use the [public reference library’s town-level rules layout](../../../../data/sources/town-meeting-authorities/README.md#town-level-rules) to collect the charter, special acts, bylaws, and adopted rules by version alongside the meetings. Follow [refresh town caches](../refresh-town-caches/SKILL.md) for the rules manifest and later refreshes.

## Inventory the town’s meetings

- Start with the [statewide publication index](../../../../data/sources/massachusetts-town-meetings/README.md) and [availability inventory](../../../../data/sources/massachusetts-town-meetings/meeting-availability.md). Check the town’s official root Town Meeting page, including side navigation and nested historical pages. Follow the Town Clerk, Archive Center, Document Center, committee, election, and Attorney General links where relevant. Check pagination, year selectors, archive dropdowns, and official-domain search results when the navigation stops.
- Give each meeting its own identity using the date, meeting type, and an explicit meeting number where the town held multiple meetings of the same type on one date. Treat continuation nights as sessions of the same meeting. Split combined annual and special pages into the actual meetings and associate each shared item only where the source supports the connection. Where the date is uncertain, record the evidence and its precision.

## Collect and process the public evidence

1. Gather issued warrants, Finance or Advisory Committee reports and supplements, clerk minutes, published official or unofficial vote counts, and Attorney General decisions. Capture article-specific motions and amendments, sponsor and board supporting materials, cited budget or capital exhibits, applicable versions of local rules and bylaws, and related ballot outcomes when published. Retain links and timestamps for recordings where they help verify a floor action.
2. Inspect each document to establish its role, meeting, article, and version. Preserve originals and record the original URL, publication page, retrieval date, and checksum in each meeting’s manifest. Deduplicate identical files while retaining publication links. Keep earlier and revised versions when their differences matter. Keep official minutes, unofficial tallies, committee votes, Attorney General decisions, and election results distinct.
3. Use the toolkit’s [source and report commands](../../references/commands.md) and [cache layout](../../../../docs/statewide-meeting-cache.md) to extract text and generate draft briefs, reports, and searchable article records. Use the importer’s `--all-meetings` option with one reviewed town selection and the local archive as the output. Inspect source pages for broken extraction, legacy layouts, tables, and scans. Record fields that need review and keep them traceable to the original document. Do not infer an approval, vote count, or article match from an unlabeled attachment or a missing record.
4. Link the warrant text, motion and amendments, recommendations, recorded local action, and subsequent decision for each article where the evidence permits. Use [meeting closeout](../meeting-closeout/SKILL.md) for reconciliation and [comparative research](../comparative-town-meeting-research/SKILL.md) to compare the resulting records with other towns.

## Deliver the local archive

Write a town index with meeting dates, source and output links, available record types, and gaps. Summarize the official locations checked, the public date range found, and the meeting and document counts. Label inaccessible links, dates with uncertain evidence, and records that need manual review. On refresh, reuse matching originals and preserve local review notes.
