"""Render single frames of one lesson scene through the real renderer, for checking marks.

  python scene_preview.py 5.4 11            every guide step of scene 11 (after the mark has landed) and the end
  python scene_preview.py 5.4 11 2.5 7      the frames at 2.5 s and 7 s of that scene
  python scene_preview.py 5.4 all           every scene, one frame per step (a crash means a broken guide)
  python scene_preview.py 5.4 11 --out DIR  write somewhere else

Writes full-size PNGs with the spoken caption, and prints the steps with their
start times. Reads only. No encoding, no narration, no lock.
"""
import bisect
import sys
from pathlib import Path

from PIL import Image

from course_scope import BASE, WORK, dest, read
import course_render as r
import walk_cut as cut
import walk_frames as frames

r.TAKES['6.1'] = ['6.1-24']


def rows_of(key):
    for folder in (WORK / 'second-pass' / key, dest(key), WORK / 'first-pass' / key):
        if (folder / 'timeline.json').exists():
            return read(folder / 'timeline.json')
    raise SystemExit('no timeline for ' + key)


def preview(key, n, seconds, out):
    script = cut.current(key)
    rows = rows_of(key)
    scene, row = script['scenes'][n - 1], rows[n - 1]
    renderer = frames
    if (key, n) == ('2.3', 16):
        import walk_chair
        renderer = walk_chair
    count = row['frames']
    path, total, _ = r.source(key, scene)
    motion = r.Motion(path, total) if total else None
    still = None if motion else Image.open(path).convert('RGB')
    frames.begin(key, row, None)
    when = [c[0] for c in row['cues']]
    info = {**scene, '_duration': count / 60, '_cues': row['cues']}
    print(f"{key} scene {n} [{scene['label']}]  {count/60:.2f}s  source {path.name}  {'UE take' if total else 'still capture'}")
    print('  narration:', scene['ko'])
    steps = []
    if not total:
        beats = frames.layout(key, n, info)
        starts = frames.synced(key, n, beats, info)
        for t, beat in zip(starts, beats):
            print(f'  step at {t:6.2f}s  title={beat[1]!r}  note={beat[2]!r}  rect={beat[3] if len(beat) > 3 else None}')
            steps.append(t)
    for c in row['cues']:
        print(f'  cue  at {c[0]/60:6.2f}s  {c[1]}')
    if not seconds:
        seconds = sorted({min(count / 60 - .05, t + 1.0) for t in steps} | {count / 60 - .05}) if steps else [count / 60 * q for q in (.1, .35, .6, .9)]
    out.mkdir(parents=True, exist_ok=True)
    made = []
    try:
        for t in sorted(seconds):
            a = max(0, min(count - 1, round(t * 60)))
            u = a / max(1, count - 1)
            i = bisect.bisect_right(when, a) - 1
            if motion:
                f = int(renderer.frame_index(key, n, scene, u, total)) if hasattr(renderer, 'frame_index') else round(u * (total - 1))
                im = motion.get(f)
            else:
                f, im = 0, still
            data = {**scene, '_total': total, '_frame': f, '_cue': i, '_cues': row['cues'], '_duration': count / 60}
            image = renderer.render(key, n, data, u, im, None)
            target = out / f's{n:02d}_{a/60:06.2f}.png'
            r.captions(image, row['cues'][i][1]).save(target)
            made.append(target)
    finally:
        if motion:
            motion.video.close()
    for p in made:
        print('  wrote', p.as_posix())


if __name__ == '__main__':
    args = sys.argv[1:]
    out = None
    if '--out' in args:
        i = args.index('--out')
        out = Path(args[i + 1])
        del args[i:i + 2]
    key = args[0]
    home = out or BASE / 'review' / 'claude-review' / key / 'preview'
    if args[1] == 'all':
        for n in range(1, len(cut.current(key)['scenes']) + 1):
            preview(key, n, [], home / 'all')
        print('all scenes of', key, 'rendered without an error')
    else:
        preview(key, int(args[1]), [float(x) for x in args[2:]], home)
