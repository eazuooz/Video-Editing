"""Compare sampled final frames to the already inspected pre-timing-fix frames.

Only byte-identical samples inherit inspection evidence. Changed images are
collected for a new visual inspection; this script never marks them reviewed.
"""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / 'projects/indie-publishing-trap/production/local'
QA = LOCAL / 'qa'
PRIOR = LOCAL / 'revisions/critical-v3-before-catalog-timing/qa'
read = lambda p: json.loads(p.read_text('utf8'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
current = read(QA / 'visual-frame-index.json')
previous = read(PRIOR / 'visual-frame-index.json')
old_by_frame = {r['frame']: r for r in previous['samples']}
unchanged, changed = [], []
for row in current['samples']:
    old = old_by_frame.get(row['frame'])
    h = sha(QA / row['file'])
    item = {**row, 'sha256': h}
    if old and h == sha(PRIOR / old['file']):
        unchanged.append(item)
    else:
        changed.append(item)

font = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 19)
sheets = []
for start in range(0, len(changed), 9):
    sheet = Image.new('RGB', (1920, 1170), '#17241d')
    draw = ImageDraw.Draw(sheet)
    for i, row in enumerate(changed[start:start+9]):
        x, y = i % 3 * 640, i // 3 * 390
        with Image.open(QA / row['file']) as im:
            sheet.paste(im.resize((640, 360)), (x, y))
        draw.text((x+7, y+361), f"{row['seconds']:.2f}s  " + row['reasons'][0], font=font, fill='white')
    name = f'changed-contact-{start//9+1:02}.jpg'
    sheet.save(QA / name, quality=90)
    sheets.append(name)

report = {
    'masterSha256': current['masterSha256'],
    'previousMasterSha256': previous['masterSha256'],
    'previousActualReview': str((PRIOR / 'actual-visual-review.json').relative_to(ROOT)),
    'method': 'SHA256 equality of decoded JPEG samples at identical frame numbers',
    'unchangedSamples': unchanged,
    'changedSamples': changed,
    'changedContactSheets': sheets,
    'changedImagesActuallyViewed': False,
}
(QA / 'sample-reuse-comparison.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', 'utf8')
print(json.dumps({'unchanged': len(unchanged), 'changed': len(changed), 'sheets': sheets}))
