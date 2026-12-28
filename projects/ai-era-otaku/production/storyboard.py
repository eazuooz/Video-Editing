"""Composite of picture + cards + caption for chosen moments, before anything is rendered.
usage: storyboard.py out.jpg [columns] [scene ids ...]    one frame per card start (+0.9 s) and per cut middle; Unity shots use the pilot or full capture when present."""
import sys, json, subprocess, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent)); import overlay_render as ov
R = Path(__file__).resolve().parents[3]; O = R / 'projects/ai-era-otaku/production/local/edit'
plan = json.loads((O / 'edit-plan.json').read_text(encoding='utf8')); caps = json.loads((O / 'caption-layout.json').read_text(encoding='utf8'))['rows']
out, cols = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5; want = set(sys.argv[3:]); F = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 48); L = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 40)
times = set()
for c in plan['cuts']:
    if want and c['scene'] not in want: continue
    times.add(round((c['startFrame'] + c['frames'] * .8) / 60, 2))
for l in plan['layers']:
    if l['fn'] in ('chip', 'dim', 'marks') or (want and l.get('scene') not in want): continue
    times.add(round(min(l['tIn'] + .9, l['tOut'] - .25), 2))
times = sorted(times); times = [t for i, t in enumerate(times) if i == 0 or t - times[i - 1] > .5]
built = [b for l in plan['layers'] for b in ov.build(l)]; built = [b for b in built if b.kind == 'dim'] + [b for b in built if b.kind != 'dim']
def one(t):
    f = round(t * 60); c = next(c for c in plan['cuts'] if c['startFrame'] <= f < c['startFrame'] + c['frames']); at = c['sourceStart'] + min(f - c['startFrame'], c['frames'] - c['holdFrames'] - 2) / 60; src = R / c['sourceFile']; im = Image.new('RGB', (1920, 1080), (40, 30, 60))
    if src.exists():
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{at:.3f}', '-i', str(src), '-frames:v', '1', '-vf', re.sub('fps=60,?', '', c['filter']), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(b) == 1920 * 1080 * 3: im = Image.frombytes('RGB', (1920, 1080), b)
    im = im.convert('RGBA')
    for b in built:
        s = b.state(t)
        if s: b.paint(im, s)
    d = ImageDraw.Draw(im)
    for q in caps:
        if q['start'] <= t < q['end']: x = q['box']; d.rectangle((x['x'], x['y'], x['x'] + x['w'], x['y'] + x['h']), fill=(255, 255, 255)); [d.text((960 - F.getlength(s) / 2, x['y'] + 8 + 62 * i), s, font=F, fill=(8, 11, 9)) for i, s in enumerate(q['text'].split('\n'))]
    d.rectangle((1500, 0, 1920, 52), fill=(0, 0, 0)); d.text((1508, 2), f"{int(t // 60)}:{t % 60:05.2f} {c['scene']}-{c['paragraph']}", font=L, fill=(255, 255, 0)); return im.convert('RGB').resize((640, 360), Image.LANCZOS)
with ThreadPoolExecutor(6) as ex: ims = list(ex.map(one, times))
page = cols * 6; n = 0
for a in range(0, len(ims), page):
    part = ims[a:a + page]; s = Image.new('RGB', (cols * 640, -(-len(part) // cols) * 360))
    for i, im in enumerate(part): s.paste(im, (i % cols * 640, i // cols * 360))
    s.save(out.replace('.jpg', f'-{n}.jpg'), quality=86); n += 1
print(len(ims), 'moments', n, 'pages')
