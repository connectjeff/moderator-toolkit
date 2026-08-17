# Natick Meeting Review Artifacts

This directory is the reference layout for town-specific toolkit output. Each meeting instance has a self-contained review bundle of generated reports, article briefs, and machine-readable derived data; official source documents remain in the source meeting workspace.

## Meetings

- [FATM 2025](fatm-2025/): 33 articles, 21 motion records, 33 articles with parsed outcomes.
- [SATM 2025](satm-2025/): 25 articles, 10 motion records, 25 articles with parsed outcomes.
- [SATM 2026](satm-2026/): 18 articles, 9 motion records, 0 articles with parsed outcomes.

## Layout Contract

- `report.html`: moderator-facing meeting report.
- `articles/`: generated Markdown article briefs.
- `review-data/`: manifest plus normalized parser outputs used by the report.
- `build-summary.json`: coverage counts, open items, provenance pointer, and generation timestamp.
- Official source files are not duplicated into this directory; report links point back to the corresponding source meeting workspace.
