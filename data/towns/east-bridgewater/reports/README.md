# East Bridgewater Meeting Review Artifacts

This directory is the reference layout for town-specific toolkit output. Each meeting instance has a self-contained review bundle of generated reports, article briefs, and machine-readable derived data; official source documents remain in the source meeting workspace.

## Meetings

- [2026-10-07 Special](2026-10-07-special/): 21 articles, 0 motion records, 0 articles with parsed outcomes.
- [2026-05-11 Special](2026-05-11-special/): 20 articles, 0 motion records, 0 articles with parsed outcomes.

## Layout Contract

- `report.html`: moderator-facing meeting report.
- `articles/`: generated Markdown article briefs.
- `review-data/`: manifest plus normalized parser outputs used by the report.
- `build-summary.json`: coverage counts, open items, provenance pointer, and generation timestamp.
- Official source files are not duplicated into this directory; report links point back to the corresponding source meeting workspace.
