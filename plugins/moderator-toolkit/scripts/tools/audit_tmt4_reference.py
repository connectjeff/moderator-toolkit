#!/usr/bin/env python3
"""Validate a private reference's recorded readability coverage; does not proofread text."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def reading_hash(path):
    text = path.read_text().split('## Extracted text', 1)[1].split('## Peripheral OCR', 1)[0]
    return hashlib.sha256(text.encode()).hexdigest()


def audit(root):
    rows = json.loads((root / 'index/pages.json').read_text())
    ledger = json.loads((root / 'review/readability-audit.json').read_text())['pages']
    expected = json.loads((root / 'review/coverage-expectations.json').read_text())
    errors = []
    sources = [r['source_image'] for r in rows]
    mapping = json.loads((root / 'working/page-map.json').read_text())
    if set(mapping) != set(sources): errors.append('Mapped sources are absent from the active index.')
    numbers = [r['page'] for r in rows if isinstance(r.get('page'), int)]
    for label, values in [('source', sources), ('printed page', numbers)]:
        errors += [f'Duplicate {label}: {k}' for k, n in Counter(values).items() if n > 1]
    wanted = set(range(expected['first_page'], expected['last_page'] + 1))
    blanks = set(expected['intentional_blank_pages'])
    if set(numbers) != wanted - blanks:
        errors.append('Printed-page coverage differs from private coverage expectations.')
    if set(ledger) != set(sources):
        errors.append('Readability ledger does not match active source inventory.')
    for r in rows:
        e = ledger.get(r['source_image'], {})
        digest = hashlib.sha256((root / r['source_image']).read_bytes()).hexdigest()
        if digest != r['source_sha256'] or digest != e.get('source_sha256'):
            errors.append(f"Source changed or unaudited: {r['id']}")
        if reading_hash(root / r['markdown']) != e.get('reading_sha256'):
            errors.append(f"Reading layer changed or unaudited: {r['id']}")
        if e.get('status') not in {'readable_with_minor_ocr', 'corrected_readable', 'quarantined'}:
            errors.append(f"Unresolved readability status: {r['id']}")
        if e.get('status') == 'quarantined' and r.get('research_usable', True):
            errors.append(f"Quarantined source remains usable: {r['id']}")
        if r.get('review_status') == 'needs-review':
            errors.append(f"Stale source-image review: {r['id']}")
    return {'records': len(rows), 'readability_records': len(ledger),
            'printed_pages': len(numbers), 'intentional_blank_pages': sorted(blanks),
            'readability_statuses': dict(Counter(e['status'] for e in ledger.values())),
            'image_review_statuses': dict(Counter(r.get('review_status', 'pending') for r in rows)),
            'errors': errors, 'passed': not errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd() / 'tmt4')
    args = parser.parse_args()
    result = audit(args.root.resolve())
    out = args.root / 'review'
    (out / 'integrity-audit.json').write_text(json.dumps(result, indent=2) + '\n')
    lines = ['# Private OCR readability audit', '',
             f"Every active reading layer reviewed: {result['readability_records']}/{result['records']}.",
             f"Integrity checks: {'PASS' if result['passed'] else 'FAIL'}.", '',
             'Scope: every page checked for coherent useful information; suspect text and complex layouts compared with photographs. This is not a word-for-word accuracy certification.', '',
             'Consult per-source notes for repairs, source-image comparisons and remaining concerns. This integrity tool does not inspect images or certify OCR accuracy.', '',
             'Rescan needs must be assessed from the actual source images and recorded by the reviewer; this tool makes no rescan determination.', '',
             'Ordinary OCR retains minor character, punctuation, hyphenation and superscript errors. Check the source image before exact quotation or relying on a legal proposition. Printed index destinations and the substantive correctness or currency of the book have not been independently validated.', '',
             'Readability and image-review counts are different: a pending image-review record may have passed the every-page readability audit. Consult readability-audit.json for per-source scope and fingerprints.', '',
             '## Integrity results', '', '```json', json.dumps(result, indent=2), '```', '']
    (out / 'CORPUS_AUDIT.md').write_text('\n'.join(lines))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)


if __name__ == '__main__':
    main()
