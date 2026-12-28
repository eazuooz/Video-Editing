"""Contact sheet of still images. usage: stills.py out.jpg cols width img [img ...]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [Path(x) for x in sys.argv[4:]]; f = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 20); h = round(w * 9 / 16); rows = -(-len(fs) // cols); S = Image.new('RGB', (cols * w, rows * h))
for i, p in enumerate(fs): im = Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle((0, 0, 12 + f.getlength(p.stem), 28), fill=(0, 0, 0)); d.text((6, 0), p.stem, font=f, fill=(255, 255, 0)); S.paste(im, (i % cols * w, i // cols * h))
S.save(out, quality=90)
