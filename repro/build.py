"""Build the source ZIP and searchable prompt book from the public files only."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse
import csv
import io
import json
import re

BASE = Path(__file__).resolve().parent
NAME = 'figure-gallery-repro-v4-public'
BOOK = 'prompt-book.html'


def read(path):
    file = BASE / path
    if file.resolve() != file:
        raise ValueError(f'Linked path: {path}')
    text = file.read_text(encoding='utf-8')
    if not text.strip():
        raise ValueError(f'Empty file: {path}')
    if path.endswith('.py'):
        compile(text, path, 'exec')
    return text


def collect():
    # Use an explicit list, so personal data and locally rendered figures stay out.
    files = {n: read(n) for n in ('catalog.csv', 'README.md', 'INDEX.md', 'LICENSE.txt',
                                  'requirements.txt', 'run.py', 'build.py', 'book.template.html')}
    rows = list(csv.DictReader(io.StringIO(files['catalog.csv'])))
    expected = {'独立示例':452, '赛题附件计算':55, '自备图面读数':2, '模拟数据':7}
    if len({r['id'] for r in rows}) != 516 or Counter(r['source'] for r in rows) != expected:
        raise ValueError('Unexpected catalogue counts')
    unique = set()
    for r in rows:
        uid = r['id']
        if not re.fullmatch(r'[NS]\d{2,3}|M\d{5}', uid):
            raise ValueError(uid)
        mcm = uid.startswith('M')
        if r['script'] != ('draw.py' if mcm else uid+'.py'):
            raise ValueError(f'Unexpected script: {uid}')
        if r['url'] and not r['url'].startswith('https://'):
            raise ValueError(f'Invalid URL: {uid}')
        root = 'files/' + uid + '/'
        names = [r['script'], 'prompt-code.txt', 'prompt-visual.txt']
        if mcm:
            names.append('prepare.py')
        for name in names:
            files[root+name] = read(root+name)
        for key in ('code', 'visual'):
            value = files[root+'prompt-'+key+'.txt'].strip()
            if uid not in value or value in unique:
                raise ValueError(f'Duplicate or mismatched prompt: {uid}')
            unique.add(value)
            r['prompt_'+key] = value
    return files, rows


def build(out):
    files, rows = collect()
    def dump(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    payload = dump(rows).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template = files['book.template.html']
    if template.count('__BOOK_DATA__') != 1:
        raise ValueError('Missing book placeholder')
    files[BOOK] = template.replace('__BOOK_DATA__',payload)
    files['prompts.jsonl'] = ''.join(dump(r)+'\n' for r in rows)
    buf = io.StringIO(newline='')
    table = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    table.writeheader()
    table.writerows(rows)
    files['prompts.csv'] = '\ufeff'+buf.getvalue()
    out.mkdir(exist_ok=False, parents=True)
    archive = out / (NAME+'.zip')
    with ZipFile(archive,'x') as z:
        for name, content in sorted(files.items()):
            entry = ZipInfo(NAME+'/'+name, date_time=(2027,1,1,0,0,0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, content.encode('utf-8'), compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(archive) as z:
        if z.testzip() or len(z.namelist()) != len(files):
            raise ValueError('ZIP integrity check failed')
    (out/BOOK).write_bytes(files[BOOK].encode('utf-8'))
    checksums = ''.join(f'{sha256(f.read_bytes()).hexdigest()}  {f.name}\n' for f in (archive,out/BOOK))
    (out/'SHA256SUMS.txt').write_bytes(checksums.encode('ascii'))
    print(f'{len(rows)} scripts and {len(rows)*2} prompts in {archive}')
    print(checksums)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New output directory')
    build(parser.parse_args().out)
