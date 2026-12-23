"""Thumbnail: one CRITTERZ frame from OpenAI's announcement video (user-chosen look) with text only."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import subprocess, hashlib, json, sys
P = Path(__file__).resolve().parents[1]; SRC = P / 'production/local/official/critterz-gameplay.mp4'; WORK = P / 'production/local/review/thumb'
AT, CROP = 32.85, (0, 236, 1244, 236 + 700)  # source seconds; 16:9 crop of the 1732x1080 frame
FONT = 'C:/Windows/Fonts/' + (sys.argv[1] if len(sys.argv) > 1 else 'NanumSquareB.ttf')
frame = WORK / 'thumb-frame.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(AT), '-i', str(SRC), '-frames:v', '1', str(frame)], check=True)
im = Image.open(frame).convert('RGB').crop(CROP).resize((1920, 1080), Image.LANCZOS)
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.15).filter(ImageFilter.UnsharpMask(3, 70, 2))
def put(img, xy, text, size, fill, stroke):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, size); x, y = xy
    d.text((x + 8, y + 10), text, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=fill, stroke_width=3, stroke_fill=fill)
WHITE, YELLOW = (255, 255, 255), (255, 222, 40)
put(im, (76, 70), '괴물 GPT-Ada', 118, WHITE, 16)
put(im, (66, 262), 'AI가', 226, WHITE, 24)
put(im, (66, 512), '2주 만에', 250, YELLOW, 26)
put(im, (66, 792), '만든 게임?', 226, WHITE, 24)
out = P / 'publishing/thumbnail.jpg'; im.save(out, quality=93, subsampling=0)
small = im.resize((336, 189), Image.LANCZOS); sheet = Image.new('RGB', (1920, 1290), (24, 24, 24)); sheet.paste(im, (0, 0)); sheet.paste(small, (20, 1090)); sheet.paste(im.resize((168, 94), Image.LANCZOS), (380, 1090)); sheet.save(WORK / 'thumb-check.jpg', quality=88)
(P / 'publishing/thumbnail.recipe.json').write_text(json.dumps({'file': 'publishing/thumbnail.jpg', 'sha256': hashlib.sha256(out.read_bytes()).hexdigest(), 'bytes': out.stat().st_size, 'size': [1920, 1080], 'userDirection': '2026-12-23: use the creature screenshot as the thumbnail and add text only (overrides the illustrated channel layout for this video)',
    'source': {'file': 'critterz-gameplay (OpenAI announcement video, see sources/official-media.json)', 'seconds': AT, 'crop': CROP, 'adjustments': 'resize to 1920x1080, contrast 1.12, color 1.15, unsharp mask; no content edits'}, 'text': ['괴물 GPT-Ada', 'AI가 2주 만에 만든 게임?'], 'font': Path(FONT).name,
    'textBasis': 'the pictured game is one of the two prototypes OpenAI says took about two weeks; the question is answered in scene 03'}, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
print(out.stat().st_size)
