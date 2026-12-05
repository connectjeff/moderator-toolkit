# Research method and data fields

This index maps publication locations for Massachusetts Town Meeting records. The [Markdown index](README.md) is the lookup table. [town-sources.json](town-sources.json) records the selected source URLs, their evidence basis, and the municipal scope. The `massachusetts-town-meeting-index` skill describes how to refresh the index. In a repository checkout, edit the JSON records and run `python tools/render_town_meeting_index.py` to regenerate the Markdown table.

## Scope

The Commonwealth's website directory supplied 351 municipalities. The Massachusetts Municipal Association's government-form directory distinguishes 259 open and 33 representative Town Meetings from 59 municipalities with council legislatures. The structured records include the 59 roster exclusions for comparison. Local government pages resolve exceptions where a municipal name or an older record could be misleading. [Commonwealth website directory](https://www.mass.gov/lists/massachusetts-city-and-town-websites) · [MMA government-form directory](https://www.mma.org/wp-content/uploads/2020/12/2021-22-MMA-Directory_FormsOfGov.pdf) · [MMA member roster](https://www.mma.org/members/member-communities/) · [North Attleborough charter](https://www.northattleborough.gov/1014/Town-Charter) · [Weymouth Town Government](https://www.weymouth.ma.us/2185/Town-Government)

Monroe has a Town Meeting entry and an official clerk-office reference. The Commonwealth says Monroe has no town website. The Chamber of Commerce profile in the Commonwealth's municipal website directory is retained as a directory reference. [Commonwealth clerk-office directory](https://www.mass.gov/info-details/business-certificates-dba-in-massachusetts)

## How links were researched

Municipal sites were searched for standing Town Meeting pages, clerk archives, individual annual and special meeting pages, and Finance, Advisory, Appropriation, or Warrant Committee pages. The research used direct retrieval, municipal sitemaps, and official-domain search results, with targeted follow-up for gaps, site migrations, and ambiguous candidate links. Where a general meeting page led to a distinct warrant or proceedings archive, the table gives the more specific source for that category. A dated publication can provide a usable entry point even when a standing archive remains unresolved.

The table records locations observed during research, including historical examples. It does not inventory every meeting or verify that every file linked by a town is available and current. Some servers reject automated retrieval, and search indexes can retain old URLs. An unresolved field means the research did not establish a reliable publication link. Coverage counts describe links located during this research.

The [public meeting availability inventory](meeting-availability.md) reports how many distinct meeting records could be identified for each town and how far back the dated listings go.

For additional historical follow-up, the State Library preserves municipal annual reports. Some reports include clerk proceedings or committee recommendations. Inspect the report contents before citing an outcome or a recommendation from it. [State Library annual report holdings](https://www.mass.gov/info-details/massachusetts-state-and-local-resources-in-the-state-library)

## Structured fields

| Field | Meaning |
| --- | --- |
| `research_date` | Snapshot date for the roster and research. |
| `home_url` | Municipal home page or recognized municipal redirect. Monroe has a null value. |
| `directory_url` | Original community link in the Commonwealth directory. |
| `sources` | Selected links keyed by role. An absent role remains unresolved. |
| `sources.*.basis` | `official content checked` means the municipal listing or a document was inspected. `retrieved with document link` means a relevant document or section was linked on a retrieved page. `retrieved` or `page retrieved` means the page or file was reachable and its role was assigned from labels, URLs, page metadata, or indexed text. `official index` means the available evidence came from a search-indexed official URL. `municipal sitemap` means the town’s current navigation identifies the page. Special cases explicitly indicate a pending direct check. |
| `sources.*.scope` | Standing page, archive, dated page, or individual document. A dated page or document is an example and can have a more recent counterpart. |
| `example_url` and `example_label` | An observed outbound link that illustrates the role. The hosting page remains the index entry. Follow that page to confirm origin and version. |
| `evidence_url` | Separate page documenting the connection, such as a municipal page linking a hosted committee site. |
| `finance_location` | `meeting_page`, `committee_page`, or `separate_report` when a report or article recommendations were located. `committee_only` records a committee page without verified report availability. `unresolved` means neither was established. |

Warrants include signed or approved warrants and article text when available. Supporting materials include motions, presentations, handouts, annotated warrants, voter packets, and meeting-specific budget documents. Outcome links lead to clerk minutes, proceedings, records of action, or article votes. Election results, committee minutes, and explicitly unofficial votes require their own labels and do not establish final Town Meeting disposition.
