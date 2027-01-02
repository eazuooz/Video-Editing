"""Make the new lessons of the sections the first uploads covered (REBUILD.md, step 3).

  python early_pass.py cues 1.1                 how the narration splits into subtitle lines
  python early_pass.py check 1.1                every table entry against its picture and subtitle count
  python early_pass.py retake 1.1               record the lines that have no take yet
  python early_pass.py narration 1.1            lay the takes on the timeline (needed before previews)
  python early_pass.py preview 1.1 3 7 --out D  frames of these scenes; "all" for every scene
  python early_pass.py sweep 1.1                draw every 5th changing frame of all scenes, camera moves included; finds errors before make
  python early_pass.py make 1.1                 render, join, check, deliver, phone copy

Run retake, narration and make through scripts/Invoke-ProductionJob.ps1. Everything after the
pictures is the same code the finished lessons used: levelling, joining, decode and transcript
checks, branding, delivery.
"""
import bisect
import os
import sys
import time
import traceback
from pathlib import Path

from course_scope import *
import course_render as r
import early
import early_code
import second_pass as sp

_wiki_source = r.source
_times = early.times


def times(key, n, scene, row):
    """The frames to draw. An overlay that is there from the start asks for frames before the first one."""
    return {i for i in _times(key, n, scene, row) if 0 <= i < row['frames']}


early.times = times


def source(key, scene):
    """A capture as before, or a UE take named in the lesson's table."""
    if key not in EARLY:
        return _wiki_source(key, scene)
    entry = early.scene_of(key, scene['number'])
    if 'take' not in entry:
        return _wiki_source(key, scene)
    path = CLIPS / (entry['take'] + '.mp4')
    proof = read(path.with_suffix('.json'))
    assert proof['requestedFPS'] == 60 and proof['encoded']['fullPtsVerified'] and proof['nativeSize'] == [1920, 1080]
    assert proof['sha256'] == sha(path) and proof['encoded']['decodedFrames'] == proof['sourceFrames']
    return path, proof['sourceFrames'], proof['sha256']


def takes_of(key):
    """Files of the UE takes this lesson plays."""
    return {name + '.mp4' for name in early.takes_in(key)}


def films(key, made):
    """Every film a lesson plays, also inside a board, is verified, unchanged and older than the lesson."""
    for name in sorted(takes_of(key)):
        path = CLIPS / name
        proof = read(path.with_suffix('.json'))
        assert proof['requestedFPS'] == 60 and proof['encoded']['fullPtsVerified'] and proof['sha256'] == sha(path), (key, name)
        assert path.stat().st_mtime < made, (key, name, 'filmed after the lesson was rendered')


def current(key):
    book, obj = read(HERE / 'batch.json'), lesson(key)
    assert obj['title'].startswith(key + ' ')
    scenes = [dict(s, number=i) for i, s in enumerate(obj['scenes'], 1)]
    return dict(obj, scenes=scenes, bookTitle=book['bookTitle'], chapter=book['chapters'][key[0]],
                videoTitle=book['bookTitle'] + ' | ' + obj['title'])


def check(key):
    """Every scene has a table entry, its steps start on lines that exist, its pictures and rectangles are real."""
    import course_sound as sound
    script, table = current(key), early.table(key)
    pairs = sound.cues(key)
    assert sorted(table.SCENES) == list(range(1, len(script['scenes']) + 1)), 'table and script differ'
    assert table.ZONE[-1][0] == len(script['scenes'])
    wrong = []

    def need(ok, *what):
        if not ok:
            wrong.append(what)
        return ok

    for scene, lines in zip(script['scenes'], pairs):
        n, entry = scene['number'], early.scene_of(key, scene['number'])
        source(key, scene)
        last = -1.
        for j, s in enumerate(entry['steps']):
            need(0 <= s.cue < len(lines), n, s.title, 'line', s.cue, 'of', len(lines))
            need(s.cue + s.late / 100 > last, n, s.title, 'order')
            last = s.cue + s.late / 100
            if 'take' in entry or 'board' in entry:
                continue
            stem = s.pic or f"{key}-{scene['asset']:02d}"
            pic = early.pic_of(stem)
            for name, rect in (('focus', s.focus), ('view', s.view)):
                if rect:
                    a, b, c, d = rect
                    need(0 <= a < c <= pic.width and 0 <= b < d <= pic.height, n, s.title, name, rect, stem, pic.size)
            if s.focus and s.view and not (wrong and wrong[-1][:2] == (n, s.title)):
                a, b, c, d = early.onto(s.focus, early.camera(pic, s.view, s.focus))
                need(a >= -4 and b >= -4 and c <= early.W + 4 and d <= early.EDGE + 4, n, s.title, 'mark outside the view', s.focus, s.view, '->', tuple(round(q) for q in (a, b, c, d)))
        if 'track' in entry:
            need(len(entry['track']) == len(entry['steps']), n, 'track')
    for what in wrong:
        print(key, *what)
    assert not wrong, f'{len(wrong)} wrong entries'
    print(key, len(script['scenes']), 'scenes checked')


def estimate(key):
    """Timeline rows guessed from the length of each line, to look at pictures before the voice exists."""
    import course_sound as sound
    import timeline61 as t
    rows, start = [], 0
    held = lesson(key)['scenes']
    for n, lines in enumerate(sound.cues(key), 1):
        at, cues = 0., []
        for ko, en in lines:
            cues.append([round(at * 60), ko, en])
            at += max(1., len(t._letters(sound.speech(key, ko))) / 6.9 + (.35 if ko.rstrip()[-1:] in '.?!' else .1))
        rows.append(dict(scene=n, start=start, frames=round(at * 60) + 16 + round(60 * float(held[n - 1].get('hold', 0))), cues=cues))
        start += rows[-1]['frames']
    return rows


def preview(key, wanted, out):
    made = sp.HOME / key / 'timeline.json'
    guess = not made.exists() or bool(os.environ.get('UE5_ESTIMATE'))          # UE5_ESTIMATE=1: lines were rewritten and not recorded yet
    script, rows = current(key), estimate(key) if guess else read(made)
    if guess:
        print(key, 'no narration yet: estimated times', round(sum(x['frames'] for x in rows) / 60, 1), 's', flush=True)
    out.mkdir(parents=True, exist_ok=True)
    for n in wanted:
        scene, row = script['scenes'][n - 1], rows[n - 1]
        count = row['frames']
        path, total, _ = source(key, scene)
        motion = r.Motion(path, total) if total else None
        still = None if motion else early.Image.open(path).convert('RGB')
        early.begin(key, row, None)
        when = [c[0] for c in row['cues']]
        starts = early.starts_of(key, n, row['cues'], count / 60)
        print(f"{key} scene {n} [{scene['label']}] {count / 60:.2f}s " + ' | '.join(
            f'{a:.2f} {s.title}' for a, s in zip(starts, early.scene_of(key, n)['steps'])), flush=True)
        ends = starts[1:] + [count / 60]
        for a, b in zip(starts, ends):
            at = max(0, min(count - 1, round(min(b - .06, a + max(1.2, (b - a) * .8)) * 60)))
            u = at / max(1, count - 1)
            i = bisect.bisect_right(when, at) - 1
            data = {**scene, '_total': total, '_frame': 0, '_cue': i, '_cues': row['cues'], '_duration': count / 60}
            im = motion.get(int(early.frame_index(key, n, data, u, total))) if motion else still
            image = early.render(key, n, data, u, im)
            r.captions(image, row['cues'][i][1]).save(out / f's{n:02d}_{at / 60:06.2f}.png')
        if motion:
            motion.video.close()


def _sweep(job):
    key, n = job
    made = sp.HOME / key / 'timeline.json'
    script, rows = current(key), read(made) if made.exists() else estimate(key)
    scene, row = script['scenes'][n - 1], rows[n - 1]
    count, when = row['frames'], [c[0] for c in row['cues']]
    path, total, _ = source(key, scene)
    motion = r.Motion(path, total) if total else None
    still = None if motion else early.Image.open(path).convert('RGB')
    early.begin(key, row, None)
    data = {**scene, '_total': total, '_frame': 0, '_cues': row['cues'], '_duration': count / 60}
    frames = range(0, count, 5) if motion else sorted(x for x in early.times(key, n, scene, row) if x < count)[::5]
    for at in frames:
        u = at / max(1, count - 1)
        data.update(_frame=at, _cue=bisect.bisect_right(when, at) - 1)
        try:
            early.render(key, n, data, u, motion.get(int(early.frame_index(key, n, data, u, total))) if motion else still)
        except Exception as error:
            return n, f'scene {n} at {at / 60:.2f} s: {type(error).__name__} {str(error)[:300]}'
    return n, None


def sweep(key):
    from concurrent.futures import ProcessPoolExecutor
    began, bad = time.time(), []
    with ProcessPoolExecutor(6) as pool:
        for n, error in pool.map(_sweep, [(key, n) for n in range(1, len(lesson(key)['scenes']) + 1)]):
            if error:
                bad.append(error)
                print(error, flush=True)
    print(key, 'swept in', round(time.time() - began), 's,', len(bad), 'scenes with errors')
    return not bad


def make(key):
    import course_check as qc
    r.source = source
    job = sp.HOME / key
    staged = job / 'body'
    if not (staged / 'review-ready.json').exists():
        check(key)
        rows = sp.narration(key, job)
        script = current(key)
        print(now(), key, 'narration levelled', sp.spread(job), flush=True)
        for stale in job.glob('assembling-*'):
            shutil.rmtree(stale)
        code = [sha(HERE / name) for name in ('early_' + key.replace('.', '_') + '.py', 'course_render.py', 'opening.py')]
        pieces = []
        for row, scene in zip(rows, script['scenes'], strict=True):
            print(now(), key, f"{row['scene']} / {len(rows)}", scene['label'], flush=True)
            previous = pieces[-1] if pieces else None
            early.begin(key, row, previous)
            link = [sha(previous / 'carry.png')] if previous else []
            pieces.append(r.piece(key, row, scene, early, [early_code.code(key, row['scene'])] + code + link, job))
        work = job / ('assembling-' + str(time.time_ns()))
        r.mux(key, rows, pieces, job, work)
        proof = read(work / 'verification.json')
        proof.update(title=script['title'], videoTitle=script['videoTitle'], followAlong=True, opening='5.3 / W1s_Om_5FU4',
                     shots=len(rows), carryLinks=len(rows) - 1,
                     framing='Editor captures with a moving camera and pointer, drawn boards and UE demo playback. Not a continuous raw recording.',
                     secondPass=dict(narration=sp.LEVELLING, retakenScenes=[], mixSha256=sha(job / 'mix.wav'),
                                     picture='new lesson for a section the first uploads covered (early_pass.py)'))
        save(work / 'verification.json', proof)
        save(work / 'script.json', script)
        qc.check(key, work)
        while room() < 7.8:
            print(now(), key, 'waiting for memory before the transcript check', round(room(), 1), flush=True)
            time.sleep(30)
        qc.finish(key, work)
        work.rename(staged)
    if dest(key).exists():
        dest(key).rename(job / ('body-before-' + str(time.time_ns())))
    staged.rename(dest(key))
    print(now(), key, sp.deliver(key), flush=True)
    print(now(), key, sp.phone(key), flush=True)


if __name__ == '__main__':
    mode, key, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    assert key in EARLY
    if mode == 'cues':
        import course_sound as sound
        for i, lines in enumerate(sound.cues(key), 1):
            print(i, ' / '.join(f'{j}:{x[0]}' for j, x in enumerate(lines)))
    elif mode == 'check':
        check(key)
    elif mode == 'sweep':
        raise SystemExit(0 if sweep(key) else 1)
    elif mode == 'preview':
        out = Path(rest[rest.index('--out') + 1]) if '--out' in rest else BASE / 'work' / 'early-preview' / key
        asked = rest[:rest.index('--out')] if '--out' in rest else rest
        preview(key, range(1, len(lesson(key)['scenes']) + 1) if asked == ['all'] else [int(x) for x in asked], out)
    else:
        rootcheck()
        sp._quiet_controls()
        try:
            with hold('second-' + key):
                if mode == 'retake':
                    sp.retake(key)
                elif mode == 'narration':
                    rows = sp.narration(key, sp.HOME / key)
                    print(key, len(rows), 'scenes', round(sum(x['frames'] for x in rows) / 60, 1), 's')
                elif mode == 'make':
                    make(key)
                else:
                    raise SystemExit(2)
        except Exception:
            traceback.print_exc(file=sys.stdout)
            sys.stdout.flush()
            raise SystemExit(1)
