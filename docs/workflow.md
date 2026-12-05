# Current Workflow

This workflow builds source-backed draft article briefs for a Natick Town Meeting folder.

## 1. Build Or Refresh The Manifest

Fetch the official meeting page and create `manifest.json`:

```sh
python3 tools/ingest_natick_meeting.py \
  --meeting-id "SATM 2026" \
  --title "2026 Spring Annual Town Meeting" \
  --url "https://www.natickma.gov/2347/2026-Spring-Annual-Town-Meeting" \
  --meeting-dir "data/towns/natick/meetings/2026-04-28-annual"
```

To regenerate from already archived HTML:

```sh
python3 tools/ingest_natick_meeting.py \
  --meeting-id "SATM 2026" \
  --title "2026 Spring Annual Town Meeting" \
  --url "https://www.natickma.gov/2347/2026-Spring-Annual-Town-Meeting" \
  --meeting-dir "data/towns/natick/meetings/2026-04-28-annual" \
  --html-file "data/towns/natick/meetings/2026-04-28-annual/sources/official-meeting-page.html"
```

## Private TMT4 Reference Preparation

Use root `tmt4/` for a moderator-supplied authorized local copy and any organized reference files derived from it. Follow [private TMT4 setup guidance](../data/sources/tmt4.md). This folder and its contents are excluded from Git and must also be excluded from public exports and deployment packages. Reference preparation is a separate local task; the command below only processes public footnote links.

## TMT4 Footnote Sources

Refresh the official TMT4 footnote web-resource registry:

```sh
python3 tools/ingest_tmt4_footnotes.py
```

Outputs:

- `data/sources/tmt4-footnotes.json`
- `data/sources/tmt4-footnotes.md`

Record unavailable official sources as gaps in the source registry.

## Historical and private evidence

Use official published records for public historical analysis. The legacy scripts that transformed private working files into public synthesis are disabled. Authorized private session drafts remain in `.private/`; TMT4-derived references remain in `tmt4/`. Never import or mirror an external private source collection. A public deliverable derived from private materials requires explicit authorization for that deliverable.

## 2. Archive High-Value Official Sources

Download and checksum the official warrant and Finance Committee recommendation book:

```sh
python3 tools/archive_manifest_sources.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --categories warrant finance_committee \
  --official-only
```

## 3. Extract PDF Text

Use Python with `pypdf` installed in the working environment:

```sh
python3 \
  tools/extract_archived_pdf_text.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --categories warrant finance_committee
```

## 4. Parse Warrant Articles

```sh
python3 tools/parse_warrant_articles.py \
  --meeting-id "SATM 2026" \
  --input "data/towns/natick/meetings/2026-04-28-annual/working/extracted-text/2026-satm-warrant-approved-3-2-2026-docx-1-1.txt" \
  --output "data/towns/natick/meetings/2026-04-28-annual/working/warrant-articles.json"
```

## 5. Build Article Source Index

```sh
python3 tools/build_article_source_index.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --output "data/towns/natick/meetings/2026-04-28-annual/working/article-source-index.json"
```

## 6. Parse Finance Committee Recommendations

```sh
python3 tools/parse_fincom_recommendations.py \
  --meeting-id "SATM 2026" \
  --input "data/towns/natick/meetings/2026-04-28-annual/working/extracted-text/fincom-recommendation-book-satm26.txt" \
  --output "data/towns/natick/meetings/2026-04-28-annual/working/fincom-recommendations.json"
```

The parser extracts:

- Recommendation.
- Vote quantum.
- Unanimity status.
- Date voted.
- Motion vote threshold.
- Discussion text.

If the FinCom book header does not match the meeting ID, generated briefs will show a source warning and will not merge the mismatched recommendation records.

## 7. Parse Motion And Amendment Documents

Archive official motion and amendment PDFs:

```sh
python3 tools/archive_manifest_sources.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --categories motion_or_amendment \
  --official-only
```

Extract PDF text:

```sh
python3 \
  tools/extract_archived_pdf_text.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --categories motion_or_amendment
```

Parse motion records:

```sh
python3 tools/parse_motion_documents.py \
  --manifest "data/towns/natick/meetings/2026-04-28-annual/manifest.json" \
  --output "data/towns/natick/meetings/2026-04-28-annual/working/motions.json"
```

The parser classifies motion records as `motion`, `procedural_motion`, `substitute_motion`, `amendment`, `memo`, `handout`, or `document`. Archived consent agenda motions are kept as meeting source material, but the toolkit does not assemble or recommend consent agendas.

## 8. Parse Final Actions From Official Minutes

Archive official minutes/action PDFs:

```sh
python3 tools/archive_manifest_sources.py \
  --manifest "data/towns/natick/meetings/2025-10-21-annual/manifest.json" \
  --categories minutes_or_actions \
  --official-only
```

Extract PDF text:

```sh
python3 \
  tools/extract_archived_pdf_text.py \
  --manifest "data/towns/natick/meetings/2025-10-21-annual/manifest.json" \
  --categories minutes_or_actions
```

Parse official final actions:

```sh
python3 tools/parse_action_documents.py \
  --manifest "data/towns/natick/meetings/2025-10-21-annual/manifest.json" \
  --output "data/towns/natick/meetings/2025-10-21-annual/working/actions.json"
```

The parser currently extracts article outcomes from official session-minutes documents. Raw voting-system reports are archived and extracted, but are not treated as final article outcomes unless a later parser can reliably map the vote columns to article actions.

## 9. Generate Draft Article Briefs

```sh
python3 tools/generate_article_briefs.py \
  --warrant-articles "data/towns/natick/meetings/2026-04-28-annual/working/warrant-articles.json" \
  --article-source-index "data/towns/natick/meetings/2026-04-28-annual/working/article-source-index.json" \
  --fincom-recommendations "data/towns/natick/meetings/2026-04-28-annual/working/fincom-recommendations.json" \
  --motions "data/towns/natick/meetings/2026-04-28-annual/working/motions.json" \
  --actions "data/towns/natick/meetings/2026-04-28-annual/working/actions.json" \
  --output-dir "data/towns/natick/meetings/2026-04-28-annual/articles"
```

## 10. Generate Moderator HTML Reports

Generate a report for every meeting folder from already archived and parsed local artifacts:

```sh
python3 tools/generate_meeting_reports.py --all
```

Or generate one meeting report:

```sh
python3 tools/generate_meeting_reports.py "data/towns/natick/meetings/2026-04-28-annual"
```

Each report is written to `report.html` in its meeting folder and includes:

- AI-generated local-news style meeting preview based on parsed local artifacts.
- Meeting overview and source-coverage counts.
- Moderator preparation table by article.
- Article-level links to briefs, Finance Committee recommendation status, motions, final action status, and source traceability.
- Manifest source cards with local archived artifacts, extracted text, and original source URLs when available.
- Open source, parser, and reviewer items.

## Current Review Notes

- SATM 2026 parsed 18 warrant articles.
- SATM 2026 parsed 18 Finance Committee article recommendation sections.
- SATM 2026 parsed 9 official motion/amendment documents: 4 substantive parsed records and 5 blank motion-form templates requiring review.
- SATM 2026 archived and extracted 2 official voting-system reports, but no official session-minutes prose was available in the manifest for final-action parsing.
- FATM 2025 parsed 33 warrant articles.
- FATM 2025 parsed 33 Finance Committee article recommendation sections from the Google Drive alternate source. The original Natick page link downloaded a Spring Annual Town Meeting 2026 recommendation book and remains recorded in the manifest as `source_mismatch`.
- FATM 2025 parsed 21 official motion/amendment documents: 14 substantive parsed records, 5 records needing OCR/manual text review, and 2 blank motion-form templates.
- FATM 2025 parsed 60 official final-action outcome records from session minutes, covering all 33 articles.
- SATM 2025 parsed 25 warrant articles.
- SATM 2025 parsed 25 Finance Committee article recommendation sections.
- SATM 2025 parsed 10 official motion/amendment documents: 6 substantive parsed records and 4 blank motion-form templates requiring review.
- SATM 2025 parsed 59 official final-action outcome records, covering 8 articles.
- SATM 2025 also parsed 25 accepted unofficial vote-result records from the Finance Committee Google workspace spreadsheet linked on the official meeting page. The source remains marked `official: false` and `accepted_unofficial: true`.
- Draft article briefs are conservative. They now include parsed FinCom recommendation fields where the source passes the meeting-header check, parsed motion/amendment details where text is available, and parsed final actions where official session minutes are available.
- FATM draft article briefs now include parsed final-action rows from official session minutes.
- Draft for/against bullets are heuristic extraction aids and require reviewer confirmation.
- Moderator HTML reports have been generated for SATM 2026, SATM 2025, and FATM 2025 from local artifacts only.


## Build a town review bundle

Run `python tools/build_town_reports.py --town-id natick --town-name Natick` from the repository root. Use `--reports-root` to choose an output folder. Each bundle contains the filterable HTML report, generated article briefs, a combined Markdown moderator packet, and machine-readable review data. Missing parsed warrants and Finance Committee documents appear as open items. Existing bundles are replaced after the new bundle is complete.

Treat `manifest.json` and archived official documents as source snapshots. Extracted text, parser JSON, generated article briefs, HTML, and town bundles can be regenerated. The tracked Natick snapshots provide regression inputs. Put hand-edited notes and session drafts under ignored `.private/`.

## Moderator sign-off

Review the article brief against the warrant, motions, and applicable action record. Run the evidence-revision command after generating the parser outputs:

```sh
python tools/meeting_review.py "data/towns/natick/meetings/2026-04-28-annual"
```

Record confirmation in an ignored file such as `.private/satm-2026-review.json`:

```json
{
  "meeting_id": "SATM 2026",
  "source_revision": "<revision printed by the command>",
  "articles": {
    "1": {"status": "confirmed", "reviewer": "<moderator>", "reviewed_at": "2026-04-01"}
  }
}
```

For a local HTML overlay, run `python tools/generate_meeting_reports.py "data/towns/natick/meetings/2026-04-28-annual" --review-file .private/satm-2026-review.json --output .private/satm-2026-report.html`. The output uses links relative to the original meeting workspace. To render the same statuses in local briefs, add `--meeting-dir "data/towns/natick/meetings/2026-04-28-annual" --review-file .private/satm-2026-review.json` to the brief-generation command and choose a directory under `.private/` for `--output-dir`.

A source or parser-output change invalidates confirmations for the meeting. Ambiguous action sequences stay flagged for review. The status describes moderator review of the evidence revision.

## Second-town pilot

The 2025 Lexington Annual Town Meeting warrant ran through the shared report build with 34 numbered articles. The manifest selects `warrant_layout: "lexington"`. The Lexington parser handles inline headings, wrapped titles, and sponsorship after the motion text. The pilot covers the warrant only. Lexington publishes separate committee reports and an action-and-vote table, which need source-specific parsing before automated reconciliation. [Published warrant](https://lexingtonma.gov/DocumentCenter/View/13606/2025-Final-Warrant-12825) · [Town Meeting materials](https://lexingtonma.gov/2266/2025-Annual-Town-Meeting) · [Official actions and votes](https://www.lexingtonma.gov/2294/2025-Annual-Town-Meeting-Legal-Postings-)
