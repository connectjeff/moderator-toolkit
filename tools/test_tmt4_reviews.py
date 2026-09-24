"""Synthetic fixtures only; never use private book content in repository tests."""
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import build_tmt4_reference as builder
import build_tmt4_review_queue as queue
from tmt4_reviews import current_review, load_reviews


class ReviewTests(unittest.TestCase):
    def test_changed_image_invalidates_confirmation(self):
        result = current_review({'review_status': 'confirmed', 'source_sha256': 'old'}, 'new')
        self.assertEqual(result['review_status'], 'needs-review')
        self.assertEqual(result['source_sha256'], 'old')

    def test_corrected_text_survives_remap_and_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ('working/ocr', 'review/pages'):
                (root/folder).mkdir(parents=True)
            (root/'sample.jpg').write_bytes(b'synthetic source identity')
            mapping = {'sample.jpg': {'page': 1, 'part': '1', 'mapping_status': 'printed_header_verified'}}
            def write_mapping():
                (root/'working/page-map.json').write_text(json.dumps(mapping))
            write_mapping()
            (root/'working/structure.tsv').write_text('1\tSample chapter\t1\n')
            (root/'working/sections.tsv').write_text('1.1\tSample section\t1\n')
            (root/'working/ocr/sample.json').write_text(json.dumps({'lines': [
                {'text': 'incorrect synthetic wording', 'x': .2, 'y': .5,
                 'width': .5, 'height': .05, 'confidence': .9}]}))
            (root/'review/pages/p001.md').write_text(
                '---\npage_id: "p001"\nsource_image: "sample.jpg"\n'
                'review_status: corrected\nreview_scope: "page"\n'
                'reviewer: "Test reviewer"\ncorrected_text: "verified synthetic wording"\n---\n')
            with patch.object(builder, 'ROOT', root), patch.object(queue, 'ROOT', root), contextlib.redirect_stdout(io.StringIO()):
                builder.main(); queue.main()
                mapping['sample.jpg']['page'] = 2
                write_mapping()
                builder.main(); queue.main(); builder.main(); queue.main()
            review = load_reviews(root)['sample.jpg']
            self.assertEqual(review['page_id'], 'p002')
            self.assertEqual(review['reviewer'], 'Test reviewer')
            self.assertEqual(review['corrected_text'], 'verified synthetic wording')
            self.assertFalse((root/'reference/pages/p001.md').exists())
            self.assertTrue((root/'review/retired/reference-pages/p001.md').exists())
            with sqlite3.connect(root/'index/search.sqlite3') as db:
                self.assertEqual(db.execute('select text, page from passages').fetchall(),
                                 [('verified synthetic wording', '2')])
            mapping['sample.jpg']['research_usable'] = False
            write_mapping()
            with patch.object(builder, 'ROOT', root), contextlib.redirect_stdout(io.StringIO()):
                builder.main()
            with sqlite3.connect(root/'index/search.sqlite3') as db:
                self.assertEqual(db.execute('select count(*) from passages').fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()
