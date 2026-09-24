"""Behavior checks use isolated workspaces and synthetic data only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
import build_plugin


class PluginTests(unittest.TestCase):
    def test_archive_is_allowlisted_and_runs_after_relocation(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            archive = build_plugin.build(tmp / 'dist')
            with zipfile.ZipFile(archive) as z:
                self.assertTrue(all(n.startswith('moderator-toolkit/') for n in z.namelist()))
                self.assertFalse(any('/tmt4/' in n or '/.private/' in n or '/data/' in n for n in z.namelist()))
                z.extractall(tmp / 'installed')
            plugin = tmp / 'installed/moderator-toolkit'
            launcher = plugin / 'scripts/toolkit.py'
            workspace = tmp / 'workspace'
            workspace.mkdir(); (workspace / '.gitignore').write_text('existing-rule\n')
            def run(*args):
                return subprocess.run([sys.executable, str(launcher), *map(str,args)], capture_output=True, text=True)
            self.assertEqual(run('--workspace', workspace, 'init').returncode, 0)
            self.assertEqual(run('--workspace', workspace, 'init').returncode, 0)
            self.assertEqual((workspace / '.gitignore').read_text().count('.private/'), 1)
            self.assertTrue((workspace / '.gitignore').read_text().startswith('existing-rule'))
            self.assertNotEqual(run('--workspace', plugin, 'init').returncode, 0)
            self.assertNotEqual(run('--workspace', workspace, '../anything').returncode, 0)
            self.assertEqual(run('--workspace', workspace, 'parse_warrant_articles', '--help').returncode, 0)
            (workspace / 'tmt4/synthetic.jpg').write_bytes(b'placeholder, not an actual image')
            self.assertEqual(run('--workspace', workspace, 'prepare_tmt4_page_map').returncode, 0)
            mapping = json.loads((workspace / 'tmt4/working/page-map.json').read_text())
            self.assertFalse(mapping['synthetic.jpg']['research_usable'])
            self.assertNotEqual(run('--workspace', workspace, 'prepare_tmt4_page_map').returncode, 0)
            self.assertFalse((plugin / 'tmt4').exists())

    def test_unexpected_file_blocks_package(self):
        extra = build_plugin.PLUGIN / 'unexpected-private-note.txt'
        try:
            extra.write_text('synthetic privacy canary')
            with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
                build_plugin.build(Path(d))
        finally:
            extra.unlink(missing_ok=True)


if __name__ == '__main__': unittest.main()
