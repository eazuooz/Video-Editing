"""#118, read-only text checks for a candidate lesson. Run with the catalog launcher.

plan() returns the 67 proposed cues, missing native poses and a binding per model
tick. A pilot binding is a *candidate* serial only. Verify PNGs, the 984-square
guide layout, permissions and recut footage separately before use. No media I/O.
"""
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path

import table118 as desk


P = Path(__file__).resolve().parent
REPO = P.parents[1]
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
SIBLING = D.parents[1]/'shorts-dev-claude/v1'
WORK = D/'work/desk118-v2-4a6c5f42f6da7450'
LESSON = 'f4240775f0d3813f9b38cf1f8298c9cfb7748c3bdfaf41741bbc7a69e5d1fb25'
QUEUE = 'f6396ff16ff58dbf4564c7ef9633d287e16212b883302c3c936519c8bb75ac8e'
GAME = '5p5nyeQ-l2I'
ALT = 'XYCm3En92_E'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, digest):
    blob = path.read_bytes()
    need(sha256(blob).hexdigest() == digest, 'Stale evidence ' + path.name)
    return blob


def sources():
    lesson = json.loads(read(P/'drafts/118-lesson-v2.json', LESSON))
    base = json.loads(read(P/lesson['base'], lesson['baseSha256']))
    queue = json.loads(read(P/'queue.json', QUEUE))
    need([r['n'] for r in queue['entries'] if 'B71' in r['refs']] == [118], 'Catalog scope')
    excluded = json.loads((P/'external-completions.json').read_bytes())
    need(excluded['queue'] == QUEUE and 118 not in {x['n'] for x in excluded['episodes']},
         'Recheck latest scope')
    # Exclude all binary assets and sidecar metadata. This cannot authorize capture.
    raw = {}
    for text, pin in base['inputsSha256'].items():
        path = REPO/text
        if path.suffix in {'.json', '.jsonl', '.py', '.cs', '.csv', '.txt'}:
            raw[path] = read(path, pin)
    need(len(raw) == 33, 'Text inputs')
    return lesson, base, raw


def check_lines(lesson, base, review):
    need(lesson['n'] == base['n'] == 118 and lesson['code'] == base['code'] == 'B71',
         'Lesson scope')
    need(lesson['clipCandidate'] == base['clip'] == GAME and lesson['status'] == 'draft'
         and not any(lesson[x] for x in ('scriptLocked', 'selected', 'voiceTimed',
                                         'finalCapture', 'humanApproved')), 'Draft only')
    need(lesson['game'] in lesson['title'] and 'skribbl.io' in lesson['titleEn']
         and all(lesson[k].count('#') == 5 for k in ('title', 'titleEn')), 'Game in title')
    lines = lesson['lines']
    need(len(lines) == len(base['lines']) == 67, 'Cue count')
    for i, (line, old) in enumerate(zip(lines, base['lines']), 1):
        shot = 'D'+str(desk.VIEWS[i]) if i in desk.VIEWS else 'G'+str(1 if i<3 else 2 if i<31 else 3)
        need(line['id'] == old['id'] == i and line['shot'] == old['shot'] == shot, f'Cue {i}')
        need(line['en'].strip() and len(line['en']) <= 36, f'English {i}')
        phrase = line['spokenKo'].strip()
        words = ' ' + line['ko'].replace(',', '').rstrip('.?') + ' '
        need(phrase and words.count(' '+phrase+' ') == 1, f'Word cue {i}')
        t = line['tick']
        need((type(t) is int and 0<=t<=60) if i in desk.VIEWS else t is None, f'Clock {i}')
    need(len(base['experiments']) == 15, 'Experiment count')
    for j, exp in enumerate(base['experiments'], 1):
        ids = [i for i in desk.VIEWS if desk.VIEWS[i] == j]
        need(exp['shot'] == 'D'+str(j) and exp['cues'] == ids and exp['engine'] == 'Unity'
             and 'Unreal' in exp['why'] and exp['newTrialRequired'], f'Experiment {j}')
    coverage = base['reference']['coverage']
    need(len(coverage) == len(review['crosswalk']) == len(base['refmap']['B71']) == 7,
         'Reference count')
    for i, (a,b) in enumerate(zip(coverage, review['crosswalk'])):
        need(a['refmapIndex'] == i and all(a[k]==b[k] for k in ('refVoiceSec','refSamplesSec','assessment')),
             f'Reference beat {i+1}')
    return lines


def state(s):
    """Same-cue equivalence only. Pin, loupe and final slide use t independently of the boards."""
    i, t = s['id'], s['tick']
    need(s == desk.pose(i,t), 'Unknown desk pose')
    stage = t if i in (25,50) else max(45,t) if i==65 else 0
    return (i, s['stack'], s['flight'], s['x'], s['y'], stage,
            tuple((b['rate'],b['count'],b['mode']) for b in s['boards']))


def pilot_index(report, score, trace):
    need(report['inputs']['count'] == len(report['checks']) == len(report['frames'])
         == len(score) == len(trace) == 208 and not report['flags'], 'Pilot scope')
    need(score == list(desk.pilot()), 'Pilot sequence')
    index = {}
    for j, (s, row, check) in enumerate(zip(score, trace, report['checks'])):
        boards, diff = desk.result(s)
        expected = dict(serial=j, id=s['id'], tick=s['tick'], view=s['view'],
                        boards=boards, diff=diff, readback=[b['image'] for b in boards])
        need(all(row[k] == check[k] == v for k,v in expected.items()), f'Trace {j}')
        label = state(s)
        serial = index.setdefault(label, j)
        need(report['frames'][f'{serial:05}.png'] == report['frames'][f'{j:05}.png'],
             f'Conflicting pilot PNG receipts {serial}/{j}')
    return index


def budget(index):
    """Local model ticks 0..60, no real timings. Entries are ['pilot',serial] or ['missing',ordinal]."""
    missing, new, bindings, counts = [], {}, {}, {}
    for i in desk.VIEWS:
        slots = []
        for t in range(61):
            k = state(desk.pose(i,t))
            if k in index:
                slots.append(('pilot',index[k]))
            else:
                if k not in new:
                    new[k] = len(missing)
                    missing.append([i,t])
                slots.append(('missing',new[k]))
        bindings[i] = slots
        counts[i] = len({x for x in slots if x[0]=='missing'})
    return dict(bindings=bindings, toFilm=missing, missingByCue=counts, missing=len(missing),
                distinct=len(index)+len(missing), pilotStates=len(index))


def geometry():
    # Window extents are continuous cell boundaries, origin at first cell centre.
    # New detail is a proposed second guide, not a verified crop of the old loupe.
    old, proposal = desk.LENS[0], (40, 42, 34, 20)
    def contains(lens, xy, margin):
        x,y,w,h = lens
        return abs(xy[0]-x)+margin <= w/2 and abs(xy[1]-y)+margin <= h/2
    outcomes = []
    for rate in (5,20,60):
        stream = desk.ink.kite(rate)
        points = list(desk.ink.PEN.iter_unpack(stream))
        i = min(range(rate), key=lambda j: (points[j][0]-32)**2+(points[j][1]-42)**2)
        xy = list(points[i][:2])
        image = desk.ink.paint(stream)[0]
        pos = 4*(128*42+32)
        white = image[pos:pos+4] == bytes([255]*4)
        outcomes.append(dict(perSecond=rate, bytes=len(stream), nearestNumber=i+1,
                             nearestXY=xy, cornerWhite=white))
    need(contains(proposal, (32,42), 2) and all(contains(proposal, o['nearestXY'], 2)
         for o in outcomes[1:]), 'Proposed D9 guide margin')
    return dict(samples=outcomes, oldLens=list(old),
                previousCentresVisible=[contains(old,o['nearestXY'],0) for o in outcomes],
                proposedD9Lens=list(proposal), proposedCellPx375=min(436/34,254/20)*984/1080*375/1080,
                placement='5 on whole board. At 20 and 60 magnify the actual cells with #4 and #9. '
                          'Verify the replacement panel at 375px, leaving cell (32,42) uncovered.')


def measurements(base):
    m, g = base['measurements'], geometry()
    need(g['samples'] == m['samples'], 'Nearest point or corner')
    points = list(desk.ink.PEN.iter_unpack(desk.ink.kite(20)))
    need([list(p) for p in points[:2]] == [m['firstPoint'],m['secondPoint']], 'Pen records')
    need(len(desk.ink.WHITE)==m['rawImageBytes']==65536 and desk.ink.PEN.size==m['pointBytes']==6,
         'Payload units')
    image = desk.result(desk.pose(13,60))[0][0]
    need(image['ink']==67 and desk.result(desk.pose(13,60))[1]==58, 'White area versus change')
    a,b = (desk.raster(**board)[0] for board in desk.pose(47,60)['boards'])
    cells = [[i%128,i//128] for i in range(128**2) if a[i*4:i*4+4]!=b[i*4:i*4+4]]
    need(cells == m['roundingDifference'] and desk.result(desk.pose(51,60))[1] == 0, 'Rounding')
    gap = m['resume']
    need(list(points[11][:2])==gap['xy'] and list(points[12][:2])==gap['nextXY']
         and gap['sequence']==12, 'Pen position')
    lost, restored = (desk.raster(**board)[0] for board in desk.pose(55,60)['boards'])
    x,y = gap['missingInkCheckXY']
    need(lost[4*(128*y+x)]==255 and restored[4*(128*y+x)]==17, 'Missing line')
    need(desk.result(desk.pose(55,59))[1]==0 and desk.result(desk.pose(55,60))[1]
         ==desk.result(desk.pose(56,60))[1]==gap['lostDifferences']==64, 'Sequence 13')
    (first,warm), diff = desk.result(desk.pose(61,60))
    (full,resume), final = desk.result(desk.pose(65,60))
    need(first['imageBytes']==gap['uncachedImageBytes']==65536
         and warm['imageBytes']==gap['cachedImageBytes']==0 and warm['hit'] and not first['hit']
         and first['laterBytes']==warm['laterBytes']==gap['tailBytes']==48
         and diff==final==gap['correctedDifferences']==0 and full['bytes']==gap['fullReplayBytes']==120
         and full['image']==resume['image']==warm['image'], 'Resume and cache')
    return dict(geometry=g, sixFullCopies=6*65536, whiteCells=16384-image['ink'],
                changedCells=58, gapOn13=64, fullReplay=120, coldPayload=65536+48,
                warmPayload=48, excludes='headers, digest, cursor, sequence and cache bookkeeping')


def crop_holds(shot):
    frames, first = shot['pixels'], shot['firstFrame']
    repeated = [i for i in range(1,len(frames)) if frames[i] == frames[i-1]]
    need(repeated == shot['adjacentEqualCrops'], 'Crop repeats')
    spans = []
    for _, group in groupby(frames):
        end = first+sum(1 for _ in group)
        if end-first >= 10:  # at least 0.4s at this source rate
            spans.append([first,end])
        first = end
    need(first==shot['endExclusive'], 'Crop count')
    return spans


def game_sources(base, raw):
    receipt = json.loads(raw[SIBLING/'game'/GAME/'evidence.json'])
    old = json.loads(raw[REPO/'projects/shorts-dev-claude/plans/118.json'])
    edit = json.loads(raw[SIBLING/'work/118/edit.json'])
    game = base['gameSource']
    stream, = receipt['probe']['streams']
    need(receipt['id']==game['id']==GAME and game['videoRecordSha']==receipt['sha256']
         and stream['avg_frame_rate']==game['fps']=='60000/1001' and receipt['silentVideoOnly']
         and (stream['width'],stream['height'])==(1920,1080) and game['localReviewOnly'],
         'Sibling receipt')
    windows = {}
    for key, spec in base['gameCandidates'].items():
        orig = spec['siblingShot']
        src = old['shots'][orig]
        cut, = [x for x in edit['shots'] if x['shot']==orig]
        start,end = spec['sourceSec']
        need(src['src']==spec['clip']==GAME and src['in']==start and src['crop']==spec['oldCrop']
             and spec['siblingEditF60']==[cut['a'],cut['b']] and not spec['confirmed']
             and abs(end-start-(cut['b']-cut['a'])/60)<1e-6, f'Sibling window {key}')
        windows[key]=dict(candidateSeconds=[start,end], sourcePts=None, confirmed=False)
    field = json.loads(raw[D/'review/118/field-4b6e41c0d2fd764c/frames.json'])
    alt = base['alternativeGame']
    clock = field['clock']
    need(field['clip']==alt['clip']==ALT and ALT!=GAME and field['source']==alt['videoRecordSha']
         and clock['timeBase']==[1,12800] and clock['packetPts']==list(range(0,8993*512,512))
         and not field['confirmed'] and not field['selected'], 'Alternate source clock')
    repeats = {}
    for s in alt['candidates']:
        key = s['key']
        row = field['shots'][key]
        a,b = s['sourceFrames']
        need([row['firstFrame'],row['endExclusive']]==[a,b] and row['pts']==clock['packetPts'][a:b]
             and row['viewport']==s['viewport'] and row['adjacentEqualFrames']==s['adjacentEqualFrames']
             and len(row['adjacentEqualCrops'])==s['adjacentEqualCrops'], f'Alternate {key}')
        repeats[key] = crop_holds(row)
    return dict(candidate=GAME, candidateRateRecord=game['fps'], windows=windows, coverConfirmed=False,
                alternate=ALT, alternateEqualCropRuns10plus=repeats, alternateRate=25,
                warning='Equal crop hashes identify inspection intervals, not visual events. '
                        'Never use this 25 fps log for the gamepad, its cover, or G3.')


def plan():
    lesson, base, raw = sources()
    review = json.loads(raw[P/'trials/sibling-117-119-story-review-v1.json'])
    row, = [item for item in review['rows'] if item['n']==118]
    lines = check_lines(lesson,base,row)
    pilot = json.loads(raw[Path(base['pilot118_v2']['report'])])
    need(pilot['inputs']==json.loads(raw[D/'review/118'/(WORK.name+'-attempt.json')])
         and pilot['inputs']['plan']==base['pilot118_v2']['inputDraftSha']
         and pilot['inputs']['plan']!=lesson['baseSha256'], 'Old pilot scope')
    def records(path):
        return [json.loads(line) for line in raw[path].decode('utf-8-sig').splitlines()]
    index = pilot_index(pilot,records(WORK.with_suffix('.jsonl')),records(WORK/'trace.jsonl'))
    return dict(n=118, draft=LESSON, textInputs=len(raw), cues=lines, **budget(index),
                measurements=measurements(base), game=game_sources(base,raw),
                holds=['candidate game clock, privacy and continuity', 'pilot PNG verification',
                       'revised guide and 375px trial for all 15 experiments', 'voice and actual clock'],
                localReviewOnly=True, scriptLocked=False, approved=False)


if __name__ == '__main__':
    result = plan()
    print(json.dumps({k:v for k,v in result.items() if k not in ('toFilm','bindings','cues')},
                     indent=2, ensure_ascii=False))
