"""Contact sheet of one region of a source: crops.py CODE MEDIA x0,y0,x1,y1 START STEP COUNT OUT.jpg [columns] [width]"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from early import font
from lesson_video import ROOT, open_media


def main():
    code, key, box, start, step, count, out = sys.argv[1:8]
    columns, width = (int(x) for x in (sys.argv[8:10] + ['8', '230'][len(sys.argv[8:10]):]))
    box = tuple(int(v) for v in box.split(','))
    state = json.loads((HERE / 'state.json').read_text(encoding='utf-8'))
    source = json.loads((HERE / state['draftRoot'][code[0]] / code / 'source-review.json').read_text(encoding='utf-8'))
    item = source['media'][key]
    height, count = round(width * (box[3]-box[1]) / (box[2]-box[0])), int(count)
    sheet = Image.new('RGB', (columns * width, -(-count // columns) * (height + 22)), '#222')
    draw = ImageDraw.Draw(sheet)
    with open_media({key: ROOT / item['file']}) as grab:
        for n in range(count):
            t = float(start) + n * float(step)
            if t >= item['seconds']:
                break
            x, y = n % columns * width, n // columns * (height + 22)
            sheet.paste(grab(key, t).crop(box).resize((width, height), Image.Resampling.LANCZOS), (x, y))
            draw.text((x + 4, y + height), f'{t:.2f}', font=font(17), fill='white')
    sheet.save(out, quality=90)
    print(out)


if __name__ == '__main__':
    main()
