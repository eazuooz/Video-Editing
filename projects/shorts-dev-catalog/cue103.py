"""Episode 103. Cue 55 voice takes against a 60 Hz sky model and 30 Hz flight."""
from hashlib import sha256
import json
from pathlib import Path

from cue100 import FPS, SAMPLES, pause, tick_for, word_edges
import flight103
import lock103 as lock
from narrate import locked, proofpath, verify
import score103
from series import P, Q, W, read, sha, store

ROOT = Q/'103'
GAMES = ('G1', 'G2', 'G3')
INSERTS = {'G1': (1,), 'G2': (2,), 'G3': (54, 55)}
TOTALS = {'G1': 210, 'G2': 180, 'G3': 240}
# These lines have constant native geometry, sky colour and reader marks for
# their entire interval. D5's ground contact moves from line 34, not 35.
HOLDS = {3, 12, 13, 14, 20, 21, 22, 23, 24, 25, 26, 31, 33, 38, 39, 40, 43, 50, 53}


def digest(data):
    return sha256(data).hexdigest()


def timeline_clips(name, take, limits):
    """An unbroken source window. Units are native 90 kHz ticks."""
    shot = limits['shots'][name]
    cut, = take['cuts']
    stamps = shot['pts']
    order = flight103.indices(name, shot)
    flight103.screen_points(shot)
    if (limits['scale'] != 90000 or limits['step'] != 3000 or limits['rate'] != 30
            or take['sha256'] != limits['source'] or take['sourceAudio'] is not False
            or not take['localScopeChecked'] or not take['confirmed']
            or cut['window'] != name or any(cut[k] != shot[k] for k in ('pts','viewport','probes'))
            or not all(type(p) is int for p in stamps)
            or take['frames'] != len(order) or len(order) != TOTALS[name]
            or shot['firstFrame']*3000 != stamps[0] or shot['endExclusive']*3000 != stamps[-1]+3000
            or take['start'] != shot['start'] or take['start'] != stamps[0]/90000
            or take['end'] != shot['end'] or take['end'] != (stamps[-1]+3000)/90000):
        raise ValueError((name, 'changed flight, clock, viewport or panel markers'))
    return [stamps[j] for j in order]


def game_timing(name, take, durations, checks):
    """Return (lead, count) by cue. Split the last flight only between source frames."""
    size = TOTALS[name]
    ids = INSERTS[name]
    first = ids[0]
    if name != 'G3':
        room = size - durations[first]
        lead = take.get('lead', min(5 if first == 1 else room//2, room-5))
        if type(lead) is not int or not 0 <= lead <= room-5:
            raise ValueError((name, 'take and tail do not fit', durations[first], size))
        return {first: (lead, size)}

    a, b = durations[54], durations[55]
    gap = pause(checks[53], checks[54], a, False)
    # The last 12 original frames are unmarked. Prefer to leave all of them
    # clear after the last take. Never force the game or the voice to stretch.
    slack = size - a - gap - b
    lead = take.get('lead', min(10, max(0, (slack-24)//2)))
    if type(lead) is not int or lead < 0:
        raise ValueError('Invalid G3 lead')
    split = (lead+a+gap+1)//2*2
    if split+b+5 > size:
        raise ValueError(('G3 takes 54 and 55 do not fit', a, b, gap, lead,
                          'need extra 60 Hz frames', split+b+5-size))
    return {54: (lead, split), 55: (0, size-split)}


def ticks(i):
    return (30,) if i in HOLDS else range(61)


def pose(i, local, count, edges):
    return score103.pose(i, tick_for(i, local, count, edges))


def build(plan, voice, audit, transcripts, limits):
    """Pure assembly. Keep all PCM samples and every pair of source frames."""
    lines, items, checks = plan['lines'], voice['items'], audit['items']
    if (len(lines) != 55 or len(transcripts) != 55 or set(plan['gameShots']) != set(GAMES)
            or set(limits['shots']) != set(GAMES) or plan['n'] != 103
            or plan['status'] != 'locked' or set(score103.VIEWS) != set(range(3, 54))):
        raise ValueError('Expected 55 locked lines with 51 sky cues and three flight windows')
    expected = {i:s for s, ids in INSERTS.items() for i in ids}
    expected.update({i:f'D{v}' for i,v in score103.VIEWS.items()})
    durations = {}
    for i, (line, item, check, raw) in enumerate(zip(lines, items, checks, transcripts, strict=True), 1):
        samples = item['samples']
        if (line['id'] != i or item['id'] != i or check['id'] != i
                or line['shot'] != expected[i] or item['shot'] != line['shot']
                or check['expected'] != line['ko'] or raw['scene'] != f'c{i:03}'
                or raw['audio_sha256'] != item['sha256'] or check['sha256'] != item['sha256']
                or type(samples) is not int or samples <= 0 or round(check['seconds']*24000) != samples
                or not 0 <= check['firstActiveMs'] < check['lastActiveMs'] <= samples/24):
            raise ValueError((i, 'check take, blind timing or locked dialogue'))
        durations[i] = (samples+SAMPLES-1)//SAMPLES

    times, clips, seen = {}, {}, set()
    for name in GAMES:
        take = plan['gameShots'][name]
        pts = timeline_clips(name, take, limits)
        if take['clip'] != plan['clip'] or seen.intersection(pts):
            raise ValueError((name, 'changed or overlapping clip'))
        seen.update(pts)
        clips[name] = pts
        times.update(game_timing(name, take, durations, checks))
    offsets = dict.fromkeys(GAMES, 0)
    cues, rows = [], []
    total = demo = 0
    for i, (line, item, raw) in enumerate(zip(lines, items, transcripts, strict=True), 1):
        shot = line['shot']
        c = dict(id=i, shot=shot, start=total, file=item['file'],
                 samples=item['samples'], sha256=item['sha256'])
        lead = times[i][0] if i in times else 0
        edges, _ = word_edges(raw, item['samples'], lead)
        if shot in GAMES:
            count = times[i][1]
            off = offsets[shot]
            c.update(sourcePts=clips[shot][off:off+count], sourceOffset=off, scale='1/90000')
            offsets[shot] += count
        else:
            if i in HOLDS:
                edges['motion'] = [[0, 30]]
                c['hold'] = 'fixed sky and section'
            else:
                start = edges['start']
                edges['motion'] = [[start, 0], [max(start+60, edges['end']), 60]]
            last = score103.CUES[score103.VIEWS[i]-1][1] == i
            pad = pause(checks[i-1], checks[i], durations[i], last)
            count = max(durations[i]+pad, edges['motion'][-1][0]+8)
            clock = [tick_for(i, j, count, edges) for j in range(count)]
            if list(dict.fromkeys(clock)) != list(ticks(i)) or clock != sorted(clock):
                raise ValueError((i, 'skipped or reversed sky pose'))
            index = {}
            for tick in ticks(i):
                index[tick] = len(rows)
                rows.append(score103.pose(i, tick))
            c.update(clockFrames=clock, views=[[shot, j, index[t]] for j,t in enumerate(clock)])
            demo += count
        if not lead <= edges['start'] <= edges['end'] <= edges['release'] <= count:
            raise ValueError((i, 'timed words outside the cue'))
        c.update(lead=lead, edges=edges, count=count, silence=count*SAMPLES-item['samples'])
        cues.append(c)
        total += count
    if total > 10800 or total-demo != 630 or len(seen) != 315 or offsets != TOTALS:
        raise ValueError(('Flight coverage or running time', total, demo, len(seen)))
    return dict(frames=total, engineFrames=demo, nativeImages=len(rows), gameFrames=630,
                uniqueGameFrames=len(seen), cues=cues, shortages=[],
                finalClearFrames=cues[-1]['count']-cues[-1]['edges']['release']), rows


def packets(n=103):
    if n != 103 or not __debug__:
        raise ValueError('Run 103 with source checks enabled')
    plan, h = locked(n)
    voice = verify(n, h)
    pin = sha(proofpath(n, h))
    base = ROOT/('blind-'+pin[:20])
    path = base/'audit.json'
    audit = read(path)
    if audit['voice'] != pin or audit['plan'] != h:
        raise ValueError('Blind ASR evidence belongs to another recording')
    if any(sha(base/name) != value for name,value in audit['files'].items()):
        raise ValueError('Blind evidence changed')
    transcripts = []
    for item in voice['items']:
        name = f"asr/c{item['id']:03}.json"
        if sha(base/name) != audit['files'][name]:
            raise ValueError('Changed word evidence for '+name)
        transcripts.append(read(base/name))
    assert sha(lock.STUDY) == lock.STUDY_SHA == plan['contactStudy']
    study = read(lock.STUDY)
    assert lock.source_cuts(read(lock.DRAFT), study) == plan['gameShots']
    result, rows = build(plan, voice, audit, transcripts, read(lock.LOG))
    result.update(plan=h, voice=pin, audit=sha(path), fullFrameLog=study['fullFrameLog'])
    return result, rows


def make():
    """No synthesis or engine. Persist the compact, deterministic pose index."""
    job, rows = packets()
    data = ''.join(json.dumps(r, separators=(',', ':'), allow_nan=False)+'\n' for r in rows).encode()
    h = digest(data)
    target = W/('score-'+h[:20]+'.jsonl')
    if not target.exists():
        with target.open('xb') as f:
            f.write(data)
    if sha(target) != h:
        raise ValueError('Existing score differs from its key')
    job.update(score=target.name, scoreSha=h, implementation=sha(Path(__file__)),
               guide=sha(P/'guide103.py'), flight=sha(P/'flight103.py'), clock=sha(P/'cue100.py'),
               pilotRunner=sha(P/'pilot103.py'), motion=sha(P/'score103.py'), study=sha(lock.STUDY))
    key = digest(json.dumps(job, sort_keys=True).encode())[:12]
    path = ROOT/('timing-'+job['voice'][:20]+'-'+key+'.json')
    if not path.exists():
        store(path, job)
    if read(path) != job:
        raise ValueError('Existing timeline differs')
    return path, job


if __name__ == '__main__':
    filename, timing = make()
    print(filename, sha(filename), {k:v for k,v in timing.items() if type(v) is int})
