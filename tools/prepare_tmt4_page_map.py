#!/usr/bin/env python3
"""Create an unverified local image inventory without overwriting a reviewed map."""
import argparse
import json
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.cwd()/'tmt4')
    a=p.parse_args(); out=a.root/'working/page-map.json'
    if out.exists(): p.error('A page map already exists; edit and review it explicitly. It will not be overwritten.')
    sources=sorted(x for x in a.root.iterdir() if x.is_file() and x.suffix.lower() in {'.jpeg','.jpg','.png','.tif','.tiff','.heic','.heif'})
    if not sources: p.error('No source images at the private root.')
    mapping={x.name:dict(page=None,part='unmapped',title='Unmapped source',mapping_status='unverified',research_usable=False,notes=['Assign printed page, part and reading bounds after image review.']) for x in sources}
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x') as f: json.dump(mapping,f,indent=2)
    print(f'Created {len(mapping)} unverified records; originals unchanged.')
if __name__=='__main__': main()
