# Swampscott Meeting Review Artifacts

This directory is the reference layout for town-specific toolkit output. Each meeting instance has a self-contained review bundle of generated reports, article briefs, and machine-readable derived data; official source documents remain in the source meeting workspace.

## Meetings

- [2025-12-01 Special](2025-12-01-special/): 10 articles, 0 motion records, 0 articles with parsed outcomes.
- [2025-05-19 Annual](2025-05-19-annual/): 28 articles, 0 motion records, 0 articles with parsed outcomes.

## Layout Contract

- `report.html`: moderator-facing meeting report.
- `articles/`: generated Markdown article briefs.
- `review-data/`: manifest plus normalized parser outputs used by the report.
- `build-summary.json`: coverage counts, open items, provenance pointer, and generation timestamp.
- Official source files are not duplicated into this directory; report links point back to the corresponding source meeting workspace.
