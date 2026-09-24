#!/usr/bin/env python3
"""Build a private, provenance-preserving Markdown/SQLite corpus from local OCR.

Book-specific structure and page mappings are private inputs, not code fixtures.
The builder never exports book text outside root tmt4/.
"""
import collections
import difflib
import hashlib
import json
import re
import sqlite3
import statistics
from pathlib import Path
from tmt4_reviews import load_reviews, current_review

ROOT = Path.cwd() / 'tmt4'
TOPICS = {
    'consent-agenda': r'consent agenda', 'warrant-scope': r'warrant|scope',
    'reconsideration': r'reconsider|rescin', 'voting': r'vot(?:e|es|ing)|ballot|majority|two.third',
    'amendments': r'amend|substitut', 'debate': r'debat|deliberat|speak',
    'quorum': r'quorum', 'moderator': r'moderator', 'finance-committee': r'finance committee',
    'appropriations': r'appropriat|budget|borrow', 'zoning': r'zoning',
    'remote-hybrid': r'remote|hybrid|electronic', 'public-hearing': r'public hearing',
    'committees': r'committee', 'privilege-order': r'privilege|point of order',
    'bylaws': r'bylaw|by-law', 'resolutions': r'resolution',
    'adjournment': r'adjourn|dissolv', 'conflict-of-interest': r'conflict of interest',
    'open-meeting-law': r'open meeting law', 'postponement': r'postpone|table',
}

def read_tsv(path):
    return [dict(id=a,title=b,start=int(c)) for a,b,c in
            (line.split('\t') for line in path.read_text().splitlines() if line.strip())]

def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def slug(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

def norm(s):
    return re.findall(r'[a-z0-9]+',s.lower())

def main_lines(data, kind):
    """Remove peripheral facing-page fragments from reading layer; keep raw OCR.

    Explicit horizontal bounds, when reviewed, take precedence over estimates.
    Index columns are ordered independently. Tables retain the raw reading order
    and are separately curated rather than reconstructed by this heuristic.
    """
    lines=data['lines']
    long=[l for l in lines if len(l['text'])>45 and l['width']>.35]
    left=statistics.median(l['x'] for l in long)-.035 if long else 0
    right=statistics.median(l['x']+l['width'] for l in long)+.035 if long else 1
    if kind.get('bounds'):
        left,right=kind['bounds']
    selected=[]; excluded=[]
    for i,l in enumerate(lines,1):
        center=l['x']+l['width']/2
        (selected if left<=center<=right else excluded).append(dict(l,raw_line=i))
    # Index is printed in two columns; Vision may interleave them.
    if kind.get('part')=='Index':
        body=[l for l in selected if l['y']<.86]
        header=[l for l in selected if l['y']>=.86]
        if body:
            split=(min(l['x'] for l in body)+max(l['x']+l['width'] for l in body))/2
            selected=header+sorted([l for l in body if l['x']<split],key=lambda l:-l['y'])+sorted([l for l in body if l['x']>=split],key=lambda l:-l['y'])
    return selected,excluded,[round(left,4),round(right,4)]

def main():
    work=ROOT/'working'; ref=ROOT/'reference'; index=ROOT/'index'
    for folder in [ref,ref/'pages',ref/'chapters',ref/'sections',ref/'tags',ref/'tables',index]:
        folder.mkdir(parents=True,exist_ok=True)
    mapping=json.loads((work/'page-map.json').read_text())
    reviews=load_reviews(ROOT)
    structure=read_tsv(work/'structure.tsv'); sections=read_tsv(work/'sections.tsv')
    for i,s in enumerate(sections):
        # Parent sections extend to the next non-descendant; boundaries share pages.
        nexts=[t['start'] for t in sections[i+1:] if not t['id'].startswith(s['id']+'.')]
        s['end_inclusive']=nexts[0] if nexts else max((m.get('page') or 0) for m in mapping.values() if str(m.get('part','')).isdigit())
    records=[]; chunks=[]; chapter_pages=collections.defaultdict(list); tag_pages=collections.defaultdict(list); seen_page_ids=set()
    missing_sources=[]
    for source,meta in mapping.items():
        stem=Path(source).stem
        ocr=work/'ocr-upright'/f'{stem}.json'
        if not ocr.exists(): ocr=work/'ocr'/f'{stem}.json'
        if not ocr.exists():
            missing_sources.append(source);continue
        raw=json.loads(ocr.read_text()); raw['source']=source
        page=meta.get('page'); part=meta.get('part','front-matter')
        if isinstance(page,int):
            part=next(s['id'] for s in reversed(structure) if s['start']<=page)
            meta['part']=part
        part_title=next((s['title'] for s in structure if s['id']==part),meta.get('title','Front matter'))
        relevant=[s for s in sections if isinstance(page,int) and s['start']<=page<=s['end_inclusive'] and s['id'].split('.')[0]==part]
        source_hash=hashlib.sha256((ROOT/source).read_bytes()).hexdigest()
        review=current_review(reviews.get(source,{}),source_hash)
        selected,excluded,bounds=main_lines(raw,meta)
        if meta.get('transcription') and meta.get('transcription_source_sha256') != source_hash:
            raise ValueError('Legacy transcription requires source-hash verification: '+source)
        if meta.get('transcription'):
            selected=[dict(text=t,raw_line=None,confidence=1.0) for t in meta['transcription']]
        corrected=review.get('review_status')=='corrected' and review.get('review_scope')=='page' and review.get('corrected_text')
        if corrected:
            selected=[dict(text=t,raw_line=None,confidence=1.0) for t in review['corrected_text'].splitlines()]
        page_id=f'p{page:03d}' if isinstance(page,int) else slug(str(page or stem))
        if page_id in seen_page_ids:
            page_id=f'{page_id}-{stem.lower()}'
        seen_page_ids.add(page_id)
        name=f'{page_id}.md'; text='\n'.join(l['text'] for l in selected)
        tags=[tag for tag,pattern in TOPICS.items() if re.search(pattern,text,re.I)]
        secondary_path=work/'tesseract'/f'{stem}.json'
        secondary=json.loads(secondary_path.read_text()) if secondary_path.exists() else {}
        secondary_text='\n'.join(l['text'] for l in secondary.get('lines',[]))
        similarity=round(difflib.SequenceMatcher(None,norm(text),norm(secondary_text),autojunk=False).ratio(),3)
        confidence=round(statistics.mean(l['confidence'] for l in selected),3) if selected else 0
        status='visually_transcribed' if meta.get('transcription') else 'ocr_requires_passage_verification'
        if corrected: status='image_verified_corrected_page'
        usable=meta.get('research_usable',True)
        if not usable: status='quarantined_requires_image_review'
        citation=f'Town Meeting Time, 4th ed. (Massachusetts Moderators Association, 2024), '+(f'chapter {part}, ' if part.isdigit() else f'{part_title}, ')+f'p. {page}' if page else f'Town Meeting Time, 4th ed. (2024), {part_title} (unnumbered)'
        record=dict(id=page_id,page=page,part=part,part_title=part_title,source_image=source,
            source_sha256=source_hash,
            markdown=f'reference/pages/{name}',ocr=str(ocr.relative_to(ROOT)),
            citation=citation,page_mapping_status=meta['mapping_status'],text_status=status,
            section_candidates=[s['id'] for s in relevant],tags=tags,
            mean_ocr_confidence=confidence,secondary_token_similarity=similarity,
            retained_lines=len(selected),excluded_peripheral_lines=len(excluded),reading_bounds=bounds,
            notes=meta.get('notes',[]))
        record.update(review_status=review.get('review_status','pending'),
                      review_scope=review.get('review_scope','passage'),
                      research_usable=usable)
        fm={k:record[k] for k in ['id','page','part','part_title','citation','page_mapping_status','text_status','review_status','review_scope','research_usable','section_candidates','tags']}
        # JSON values are valid YAML scalar/list values; avoid a YAML dependency.
        content='---\n'+'\n'.join(k+': '+json.dumps(v,ensure_ascii=False) for k,v in fm.items())+'\n---\n\n'
        content+=f'# {part_title} — '+(f'page {page}' if page else 'unnumbered')+'\n\n'
        content+=f'**Citation:** {citation}.\n\n'
        content+=f'[Source image](../../{source}) · [Upright preview](../../working/previews/{stem}.jpg) · [Raw OCR with coordinates](../../{record["ocr"]})\n\n'
        content+='Text is a local working transcription. OCR confidence is not proof of accuracy. Verify the cited passage and footnotes against the image before relying on it. Section candidates may share a boundary page; determine the actual section from its heading and context.\n\n'
        content+='## Extracted text\n\n'
        if not usable:
            content+='**Quarantined:** This reading layer is retained for repair, not research. Consult the source image.\n\n'
        for i,line in enumerate(selected,1):
            content+=f'<a id="l{i:03d}"></a>\n{line["text"]}  \n'
        if excluded:
            content+='\n## Peripheral OCR (not used as this page’s evidence)\n\n'
            content+='Facing-page fragments and possible margin/header text are preserved here for audit. They are not assigned this page number.\n\n'
            content+='\n'.join(l['text'] for l in excluded)+'\n'
        (ref/'pages'/name).write_text(content)
        records.append(record);chapter_pages[part].append(record)
        for tag in tags:tag_pages[tag].append(record)
        for start in range(0,len(selected) if usable else 0,6):
            ls=selected[start:start+6]
            chunk=dict(id=f'{page_id}-l{start+1:03d}',page_id=page_id,page=page,part=part,
                section_candidates=record['section_candidates'],tags=tags,citation=citation,
                text_status=status,page_mapping_status=record['page_mapping_status'],
                source_image=source,source_sha256=record['source_sha256'],
                markdown=f'reference/pages/{name}#l{start+1:03d}',
                line_start=start+1,line_end=start+len(ls),text='\n'.join(l['text'] for l in ls))
            chunks.append(chunk)
    # Preserve obsolete generated pages privately, but remove them from the
    # active reading directory after page-number corrections.
    active_names={Path(r['markdown']).name for r in records}
    for path in (ref/'pages').glob('*.md'):
        if path.name not in active_names:
            retired=ROOT/'review/retired/reference-pages'
            retired.mkdir(parents=True,exist_ok=True)
            target=retired/path.name
            if target.exists():
                import time
                target=retired/(path.stem+'-'+str(time.time_ns())+'.md')
            path.rename(target)
    for part,pages in chapter_pages.items():
        title=pages[0]['part_title']; rows=[f'# {title}\n\nPage-linked reading guide. Each page includes source-image provenance and OCR status.\n']
        for r in pages:rows.append(f'- [Page {r["page"] or r["id"]}](../pages/{r["id"]}.md)')
        (ref/'chapters'/f'{slug(part)}.md').write_text('\n'.join(rows)+'\n')
    for section in sections:
        pages=[r for r in records if section['id'] in r['section_candidates']]
        (ref/'sections'/f'{section["id"]}.md').write_text(f'# § {section["id"]}. {section["title"]}\n\nStart page {section["start"]}, verified against the photographed contents. Boundary pages can contain multiple sections; read headings before attributing a passage.\n\n'+'\n'.join(f'- [Page {r["page"]}](../pages/{r["id"]}.md)' for r in pages)+'\n')
    for tag,pages in tag_pages.items():
        (ref/'tags'/f'{tag}.md').write_text(f'# {tag}\n\nMachine-assigned discovery tag; not an authoritative classification.\n\n'+'\n'.join(f'- [Page {r["page"] or r["id"]}: {r["part_title"]}](../pages/{r["id"]}.md)' for r in pages)+'\n')
    write_json(index/'pages.json',records);write_json(index/'sections.json',sections)
    (index/'chunks.jsonl').write_text('\n'.join(json.dumps(c,ensure_ascii=False) for c in chunks)+'\n')
    conn=sqlite3.connect(index/'search.sqlite3')
    conn.execute('DROP TABLE IF EXISTS passages')
    conn.execute('CREATE VIRTUAL TABLE passages USING fts5(id UNINDEXED,page UNINDEXED,part UNINDEXED,citation UNINDEXED,markdown UNINDEXED,source_image UNINDEXED,text, tokenize="unicode61")')
    conn.executemany('INSERT INTO passages VALUES(?,?,?,?,?,?,?)',[(c['id'],str(c['page'] or ''),c['part'],c['citation'],c['markdown'],c['source_image'],c['text']) for c in chunks]);conn.commit();conn.close()
    numbers={r['page'] for r in records if isinstance(r['page'],int)}
    gaps=sorted(set(range(1,max(numbers)+1))-numbers)
    uncertain=[r['id'] for r in records if r['page_mapping_status'] not in ['printed_header_verified','toc_and_sequence_verified','front_matter_verified','cover_verified']]
    low=[r['id'] for r in records if r['mean_ocr_confidence']<.90]
    disagreement=[r['id'] for r in records if r['secondary_token_similarity']<.75]
    report=dict(images=len(mapping),pages_created=len(records),chunks=len(chunks),sections=len(sections),
        chapter_count=sum(s["id"].isdigit() for s in structure),missing_ocr=missing_sources,unphotographed_page_numbers=gaps,
        uncertain_page_mappings=uncertain,lower_ocr_confidence=low,secondary_disagreement=disagreement)
    write_json(index/'coverage.json',report)
    (ref/'COVERAGE.md').write_text('# Coverage and verification\n\n'+f'{len(records)} source images represented; {len(chunks)} searchable passages; {len(sections)} section guides.\n\n' +
        f'Printed page numbers without a dedicated image: {gaps}. These are not reconstructed or assumed blank.\n\n' +
        f'Page mappings requiring review: {uncertain}.\n\n'+
        f'Lower OCR confidence: {low}.\n\n'+
        f'Substantial disagreement with the independent full-frame OCR pass: {disagreement}. Gutter fragments, rotated pages, and tables can cause disagreement; this is a review signal, not a measured error rate.\n\n'+
        'All OCR prose requires passage-level image verification for analytic use. Chapter/section mapping is based on the photographed contents, not model memory. All raw OCR is retained, including peripheral fragments. Table text has a separately curated resource; do not infer cell relationships from OCR line order.\n')
    toc=['# Town Meeting Time, 4th Edition — private local reference\n',
         'Massachusetts Moderators Association, 2024. ISBN 978-0-9711679-1-9.\n',
         '**Private working reference. Do not publish this corpus or its images.**\n',
         '[Coverage and verification](COVERAGE.md) · [Tables](tables/README.md)\n',
         'Search from the toolkit root: `python3 tools/search_tmt4.py "consent agenda"`. Results link to page and line anchors. Read the source image and neighboring passages before making a claim. TMT4 is a 2024 reference; compare current law and the applicable town rules separately.\n',
         '## Chapters and appendices\n']
    for part,pages in chapter_pages.items():toc.append(f'- [{pages[0]["part_title"]}](chapters/{slug(part)}.md)')
    toc+=['\n## Sections\n']+[f'- [§ {s["id"]}. {s["title"]}](sections/{s["id"]}.md) — p. {s["start"]}' for s in sections]
    toc+=['\n## Discovery tags\n']+[f'- [{tag}](tags/{tag}.md)' for tag in sorted(tag_pages)]
    (ref/'README.md').write_text('\n'.join(toc)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
