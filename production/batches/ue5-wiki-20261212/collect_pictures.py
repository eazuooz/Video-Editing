"""Put the wiki pictures of a section into captures/<section>-NN.<ext>, in page order.

  python collect_pictures.py PAGES_DIR            list only: which local file every picture comes from
  python collect_pictures.py PAGES_DIR --write    copy new files and add them to sources.json

PAGES_DIR holds the public wiki pages as <page>.html (3.1 = 3.1-3.3, 5.1 = 5.1-5.2). Nothing is
downloaded: every picture has a local original in the capture project. A file that already exists
in captures/ is never replaced; a different file with the same name stops the run.
"""
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
LAB = Path('E:/YamyamProduction/ue5-wiki/engine-projects/YamUE5Wiki1220')
CAPTURES = Path('D:/YamyamProduction/ue5-wiki/v1/captures')
# page -> folder in LAB/compare with the pictures that kept their first upload name
OLD = {'1.1': 1, '1.2': 2, '2.1': 3, '2.2': 4, '3.1': 6, '3.4': 7, '4.1': 8, '4.2': 9, '4.3': 10, '5.1': 11, '5.3': 12}
FOLDERS = ('fig12', 'fig3', 'fig3v', 'fig45', 'field', 'extras', 'lesson', 'figext', 'figbrowser',
           'finalBP', 'focus', 'pair', 'shots', 'materials', 'original')
FIRST = {'3.4': 1}  # earlier captures of 3.4 counted the YouTube embed at the top of the page
SECTION = re.compile(r'^\s*(\d\.\d)\s')


def plain(value):
    return ''.join(x[0] for x in (value or []))


def blocks(page):
    text = page.read_text('utf8')
    data = json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', text, re.S)[1])
    out = {}
    for key, value in data['props']['pageProps']['recordMap']['block'].items():
        value = value.get('value', value)
        if isinstance(value, dict) and 'value' in value and 'type' not in value:
            value = value['value']
        out[key] = value
    return out


def same(a, b):
    return Image.open(a).convert('RGB').tobytes() == Image.open(b).convert('RGB').tobytes()


def originals():
    found = {}
    for folder in FOLDERS:
        for f in sorted((LAB / folder).rglob('*')) if (LAB / folder).exists() else []:
            if f.suffix.lower() in ('.png', '.jpg', '.mp4', '.gif'):
                found.setdefault(f.name.lower(), f)
    for f in LAB.parent.joinpath('YamUE5Sequencer').glob('*.mp4'):
        found.setdefault(f.name.lower(), f)
    return found


def rows(pages, page, local):
    data = blocks(pages / f'{page}.html')
    root = next(i for i, b in data.items() if b.get('type') == 'page' and b.get('content'))
    old = sorted((LAB / 'compare' / str(OLD[page])).glob('*.png'))
    out, state = [], dict(section=page, head='', old=0, same=0, named=0)

    def walk(i):
        b = data.get(i)
        if not b:
            return
        kind, props = b.get('type'), b.get('properties') or {}
        if kind in ('header', 'sub_header', 'sub_sub_header'):
            state['head'] = plain(props.get('title'))
            if (m := SECTION.match(state['head'])) and m[1][0] == page[0]:
                state['section'] = m[1]
        if kind in ('image', 'video'):
            source = plain(props.get('source'))
            name = source.split(':')[-1] if source.startswith('attachment') else source
            path = local.get(re.sub(r'^ue58-', '', name.lower())) or local.get(name.lower())
            if kind == 'image' and not name.startswith('ue58-'):
                # LAB/compare keeps every picture that was not redrawn as "ue58-...", in page order.
                kept, state['old'] = old[state['old']], state['old'] + 1
                state['same'] += path is not None and same(path, kept)
                state['named'] += path is not None
                path = kept
            out.append(dict(page=page, section=state['section'], kind=kind, name=name[-60:], path=path,
                            caption=plain(props.get('caption')), head=state['head']))
        for child in b.get('content') or []:
            if kind != 'page' or i == root:
                walk(child)
    walk(root)
    assert state['old'] == len(old), (page, state['old'], len(old))
    print(page, 'order check: pictures with a known name', state['named'], 'identical', state['same'])
    return out


def main():
    pages, write = Path(sys.argv[1]), '--write' in sys.argv
    local, book = originals(), json.loads((HERE / 'sources.json').read_text('utf-8-sig'))
    count, listing = {}, []
    for page in OLD:
        for row in rows(pages, page, local):
            if row['kind'] == 'video' and 'youtu' in row['name']:
                continue
            n = count[row['section']] = count.get(row['section'], FIRST.get(row['section'], 0)) + 1
            row['stem'] = f"{row['section']}-{n:02d}"
            listing.append(row)
    for row in listing:
        path = row['path']
        if path is None:
            print(row['stem'], 'NO LOCAL FILE', row['kind'], row['name'])
            continue
        target = CAPTURES / (row['stem'] + path.suffix.lower())
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() != sha:
            row['clash'] = True
            continue
        if write:
            if not target.exists():
                shutil.copyfile(path, target)
            size = Image.open(target).size if target.suffix != '.mp4' else (0, 0)
            book.setdefault(target.name, dict(wiki=row['page'], index=int(row['stem'].split('-')[1]), source=path.name,
                                              sha256=sha, name=target.name, w=size[0], h=size[1], caption=row['caption']))
    if write:
        (HERE / 'sources.json').write_text(json.dumps(book, ensure_ascii=False, indent=2), 'utf8')
    for section in sorted(count):
        mine = [r for r in listing if r['section'] == section]
        print(section, 'pictures', len(mine), 'missing', sum(r['path'] is None for r in mine),
              'same name, other file', [r['stem'] for r in mine if r.get('clash')])


if __name__ == '__main__':
    main()
