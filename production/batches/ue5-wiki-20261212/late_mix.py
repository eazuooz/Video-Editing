"""Later lessons (2.3, 5.4, 6.x, 7.x) with scenes added between the finished ones.

episodes/<key>.json         the longer script. "from" is the number a scene had before; an added scene has none.
episodes/before/<key>.json  the script the finished scenes were drawn for, unchanged
episodes/before/<key>-takes.json  the voice files of those scenes
early_<k>_<n>.py            the pictures of the added scenes only, in the form early.py draws

A finished scene is drawn by the code that drew it before, under its old number, so nothing in that code changes.
An added scene is drawn by early.py. Everything else (levelling, joining, checks, delivery) is second_pass.py.

  python late_mix.py cues 7.2                 subtitle lines of the added scenes
  python late_mix.py check 7.2                every table entry against its picture, subtitle count and old subtitles
  python late_mix.py preview 7.2 3 7 --out D  frames of added scenes
  python late_mix.py narration 7.2            lay the takes on the timeline
  python late_mix.py sweep 7.2                draw the added scenes; finds errors before the render
  then: second_pass.py rebuild 7.2
"""
import functools
import os
import sys
import time
import types
from pathlib import Path

from course_scope import *
import course_render as r
import early
import early_code

BEFORE = HERE / 'episodes' / 'before'
_capture = r.source


def extended(key):
    return (BEFORE / (key + '.json')).exists()


def base(key):
    return read(BEFORE / (key + '.json'))


def renumber(key, numbers):
    """Old scene numbers as they are now."""
    now_at = {s['from']: n for n, s in enumerate(lesson(key)['scenes'], 1) if 'from' in s}
    return [now_at[n] for n in numbers if n in now_at]


def current(key):
    import walk_cut as cut
    old, new = cut.as_drawn(key, base(key)), lesson(key)
    scenes = []
    for n, s in enumerate(new['scenes'], 1):
        scene = dict(old['scenes'][s['from'] - 1], **s) if 'from' in s else dict(s)
        if 'from' in s:          # the picture is the old one, whatever the script file says
            scene['asset'] = old['scenes'][s['from'] - 1]['asset']
        scenes.append(dict(scene, number=n))
    return dict(old, outcome=new['outcome'], scenes=scenes)


def voice_items(key):
    items = plan(key)
    assert all(wav_ok(path) for _, path in items), key
    return items


def lines(key):
    """Subtitle lines. 6.1 keeps the lines that were set by hand."""
    import course_sound as sound
    if key != '6.1':
        return sound.cues(key)
    approved, out = read(HERE / 'episodes' / '6.1-cues.json'), []
    for s in lesson(key)['scenes']:
        kept = approved.get(str(s.get('from')))
        same = kept and ' '.join(x[0] for x in kept) == ' '.join(s['ko'].split())
        out.append([tuple(x) for x in kept] if same else sound.aligned(key, s['ko'], s['en']))
    return out


def takes_of(key):
    return {name + '.mp4' for name in early.takes_in(key)}


def source(key, scene):
    if not extended(key) or 'from' in scene or 'number' not in scene:   # the old drawing code asks for a film by asset only
        return _capture(key, scene)
    entry = early.scene_of(key, scene['number'])
    if 'take' not in entry:
        return _capture(key, scene)
    path = CLIPS / (entry['take'] + '.mp4')
    proof = read(path.with_suffix('.json'))
    assert proof['requestedFPS'] == 60 and proof['encoded']['fullPtsVerified'] and proof['nativeSize'] == [1920, 1080]
    assert proof['sha256'] == sha(path) and proof['encoded']['decodedFrames'] == proof['sourceFrames']
    return path, proof['sourceFrames'], proof['sha256']


class Renumbered:
    """The old drawing code, called with the number the scene had."""

    def __init__(self, module, old):
        self.module, self.old = module, old

    def __getattr__(self, name):
        if name == 'fall_frames':
            raise AttributeError(name)
        f = getattr(self.module, name)
        if name in ('steps', 'times', 'frame_index', 'render'):
            return lambda key, n, *rest: f(key, self.old, *rest)
        return f


def reels(key, job, rows, scenes):
    import walk_cut as cut
    import walk_frames as frames
    drawn = cut.code_of(key)
    fresh = [sha(HERE / name) for name in ('early_' + key.replace('.', '_') + '.py', 'course_render.py', 'opening.py')]
    keep, r.source = r.source, source
    pieces = []
    try:
        for row, scene in zip(rows, scenes, strict=True):
            print(now(), key, f"{row['scene']} / {len(rows)}", scene['label'], '' if 'from' in scene else '(added)', flush=True)
            last = pieces[-1] if pieces else None
            link = [sha(last / 'carry.png')] if last else []
            if 'from' not in scene:
                early.begin(key, row, last)
                pieces.append(r.piece(key, row, scene, early, [early_code.code(key, row['scene'])] + fresh + link, job))
                continue
            old, module, extra = scene['from'], frames, []
            if (key, old) == ('2.3', 16):
                import walk_chair
                module, extra = walk_chair, [sha(HERE / 'walk_chair.py')]
            if (key, old) == ('6.4', 5):
                import walk_steady
                module, extra = walk_steady, [sha(HERE / 'walk_steady.py')]
            if (key, old) == ('7.2', 19):
                extra = [_capture(key, dict(asset=18))[2]]
            frames.begin(key, row, last)
            pieces.append(r.piece(key, row, scene, Renumbered(module, old), drawn + link + extra + [early_code.RENUMBERED], job))
    finally:
        r.source = keep
    return pieces


# --- before the voice exists, and checks ---------------------------------------------------------

def _early_pass(key):
    """early_pass.py's estimate, preview and draw test, for the added scenes of this lesson."""
    import early_pass as ep
    ep.current, ep.source, ep.lesson = current, source, lesson
    import course_sound as sound
    if key == '6.1':
        sound.cues = lines
    made = ep.sp.HOME / key / 'timeline.json'
    if not made.exists() or len(read(made)) != len(lesson(key)['scenes']) or (os.environ.get('UE5_ESTIMATE') and sys.argv[1] == 'preview'):
        ep.sp = types.SimpleNamespace(HOME=Path('not-recorded-yet'))          # the timeline there is of the shorter lesson
    return ep


def _sweep_one(key, n):
    return _early_pass(key)._sweep((key, n))


def added(key):
    return [n for n, s in enumerate(lesson(key)['scenes'], 1) if 'from' not in s]


def check(key):
    script, table, pairs, wrong = current(key), early.table(key), lines(key), []
    assert sorted(table.SCENES) == added(key), ('table and script differ', sorted(set(table.SCENES) ^ set(added(key))))
    assert table.ZONE[-1][0] == len(script['scenes'])

    def need(ok, *what):
        if not ok:
            wrong.append(what)

    for scene, cues in zip(script['scenes'], pairs, strict=True):
        n = scene['number']
        source(key, scene)
        if 'from' in scene:
            continue
        entry, last = early.scene_of(key, n), -1.
        for s in entry['steps']:
            need(0 <= s.cue < len(cues), n, s.title, 'line', s.cue, 'of', len(cues))
            need(s.cue + s.late / 100 > last, n, s.title, 'order')
            last = s.cue + s.late / 100
            if 'take' not in entry and 'board' not in entry:
                stem = s.pic or f"{key}-{scene['asset']:02d}"
                pic = early.pic_of(stem)
                for rect in (s.focus, s.view):
                    if rect:
                        a, b, c, d = rect
                        need(0 <= a < c <= pic.width and 0 <= b < d <= pic.height, n, s.title, rect, stem, pic.size)
        if 'track' in entry:
            need(len(entry['track']) == len(entry['steps']), n, 'track')
    # A finished scene keeps the subtitle lines it was drawn with: its pictures start on them.
    first = read(BEFORE / (key + '-lines.json'))
    for scene, cues in zip(script['scenes'], pairs):
        if 'from' in scene:
            need([list(x) for x in cues] == first[str(scene['from'])], scene['number'], 'subtitle lines differ from the finished scene', scene['from'])
    for what in wrong:
        print(key, *what)
    assert not wrong, f'{len(wrong)} wrong entries'
    print(key, len(script['scenes']), 'scenes checked,', len(added(key)), 'added')


if __name__ == '__main__':
    mode, key, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    assert extended(key), key
    if mode == 'cues':
        for n, (s, cues) in enumerate(zip(lesson(key)['scenes'], lines(key)), 1):
            if 'from' not in s and (not rest or str(n) in rest):
                print(f"{n} [{s['label']}]")
                for i, (ko, _) in enumerate(cues):
                    print('   ', i, ko)
        raise SystemExit
    if mode == 'check':
        check(key)
        raise SystemExit
    if mode == 'preview':
        out = Path(rest[rest.index('--out') + 1])
        rest = rest[:rest.index('--out')]
        _early_pass(key).preview(key, added(key) if rest == ['all'] else [int(x) for x in rest], out)
        raise SystemExit
    if mode == 'sweep':
        from concurrent.futures import ProcessPoolExecutor
        began = time.time()
        with ProcessPoolExecutor(5) as pool:
            bad = [e for _, e in pool.map(functools.partial(_sweep_one, key), added(key)) if e]
        print(*bad, sep='\n')
        print(key, len(added(key)), 'added scenes swept in', round(time.time() - began), 's,', len(bad), 'with errors')
        raise SystemExit(1 if bad else 0)
    assert mode == 'narration', mode
    import second_pass as sp
    rootcheck()
    rows = sp.narration(key, sp.HOME / key)
    print(key, len(rows), 'scenes', round(sum(x['frames'] for x in rows) / 60, 1), 's', sp.spread(sp.HOME / key))
