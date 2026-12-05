# Meeting Manifest Schema

Each Town Meeting folder should contain a `manifest.json` file generated from official source pages and reviewed as source material changes.

## Top-Level Fields

- `meeting_id`: Canonical identifier based on the date and type, such as `YYYY-MM-DD Annual`. Add a number when distinct meetings of the same type share a date.
- `meeting_aliases`: Optional previous identifiers used to look up migrated meetings.
- `town`: Town name.
- `meeting_date`: ISO calendar date when the public source identifies one.
- `statewide_bootstrap`: True for generated statewide cache workspaces. Source verification and local parser coverage remain review items.
- `warrant_layout`: Optional parser layout. Defaults to `natick`. Use `lexington` for its inline headings and trailing sponsors. Use `generic` for cross-town draft article extraction.
- `state`: State abbreviation.
- `official_page_url`: Official meeting page URL.
- `retrieved_at`: ISO-8601 timestamp for the source-page retrieval.
- `retrieval_date`: Local date of retrieval.
- `source_policy`: Path to the project source policy used for interpretation.
- `sources`: Array of source entries.
- `open_items`: Known missing, uncertain, or review-needed items.

## Source Entry Fields

- `id`: Stable slug for the source entry.
- `title`: Link text or document title from the official page.
- `url`: Absolute URL.
- `category`: Normalized category, such as `warrant`, `finance_committee`, `motion_or_amendment`, `presentation`, `minutes_or_actions`, `resource`, or `meeting_page`.
- `source_type`: `web_page`, `document`, `spreadsheet`, `video`, or `unknown`.
- `official`: Boolean indicating whether the document is authoritative for its recorded role. A town can publish a provisional tally without certifying it.
- `accepted_unofficial`: Optional boolean. Use only for non-official sources that the project has explicitly accepted under `docs/official-source-policy.md`, such as Finance Committee Google workspace vote-result files linked from an official meeting page.
- `acceptance_basis`: Optional string explaining why an accepted unofficial source may be used and how it must be labeled.
- `listed_on_official_page`: Boolean.
- `retrieved_at`: Timestamp when the manifest was generated.
- `local_path`: Local artifact path if downloaded or archived.
- `publishing_page_url`: Official page leading to the download.
- `source_sha256`: SHA-256 of the exact archived bytes.
- `verification_basis` and `meeting_date_basis`: How the document type and attachment to the dated meeting were established.
- `ocr_status`: Review status of any automated OCR text.
- `status`: `identified`, `archived`, `parsed`, `summarized`, `reviewed`, or `needs_review`.
- `notes`: Free-text provenance or review notes.

## Article Brief Relationship

Article briefs should cite only manifest source entries unless a reviewer explicitly adds another official source to the manifest. When generated article briefs refer to a document, they should use the source `id` and URL from `manifest.json`.
