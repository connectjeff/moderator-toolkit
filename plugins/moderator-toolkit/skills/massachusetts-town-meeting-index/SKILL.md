---
name: massachusetts-town-meeting-index
description: Find or refresh Massachusetts municipal Town Meeting source links for warrants, supporting documents, official outcomes, and Finance, Advisory, or Appropriation Committee recommendations.
---

# Massachusetts Town Meeting source index

For a lookup, start with the [statewide index](../../../../data/sources/massachusetts-town-meetings/README.md). For refreshes and machine-readable records, read the [research method and data fields](../../../../data/sources/massachusetts-town-meetings/method.md).

1. Identify the municipality and confirm that its legislative body uses open or representative Town Meeting. Reconcile the municipal roster and government-form directory. Use the municipality's current charter to resolve any conflict.
2. Start at the [Commonwealth's municipal website directory](https://www.mass.gov/lists/massachusetts-city-and-town-websites). Find the town's Town Meeting or Town Clerk publication page. Check the current site's sitemap when search results lead to retired pages. Use the State Library's municipal annual reports for historical records and towns with no municipal website. Prefer a standing archive, then a year-specific page, then an official direct document as a dated example. Follow official redirects and cross-links.
3. Check three distinct categories: warrants and articles, supporting materials such as motions and presentations, and formal outcomes such as clerk minutes, vote tables, or records of action. A warrant, annotated warrant, and committee recommendation can have different legal status. Confirm the municipality and meeting on direct documents.
4. Search for Finance Committee, Advisory Committee, Appropriation Committee, and local variants. Look for an article recommendation report or annotated warrant on the meeting page, a report on the committee site, or a linked separate report. Record a committee landing page independently when no recommendation report is visible.
5. Record the URL, evidence label, verification basis, and date. When an official page is available only through indexed content, label that basis. When a page or document type remains unresolved, record the gap and give the official town or clerk link as the next starting point. Never infer publication from a committee's statutory duties or from a search query alone.
6. In the repository, edit the structured file and regenerate the table with `python tools/render_town_meeting_index.py`. Recheck redirects and role assignments, compare the Town Meeting rows against the municipal roster, and summarize coverage by material type. Use only public sources in this reference set.

For records tied to a specific session, continue with the [meeting-sources skill](../meeting-sources/SKILL.md).
