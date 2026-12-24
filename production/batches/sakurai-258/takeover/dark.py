"""Black pictures inside the recordings an episode plays: dark.py CODE [TAKE]

Reads audio_windows() of the plates, which also describes the live picture, and samples each window
ten times a second. Prints the source seconds whose picture is almost black.
"""
import sys
from pathlib import Path
from PIL import ImageStat

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from check_scenes import check
from cue_clock import build
from inventory import load
from lesson_video import bind, model, open_media
from peek import draft


def main():
    code, take = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '-'
    path, script = check(code, subtitles=True)
    blocks = load(path.parent / 'subtitle-pairs.json')['scenes']
    if take == '-':
        module, paths, clock = draft(code, path, blocks)
    else:
        take = (HERE / take).resolve()
        clock, _ = build(take / 'voice', 'sakurai-' + script['episode'].lower(), script, blocks, .72, path.parent, None, None)
        _, module, paths = model(code, take)
    bind(module, clock)
    tables = getattr(module, 'audio_windows', lambda scene: [])
    with open_media(paths) as grab:
        for scene in clock['scenes']:
            sid = scene['id']
            rows = module.spans(sid) if hasattr(module, 'spans') else None
            if rows is not None:
                rows = [(r[0], r[3], min(r[3] + (r[2] - r[1]) / 60, *r[4:5], float('inf'))) for r in rows]
            else:
                rows = [(w[0], w[3], w[4]) for w in (tables(sid) or [])]
            for media, start, stop in rows:
                if str(paths[media]).lower().endswith(('.wav', '.ogg', '.mp3', '.flac')):
                    continue
                dark = []
                for k in range(int((stop - start) * 10)):
                    t = start + k / 10
                    if ImageStat.Stat(grab(media, t).resize((96, 54)).convert('L')).mean[0] < 14:
                        dark.append(round(t, 1))
                print(sid, media, round(start, 2), round(stop, 2), 'dark', dark or '-', flush=True)


if __name__ == '__main__':
    main()
