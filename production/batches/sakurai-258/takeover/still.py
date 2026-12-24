"""Full plates before encoding: still.py CODE TAKE OUTPUT.jpg scene:frame ... (two per row; TAKE '-' is a draft without a voice)"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from check_scenes import check
from cue_clock import build
from inventory import load
from lesson_video import bind, model, open_media
from peek import draft


def main():
    code, take, out, asked = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    path, script = check(code, subtitles=True)
    blocks = load(path.parent / 'subtitle-pairs.json')['scenes']
    if take == '-':
        module, paths, clock = draft(code, path, blocks)
    else:
        take = (HERE / take).resolve()
        clock, _ = build(take / 'voice', 'sakurai-' + script['episode'].lower(), script, blocks, .72, path.parent, None, None)
        _, module, paths = model(code, take)
    bind(module, clock)
    length = {s['id']: s['actionEndFrameExclusive'] - s['startFrame'] for s in clock['scenes']}
    sheet = Image.new('RGB', (1920, -(-len(asked) // 2) * 540))
    with open_media(paths) as grab:
        for n, name in enumerate(asked):
            scene, frame = name.split(':')
            image = module.render(scene, int(frame) / length[scene], grab)
            sheet.paste(image.resize((960, 540), Image.Resampling.LANCZOS), (n % 2 * 960, n // 2 * 540))
    sheet.save(out, quality=90)


if __name__ == '__main__':
    main()
