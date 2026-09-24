# Plugin validation

The source plugin lives in `plugins/moderator-toolkit/`. Build with `python3 tools/build_plugin.py`; the archive is written under ignored `dist/` with a source-neutral checksum inventory.

Validation performed:

- Codex plugin manifest validator and all seven skill frontmatter validators passed.
- Four synthetic behavioral tests passed: review invalidation on source change; correction persistence across remapping/rebuild and quarantine exclusion; relocated plugin execution with workspace isolation and non-overwriting initialization; rejection of unexpected package files.
- Python syntax compilation passed.
- PDF extraction command loaded successfully with `pypdf` in an isolated environment.
- Local Markdown reference targets resolved inside the plugin.

The explicit allowlist contains only plugin instructions, templates, public source guidance and executable tools. No meeting corpus, private source metadata, book content, images, OCR, review records or historical extracts are packaged. A separate local reference audit is required for each moderator’s own materials; this report does not certify another user’s corpus.

The tools produce drafts and heuristic extraction results. Legal conclusions require current primary sources and applicable local rules. Natick parser behavior does not establish compatibility with another town’s document layout. Optional image OCR requires the dependencies described in the plugin reference preparation guide.

The plugin package is prepared for review. Installation, marketplace registration, committing and publication have not been performed.
