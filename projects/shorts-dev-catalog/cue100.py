"""100. Build a seekable 60 Hz timeline from existing voice and blind ASR evidence."""
import json
import math
from pathlib import Path

import pilot100 as native
import score100
import timing100 as cadence
from narrate import locked, proofpath, verify
from series import P, Q, W, read, sha, store


FPS = 60
SAMPLES = 24000 // FPS
GAMES = tuple(f'G{i}' for i in range(1, 9))
# A stationary simulation can still reveal probes, change the camera or trace
# an arrow. Only these lines also hold the Unity guide and both cameras still.
HOLDS = {
    4: 'four contact points', 5: 'wheel centre', 8: 'four probe lengths',
    10: 'level suspension', 12: 'curb height', 13: 'compression', 14: 'force',
    34: 'slip distance', 48: 'final bank angles',
}
# Match replay speed across paired runs instead of stretching them to different
# phrases. For each, 61 samples include both endpoints of one second of video.
PAIRS = {2, 3, 19, 22, 32, 33}
# The first damper reversal and the centre ray crossing the curb are visible
# events in score100. Bind them to whole words, never a share of a character.
EVENTS = {21: ((5, '아래로'), (15, '위로')), 27: ((20, '넘어'),)}


def timeline_clips(name, take, limits, need=204):
    """Use the selected unbroken insert and the measured millisecond clock."""
    ref = limits['shots'][name]
    cut, = take['cuts']
    pts = ref['pts']
    first, end = ref['firstFrame'], ref['endExclusive']
    if (limits['scale'] != cadence.SCALE or take['sha256'] != limits['source']
            or take.get('frames', need) != need or not 0 <= first < end < cadence.TOTAL
            or cut['window'] != name or cut['viewport'] != ref['viewport']
            or cut['pts'] != pts or len(pts) != 102 or end-first != 102
            or pts != list(cadence.observed()[first:end])
            or round(1000*take['start']) != pts[0]
            or round(1000*take['end']) != cadence.stamp(end)):
        raise ValueError(f'{name}: source, cut, viewport or time range changed')
    out = cadence.expand(pts)
    cadence.validate(pts, out)
    if len(out) != need or need != 204:
        raise ValueError(f'{name}: expected exactly 204 output frames')
    return out


def word_edges(raw, samples, lead=0):
    words = []
    previous = 0
    for index, word in enumerate(raw['words']):
        text = word['text'].strip()
        if not any(c.isalnum() for c in text):
            continue
        a, b = word['timestamp']
        if a is None or b is None or not previous <= a < b <= samples/24000 + .0001:
            raise ValueError((raw['scene'], 'check word timing', index, text, a, b))
        previous = b
        words.append((index, text, lead+round(FPS*a), lead+round(FPS*b)))
    if not words:
        raise ValueError((raw['scene'], 'no timed words'))
    return dict(start=words[0][2], end=words[-1][2], release=words[-1][3]), words


def motion(i, edges, words):
    """Return [output frame, model tick] knots. Never skip a simulation tick."""
    if i in HOLDS:
        return [[0, 30]]  # The same representative pose as the native probe.
    start, end = edges['start'], edges['end']
    if i in PAIRS:
        start = max(start, end-60)
        return [[start, 0], [start+60, 60]]
    points = [[start, 0]]
    for tick, prefix in EVENTS.get(i, ()):
        hits = [frame for _, text, frame, _ in words if text.startswith(prefix)]
        if len(hits) != 1:
            raise ValueError((i, 'check ASR event word', prefix, words))
        prior, clock = points[-1]
        if hits[0]-prior < tick-clock:
            raise ValueError((i, 'event words too close', prefix))
        points.append([hits[0], tick])
    last, clock = points[-1]
    points.append([max(end, last+60-clock), 60])
    return points


def tick_for(i, local, count, edges):
    points = edges['motion']
    if not 0 <= local < count or not 0 <= points[0][0] <= points[-1][0] < count:
        raise ValueError((i, 'motion outside the cue', local, count, points))
    if local <= points[0][0]:
        return points[0][1]
    for (a, u), (b, v) in zip(points, points[1:]):
        if local <= b:
            return u + (v-u)*(local-a)//(b-a)
    return points[-1][1]


def pose(i, local, count, edges):
    return score100.pose(i, tick_for(i, local, count, edges))


def pause(current, following, count, scene_end):
    if following is None:
        return 12
    # Subtract silence already present in the recordings, including the
    # fractional final frame of the first PCM. Same targets as cue099.
    natural = round(count*1000/FPS-current['lastActiveMs']+following['firstActiveMs'])
    minimum, target = (3, 218) if scene_end else (1, 133)
    return max(minimum, math.ceil((target-natural)*FPS/1000))


def build(plan, voice, audit, transcripts, limits):
    """Assemble in memory. No files, model calls, rendering or approvals."""
    lines, items, checks = plan['lines'], voice['items'], audit['items']
    if (len(lines) != 70 or len(transcripts) != len(lines)
            or tuple(l['shot'] for l in lines if l['shot'].startswith('G')) != GAMES
            or set(plan['gameShots']) != set(GAMES)
            or set(score100.VIEWS.values()) != set(range(1, 41))):
        raise ValueError('Expected 70 lines, eight inserts and 40 Unity views')
    cues, rows, seen = [], [], set()
    total = demo = 0
    for i, (line, item, check, raw) in enumerate(
            zip(lines, items, checks, transcripts, strict=True), 1):
        shot, samples = line['shot'], item['samples']
        game = shot in GAMES
        if (line['id'] != i or item['id'] != i or check['id'] != i
                or item['shot'] != shot or check['expected'] != line['ko']
                or raw['scene'] != f'c{i:03}' or raw['audio_sha256'] != item['sha256']
                or check['sha256'] != item['sha256'] or type(samples) is not int or samples <= 0
                or round(check['seconds']*24000) != samples
                or not 0 <= check['firstActiveMs'] < check['lastActiveMs'] <= samples/24
                or (game and i in score100.VIEWS)
                or (not game and shot != f'D{score100.VIEWS.get(i)}')):
            raise ValueError((i, 'stale or inconsistent voice, audit or shot'))
        duration = (samples+SAMPLES-1)//SAMPLES
        cue = dict(id=i, shot=shot, start=total, file=item['file'],
                   sha256=item['sha256'], samples=samples)
        if game:
            take = plan['gameShots'][shot]
            pts = timeline_clips(shot, take, limits)
            if take['clip'] != plan['clip'] or seen.intersection(pts):
                raise ValueError((shot, 'wrong clip or overlapping game windows'))
            seen.update(pts)
            count = len(pts)
            room = count-duration
            # Keep the opening prompt immediate. Later inserts share their slack
            # on both sides unless a reviewed lead is supplied in the shot.
            lead = take.get('lead', min(room-5, 5 if i == 1 else room//2))
            if type(lead) is not int or not 0 <= lead <= room-5:
                raise ValueError((shot, 'voice and tail do not fit 204 frames', samples, lead))
            edges, _ = word_edges(raw, samples, lead)
            cue.update(sourcePts=pts, scale='1/1000')
        else:
            lead = 0
            edges, words = word_edges(raw, samples)
            edges['motion'] = motion(i, edges, words)
            following = checks[i] if i < len(checks) else None
            pad = pause(check, following, duration, i == score100.CUES[score100.VIEWS[i]-1][-1])
            count = max(duration+pad, edges['motion'][-1][0]+8)
            clock = [tick_for(i, frame, count, edges) for frame in range(count)]
            expected = [30] if i in HOLDS else list(range(61))
            if list(dict.fromkeys(clock)) != expected or clock != sorted(clock):
                raise ValueError((i, 'missing pose or reversed clock'))
            index = {}
            for tick in expected:
                index[tick] = len(rows)
                rows.append(score100.pose(i, tick))
            if i in HOLDS:
                cue['hold'] = HOLDS[i]
            cue.update(clockFrames=clock, views=[[shot, frame, index[t]] for frame, t in enumerate(clock)])
            demo += count
        if not lead <= edges['start'] <= edges['end'] <= edges['release'] <= count:
            raise ValueError((i, 'speech outside the cue'))
        cue.update(lead=lead, edges=edges, count=count, silence=SAMPLES*count-samples)
        cues.append(cue)
        total += count
    if total > 10800 or total-demo != 1632 or len(seen) != 816:
        raise ValueError(('Check the running time or source coverage', total, demo, len(seen)))
    return dict(frames=total, engineFrames=demo, nativeImages=len(rows), gameFrames=total-demo,
                uniqueGameFrames=len(seen), cues=cues, shortages=[]), rows


def packets(n=100):
    if n != 100:
        raise ValueError(n)
    plan, h = locked(n)
    voice = verify(n, h)
    pin = sha(proofpath(n, h))
    base = Q/'100'
    audit_dir = base/('blind-'+pin[:20])
    path = audit_dir/'audit.json'
    audit = read(path)
    if audit['voice'] != pin or audit['plan'] != h:
        raise ValueError('Blind audit belongs to a different plan or recording')
    transcripts = []
    for item in voice['items']:
        name = f"asr/c{item['id']:03}.json"
        if sha(audit_dir/name) != audit['files'][name]:
            raise ValueError(f'Blind evidence changed: {name}')
        transcripts.append(read(audit_dir/name))
    log_hash = read(P/'trials/100-shot-study.json')['fullFrameLog']
    log, = (f for f in base.glob('contact-*/frames.json') if sha(f) == log_hash)
    timing, rows = build(plan, voice, audit, transcripts, read(log))
    timing.update(plan=h, voice=pin, audit=sha(path), fullFrameLog=log_hash)
    return timing, rows


def make():
    """Save only a verified timeline and its content-addressed Unity input."""
    timing, rows = packets()
    data = ''.join(json.dumps(r, separators=(',', ':'), allow_nan=False)+'\n' for r in rows).encode()
    key = native.digest(data)
    target = W/('score-'+key[:20]+'.jsonl')
    if not target.exists():
        with target.open('xb') as stream:
            stream.write(data)
    if sha(target) != key:
        raise ValueError('Existing score differs from its content key')
    timing.update(score=target.name, scoreSha=key, implementation=sha(Path(__file__)),
                  nativeSource=native.digest(native.stage_source()), pilotRunner=sha(P/'pilot100.py'),
                  shader=sha(native.editor/'DevSpatial.shader'), motion=sha(P/'score100.py'),
                  model=sha(P/'axle100.py'), detail=sha(P/'springs100.py'),
                  guide=sha(P/'guide100.py'), clock=sha(P/'timing100.py'))
    probe = native.digest(json.dumps(timing, sort_keys=True).encode())
    dest = Q/'100'/('timing-'+timing['voice'][:20]+'-'+probe[:12]+'.json')
    if not dest.exists():
        store(dest, timing)
    if read(dest) != timing:
        raise ValueError('Existing timing evidence differs from this run')
    return dest, timing


if __name__ == '__main__':
    path, result = make()
    print(path, sha(path), {k: v for k, v in result.items() if type(v) is int})
