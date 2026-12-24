"""Contact sheet of one source: strip.py CODE MEDIA START STEP COUNT OUTPUT.jpg [columns] [width]"""
import json
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from early import font
from lesson_video import ROOT, open_media
from PIL import ImageDraw


def main():
    code, key, start, step, count, out = sys.argv[1:7]
    columns, width = (int(x) for x in (sys.argv[7:9] + ['6', '260'][len(sys.argv[7:9]):]))
    state = json.loads((HERE / 'state.json').read_text(encoding='utf-8'))
    source = json.loads((HERE / state['draftRoot'][code[0]] / code / 'source-review.json').read_text(encoding='utf-8'))
    item = source['media'][key]
    height = round(width * item['size'][1] / item['size'][0])
    count = int(count)
    sheet = Image.new('RGB', (columns * width, -(-count // columns) * (height + 24)), '#222')
    draw = ImageDraw.Draw(sheet)
    with open_media({key: ROOT / item['file']}) as grab:
        for n in range(count):
            t = float(start) + n * float(step)
            if t >= item['seconds']:
                break
            x, y = n % columns * width, n // columns * (height + 24)
            sheet.paste(grab(key, t).resize((width, height), Image.Resampling.BILINEAR), (x, y))
            draw.text((x + 4, y + height + 1), f'{t:.2f}s  {round(t * 60)}', font=font(16), fill='white')
    sheet.save(out, quality=88)
    print(out, item['size'], item['seconds'], item.get('fps'))


if __name__ == '__main__':
    main()
