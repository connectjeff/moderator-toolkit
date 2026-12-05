# Private reference preparation

Use a working folder with root `tmt4/` and `.private/` ignored by Git. The provided OCR/map tools expect source images directly under `tmt4/`; preserve source originals there. For an existing layout, inspect and adapt paths instead of copying external private collections. Do not put copyrighted test fixtures into the plugin.

## Build inputs

- `working/page-map.json`: object keyed by source filename. Each value has `page` (integer or null), `part`, `title`, `mapping_status`, optional normalized horizontal `bounds`, and `research_usable`. The inventory tool creates unverified, quarantined entries and refuses to overwrite a map. Review before setting a record usable.
- `working/structure.tsv`: tab-separated part identifier, title and starting printed page, sorted ascending.
- `working/sections.tsv`: tab-separated section identifier, title and starting page, sorted ascending. Create these from the moderator’s actual contents pages. No book structure is supplied in the plugin.
- `working/ocr/<source-stem>.json`: Apple Vision-style `lines`, each with `text`, `confidence`, `x`, `y`, `width`, `height`. Coordinates are normalized, origin lower-left. Optional `working/ocr-upright/` overrides and independent `working/tesseract/` comparisons.

On macOS, run `swift <repo>/tools/ocr_local_images.swift <private-output-directory> <source-images...>` with output `tmt4/working/ocr/`. It preserves originals and skips existing OCR files. Check errors and coverage. Other platforms may supply compatible primary OCR JSON. Use the same coordinate conventions. [Apple Vision text recognition](https://developer.apple.com/documentation/vision/recognizing-text-in-images)

The optional `ocr_tmt4_images` command creates independent comparison text and previews. Install the Python packages with `python -m pip install Pillow pillow-heif` and make the Tesseract executable and its English language data available. [Pillow](https://pypi.org/project/Pillow/) · [pillow-heif](https://pypi.org/project/pillow-heif/) · [Tesseract installation](https://tesseract-ocr.github.io/tessdoc/Installation.html)

Run `prepare_tmt4_page_map`, then finish private mapping/structure inputs, `build_tmt4_reference` and `build_tmt4_review_queue`. These are heuristic drafts until reviewed. Do not rerun OCR or mapping destructively over reviewed sources. Source/page and table relationships require image checks.

## Correction and readability records

`review/pages/<id>.md` holds JSON-valued frontmatter fields. For a complete corrected page, set `review_status: corrected`, `review_scope: page`, `corrected_text` to the entire replacement page, `reviewer`, `reviewed_at`, `notes`, and `source_sha256`. Confirmed image checks use `confirmed`; uncertainty uses `needs-review`. Partial-passage corrections are retained as notes and are not spliced into whole-page OCR. Run `apply_tmt4_reviews` to rebuild while preserving decisions by source identity. New source images invalidate hashed reviews. Avoid unbound legacy transcriptions in page maps.

An every-page readability ledger is separate: `review/readability-audit.json` contains `pages` keyed by source filename, each with page, status (`readable_with_minor_ocr`, `corrected_readable`, or `quarantined`), method, notes, source_sha256, reading_sha256 and recorded_at. The reading hash covers the exact Markdown substring after `## Extracted text` and before `## Peripheral OCR`. Record hashes only after inspecting that content. Quarantined entries must have `research_usable: false` in the map and be excluded from search.

Private `review/coverage-expectations.json` supplies first_page, last_page and intentional_blank_pages, all from actual source review. Run `audit_tmt4_reference` to check inventory, coverage, hashes and dispositions. It validates recorded review integrity; it does not perform the review. Consult the generated private report and resolve failures before claiming completion.

Review table rows with all column headings and footnotes. Preserve nested index entries and carryovers. Treat printed reference destinations as unvalidated unless actually followed and checked. Keep status explicit when a chapter-boundary page contains more than one section.
