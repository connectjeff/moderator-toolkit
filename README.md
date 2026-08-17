# Town Moderator's Toolkit

This project is a working toolkit for preparing for and reviewing Town Meeting. It is designed around official source material only: Massachusetts law, Town Meeting Time, the applicable town charter and bylaws, and official town-published warrant, motion, recommendation, presentation, minutes, and action materials.

The initial test town is Natick, Massachusetts. Meeting artifacts are stored by Town Meeting instance using short folder names such as:

- `SATM 2026` for Spring Annual Town Meeting 2026
- `FATM 2025` for Fall Annual Town Meeting 2025
- `STM 2024` for Special Town Meeting 2024

## Core Outputs

For each warrant article, the toolkit should produce a moderator-facing brief that includes:

- Article identifier, title, sponsor, and official source links.
- Plain-language summary of the article and what Town Meeting is being asked to do.
- Related motions, substitute motions, procedural motions, amendments, and sponsor materials.
- Finance Committee recommendation, vote status, discussion highlights, and summarized arguments for and against when an official recommendation book is available.
- Notes for floor management, including likely amendments, vote thresholds, conflicts, special rules, and questions the moderator may need to resolve.

## Source Standard

The toolkit must distinguish official sources from background material. Article summaries and recommendations should be based only on official sources listed in the meeting source manifest.

See [official source policy](docs/official-source-policy.md) and the [article brief template](templates/article-brief.md).

Missing official sources that require manual acquisition are tracked in [TODO](TODO.md).

Town Meeting Time source tracking:

- [TMT4 source status](data/sources/tmt4.md)
- [TMT4 footnote web resources](data/sources/tmt4-footnotes.md)

Natick historical research:

- [Natick historical Town Meeting research set](data/towns/natick/history/README.md)
- [Natick public-safe historical synthesis](data/towns/natick/public-synthesis/README.md)

The Natick history files are a town-specific example built from a read-only body of past moderator and Finance Committee working files. Other towns should provide their own comparable evidence set before the toolkit generates prior-practice, tradition, or decorum examples for that town.

## Toolkit Commands

The current command-line workflow can:

- Build a source manifest from an official Natick Town Meeting page.
- Archive selected official source documents with checksums.
- Extract text from archived warrant and Finance Committee PDFs.
- Parse warrant articles into structured JSON.
- Generate draft article briefs.
- Generate per-meeting moderator HTML reports with overview, preparation, article, and source-traceability sections.
- Build Natick-specific historical research notes from read-only past meeting working files.
- Generate public-safe historical synthesis and answer prototype moderator questions from that synthesis.

See [current workflow](docs/workflow.md).

Installation and platform-specific configuration are documented in [cross-platform setup](docs/setup.md).

## Current Test Meetings

- [SATM 2026](data/meetings/SATM%202026/README.md) ([moderator report](data/meetings/SATM%202026/report.html))
- [SATM 2025](data/meetings/SATM%202025/README.md) ([moderator report](data/meetings/SATM%202025/report.html))
- [FATM 2025](data/meetings/FATM%202025/README.md) ([moderator report](data/meetings/FATM%202025/report.html))

The standardized town-level review bundles are available in [Natick meeting reports](data/towns/natick/reports/README.md). This directory layout is the model for future towns using the toolkit.

## Development Roadmap

See [roadmap](docs/roadmap.md) for the prioritized feature list.

## License

This project is licensed under the [MIT License](LICENSE).
