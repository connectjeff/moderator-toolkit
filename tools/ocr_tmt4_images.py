#!/usr/bin/env python3
"""Decode and OCR a private local image collection; never exports source content.

Requires Pillow, pillow-heif, and the local tesseract executable.
All generated files stay inside the Git-ignored root tmt4 directory.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import io
import json
import os
import shutil
import sys
from pathlib import Path
import subprocess
ROOT = Path.cwd() / 'tmt4'

def process(source):
    from PIL import Image, ImageOps

    work = ROOT / 'working'
    target = work / 'tesseract' / (source.stem + '.json')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if target.exists() and json.loads(target.read_text()).get('sha256') == digest:
        return source.name, 'cached'
    image = ImageOps.exif_transpose(Image.open(source)).convert('RGB')
    width, height = image.size
    # Preserve full frame, including printed page numbers and footnotes.
    image.thumbnail((3200, 3200))
    preview = image.copy()
    preview.thumbnail((1600, 1600))
    preview.save(work / 'previews' / (source.stem + '.jpg'), quality=90)
    gray = ImageOps.autocontrast(ImageOps.grayscale(image), cutoff=1)
    prepared = work / 'prepared' / (source.stem + '.png')
    gray.save(prepared)
    env = dict(os.environ, OMP_THREAD_LIMIT='1')
    result = subprocess.run(['tesseract', str(prepared), 'stdout', '--psm', '6', '-l', 'eng', 'tsv'], capture_output=True, text=True, check=True, env=env)
    rows = list(csv.DictReader(io.StringIO(result.stdout), delimiter='\t', quoting=csv.QUOTE_NONE))
    lines = {}
    for row in rows:
        if row['level'] != '5' or not row.get('text', '').strip():
            continue
        key = (row['block_num'], row['par_num'], row['line_num'])
        lines.setdefault(key, []).append(row)
    extracted = []
    for words in lines.values():
        extracted.append(dict(text=' '.join(w['text'] for w in words),
            confidence=sum(float(w['conf']) for w in words)/len(words)/100,
            x=min(int(w['left']) for w in words)/gray.width,
            y=min(int(w['top']) for w in words)/gray.height,
            words=[dict(text=w['text'],confidence=float(w['conf'])/100,
                left=int(w['left']),top=int(w['top']),width=int(w['width']),height=int(w['height'])) for w in words]))
    data = dict(source=source.name, sha256=digest, original_size=[width,height],
                prepared_size=list(gray.size), engine='Tesseract eng psm6; full frame; autocontrast',
                lines=extracted)
    target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    prepared.unlink()
    return source.name, f'{len(extracted)} lines'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    if sys.platform == "emscripten":
        parser.error("OCR requires native Python and the Tesseract executable.")
    if not shutil.which("tesseract"):
        parser.error("Install Tesseract and add it to PATH.")
    try:
        import pillow_heif
    except ImportError:
        parser.error("Install the optional Pillow and pillow-heif packages.")
    pillow_heif.register_heif_opener()
    for name in ['tesseract','prepared','previews']:
        (ROOT/'working'/name).mkdir(parents=True,exist_ok=True)
    sources=sorted(p for p in ROOT.iterdir() if p.suffix.lower() in {'.jpg','.jpeg','.heic','.heif','.png','.tiff','.tif'})
    sources=sources[:args.limit] if args.limit else sources
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(process,p):p for p in sources}
        failures=[]
        for i,f in enumerate(concurrent.futures.as_completed(futures),1):
            try:
                name,status=f.result(); print(f'{i}/{len(sources)} {name}: {status}',flush=True)
            except Exception as e:
                failures.append({'source':futures[f].name,'error':str(e)})
                print(f'ERROR {futures[f].name}: {e}',flush=True)
    (ROOT/'working'/'ocr-status.json').write_text(json.dumps(dict(total=len(sources),failed=failures),indent=2)+'\n')
    if failures: raise SystemExit(1)

if __name__=='__main__': main()
