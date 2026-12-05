#!/usr/bin/env python3
"""Run toolkit commands from the repository checkout against a moderator workspace."""
import argparse
import json
import os
from pathlib import Path
import runpy
import sys

PLUGIN = Path(__file__).resolve().parents[1]
REPO = PLUGIN.parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path)
    p.add_argument('--list', action='store_true')
    p.add_argument('command', nargs='?')
    p.add_argument('args', nargs=argparse.REMAINDER)
    a = p.parse_args()
    allowed = json.loads((PLUGIN / 'scripts/commands.json').read_text())
    if a.list:
        print('\n'.join(['init', *allowed])); return
    if a.command not in {'init', *allowed}:
        p.error('Select init or a command shown by --list.')
    if not a.workspace:
        p.error('--workspace is required.')
    workspace = a.workspace.resolve()
    if workspace == PLUGIN or PLUGIN in workspace.parents:
        p.error('The workspace must be outside the installed plugin.')
    if a.command == 'init':
        workspace.mkdir(parents=True, exist_ok=True)
        ignores = workspace / '.gitignore'
        existing = ignores.read_text() if ignores.exists() else ''
        rules = ['.private/', '/[tT][mM][tT]4/', '/data/sources/[tT][mM][tT]4/']
        missing = [r for r in rules if r not in existing.splitlines()]
        if missing:
            with ignores.open('a') as f:
                f.write(('\n' if existing and not existing.endswith('\n') else '') + '\n'.join(missing) + '\n')
        for folder in ['.private', 'tmt4', 'data/meetings']:
            (workspace / folder).mkdir(parents=True, exist_ok=True)
        print(f'Prepared workspace: {workspace}'); return
    if not workspace.is_dir():
        p.error('Workspace does not exist; initialize it first.')
    no_args = {'build_tmt4_reference', 'build_tmt4_review_queue', 'apply_tmt4_reviews'}
    if a.command in no_args and a.args:
        if a.args == ['--help']:
            print(f'{a.command}: rebuild private outputs from existing workspace/tmt4 inputs. No arguments. Read references/private-reference.md first.')
            return
        p.error('This command takes no arguments.')
    os.chdir(workspace)
    tool = REPO / 'tools' / allowed[a.command]
    if not tool.is_file():
        p.error('Run the launcher from the full moderator-toolkit checkout.')
    sys.path.insert(0, str(tool.parent))
    sys.argv = [str(tool), *a.args]
    runpy.run_path(str(tool), run_name='__main__')


if __name__ == '__main__':
    main()
