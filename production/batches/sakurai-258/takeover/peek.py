"""Look at the plates before encoding: start, middle and end of every caption.

peek.py CODE TAKE OUTPUT_FOLDER [scene ...]
TAKE is relative to the batch folder. Nothing is written into the take.
TAKE '-' previews a draft that has no voice yet: every scene gets its planned length and the captions
share it by their number of characters, so the timing is only rough. It is meant for layout faults.
"""
import importlib.util
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from check_scenes import check
from cue_clock import build
from early import font
from inventory import load
from lesson_video import ROOT, bind, model, open_media

W, H, TEXT, PER_ROW, ROWS = 260, 146, 40, 2, 8


def draft(code, path, blocks):
    media = load(path.parent / 'source-review.json')['media']
    spec = importlib.util.spec_from_file_location('plates_' + code, path.parent / 'plates.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    least = getattr(module, 'MIN_ACTION', {})
    scenes, cues, at = [], [], 120
    for block in blocks:
        sid = block['id']
        length = max(round(60 * module.REFERENCE_SECONDS[sid]), least.get(sid, 0))
        size = [len(c['ko'].replace(' ', '')) for c in block['cues']]
        head = at
        for cue, n in zip(block['cues'], size):
            stop = head + length * n / sum(size)
            cues.append(dict(scene=sid, startFrame=round(head) + 2, endFrameExclusive=round(stop) - 14, ko=cue['ko']))
            head = stop
        scenes.append(dict(id=sid, startFrame=at, actionEndFrameExclusive=at + length))
        at += length + 43
    return module, {k: ROOT / v['file'] for k, v in media.items()}, dict(scenes=scenes, cues=cues)


def main():
    code, out = sys.argv[1], Path(sys.argv[3])
    path, script = check(code, subtitles=True)
    blocks = load(path.parent / 'subtitle-pairs.json')['scenes']
    if sys.argv[2] == '-':
        module, paths, clock = draft(code, path, blocks)
    else:
        take = (HERE / sys.argv[2]).resolve()
        clock, _ = build(take / 'voice', 'sakurai-' + script['episode'].lower(), script, blocks, .72, path.parent, None, None)
        _, module, paths = model(code, take)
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
