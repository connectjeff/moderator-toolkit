# Toolkit commands

Use commands from the checkout with native Python. The launcher can run supported commands against a separate moderator workspace. Run `--list` to see available commands and `--help` on a command for its arguments.

```sh
python "/path/to/checkout/plugins/moderator-toolkit/scripts/toolkit.py" --workspace "/path/to/workspace" init
python "/path/to/checkout/plugins/moderator-toolkit/scripts/toolkit.py" --workspace "/path/to/workspace" search_meeting_archive --town "YOURTOWNNAME"
```

Use a meeting folder under the [archive layout](../../../docs/statewide-meeting-cache.md), and take its meeting ID from `manifest.json`. The [workflow](../../../docs/workflow.md) describes how to assemble, rebuild, and sign off on that evidence.

| Task | Command |
| --- | --- |
| Import a reviewed public archive selection | `python tools/import_town_meeting_cache.py --help` |
| Search public evidence across meetings | `search_meeting_archive` |
| Build article decision records and render follow-up, fiscal, rules, or change views | `article_research` |
| Download sources named in a manifest | `archive_manifest_sources` |
| Extract archived PDF text | `extract_archived_pdf_text` |
| Extract warrant articles and committee positions | `parse_warrant_articles`, `parse_fincom_recommendations` |
| Attach article-specific sources and parse motions and actions | `build_article_source_index`, `parse_motion_documents`, `parse_action_documents` |
| Generate Markdown article briefs and an HTML meeting report | `generate_article_briefs`, `generate_meeting_reports` |
| Build a town’s review bundles from the checkout | `python tools/build_town_reports.py --town-id "YOURTOWNID" --town-name "YOURTOWNNAME"` |
| Obtain an evidence revision for a private moderator review | `meeting_review` |

Use only verified public records in shared outputs. The [private reference guide](private-reference.md) covers the separate TMT4 commands.
