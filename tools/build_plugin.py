#!/usr/bin/env python3
"""Build the moderator plugin using explicit file mappings; never archive workspace data."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/moderator-toolkit'
TOOLS = [
    'ingest_natick_meeting', 'archive_manifest_sources', 'extract_archived_pdf_text',
    'parse_warrant_articles', 'build_article_source_index', 'parse_fincom_recommendations',
    'parse_motion_documents', 'parse_action_documents', 'generate_article_briefs',
    'generate_meeting_reports', 'ingest_tmt4_footnotes', 'prepare_tmt4_page_map',
    'build_tmt4_reference', 'build_tmt4_review_queue', 'apply_tmt4_reviews',
    'search_tmt4', 'audit_tmt4_reference', 'ocr_tmt4_images',
]
HELPERS = ['tmt4_reviews.py', 'ocr_local_images.swift']
SKILLS = ['moderator-toolkit', 'meeting-sources', 'article-scope-review',
          'procedural-research', 'session-preparation', 'meeting-closeout', 'tmt4-reference',
          'prop-2-5-article-review']
STATIC = ['.codex-plugin/plugin.json', 'README.md', 'scripts/toolkit.py',
          'references/commands.md', 'references/private-reference.md',
          'assets/ruling-note.md', 'assets/session-plan.md']
COPIES = {'docs/official-source-policy.md': 'references/source-policy.md',
          'docs/manifest-schema.md': 'references/manifest-schema.md',
          'templates/article-brief.md': 'assets/article-brief.md'}


def build(output):
    allowed = set(STATIC + ['scripts/commands.json'] +
                  [f'skills/{s}/SKILL.md' for s in SKILLS] + list(COPIES.values()))
    for source, target in {**COPIES, **{f'tools/{n}': f'scripts/tools/{n}' for n in
                           [*[t + '.py' for t in TOOLS], *HELPERS]}}.items():
        src, dst = ROOT / source, PLUGIN / target
        if src.is_symlink() or not src.is_file():
            raise ValueError(f'Invalid allowlisted source: {source}')
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_symlink(): raise ValueError(f'Symlink destination: {target}')
        shutil.copyfile(src, dst)
        allowed.add(target)
    (PLUGIN / 'scripts/commands.json').write_text(json.dumps({t: t + '.py' for t in TOOLS}, indent=2) + '\n')
    for path in PLUGIN.rglob('*'):
        if path.is_symlink(): raise ValueError('Plugin symlinks are forbidden.')
        if path.is_file() and '__pycache__' not in path.parts and path.relative_to(PLUGIN).as_posix() not in allowed:
            raise ValueError(f'Unexpected plugin file: {path.relative_to(PLUGIN)}')
    output.mkdir(parents=True, exist_ok=True)
    version = json.loads((PLUGIN / '.codex-plugin/plugin.json').read_text())['version']
    archive = output / f'moderator-toolkit-{version}.zip'
    inventory = {}
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for relative in sorted(allowed):
            path = PLUGIN / relative
            if not path.is_file() or path.is_symlink(): raise ValueError(f'Missing or unsafe plugin file: {relative}')
            data = path.read_bytes()
            inventory[relative] = hashlib.sha256(data).hexdigest()
            info = zipfile.ZipInfo('moderator-toolkit/' + relative, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    (output / 'plugin-files.json').write_text(json.dumps(inventory, indent=2) + '\n')
    print(f'{archive}: {len(inventory)} allowlisted files')
    return archive


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, default=ROOT / 'dist')
    a = p.parse_args(); build(a.output.resolve())


if __name__ == '__main__': main()
