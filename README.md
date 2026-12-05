# Town Moderator’s Toolkit

An agent plugin and working repository for preparing Massachusetts Town Meeting sessions from traceable sources. Natick is the initial parser implementation; moderators in other towns supply their own charter, bylaws, adopted rules and meeting documents.

## Who this is for

This toolkit is designed for Massachusetts Town Meeting moderators to facilitate their work before, during and after Town Meeting. Massachusetts has approximately 292 town moderator roles, corresponding to its 292 towns with Town Meeting government, according to the [Massachusetts Municipal Association's 2023 overview](https://www.mma.org/local-government-101/). This is an estimate of roles, not a count of currently serving individuals or association members; a moderator may also be chosen for an individual meeting under [state law](https://malegislature.gov/Laws/GeneralLaws/Parti/Titlevii/Chapter39/Section14).

The plugin includes related skills for session preparation, warrant and motion scope review, procedural research, official document processing, private OCR reference maintenance, and post-meeting reconciliation. It produces draft briefs, proposed rulings, speaking notes and follow-up records for moderator review.

Start with [plugin setup and commands](plugins/moderator-toolkit/README.md), [workflow](docs/workflow.md), and [source policy](docs/official-source-policy.md).

## Private references

Each moderator supplies an authorized local copy of Town Meeting Time. Root `tmt4/` and `.private/` are ignored local storage. No scans, book text, corrections, indexes, personal provenance, or private working papers are included in the plugin. See [TMT4 setup](data/sources/tmt4.md).

The former automatic private-history export pipeline is retired. Historical public claims must be supported independently by official published evidence. Existing local legacy artifacts have been preserved in ignored storage; do not run legacy scripts as an export workflow.

## Development

```sh
python3 -m unittest discover -s tools -p 'test_*.py'
python3 tools/build_plugin.py
```

The build uses an explicit file allowlist and emits only the plugin archive. It never archives the repository as a whole. The archive contains tools and instructions, not meeting records or private reference data. No installation, publication or release is performed by the build command.

Existing meeting examples remain repository working materials; generated summaries and parser output require source review. See [remaining development work](TODO.md).

## License

This project is provided as-is for municipal government use. The plugin conveys no rights to third-party source materials.
