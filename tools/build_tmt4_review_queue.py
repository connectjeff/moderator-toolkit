#!/usr/bin/env python3
"""Build a private, editable image/OCR comparison queue for the local TMT4 copy."""
import difflib, json, re
from pathlib import Path
from tmt4_reviews import REVIEW_FIELDS, load_reviews, current_review

ROOT = Path.cwd() / 'tmt4'

def ocr_text(path):
    if not path.exists(): return '[OCR file not available]'
    data = json.loads(path.read_text())
    return '\n'.join(x.get('text','') for x in data.get('lines',[])).strip() or '[No OCR text]'

def md_text(path):
    text = path.read_text() if path.exists() else '[Generated transcription not available]'
    if '## Extracted text' in text: text = text.split('## Extracted text',1)[1]
    if '## Peripheral OCR' in text: text = text.split('## Peripheral OCR',1)[0]
    text = re.sub(r'<a id="[^"]+"></a>\n','',text)
    return re.sub(r'  \n','\n',text).strip()

def safe_id(value): return re.sub(r'[^a-zA-Z0-9._-]+','-',value).strip('-').lower()

def main():
    records = json.loads((ROOT/'index/pages.json').read_text())
    coverage = json.loads((ROOT/'index/coverage.json').read_text())
    prior_reviews = load_reviews(ROOT)
    out = ROOT/'review'; pages = out/'pages'; comps = out/'comparisons'
    pages.mkdir(parents=True, exist_ok=True); comps.mkdir(parents=True, exist_ok=True)
    disagreement = set(coverage.get('secondary_disagreement',[]))
    low = set(coverage.get('lower_ocr_confidence',[]))
    uncertain = set(coverage.get('uncertain_page_mappings',[]))
    table_ids = {'p265','p266','p266-img_6393','p265-img_6442'}
    queue=[]
    for n,r in enumerate(records,1):
        rid=r['id']; stem=Path(r['source_image']).stem
        reasons=[]
        if rid in table_ids: reasons.append('table/back-cover resource')
        if rid in low: reasons.append('lower OCR confidence')
        if rid in disagreement: reasons.append('Vision/Tesseract disagreement')
        if rid in uncertain: reasons.append('uncertain page mapping')
        priority = 1 if rid in table_ids else (2 if reasons else 3)
        generated=ROOT/r['markdown']; vision=ROOT/'working/ocr'/f'{stem}.json'; tess=ROOT/'working/tesseract'/f'{stem}.json'
        upright=ROOT/'working/ocr-upright'/f'{stem}.json'
        if upright.exists(): vision=upright
        vtxt=ocr_text(vision); ttxt=ocr_text(tess); gtxt=md_text(generated)
        diff=''.join(difflib.unified_diff(vtxt.splitlines(True), ttxt.splitlines(True), fromfile='Apple Vision', tofile='Tesseract')) or '(No line-level difference.)'
        comp_name=f'{safe_id(rid)}.md'; review_name=f'{safe_id(rid)}.md'
        comp=f'''# OCR comparison — {rid}\n\n**Citation:** {r['citation']}.  \n**Priority:** {priority} ({'; '.join(reasons) if reasons else 'general queue'}).\n\n- [Original source image](../../{r['source_image']})\n- [Normalized preview](../../working/previews/{stem}.jpg)\n- [Generated page transcription](../../{r['markdown']})\n- [Apple Vision JSON](../../{vision.relative_to(ROOT)})\n- [Tesseract JSON](../../{tess.relative_to(ROOT)})\n\n## Apple Vision candidate\n\n```text\n{vtxt}\n```\n\n## Tesseract candidate\n\n```text\n{ttxt}\n```\n\n## Candidate diff\n\n```diff\n{diff}\n```\n\n## Generated reading-layer transcription\n\n```text\n{gtxt}\n```\n\nCompare the image with all three candidates. The generated reading layer may intentionally omit peripheral or facing-page OCR.\n'''
        (comps/comp_name).write_text(comp)
        review=f'''---\npage_id: {json.dumps(rid)}\nprinted_page: {json.dumps(r.get('page'))}\nsource_image: {json.dumps(r['source_image'])}\nreview_status: pending\nreviewer: ""\nconfirmation: ""\ncorrected_text: ""\nnotes: ""\n---\n\n# Manual review — {rid}\n\n**Citation:** {r['citation']}.  \n**Priority:** {priority} ({'; '.join(reasons) if reasons else 'general queue'}).\n\n- [Original source image](../../{r['source_image']})\n- [Normalized preview](../../working/previews/{stem}.jpg)\n- [OCR/text comparison](../comparisons/{comp_name})\n- [Generated page transcription](../../{r['markdown']})\n\n## What to do\n\n1. Open the image and compare it with the OCR comparison.\n2. If the generated text is accurate enough for the cited passage, change `review_status` to `confirmed`.\n3. If text needs correction, change it to `corrected`, set `review_scope` to `page`, put the complete corrected page in `corrected_text`, and describe the change in `notes`.\n4. Use `needs-review` when the image is unclear or needs another image check.\n\n## Reviewer decision\n\nEdit the YAML fields above. Do not edit the raw image or raw OCR files. After editing one or more records, run:\n\n```sh\npython3 tools/apply_tmt4_reviews.py\n```\n\nThat command records decisions in the private index and rebuilds the private reading and search layers; only complete page corrections replace OCR.\n'''
        prior = prior_reviews.get(r['source_image'], {})
        decision = current_review(prior, r['source_sha256'])
        for field in REVIEW_FIELDS:
            if field in decision:
                value = json.dumps(decision[field], ensure_ascii=False)
                pattern = rf'(?m)^{field}:.*$'
                if re.search(pattern, review):
                    review = re.sub(pattern, lambda _: f'{field}: {value}', review, count=1)
                else:
                    review = review.replace('\n---\n', f'\n{field}: {value}\n---\n', 1)
        # Keep the old hash when a source changed, so rebuilding cannot silently
        # promote an obsolete confirmation to the replacement photograph.
        if 'source_sha256' not in decision:
            review = review.replace('\n---\n', '\nsource_sha256: '+json.dumps(r['source_sha256'])+'\n---\n', 1)
        if 'review_scope' not in decision:
            review = review.replace('\n---\n', '\nreview_scope: "passage"\n---\n', 1)
        review = review.replace('## Reviewer decision', '## Review decision')
        review = review.replace('set `review_scope` to `page`, put the complete corrected page in `corrected_text`', 'put the replacement text in `corrected_text` and set `review_scope` to `page` only when it replaces the entire page')
        (pages/review_name).write_text(review)
        queue.append({'id':rid,'page':r.get('page'),'citation':r['citation'],'priority':priority,'reasons':reasons,'review_markdown':f'review/pages/{review_name}','comparison_markdown':f'review/comparisons/{comp_name}','source_image':r['source_image']})
    queue.sort(key=lambda x:(x['priority'], x['page'] is None, x['page'] or 9999, x['id']))
    active_names = {safe_id(r['id'])+'.md' for r in records}
    for folder in (pages, comps):
        for path in folder.glob('*.md'):
            if path.name not in active_names:
                retired = out/'retired'/folder.name
                retired.mkdir(parents=True, exist_ok=True)
                target = retired/path.name
                if target.exists():
                    import time
                    target = retired/(path.stem+'-'+str(time.time_ns())+'.md')
                path.rename(target)
    lines=['# TMT4 manual review queue','', '**Private local working material.** These files are ignored by git and must not be published. Review decisions are editable in each linked page. You may also reply in chat with a page ID and `confirmed`, `needs-review`, or a correction; I will apply that decision to the local files.','', '## Start here','', 'Review priority 1 first: the Appendix A rank-of-motions table and back-cover duplicate. Then review lower-confidence pages and pages where independent OCR passes disagree. Finally review the general queue as time permits. A missing printed page number means no dedicated photograph was supplied; it is a coverage gap, not an OCR task.','', '## Priority queue','']
    for p in (1,2,3):
        lines += [f'### Priority {p}', '']
        for q in [x for x in queue if x['priority']==p]:
            why='; '.join(q['reasons']) or 'general review'
            lines.append(f'- [{q["id"]}](pages/{safe_id(q["id"])}.md) — {q["citation"]} — {why}; [comparison](comparisons/{safe_id(q["id"])}.md)')
        lines.append('')
    lines += ['## Review status meanings','', '- `pending`: not reviewed yet.', '- `confirmed`: image checked and generated text accepted.', '- `corrected`: reviewer supplied replacement text.', '- `needs-review`: image or interpretation requires another human pass.', '', f'{len(queue)} review pages and {len(queue)} comparison pages were generated.']
    (out/'index.md').write_text('\n'.join(lines)+'\n')
    (out/'README.md').write_text((out/'index.md').read_text())
    print(json.dumps({'review_pages':len(queue),'priority_1':sum(x['priority']==1 for x in queue),'priority_2':sum(x['priority']==2 for x in queue),'priority_3':sum(x['priority']==3 for x in queue)},indent=2))

if __name__=='__main__': main()
