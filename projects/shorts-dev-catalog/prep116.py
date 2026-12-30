"""Read-only #116 motion budget. plan() uses text ledgers and CPU geometry only.

toFilm lists [shot, local tick] inputs to field116_v2.packet, one per missing
native pose. bindings[shot][tick] points into poses. Always apply the guide
of the ORIGINAL shot and tick. Verify actual PNGs and traces before reuse.
No speech, final clock, file selection, capture or board operations here.
"""
from hashlib import sha256
import json
from math import hypot, isclose
from pathlib import Path
from struct import pack

import field116_v2 as model
import guide116_v2 as guide
import score116 as score
from checks116 import header


ROOT = Path(__file__).resolve().parent
LESSON = '41449c78c77105dd28d0f1cd6db87a86c93762db39f167b185cbae650a99d97b'

# Exact future word group, model focus tick, inclusive end of its local run,
# and visual intent. A None end is a separate explanatory graphic, never
# another motion interval or a duplicate switch frame. No audio estimates.
CUES = {
    'D1': [
        ('밝은 띠를', 0, 14, 'Mark the band under the left ring'),
        ('밝아질수록', 30, 44, 'Track the middle ring brightening'),
        ('깊이 휘어요', 60, 74, 'Middle crest at the fixed root'),
        ('옮겨 가죠', 120, 120, 'Right crest, rings stay put')],
    'D2': [
        ('똑같이', 30, 44, 'Slide all five levels together'),
        ('미끄러져요', 60, 60, 'Root and tip both 40 cm from the pin'),
        ('네 마디로', 75, 90, 'Outline four spans, five pairs of points'),
        ('붙여 두고', 120, 120, 'Root reaches the pin here, not during the return'),
        ('가운데는 조금', 120, None, 'Compare the middle 10 cm with the 40 cm tip'),
        ('활처럼', 120, None, 'Trace the bent centreline against the old outline')],
    'D3': [
        ('다 같이', 30, 60, 'All blades together'),
        ('안 가죠', 120, 120, 'No travelling crest'),
        ('제각각', 121, 181, 'Switch to independent phases'),
        ('어느 쪽이', 211, 241, 'Compare the inconsistent order'),
        ('왼쪽부터', 242, 362, 'Switch to travelling crests at 242, 302, 362')],
    'D4': [
        ('두 고리가', 0, None, 'Find both roots before starting the clock'),
        ('이 미터', 0, None, 'Measure centre to centre'),
        ('이 미터씩', 0, 59, 'Start with the left peak at 2 m/s'),
        ('일 초', 60, 60, 'Right peak exactly 60 ticks later')],
    'D5': [
        ('두 배로', 0, 29, '4 m/s, same distance, right blade already bent'),
        ('반 초', 30, 60, 'Right peak at 30, continue through 60'),
        ('시간차가', 60, None, 'Compare the 60- and 30-tick gaps'),
        ('더 빨리', 60, None, 'Keep both distance marks at 2 m')],
    'D6': [
        ('일흔두 개', 0, 14, 'Count eight rows of nine'),
        ('점 열 개로', 30, 44, 'Zoom in on the ten vertices'),
        ('매번', 60, 89, 'Show individual CPU position updates'),
        ('칠백스무 개나', 90, 120, '72 times 10 positions, not draw calls')],
    'D7': [
        ('미리', 0, 14, 'Use the original mesh'),
        ('그래픽 카드가', 30, 44, 'Move vertices while drawing'),
        ('정점 셰이더예요', 60, 89, 'Label the vertex shader'),
        ('다시 보낼', 90, 120, 'Compare at D6 tick 90, zero resent positions only')],
    'D8': [
        ('예순네', 0, 29, 'One patch, eight by eight'),
        ('네 구역이면', 30, 44, 'Four patches, 256 blades'),
        ('왜 구역을', 60, 60, 'Compare near A/B with far C/D')],
    'D9': [
        ('멀리선', 29, 29, 'Far C inset, tip visible, root obscured'),
        ('하나로', 30, 44, 'Switch the two far patches from four to one section'),
        ('삼각형은', 60, 60, 'Same 256 blades, 2048 to 1280 triangles')],
    'D10': [
        ('오른쪽으로', 0, 13, 'Turn with all four patches requested'),
        ('걸쳐도', 24, 24, 'D partially inside at 14–24'),
        ('벗어나면', 25, 51, 'D excluded, still not fully behind'),
        ('한꺼번에', 52, 60, 'D now behind, three patches since 25')],
    'D11': [
        ('잔무늬를', 31, 60, 'Show the broad band, introduce the fine ripple after 30'),
        ('잘게', 75, 120, 'Compare individual root brightness with tip motion')],
    'D12': [
        ('같은 바람을', 30, 30, 'Identify the pinned and free edges, wind right'),
        ('방향을 틀죠', 60, 120, 'Turn through 90, map arrow up, mark the tip')],
    'D13': [
        ('두 고리로', 0, 59, 'Travel from the left peak toward the right'),
        ('거꾸로', 60, 60, 'One turning crest, no arrow, return at 61'),
        ('오른쪽이 먼저', 61, 120, 'Refer back to peak 60, left peaks at 120, clear guides')],
}
GAMES = {'G1': (1, '물결이'), 'G2': (25, '먼 풀까지'), 'G3': (51, '차례로')}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path, digest):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == digest, f'Changed evidence {path.name}')
    return raw


def evidence():
    d = json.loads(read(ROOT/'drafts/116-lesson-v2.json', LESSON))
    pins = d['inputsSha256']
    for name in ('field116_v2.py', 'guide116_v2.py', 'score116.py', 'reeds116.py',
                 'trials/116-revision-guides-v2.json', 'trials/116-field-guides-review-v2.json'):
        read(ROOT/name, pins['projects/shorts-dev-catalog/'+name])
    # pose_key assumes the native camera, mesh and material selectors below.
    for name, digest in (
            ('ReedWind116V2.shader.txt', 'c01ed49cc6efef7c4f81bb1157cb938625a42dfae1e475dfcb1eab6bb7df9e76'),
            ('ReedGeometry116V2.cs.txt', 'c300d823cd5d5727f5cb2143cd91518f891508f556de49d3758fd2147c3eedc9'),
            ('ReedLab116V2.cs.txt', '60a6fb98a2bdb461f5920978d0e493b45ee92f7ae39a6baf408f6a5e7b678113')):
        read(ROOT/name, digest)
    reports = {}
    for source, tag, count in (('v1', 'previous', 220), ('v2', 'revised', 37)):
        trial = d['pilot'][tag]['trial']
        filename = next(p for p in pins if p.endswith('/'+trial+'-check.json'))
        r = json.loads(read(Path(filename), pins[filename]))
        need(Path(r['capture']).name == trial and not r['flags']
             and len(r['checks']) == len(r['frames']) == count, 'Incomplete pilot')
        reports[source] = r
    return d, reports


def pose_key(row):
    """Hash renderer inputs within each study. D4 and D13 use the same pair.
    D5 uses a different pilot revision. Equal shifts alone do not establish
    equal pixels. Unity reads shift as float, including on the reverse leg.
    """
    fields = ('top bottom roots halfWidth probeX referenceXYZ areaBoxes active submit '
              'segments field grid close modes modeStage lampX amount fixed updatedXYZ '
              'primarySurface phaseIndex rootOffsetXZ rootLight poleXYZ flagXYZ flagIndices')
    state = {k: row[k] for k in fields.split() if k in row}
    state['shot'] = 'D4' if row['shot'] == 'D13' else row['shot']
    state['view'] = 8 if row['view'] == 14 else row['view']
    state['wideOutline'] = row['field'] and row['id'] >= 50
    state['shift32'] = pack('<f', row['shift']).hex()
    raw = json.dumps(state, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return sha256(raw.encode()).hexdigest()


def geometry(row):
    """Check projections in each 1080×540 native viewport, not occlusion."""
    s, t = row['shot'], row['tick']

    def visible(xy, panel, radius):
        need(xy and radius <= xy[0] <= 1080-radius
             and radius <= xy[1]-540*panel <= 540-radius, f'{s}:{t} cropped marker')

    for j, cam in enumerate((row['top'], row['bottom'])):
        panel = header(0, row, j)
        for x in row['rings']:
            visible(score.project(cam, (x, 0, 0), j), j, 20)
        if panel['vertices']:
            for k in row.get('probeRoot', ()):
                for point in model.centreline(row, k):
                    visible(score.project(cam, point, j), j, 12)
    if s in ('D6', 'D7'):
        zoom = guide.points(model.centreline(row, row['probeRoot'][0]))
        need(len(zoom) == 10 and all(904 <= x <= 1040 and 610 <= y <= 961 for x, y in zoom)
             and row['uploads'] == (720 if s == 'D6' else 0), 'Invalid vertex comparison')
    elif s == 'D8':
        need(row['blades'] == (64 if t < 30 else 256), 'Patch switch')
    elif s == 'D9':
        curve = model.centreline(row, 128)
        a, b = [score.project(row['top'], p) for p in (curve[0], curve[-1])]
        visible([round((x+y)/2) for x, y in zip(a, b)], 0, 79)
        need(row['segments'] == ([4]*4 if t < 30 else [4, 4, 1, 1])
             and row['triangles'] == (2048 if t < 30 else 1280), 'Wrong far counts')
    elif s == 'D10':
        need((row['partial'][3], row['submit'][3], row['behind'][3]) ==
             (14 <= t < 25, t < 25, t >= 52), 'Wrong visibility switch')
    elif s == 'D12':
        need(isclose(hypot(*row['windXZ']), 1.) and row['flagXYZ'][3:6] == row['poleXYZ'][3:],
             'Invalid shared wind or pole')
        for i in range(0, 78, 3):
            visible(score.project(row['top'], row['flagXYZ'][i:i+3]), 0, 14)


def sample(row, entry, report):
    """Match a candidate pose to recorded measurements, without opening PNGs."""
    i = entry['frame']
    fact = report['checks'][i]
    need(fact['frame'] == i and Path(report['capture']).name == entry['trial'], 'Pilot index')
    if entry['source'] == 'v2':
        need(all(fact[k] == row[k] for k in ('shot', 'tick', 'cueIds')), 'V2 shot mismatch')
    else:
        old = score.scene(score.pose(fact['id'], fact['tick']))
        need(pose_key(dict(old, shot=row['shot'])) == pose_key(row), 'Legacy pose mismatch')
    guide.match(row, fact['panels'])
    return dict(entry, pngSha=report['frames'][f'{i:05d}.png'])


def anchors(d):
    """Model ticks and candidate source frames are separate from future speech."""
    result = []
    for e in d['experiments']:
        s = e['shot']
        start = 0
        need(e['cues'] == list(range(model.CUES[s][0], model.CUES[s][1]+1))
             and e['lastTick'] == model.LAST_TICK[s], 'Changed experiment')
        for i, (phrase, focus, end, action) in zip(e['cues'], CUES[s], strict=True):
            run = None
            if end is not None:
                need(start <= focus <= end, 'Out-of-order focus')
                run = [start, end+1]
                start = end+1
            else:
                need(focus == max(0, start-1), 'Wrong comparison pose')
            result.append(dict(id=i, shot=s, phrase=phrase, focusTick=focus,
                               modelRun=run, action=action))
        need(start == e['lastTick']+1, f'{s} incomplete')
    for s, (i, phrase) in GAMES.items():
        game = d['gameCandidates'][s]
        impact, = game['cueImpact']
        lo, hi = game['sourceFrames60']
        a, b = impact['windowF60']
        need(impact['id'] == i and lo <= a <= game['anchorSourceFrame'] < b <= hi
             and [lo, hi] == [game['logFirstFrame']+x for x in game['span']]
             and game['pts'] == [lo*256, hi*256], 'Game candidate outside studied span')
        result.append(dict(id=i, shot=s, phrase=phrase, maxFrames=hi-lo,
                           sourceSpan=[lo, hi], wordWindow=[a, b], action=impact['action']))
    result.sort(key=lambda item: item['id'])
    for i, (r, line) in enumerate(zip(result, d['lines'], strict=True), 1):
        words = line['ko'].rstrip('.,?!').replace(',', '').split()
        part = r['phrase'].split()
        need(i == r['id'] == line['id'] and r['shot'] == line['shot']
             and sum(words[x:x+len(part)] == part for x in range(len(words))) == 1,
             f'Cue {i} needs one exact whole-word target')
    return result


def plan():
    d, reports = evidence()
    cues = anchors(d)
    pilot, poses, bindings = [], {}, {}
    legacy = {(x['id'], x['tick']): x['frame'] for x in reports['v1']['checks']}
    for e in d['experiments']:
        s = e['shot']
        slots = bindings[s] = []
        keys = []
        for t in range(model.LAST_TICK[s]+1):
            row = model.packet(s, t)
            geometry(row)
            key = pose_key(row)
            slots.append(key)
            pose = poses.setdefault(key, dict(input=[s, t], selected=[], extra=[]))
            entry = guide.resolve(s, t)
            if entry:
                keys.append([t, entry['frame']])
                need(entry['trial'] == e['pilot']['trial'], 'Wrong pilot')
                record = sample(row, entry, reports[entry['source']])
                pilot.append(record)
                pose['selected'].append(record)
            if s not in model.CHANGES:
                i = legacy.get((row['id'], row['studyTick']))
                if i is not None and (not entry or entry['frame'] != i):
                    candidate = dict(source='v1', trial=e['pilot']['trial'], frame=i, shot=s, tick=t)
                    pose['extra'].append(sample(row, candidate, reports['v1']))
        need(keys == e['pilot']['keys'], f'Pilot mismatch {s}')
    for pose in poses.values():
        hashes = {r['pngSha'] for r in pose['selected']+pose['extra']}
        need(len(hashes) <= 1, f"Conflicting pilot pixels {pose['input']}")
    old = reports['v1']['frames']
    need(old['00209.png'] == old['00213.png'] and bindings['D13'][60] == bindings['D4'][60]
         and bindings['D13'] == bindings['D4'] + bindings['D4'][-2::-1], 'Turnaround mismatch')
    need([model.packet('D3', t)['probeOffsets'][4::5] for t in (0, 120)]
         == [[.4]*3, [0.]*3], 'Review uniform phase direction')
    need(len(pilot) == 52 and len(cues) == 51 and model.HZ == 60, 'Changed lesson')
    missing = [r['input'] for r in poses.values() if not r['selected']]
    extra = [r['input'] for r in poses.values() if r['extra'] and not r['selected']]
    for cue in cues:
        if cue['shot'] in GAMES:
            continue
        run = cue['modelRun']
        keys = bindings[cue['shot']]
        active = set(keys[slice(*run)]) if run else {keys[cue['focusTick']]}
        cue['nativeStates'] = len(active)
        cue['missingStates'] = sum(not poses[k]['selected'] for k in active)
    return dict(lesson=LESSON, hz=60, cues=cues, poses=poses, bindings=bindings,
                toFilm=missing, extraCandidates=extra, measuredKeys=len(pilot),
                modelTicks=sum(map(len, bindings.values())), speechTimed=False,
                reviewBeforeLock=[
                    '12: uniform blades rise together from 40 cm tip offset to zero. Use 다 같이 움직여요.',
                    '9: the pin is a target until tick 120. Do not announce a fixed root mid-return.',
                    '49–50: label the previous right crest on a separate diagram. Tick 60 appears once.',
                    'Check v1/v2 seams in motion. D4 and D5 pilot PNG hashes differ at equal displacements.'],
                pngsRead=False, finalCapture=False, notes=[
                    'Model runs and source spans are half-open. Run length is not narration duration.',
                    'Check whole ASR words before placing motion. Use separate diagrams for excess speech.',
                    'Keep D4/D5 crest gaps exact. Start from the spoken result and count back 60/30 ticks.',
                    'Use a boundary diagram for D10 if cues 41–42 cannot straddle ticks 24–25.',
                    'Extra pilots still need selection and file checks. Do not replay pilot clips.'])


if __name__ == '__main__':
    report = plan()
    print(json.dumps(dict(cues=len(report['cues']), ticks=report['modelTicks'],
                          distinct=len(report['poses']), missing=len(report['toFilm']),
                          possibleExtra=len(report['extraCandidates']), speechTimed=False)))
