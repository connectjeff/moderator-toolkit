#!/usr/bin/env python3
"""Search private local TMT4 passages with citations; never invent an answer."""
import argparse
import hashlib
from audit_tmt4_reference import reading_hash
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path.cwd() / 'tmt4'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('query',nargs='?',default='')
    p.add_argument('--page',type=int)
    p.add_argument('--chapter')
    p.add_argument('--limit',type=int,default=8)
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    db=ROOT/'index'/'search.sqlite3'
    if not db.exists():p.error('Private reference index is unavailable. Supply and prepare an authorized local copy; do not answer from an absent source.')
    words=re.findall(r'\w+',a.query)
    if not words and a.page is None:p.error('Provide a search phrase or --page.')
    conn=sqlite3.connect(f'file:{db}?mode=ro',uri=True);conn.row_factory=sqlite3.Row
    conditions=[];params=[]
    if words:
        conditions.append('passages MATCH ?');params.append(' AND '.join('"'+w+'"' for w in words))
    if a.page is not None:conditions.append('page=?');params.append(str(a.page))
    if a.chapter:conditions.append('part=?');params.append(a.chapter)
    sql='SELECT * FROM passages WHERE '+' AND '.join(conditions)
    sql+=' ORDER BY '+('rank' if words else 'id')+' LIMIT ?';params.append(max(1,min(a.limit,100)))
    rows=[dict(r) for r in conn.execute(sql,params)];conn.close()
    metadata={r['id']:r for r in json.loads((ROOT/'index'/'pages.json').read_text())}
    audit_path=ROOT/'review/readability-audit.json'
    audit=json.loads(audit_path.read_text()).get('pages',{}) if audit_path.exists() else {}
    for r in rows:
        m=metadata[r['id'].rsplit('-l',1)[0]]
        entry=audit.get(m['source_image'],{})
        source_changed=hashlib.sha256((ROOT/m['source_image']).read_bytes()).hexdigest()!=m['source_sha256']
        readability=entry.get('status','not_audited')
        if source_changed or entry and (entry.get('source_sha256')!=m['source_sha256'] or entry.get('reading_sha256')!=reading_hash(ROOT/m['markdown'])): readability='stale_audit'
        r.update(readability_status=readability,text_status='stale_source_requires_review' if source_changed else m['text_status'],page_mapping_status=m['page_mapping_status'],section_candidates=m['section_candidates'],
            review_status='needs-review' if source_changed else m.get('review_status','pending'),review_scope=m.get('review_scope','passage'),
            markdown=str(ROOT/r['markdown']),source_image=str(ROOT/r['source_image']))
    if a.json:print(json.dumps(rows,ensure_ascii=False,indent=2));return
    if not rows:print('No matching passage. Try a narrower phrase or consult the section index; absence of a match is not evidence of a rule.');return
    for r in rows:
        print(f'\n{r["citation"]}\n{r["markdown"]}\nSource: {r["source_image"]}\nStatus: {r["text_status"]}; readability: {r["readability_status"]}; review: {r["review_status"]} ({r["review_scope"]}); section candidates: {", ".join(r["section_candidates"])}\n{r["text"]}\n')

if __name__=='__main__':main()
