# Statewide Town Meeting cache

The [town cache index](../data/towns/README.md) lists the workspaces that can be used immediately and shows towns with partial or unresolved coverage. The [statewide source index](../data/sources/massachusetts-town-meetings/README.md) remains the starting point for finding updates.

The [public meeting availability inventory](../data/sources/massachusetts-town-meetings/meeting-availability.md) gives per-town counts and date ranges for records identified in public listings.

## Selection and source provenance

The December 5, 2026 bootstrap searched the municipal publication pages, warrant archives, committee libraries, and official indexed documents for each of the 292 towns. It selected up to two of the most recent identifiable meeting instances with a downloadable warrant or Finance, Advisory, Appropriation, or Warrant Committee report. Annual and special meetings can count separately on the same date. A warrant by itself qualifies. A report is associated with a warrant only when meeting evidence supports the match. Some towns publish committee recommendations within the warrant packet.

Public PDFs, Word files, and occasional text-bearing municipal pages are cached in their original formats. The source manifest records the URL, publication page, retrieval date, meeting date evidence, and SHA-256 checksum. The extracted text and all downstream outputs are drafts. Poppler retained page boundaries for the bootstrap extraction. Tesseract supplied draft text for selected image-only PDFs, with the OCR status recorded in each manifest. Review the original warrant before relying on an article extract, and use the official clerk record for outcomes.

This pass does not establish universal two-meeting coverage. Municipal sites may block direct downloads, post scans without identifiable dates, change URLs, or publish records in a newer location the search did not find. The coverage file records one-meeting and no-qualified-download cases and records discovery counts. The newest cached date may precede a newer published meeting.

## Folder layout

- `data/towns/<town-id>/meetings/<date>-<kind>/manifest.json` records the sources and open review items.
- `sources/` under a meeting holds the original public files.
- `working/extracted-text/` holds source text, and `working/` also holds parser outputs.
- `articles/` and `report.html` hold generated moderator-facing drafts when the parser recovers usable headings.
- `public-records.md` can provide a meeting-level inventory of archived files and gaps. `research/` holds meeting-specific Markdown reviews based on published evidence.
- `research/article-evidence.json` holds verified entries for the [article research views](article-research.md). A rebuild writes the combined record to `working/article-decisions.json`.
- `data/towns/<town-id>/reports/` holds the town review index, bundled report, Markdown packet, and review data for each cached meeting.
- `data/towns/<town-id>/history/` can hold shareable, source-cited historical reports spanning meetings.

To rebuild reports from the repository root, replace `YOURTOWNID` with the town’s folder ID and `YOURTOWNNAME` with its display name. Find both in the [town cache index](../data/towns/README.md).

```sh
python tools/build_town_reports.py --town-id "YOURTOWNID" --town-name "YOURTOWNNAME"
```

The builder picks the town-specific meeting folders when present. To select one meeting, use `--meeting "MEETINGID"` and replace `MEETINGID` with the meeting’s ID as listed in its `manifest.json`. Use `--package-only` to refresh the review bundle from existing parser outputs. Local review records belong under ignored `.private/`.

## Import a reviewed selection

Use `tools/import_town_meeting_cache.py --help` to see the importer options. It takes one JSON file per town, with fields `town`, `form`, and `selected`. Each meeting entry has a `date` in ISO format, a `kind` of `annual`, `special`, or `unspecified`, and a `sources` array. Each source specifies its public `url`, `final_url`, publishing page `parent`, `label`, `document_role`, `extension`, verification basis `match`, `date_status`, `sha256`, and local staging paths `cache_file` and `cache_text`. Set `ocr_status` to document automated OCR. Original and extracted-text paths must be beneath the supplied cache root.

Review dates and document identity before importing. The importer verifies source checksums, uses the existing meeting report builder, and regenerates the town coverage files. Keep unverified candidates and external private working papers outside the public cache.

For a local archive, use `--all-meetings` with one town selection and a separate `--output` directory, such as `.private/town-archives`. The importer writes a town index and `coverage.json` in that directory’s town folder. Use an optional `meeting_id` when two separately numbered meetings share a date and type.
