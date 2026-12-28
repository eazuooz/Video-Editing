"""Channel layout thumbnail: yellow header, white ground, black/red headline, an illustration and the Yamyam cat.
The picture idea is the video's own demonstration: a plain square on the left monitor, a finished little game bursting out of the right one."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import hashlib, json, sys
R = Path(__file__).resolve().parents[3]; P = R / 'projects/ai-era-otaku'; FRAME = Path(sys.argv[1]); W, H = 1920, 1080
FONT = 'C:/Windows/Fonts/' + ('NanumSquareB.ttf')
YEL, INK, RED = (255, 222, 0), (16, 16, 18), (226, 24, 32)
im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
glow = Image.new('L', (W, H), 0); ImageDraw.Draw(glow).ellipse((880, 260, 1980, 1180), fill=150); im.paste(Image.new('RGB', (W, H), (255, 240, 170)), (0, 0), glow.filter(ImageFilter.GaussianBlur(110))); d = ImageDraw.Draw(im)
d.rectangle((0, 0, W, 112), fill=YEL); f = ImageFont.truetype(FONT, 58); d.text((64, 24), '얌얌코딩', font=f, fill=INK); d.text((330, 24), '|  AI 시대에 살아남는 사람', font=f, fill=INK)
def monitor(box, screen, border=16):
    x0, y0, x1, y1 = box; d.rounded_rectangle((x0 + 10, y0 + 14, x1 + 10, y1 + 14), 30, fill=(214, 206, 170)); d.rounded_rectangle(box, 30, fill=(36, 39, 48), outline=INK, width=8)
    s = screen.resize((x1 - x0 - 2 * border - 16, y1 - y0 - 2 * border - 16), Image.NEAREST); m = Image.new('L', s.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s.width - 1, s.height - 1), 16, fill=255); im.paste(s, (x0 + border + 8, y0 + border + 8), m)
    cx = (x0 + x1) // 2; d.polygon(((cx - 46, y1), (cx + 46, y1), (cx + 66, y1 + 46), (cx - 66, y1 + 46)), fill=(36, 39, 48)); d.rounded_rectangle((cx - 110, y1 + 40, cx + 110, y1 + 60), 10, fill=(36, 39, 48))
plain = Image.new('RGB', (320, 220), (24, 28, 38)); q = ImageDraw.Draw(plain)
for g in range(0, 320, 32): q.line((g, 0, g, 220), fill=(38, 44, 58)); q.line((0, g, 320, g), fill=(38, 44, 58))
q.rectangle((136, 86, 184, 134), fill=(255, 255, 255)); monitor((70, 730, 420, 976), plain)
game = Image.open(FRAME).convert('RGB').crop((1010, 230, 1650, 590)); monitor((690, 656, 1270, 976), game)
d.polygon(((464, 826), (560, 826), (560, 788), (650, 858), (560, 928), (560, 890), (464, 890)), fill=RED, outline=INK, width=6)
def line(y, text, size, fill, x=58, squeeze=1.0):
    f = ImageFont.truetype(FONT, size); w = round(f.getlength(text)) + 60; t = Image.new('RGBA', (w, round(size * 1.35)), (0, 0, 0, 0)); ImageDraw.Draw(t).text((24, 8), text, font=f, fill=fill + (255,), stroke_width=6, stroke_fill=fill + (255,)); t = t.resize((round(w * squeeze), t.height), Image.LANCZOS); im.paste(t, (x - 24, y), t)
line(150, 'AI 시대, 결국', 190, INK); line(382, '오타쿠가 산다', 236, RED, squeeze=.92)
cat = Image.open(R / 'shared/assets/branding/cat-reactions-v1/realize.png').convert('RGBA'); cat = cat.crop(cat.getbbox()); k = 640 / cat.width; cat = cat.resize((640, round(cat.height * k)), Image.LANCZOS)
im.paste(cat, (W - 640, H - cat.height + 46), cat)
out = P / 'publishing/thumbnail.jpg'; im.save(out, quality=93, subsampling=0); im.resize((336, 189), Image.LANCZOS).save(Path(sys.argv[2]) if len(sys.argv) > 2 else out.with_name('thumb-small.jpg'))
(P / 'publishing/thumbnail.recipe.json').write_text(json.dumps({'file': 'publishing/thumbnail.jpg', 'sha256': hashlib.sha256(out.read_bytes()).hexdigest(), 'size': [W, H], 'layout': 'channel standard: yellow header, white ground, black/red Korean headline, illustration, cat with 얌얌코딩', 'text': ['AI 시대, 결국', '오타쿠가 산다'], 'picture': 'own Unity demonstration drawn as a small monitor (square -> finished game) and the channel cat (shared/assets/branding/cat-reactions-v1/realize.png)', 'textBasis': 'scenes 01-4 and 07-3', 'font': Path(FONT).name}, ensure_ascii=False, indent=2) + '\n', encoding='utf8'); print(out.stat().st_size)
