# Natick Meeting Review Artifacts

This directory is the reference layout for town-specific toolkit output. Each meeting instance has a self-contained review bundle of generated reports, article briefs, and machine-readable derived data; official source documents remain in the source meeting workspace.

## Meetings

- [2026-10-20 Annual](2026-10-20-annual/): 17 articles, 1 motion records, 0 articles with parsed outcomes.
- [2026-04-28 Annual](2026-04-28-annual/): 18 articles, 9 motion records, 0 articles with parsed outcomes.
- [2025-10-21 Annual](2025-10-21-annual/): 33 articles, 21 motion records, 33 articles with parsed outcomes.
- [2025-04-22 Annual](2025-04-22-annual/): 25 articles, 10 motion records, 25 articles with parsed outcomes.
- [2024-10-15 Annual](2024-10-15-annual/): 32 articles, 0 motion records, 32 articles with parsed outcomes.
- [2024-04-23 Special](2024-04-23-special/): 2 articles, 0 motion records, 0 articles with parsed outcomes.
- [2024-04-23 Annual](2024-04-23-annual/): 31 articles, 0 motion records, 32 articles with parsed outcomes.
- [2023-10-17 Annual](2023-10-17-annual/): 33 articles, 0 motion records, 5 articles with parsed outcomes.
- [2023-04-25 Annual](2023-04-25-annual/): 35 articles, 0 motion records, 5 articles with parsed outcomes.
- [2022-10-18 Annual](2022-10-18-annual/): 29 articles, 0 motion records, 0 articles with parsed outcomes.
- [2022-04-26 Annual](2022-04-26-annual/): 30 articles, 0 motion records, 0 articles with parsed outcomes.
- [2021-10-19 Annual](2021-10-19-annual/): 39 articles, 0 motion records, 0 articles with parsed outcomes.
- [2021-04-13 Annual](2021-04-13-annual/): 33 articles, 0 motion records, 0 articles with parsed outcomes.
- [2020-10-20 Special](2020-10-20-special/): 20 articles, 0 motion records, 0 articles with parsed outcomes.
- [2020-10-20 Annual](2020-10-20-annual/): 26 articles, 0 motion records, 0 articles with parsed outcomes.
- [2020-07-07 Annual](2020-07-07-annual/): 44 articles, 0 motion records, 20 articles with parsed outcomes.
- [2019-10-15 Annual](2019-10-15-annual/): 44 articles, 0 motion records, 0 articles with parsed outcomes.
- [2019-04-23 Special](2019-04-23-special/): 4 articles, 0 motion records, 0 articles with parsed outcomes.
- [2019-04-09 Annual](2019-04-09-annual/): 28 articles, 0 motion records, 6 articles with parsed outcomes.
- [2018-10-16 Annual](2018-10-16-annual/): 42 articles, 0 motion records, 0 articles with parsed outcomes.
- [2018-04-10 Annual](2018-04-10-annual/): 38 articles, 0 motion records, 10 articles with parsed outcomes.
- [2018-02-27 Special](2018-02-27-special/): 4 articles, 0 motion records, 4 articles with parsed outcomes.
- [2017-10-17 Annual](2017-10-17-annual/): 56 articles, 0 motion records, 0 articles with parsed outcomes.
- [2017-05-09 Special](2017-05-09-special/): 4 articles, 0 motion records, 0 articles with parsed outcomes.
- [2017-04-11 Annual](2017-04-11-annual/): 41 articles, 0 motion records, 0 articles with parsed outcomes.
- [2016-11-01 Special](2016-11-01-special/): 12 articles, 0 motion records, 0 articles with parsed outcomes.
- [2016-10-18 Annual](2016-10-18-annual/): 34 articles, 0 motion records, 0 articles with parsed outcomes.
- [2016-04-12 Special](2016-04-12-special/): 4 articles, 0 motion records, 5 articles with parsed outcomes.
- [2016-04-12 Annual](2016-04-12-annual/): 39 articles, 0 motion records, 38 articles with parsed outcomes.
- [2015-10-20 Annual](2015-10-20-annual/): 35 articles, 0 motion records, 0 articles with parsed outcomes.
- [2015-04-14 Annual](2015-04-14-annual/): 37 articles, 0 motion records, 38 articles with parsed outcomes.
- [2014-10-21 Annual](2014-10-21-annual/): 42 articles, 0 motion records, 40 articles with parsed outcomes.
- [2014-04-08 Annual](2014-04-08-annual/): 46 articles, 0 motion records, 44 articles with parsed outcomes.
- [2013-10-15 Annual](2013-10-15-annual/): 23 articles, 0 motion records, 23 articles with parsed outcomes.
- [2013-04-23 Annual](2013-04-23-annual/): 43 articles, 0 motion records, 0 articles with parsed outcomes.
- [2012-10-16 Annual](2012-10-16-annual/): 33 articles, 0 motion records, 33 articles with parsed outcomes.
- [2012-04-10 Annual](2012-04-10-annual/): 36 articles, 0 motion records, 35 articles with parsed outcomes.
- [2011-10-18 Annual](2011-10-18-annual/): 24 articles, 0 motion records, 24 articles with parsed outcomes.
- [2011-04-12 Annual](2011-04-12-annual/): 43 articles, 0 motion records, 0 articles with parsed outcomes.
- [2010-10-19 Annual](2010-10-19-annual/): 37 articles, 0 motion records, 0 articles with parsed outcomes.
- [2010-04-27 Annual](2010-04-27-annual/): 48 articles, 0 motion records, 0 articles with parsed outcomes.
- [2009-10-20 Annual](2009-10-20-annual/): 62 articles, 0 motion records, 31 articles with parsed outcomes.
- [2009-04-14 Annual](2009-04-14-annual/): 0 articles, 0 motion records, 0 articles with parsed outcomes.

## Layout Contract

- `report.html`: moderator-facing meeting report.
- `articles/`: generated Markdown article briefs.
- `review-data/`: manifest plus normalized parser outputs used by the report.
- `build-summary.json`: coverage counts, open items, provenance pointer, and generation timestamp.
- Official source files are not duplicated into this directory; report links point back to the corresponding source meeting workspace.
