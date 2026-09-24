#!/usr/bin/env python3
"""Rebuild private reading/search layers from source-linked review decisions."""
import json
from collections import Counter
from pathlib import Path
from tmt4_reviews import load_reviews

ROOT = Path.cwd() / 'tmt4'


def main():
    reviews = load_reviews(ROOT)
    for source, review in reviews.items():
        status = review.get('review_status', 'pending')
        if status not in {'pending', 'confirmed', 'corrected', 'needs-review'}:
            raise ValueError(f'Invalid review status for {source}: {status}')
        if status == 'corrected' and not review.get('corrected_text'):
            raise ValueError(f'Correction has no replacement text: {source}')
    import build_tmt4_reference
    import build_tmt4_review_queue
    build_tmt4_reference.ROOT = ROOT
    build_tmt4_review_queue.ROOT = ROOT
    build_tmt4_reference.main()
    build_tmt4_review_queue.main()
    decisions = list(load_reviews(ROOT).values())
    (ROOT/'index/review-decisions.json').write_text(
        json.dumps(decisions, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'records': len(decisions), 'by_status': dict(Counter(
        d.get('review_status', 'pending') for d in decisions))}, indent=2))


if __name__ == '__main__':
    main()
