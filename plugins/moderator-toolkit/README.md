# Town Moderator Toolkit plugin

Eight related skills support session preparation, official sources, article scope, Proposition 2½ article review, procedural research, private reference maintenance and closeout. The entry skill is `moderator-toolkit`. Natick document parsers are included; other towns require source-specific adaptation.

## Working folder

Keep the installed plugin separate from the moderator’s working data. Run the included launcher with an explicit working folder:

```sh
python3 /absolute/path/to/moderator-toolkit/scripts/toolkit.py --workspace /absolute/path/to/meeting-work init
python3 /absolute/path/to/moderator-toolkit/scripts/toolkit.py --list
python3 /absolute/path/to/moderator-toolkit/scripts/toolkit.py --workspace /absolute/path/to/meeting-work parse_warrant_articles --help
```

Initialization adds privacy ignores and creates `.private/`, `tmt4/` and `data/meetings/` without overwriting existing files. Read [commands](references/commands.md) for the document pipeline. Python 3.10+ is required; PDF extraction additionally needs `pypdf`. Image OCR is optional and has platform-specific dependencies described in [private reference preparation](references/private-reference.md). No network credentials or background hooks are required.

The skill paths and scripts work from a copied/installed plugin. All tool data paths are resolved in the supplied working folder. Never use the plugin cache as the working folder. Each moderator supplies local rules, meeting documents and an authorized private reference copy. Nothing in this plugin certifies legal conclusions or parser output.

## Packaging and installation

From the source repository, run `python3 tools/build_plugin.py` to produce a distributable zip containing only allowlisted plugin files. The zip contains no meeting corpus or private reference material. The source plugin folder is `plugins/moderator-toolkit/`.

Use Codex’s local-plugin installation workflow for this folder or archive. Creating this package does not install or publish it. Install in a new task when ready to use its skills; retain the working folder separately. No marketplace registration is required to review the prepared package.
