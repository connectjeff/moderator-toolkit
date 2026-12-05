# Massachusetts Town Moderator’s Toolkit plugin

The checkout contains the plugin manifest, skills, and the Python tools used by those skills. Keep the checkout together so the skills can find the statewide index, templates, source policy, and commands. The [repository README](../../README.md#plugin-skills-and-examples) lists every skill and gives an example prompt for each.

## Working folder

Use the repository checkout as the source for the launcher. Choose a separate working folder where private material can stay local.

```sh
python plugins/moderator-toolkit/scripts/toolkit.py --workspace /path/to/meeting-work init
python plugins/moderator-toolkit/scripts/toolkit.py --list
python plugins/moderator-toolkit/scripts/toolkit.py --workspace /path/to/meeting-work parse_warrant_articles --help
```

Initialization adds privacy ignores and sets up the working folders. The [command reference](references/commands.md) describes the document workflow. The [repository setup](../../docs/setup.md) covers Python dependencies. See [private reference setup](references/private-reference.md) for working with your authorized local copy.
