"""Private review metadata shared by the TMT4 tools (no book content)."""
import hashlib
import json
from pathlib import Path

REVIEW_FIELDS = ('review_status', 'reviewer', 'confirmation', 'corrected_text',
                 'notes', 'review_scope', 'reviewed_at', 'source_sha256')


def frontmatter(path):
    text = Path(path).read_text()
    if not text.startswith('---\n') or '\n---\n' not in text[4:]:
        return {}, text
    header, body = text[4:].split('\n---\n', 1)
    data = {}
    for line in header.splitlines():
        if ':' not in line:
            continue
        key, value = line.split(':', 1)
        try:
            data[key] = json.loads(value.strip())
        except ValueError:
            data[key] = value.strip().strip('"')
    return data, body


def load_reviews(root):
    """Key by stable source identity; page numbers can change during review."""
    reviews = {}
    for path in sorted((root / 'review/pages').glob('*.md')):
        data, _ = frontmatter(path)
        source = data.get('source_image')
        if not source:
            continue
        previous = reviews.get(source)
        if previous and previous.get('review_status') != 'pending':
            if data.get('review_status') == 'pending':
                continue
            if any(previous.get(k, '') != data.get(k, '') for k in REVIEW_FIELDS):
                raise ValueError(f'Conflicting review decisions for {source}; resolve before rebuilding')
        reviews[source] = data
    return reviews


def current_review(review, source_hash):
    """A replacement photograph must not inherit a verified transcription."""
    result = dict(review or {})
    if result.get('source_sha256') and result['source_sha256'] != source_hash:
        result['review_status'] = 'needs-review'
        result['confirmation'] = 'Source image changed after review; previous decision retained for reference.'
    return result


def source_hash(root, source):
    return hashlib.sha256((root / source).read_bytes()).hexdigest()
