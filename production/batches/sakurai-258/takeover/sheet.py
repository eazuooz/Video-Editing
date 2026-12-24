"""Contact sheet of any recording: sheet.py FILE START STEP COUNT OUTPUT.jpg [columns] [width]

FILE is absolute or relative to the repository root. Frames are taken from the nearest earlier key
frame, so a long recording is not decoded from its beginning.
"""
import sys
from pathlib import Path
import av
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from early import font
from lesson_video import ROOT


def frames(path, times):
    with av.open(str(path)) as box:
        stream = box.streams.video[0]
        stream.thread_type = 'AUTO'
        base = float((stream.start_time or 0) * stream.time_base)
        step = 1 / float(stream.average_rate)
        source, last = None, -1e9
        for t in times:
            if source is None or t - last > 4 or t < last:
                box.seek(max(0, int((t + base) / stream.time_base)), stream=stream)
                source = box.decode(stream)
            for frame in source:
                now = float(frame.pts * stream.time_base) - base
                if now >= t - step / 2:
                    last = now
                    yield t, frame.to_image()
                    break
            else:
                return


def main():
    name, start, step, count, out = sys.argv[1:6]
    columns, width = (int(x) for x in (sys.argv[6:8] + ['6', '260'][len(sys.argv[6:8]):]))
    path = Path(name) if Path(name).is_absolute() else ROOT / name
    times = [float(start) + float(step) * k for k in range(int(count))]
    sheet = draw = None
    for k, (t, image) in enumerate(frames(path, times)):
        if sheet is None:
            height = round(width * image.height / image.width)
            rows = -(-len(times) // columns)
            sheet = Image.new('RGB', (columns * width, rows * (height + 20)), '#202020')
            draw = ImageDraw.Draw(sheet)
        x, y = k % columns * width, k // columns * (height + 20)
        sheet.paste(image.resize((width, height)), (x, y))
        draw.text((x + 4, y + height + 1), f'{t:.2f}', font=font(14), fill='white')
    sheet.save(out, quality=88)
    print(out, sheet.size)


if __name__ == '__main__':
    main()
