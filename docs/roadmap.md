# Roadmap

Status labels in this roadmap are `Done`, `In progress`, `Planned`, and `Deferred`.

## Current Focus: FATM 2026

Status checked: 2026-08-16

Canonical official page: https://www.natickma.gov/2380/2026-Fall-Annual-Town-Meeting

- The meeting is scheduled to begin Tuesday, October 20, 2026, with continuation dates of October 22, October 27, and October 29 if needed.
- The page is live, but its meeting-specific sections for related documents, motions and amendments, sponsor presentations, and minutes and actions still contain only `TBD`.
- Resource links currently include the Finance Committee website, Town Administration FY2027 Budget Book, Natick Public Schools FY2027 Budget Book, the August 2026 Town Meeting member list, the member handbook, motion form, April 2026 new-member orientation, and a link to Town Meeting Time, 4th Edition.
- The official Community Preservation page separately lists four FATM 2026 project applications: Natick Historic Photos, CRT/Rail Trail Connector and Native Garden, South Natick Parks (Part One), and Murphy Park. Treat these as discovery leads until their relationship to the warrant is confirmed and they are deliberately added to the meeting manifest.
- The Select Board's notice sets August 20, 2026, at 5:00 p.m. as the warrant-article submission deadline. The official meeting page should be refreshed after that deadline and whenever the Town posts the warrant or other meeting-specific material.

Immediate FATM 2026 work:

1. Create `data/meetings/FATM 2026/`, archive the official page, and generate a reviewed baseline manifest.
2. Add a repeatable manifest-refresh and link-diff workflow so newly posted, removed, or replaced sources are visible without manual page comparison.
3. Recheck the official page after the warrant deadline; archive the warrant, Finance Committee recommendation book, motions, presentations, and action materials as they appear.
4. Run the existing extraction, parsing, article-source indexing, brief generation, and report generation workflow incrementally as usable official sources become available.
5. Keep the public TMT4 link as source metadata only. Do not ingest or implement against the book until the licensed local-copy dependency below is resolved.

## TMT4 Dependency Boundary

- A task to acquire a licensed copy of `Town Meeting Time, 4th Edition` for use in this project is in progress and is being handled offline.
- The licensed source must not be committed to the public repository. Its provenance, permitted use, storage, and access controls must be documented before implementation begins.
- Public TMT4 footnote resources may continue to be tracked independently.

The following implementation work is `Deferred` until a licensed local copy and its permitted-use terms are available:

- TMT4 text extraction, private indexing, retrieval, citation mapping, quote verification, and excerpt controls.
- Procedural answers or recommendations that require a cited TMT4 passage.
- TMT4-backed validation of motion precedence, amendment scope, debate rules, vote thresholds, consent-agenda criteria, or moderator rulings.
- Conflict detection or side-by-side comparison between TMT4, Massachusetts law, local charter/bylaws/rules, and meeting materials.
- TMT4-enabled bench books, town profiles, or authenticated reader features.

Unblocked work may preserve extension points for these features, but must label procedural fields as needing authoritative review rather than infer TMT4 rules.

## Execution Plan: Unblocked Work

### Phase 1: FATM 2026 Readiness

- `Planned`: Establish the FATM 2026 folder, baseline manifest, source snapshot, and README.
- `Planned`: Implement manifest refresh/diff output with added, removed, changed-URL, and changed-title source reporting.
- `Planned`: Add a lightweight source-status report suitable for repeated checks before and during Town Meeting.
- `Planned`: Add FATM 2026 to the main README and workflow examples once its meeting folder exists.

Exit condition: the project can detect and report newly posted FATM 2026 material and ingest each supported official source without rebuilding the meeting from scratch.

### Phase 2: Existing Source Review And Data Quality

- `Planned`: Review the 16 currently flagged motion records: FATM 2025 has 5 `no_extractable_text` records and 2 blank templates; SATM 2025 has 4 blank templates; SATM 2026 has 5 blank templates.
- `Planned`: Add OCR or a documented manual-transcription path for official PDFs without usable embedded text.
- `Planned`: Resolve the FATM 2025 Finance Committee `source_mismatch` record and preserve the correct source/provenance decision.
- `Planned`: Reconcile manifest entries still marked `identified` with already archived or parsed artifacts, and review external-link official status.
- `Planned`: Add automated fixture-based tests for ingest, archive metadata, extraction-state transitions, and each parser before expanding heuristics.

Exit condition: flagged sources have an explicit disposition, status values reflect actual processing state, and parser behavior is protected by repeatable tests.

### Phase 3: Article, Motion, And Finance Committee Integration

- `In progress`: Attach motions, amendments, presentations, minutes/actions, and other related documents to articles.
- `Planned`: Improve article-source matching by parsing document text in addition to source titles, with confidence and reviewer override fields.
- `Planned`: Compare warrant language, Finance Committee motion text, and article-specific motion documents using structured differences and source citations.
- `Planned`: Extract stated motion labels and vote-threshold language without deciding whether the stated threshold is legally or procedurally correct.
- `Planned`: Detect explicit motion dependencies such as “if Article 12 passes/fails.”
- `Planned`: Replace heuristic for/against bullets with structured, source-grounded discussion summaries that require reviewer confirmation.

Exit condition: each article has an auditable source relationship map and clearly distinguishes extracted facts, detected differences, and human judgments.

### Phase 4: Final Actions And Past-Meeting Review

- `Done`: FATM 2025 final actions cover all 33 articles from official session minutes.
- `In progress`: Meeting reports show action status, parsed votes, missing outcomes, and comparisons among warrant intent, motions, recommendations, and final action.
- `Planned`: Build a reliable parser for raw voting-system reports so SATM 2026 can obtain final-action rows without prose minutes.
- `Planned`: Distinguish the final main-motion result from intermediate procedural outcomes in a compact article status field.
- `Planned`: Track reconsideration, referral, indefinite postponement, amendments, and other final-action handling as structured events.
- `Planned`: Review conservative action-parser output against official source documents and retain reviewer confirmation metadata.

Exit condition: final article disposition is reliable, intermediate votes remain traceable, and uncertainty is explicit.

### Phase 5: Reviewer Workflow, Reports, And Exports

- `Done`: Generate per-meeting HTML reports with article status, source coverage, preparation notes, and source traceability.
- `Done`: Generate standardized per-town/per-meeting review bundles containing HTML reports, article briefs, normalized review data, and build summaries.
- `Planned`: Add a reviewer workflow for confirming article briefs, source matches, summaries, and final-action interpretations.
- `Planned`: Add report filters for unresolved issues, motions received, Finance Committee positions, and likely procedural complexity.
- `Planned`: Generate export-ready moderator packets in Markdown first, then PDF and Word after the review state is stable.
- `Planned`: Make every export retain source citations, unresolved flags, review status, and generation timestamp.

Exit condition: a reviewer can move a meeting from draft ingestion to an explicitly approved, source-traceable moderator packet.

### Phase 6: Multi-Town Configuration

- `Planned`: Define town profiles for charter, bylaws, adopted rules, source URLs, article numbering conventions, and committee names.
- `Planned`: Keep Natick as the regression profile and add a documented setup path for a second town.
- `Planned`: Separate town-supplied facts from inferred defaults and require provenance for each local authority.
- `Deferred`: Populate or validate TMT4-dependent procedural and vote-threshold fields until the licensed-source dependency is resolved.

Exit condition: another moderator can configure source discovery and meeting processing without changing parser code, while procedural authority remains explicitly bounded.

## Completed Foundation

- `Done`: Create per-meeting folders and source manifests.
- `Done`: Track downloaded, parsed, summarized, and reviewed source states.
- `Done`: Separate official sources from background or discovery-only sources in generated briefs.
- `Done`: Extract warrant articles and parse Finance Committee recommendation sections for the current regression meetings.
- `Done`: Archive and classify motion/amendment documents for SATM 2026 and FATM 2025.
- `Done`: Generate draft article briefs with unresolved-source flags.
- `Done`: Generate Natick historical research and public-safe synthesis without publishing raw working-file text.
- `Done`: Remove machine-specific runtime/source paths, document macOS and Windows setup, and add cross-platform compile, entrypoint, and unit-test coverage.
