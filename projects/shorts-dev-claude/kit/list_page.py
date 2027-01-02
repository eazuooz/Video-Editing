"""Builds one local page that plays every finished level-design Short and collects the viewer's notes.

Usage: python -X utf8 projects/shorts-dev-claude/kit/list_page.py
Output: output/shorts-leveldesign-111/index.html (ignored by Git; the videos stay where they are)
"""
import json
import pathlib
import re
import subprocess

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
KIT = ROOT / 'projects/shorts-dev-claude'
DONE = pathlib.Path('D:/YamyamProduction/shorts-dev-claude/v1/output')
OUT = ROOT / 'output/shorts-leveldesign-111'
ROWS = json.load(open(ROOT / 'production/batches/architectural-111-20261106/worklist.json', encoding='utf8'))['rows']

(OUT / 'covers').mkdir(parents=True, exist_ok=True)


def seconds(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True).stdout)


def cover(name, source):
    small = OUT / 'covers' / f'{name}.jpg'
    picture = Image.open(source).convert('RGB')
    w, h = picture.size
    picture.crop((0, int(h * 0.26), w, int(h * 0.93))).resize((300, 357)).save(small, quality=82)
    return f'covers/{name}.jpg'


items = []
for row in ROWS:
    chapter, part = row['topicId'].split('.')
    number = 10000 + int(chapter) * 100 + int(part)
    film = DONE / str(number) / 'captioned.mp4'
    if film.exists():
        plan = json.load(open(KIT / f'plans/{number}.json', encoding='utf8'))
        record = json.load(open(KIT / f'records/{number}.json', encoding='utf8'))
        items.append(dict(id=row['topicId'], chapter=row['chapterName'], title=re.sub(r'\s*#.*$', '', plan['title']['ko']).strip(), game=plan['gameKo'],
                          seconds=round(record['seconds']), film=film.as_uri(), cover=cover(number, DONE / str(number) / 'cover.jpg'), old=False))
        continue
    film = next((ROOT / 'output' / row['slug']).glob('*.captioned.mp4'))      # the three that existed before this set
    still = OUT / 'covers' / f'{number}-full.jpg'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', '3', '-i', str(film), '-frames:v', '1', str(still)], check=True)
    project = json.load(open(ROOT / row['project'], encoding='utf8'))
    title = project['title'] if isinstance(project['title'], str) else project['title']['ko']
    items.append(dict(id=row['topicId'], chapter=row['chapterName'], title=re.split(r'\s*[|#]', title)[0].strip(), game='예전 형식', seconds=round(seconds(film)), film=film.as_uri(), cover=cover(number, still), old=True))
    still.unlink()

items.sort(key=lambda r: r['id'])
page = (pathlib.Path(__file__).with_name('list_page.html')).read_text(encoding='utf8')
(OUT / 'index.html').write_text(page.replace('/*ITEMS*/[]', json.dumps(items, ensure_ascii=False).replace('</', '<\\/')), encoding='utf8')
print(len(items), 'films', sum(r['seconds'] for r in items) // 60, 'minutes', OUT / 'index.html')
