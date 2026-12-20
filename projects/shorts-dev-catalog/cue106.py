"""Pair the 62 intact narration takes with three silent ARC shots and the recovery lab."""
from hashlib import sha256
import json
from pathlib import Path

from cue100 import FPS, SAMPLES, pause
from flight106 import GAMES, INSERTS, TOTALS, LOG, timeline_clips, word_edges, validate
import lock106 as lock
from narrate import locked, proofpath, verify
import score106
from series import P, Q, W, read, sha, store

ROOT = Q/'106'


def digest(data):
    return sha256(data).hexdigest()


def game_timing(name,take,durations,checks):
    """Split only at intact take boundaries. The last line gets the spare tail."""
    ids = INSERTS[name]
    capacity = TOTALS[name]
    lengths = [durations[i] for i in ids]
    if take['frames']!=capacity or any(type(n) is not int or n<1 for n in lengths):
        raise ValueError('Game clock or voice length changed')
    gaps = [pause(checks[i-1],checks[i],durations[i],False) for i in ids[:-1]]
    spare = capacity-sum(lengths)-sum(gaps)
    if spare < 0:
        raise ValueError((name,'intact voice needs more room',-spare))
    lead = min(5 if name=='G1' else 10,spare//2)
    counts = [n+gap for n,gap in zip(lengths,gaps)] + [lengths[-1]+spare-lead]
    counts[0] += lead
    assert sum(counts)==capacity
    return {i:(lead if j==0 else 0,counts[j]) for j,i in enumerate(ids)}


def build(plan, voice, audit, transcripts, limits):
    """Pure assembly. Keep all PCM samples and every original source timestamp."""
    lines, items, checks = plan['lines'], voice['items'], audit['items']
    if (len(lines) != 62 or len(transcripts) != 62 or set(plan['gameShots']) != set(GAMES)
            or set(limits['shots']) != set(GAMES) or plan['n'] != 106
            or plan['status'] != 'locked' or set(score106.VIEWS) != set(range(1,63))-{1,2,35,56,57,58}):
        raise ValueError('Expected 62 locked lines with 56 recovery cues and three game windows')
    expected = {i:s for s, ids in INSERTS.items() for i in ids}
    expected.update({i:f'D{v}' for i,v in score106.VIEWS.items()})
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
            c.update(sourcePts=clips[shot][off:off+count], sourceOffset=off, scale='1/1000',sourceAudio=False)
            offsets[shot] += count
        else:
            last = score106.CUES[score106.VIEWS[i]-1][1]==i
            following = checks[i] if i<len(checks) else None
            count = max(2, durations[i]+pause(checks[i-1],following,durations[i],last))
            pos = len(rows)
            rows.extend(score106.pose(i,j,count-1) for j in range(count))
            c.update(clockFrames=list(range(count)),views=[[shot,j,pos+j] for j in range(count)])
            demo += count
        if not lead <= edges['start'] <= edges['end'] <= edges['release'] <= count:
            raise ValueError((i, 'timed words outside the cue'))
        c.update(lead=lead, edges=edges, count=count, silence=count*SAMPLES-item['samples'])
        cues.append(c)
        total += count
    validate(cues)
    if total > 10800 or total-demo != 762 or len(seen) != 762 or offsets != TOTALS:
        raise ValueError(('Gameplay coverage or running time', total, demo, len(seen)))
    return dict(frames=total, engineFrames=demo, nativeImages=len(rows), gameFrames=762,
                uniqueGameFrames=len(seen), cues=cues, shortages=[],
                finalClearFrames=cues[-1]['count']-cues[-1]['edges']['release']), rows


def packets(n=106):
    if n != 106 or not __debug__:
        raise ValueError('Run 106 with source checks enabled')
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
    assert lock.source_cuts(study,read(lock.pilot.draft))==plan['gameShots']
    result, rows = build(plan,voice,audit,transcripts,read(LOG))
    result.update(plan=h,voice=pin,audit=sha(path),fullFrameLog=study['frameReview']['sha256'])
    return result,rows


def make():
    """No synthesis or engine. Persist the 60 Hz pose index."""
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
               guide=sha(P/'guide106.py'), flight=sha(P/'flight106.py'), clock=sha(P/'cue100.py'),
               pilotRunner=sha(P/'pilot106.py'), motion=sha(P/'score106.py'), study=sha(lock.STUDY))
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
