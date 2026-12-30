"""Read-only #119 draw map. No Unity, media, staging, or output files.

route[str(cue)][position] selects ("pilot"|"new", frame). Read that frame's
own four camera rows and PNG. Apply guides to the *requested* cue and position,
never to the source cue. Positions 0..60 are not spoken times or movie frames.
With dense=True, bridges also covers every intervening recorded 120 Hz tick.
"""
from hashlib import sha256
import json
import re

import prep119 as prep
import score119 as score
from prep119 import D, P, Q, R, document, require


PILOT = D/'work/impact119v3-1802c4f145d92800'
BASE = D/'work/impact119-df76aad4a9adc55d'
PREP_SHA = '337afbdd442f8e1bf48c4952c9d6e2061e36df09130d68db368684d091377f2f'


def score_bytes(rows):
    return ''.join(json.dumps(r, separators=(',', ':'), allow_nan=False)+'\n' for r in rows).encode()


def physics_tick(row, starts):
    """ImpactLab119V3.Time, including absolute endpoints in corrected pickups."""
    reference = score.pose(row['id'], row['tick'])
    require(all(row[k] == reference[k] for k in ('view', 'left', 'right')), 'Wrong experiment')
    event = row['event']
    hit = starts[event] if event else 0
    mode = row['style']
    require(type(hit) is int and hit >= 0 and type(mode) is int and mode in range(4)
            and bool(mode) == bool(event), 'Invalid collision origin')
    a = row['a'] + (hit if mode in (1, 3) else 0)
    b = row['b'] + (hit if mode in (1, 2) else 0)
    for trial in (row['left'], row['right']):
        require(type(a) is int and type(b) is int and
                (-100 if trial in score.PRE else 0) <= a <= b <= score.TRIALS[trial],
                'Exposure outside replay')
    return (a*(60-row['tick']) + b*row['tick'] + 30)//60


def visual_key(row, t):
    """Exact native draw inputs before guides. No merging by apparent similarity.

    View changes the lens family, the left reference time, and right outfit.
    With the same ordered trial pair these three rules fully determine both
    camera fits, the backdrop and capsule colours, including D3's reveal.
    """
    v, i = row['view'], row['id']
    peel = v == 13 or (v == 3 and (i > 12 or (i == 12 and row['tick'] >= 30)))
    return (row['left'], row['right'], 0 if v in (5, 10) else t, t,
            v in (5, 6, 10, 11), peel)


def verify_camera(row, t, frame, cameras):
    left, right, u, v, _, peel = visual_key(row, t)
    require(len(cameras) == 4, 'Incomplete exposure')
    for j, r in enumerate(cameras):
        trial, time = (right, v) if j % 2 else (left, u)
        body = trial in {'run', 'carry', 'zero', 'joined', 'flat', 'stairs', 'rest', 'shoulder'}
        skin = j < 2 and body and not (j == 1 and peel)
        require((r['frame'], r['panel'], r['column'], r['trial'], r['time']) ==
                (frame, j//2, j%2, trial, time)
                and all(r[k] == row[k] for k in ('id', 'tick', 'view'))
                and r['skin'] is skin and r['background'] is (j < 2 and trial in ('stairs', 'stepBalls')),
                'Mismatched native sample')
    return [{k:v for k,v in r.items() if k not in ('frame','id','tick','view')} for r in cameras]


def pilot_bank(pre):
    pilot = pre['draft']['pilot119_v3']
    check, pin = document(Q/(PILOT.name+'-check.json'))
    cfg = check['inputs']
    require(pin == pilot['reportSha'] and check['replay'] == BASE.as_posix()
            and check['capture'] == PILOT.as_posix() and cfg['solverRerun'] is False
            and cfg['hz'] == score.HZ == 120 and not cfg['gameplayIncluded']
            and cfg['count'] == len(check['frames']) == len(check['checks']) == 208
            and not check['flags'], 'Unexpected 119 pilot')
    for folder in (PILOT, BASE):
        require(folder.resolve() == D.resolve()/'work'/folder.name, 'Redirected bank')
    require((PILOT/'done.txt').read_text('utf-8-sig').strip() == cfg['engine']['version']+' 208',
            'Incomplete pilot')
    rows = list(score.pilot())
    trace = (PILOT/'trace.jsonl').read_bytes()
    require(sha256(trace).hexdigest() == check['native']['trace.jsonl']
            and sha256(score_bytes(rows)).hexdigest() == cfg['score']
            and sha256((R/'unity/VideoEditing/Assets/Editor/DevSpatial.shader').read_bytes()).hexdigest()
            == cfg['shader'], 'Trace, score or shader changed')
    pins = pre['draft']['inputsSha256']
    for k, v in cfg['unity'].items():
        require(pins['projects/shorts-dev-catalog/revision119v3/'+k+'.txt'] == v, 'V3 source')
    for ext, field in [('.txt', 'settings'), ('.runs', 'runs'), ('.jsonl', 'score')]:
        require(pins[PILOT.with_suffix(ext).as_posix()] == cfg[field], 'Pilot stream')
    require(all(pins[(BASE/(s+'.jsonl')).as_posix()] == check['native'][s+'.jsonl']
                for s in score.TRIALS), 'Physical replay')
    trace = [json.loads(line) for line in trace.splitlines()]
    require(len(trace) == 4*len(rows), 'Camera count')
    frames, seen = [], {}
    for i, row in enumerate(rows):
        t = physics_tick(row, pre['trialStarts'])
        name = f'{i:05}.png'
        digest = check['frames'][name]
        require(re.fullmatch('[0-9a-f]{64}', digest)
                and (PILOT/name).resolve() == PILOT.resolve()/name and (PILOT/name).is_file(),
                'Missing or redirected pilot frame')
        signature = (digest, verify_camera(row, t, i, trace[4*i:4*i+4]))
        require(seen.setdefault(visual_key(row,t),signature) == signature,
                'Native cameras or recorded PNG pins disagree at equal draw state')
        frames.append(dict(pose=row, physicsTick=t, pngSha=digest))
    return dict(folder=PILOT.as_posix(), checkSha=pin, traceSha=check['native']['trace.jsonl'],
                replay=BASE.as_posix(), replaySha=check['sourceReceipt'], settingsSha=cfg['settings'],
                runsSha=cfg['runs'], stride=4, frames=frames, inputs=cfg)


def cover(starts, frames, dense=False):
    """Reuse matching states across cues. Always prefer the exact original id/position."""
    sources, exact, poses = {}, {}, []
    for i, frame in enumerate(frames):
        row, t = frame['pose'], frame['physicsTick']
        pair = (row['id'], row['tick'])
        require(pair not in exact and row == score.pose(*pair) and physics_tick(row, starts) == t,
                'Stale pilot')
        key = visual_key(row, t)
        exact[pair] = (key, i)
        sources.setdefault(key, ('pilot', i))
    pilot_states = set(sources)
    used = set()

    def bind(row, t):
        require(t == physics_tick(row, starts), 'Replay diverges from schedule')
        key = visual_key(row, t)
        used.add(key)
        if key not in sources:
            sources[key] = ('new', len(poses))
            poses.append(row)
        return sources[key]

    ticks, route, bridges = {}, {}, {}
    exact_count = pilot_count = 0
    for cue in score.VIEWS:
        clock = ticks[str(cue)] = []
        path = route[str(cue)] = []
        for k in range(61):
            row, t = prep.scheduled(cue, k, starts)
            require(not clock or t >= clock[-1], 'Non-monotone cue')
            source = bind(row, t)
            if (cue, k) in exact:
                key, index = exact[cue, k]
                if key == visual_key(row, t):
                    source = ('pilot', index)
                    exact_count += 1
            clock.append(t)
            path.append(source)
            pilot_count += source[0] == 'pilot'
    grid_new = len(poses)
    # Keep the default capture prefix stable. Only after the entire grid has
    # been assigned do we add any remaining physical samples between positions.
    for cue in score.VIEWS:
        clock = ticks[str(cue)]
        for k, (a,b) in enumerate(zip(clock, clock[1:])):
            for t in range(a+1,b):
                row = dict(score.pose(cue,k), a=t, b=t, event='', style=0)
                source = bind(row,t) if dense else sources.get(visual_key(row,t))
                bridges.setdefault(str(cue),[]).append(dict(after=k, physicsTick=t, source=source))
    require(pilot_states <= used, 'Unused pilot state')
    counts = dict(requests=len(route)*61, pilotFrames=len(frames), pilotStates=len(pilot_states),
                  exactPilots=exact_count, pilotRequests=pilot_count, gridNew=grid_new,
                  new=len(poses), states=len(used), extraNew=len(poses)-grid_new)
    return dict(counts=counts, route=route, ticks=ticks, bridges=bridges, dense=dense,
                poses=poses, scoreSha=sha256(score_bytes(poses)).hexdigest())


def build(dense=False):
    require(sha256((P/'prep119.py').read_bytes()).hexdigest() == PREP_SHA, 'Updated 119 clock')
    pre = prep.build()
    require({r['id']:int(r['shot'][1:]) for r in pre['draft']['lines'] if r['shot'].startswith('D')}
            == score.VIEWS, 'Lesson and pose bank disagree')
    bank = pilot_bank(pre)
    bank.update(cover(pre['trialStarts'], bank['frames'], dense))
    marks = []
    for event in pre['landmarks']:
        cue, t = str(event['id']), event['physicsTick']
        positions = [k for k,v in enumerate(bank['ticks'][cue]) if v == t]
        require(positions and event['row']['tick'] in positions, 'Lost physics event')
        source = bank['route'][cue][event['row']['tick']]
        marks.append(dict(id=event['id'], phrase=event['phrase'], physicsTick=t,
                          positions=positions, source=source))
    return dict(n=119, draftSha=pre['draftSha'], prepSha=PREP_SHA, bank=bank, landmarks=marks,
                starts=pre['trialStarts'], holds=pre['holds'], solverRerun=False, mediaRehashed=False,
                voiceTimed=False, finalCapture=False, localReviewOnly=True)


if __name__ == '__main__':
    result = build()
    bank = result['bank']
    dense = cover(result['starts'], bank['frames'], True)
    print(json.dumps(dict(grid=bank['counts'], scoreSha=bank['scoreSha'], dense=dense['counts'],
                          denseSha=dense['scoreSha'], landmarks=result['landmarks']), ensure_ascii=False))
