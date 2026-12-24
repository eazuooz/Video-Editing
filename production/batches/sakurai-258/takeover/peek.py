"""Look at the plates of a recorded take before encoding: start, middle and end of every caption.

peek.py CODE TAKE OUTPUT_FOLDER [scene ...]
TAKE is relative to the batch folder. Nothing is written into the take.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from check_scenes import check
from cue_clock import build
from early import font
from inventory import load
from lesson_video import bind, model, open_media

W, H, TEXT, PER_ROW, ROWS = 260, 146, 40, 2, 8


def main():
    code, take, out = sys.argv[1], (HERE / sys.argv[2]).resolve(), Path(sys.argv[3])
    path, script = check(code, subtitles=True)
    stem = 'sakurai-' + script['episode'].lower()
    blocks = load(path.parent / 'subtitle-pairs.json')['scenes']
    clock, _ = build(take / 'voice', stem, script, blocks, .72, path.parent, None, None)
    script, module, paths = model(code, take)
    bind(module, clock)
    spans = {s['id']: s for s in clock['scenes']}
    chosen = [c for c in clock['cues'] if len(sys.argv) < 5 or c['scene'] in sys.argv[4:]]
    sheets, per_page = [], PER_ROW * ROWS
    with open_media(paths) as grab:
        for n, cue in enumerate(chosen):
            if n % per_page == 0:
                left = min(per_page, len(chosen) - n)
                sheets.append(Image.new('RGB', (W * 3 * PER_ROW + 12, -(-left // PER_ROW) * (H + TEXT)), '#222'))
            sheet, k = sheets[-1], n % per_page
            draw = ImageDraw.Draw(sheet)
            x, y = k % PER_ROW * (W * 3 + 12), k // PER_ROW * (H + TEXT)
            scene = spans[cue['scene']]
            start, stop = scene['startFrame'], scene['actionEndFrameExclusive']
            a, b = cue['startFrame'], min(cue['endFrameExclusive'], stop)
            for j, frame in enumerate((a + 8, (a + b) // 2, b - 8)):
                image = module.render(cue['scene'], (frame - start) / (stop - start), grab)
                assert image.size == (1920, 1080) and image.mode == 'RGB'
                sheet.paste(image.resize((W, H), Image.Resampling.LANCZOS), (x + j * W, y))
            draw.text((x + 4, y + H + 4), f"{cue['scene']}  {a - start}-{b - start}  " + cue['ko'].replace('\n', ' '),
                      font=font(21), fill='white')
    out.mkdir(parents=True, exist_ok=True)
    for n, sheet in enumerate(sheets, 1):
        target = out / f'peek-{code}-{n:02}.jpg'
        sheet.save(target, quality=90)
        print(target)


if __name__ == '__main__':
    main()
