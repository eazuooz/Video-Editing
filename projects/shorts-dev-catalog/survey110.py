"""Read-only shot scouting for 110. Only existing JSON records and one JPEG sheet.

No source video access. Frame numbers outside the eight observed thumbnails
are nominal search bounds, not a newly decoded PTS list or approved cuts.
"""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image


P = Path(__file__).resolve().parent
D = Path('D:/YamyamProduction/shorts-dev-catalog/v1')
RESULT = P/'trials/110-shot-candidates.json'
CLIP = 'n-K89JlUang'
FPS, SCALE, STRIDE = 60, 15360, 256
PLAN = 'f1f67afcaf6b94b46ff52fd6fd67d4f2730b0eb1868fd351e89dd0128a26a72b'
SOURCE = '4ab49b6dff1bc582f8c473685f5c2cf94687304975287f11b855f25846c6c504'
# Frame range, fixed square crop X, zero-based thumbnail indices and lines.
PICKS = {'G1': (1209, 1413, 540, [16, 17, 18], [1, 2]),
         'G2': (2634, 2994, 228, [35, 36, 37, 38, 39], [30, 31, 32])}


def checksum(path):
    if path.suffix not in ('.json', '.jpg', '.py'):
        raise ValueError('Only review metadata, the sheet and this script are allowed')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, expected=None):
    if path.suffix != '.json' or (expected and checksum(path) != expected):
        raise ValueError('Changed metadata '+path.name)
    return json.loads(path.read_bytes())


def frame_at(seconds):
    number = Fraction(str(seconds))*FPS
    if number < 0 or number.denominator != 1:
        raise ValueError('Not on the replay clock')
    return int(number)


def check_sheet(survey, jpg, expected):
    if (survey['file'] != SOURCE or survey['id'] != CLIP or survey['scale'] != '1/15360'
            or survey['continuous'] is not False or len(survey['times']) != 64
            or jpg.suffix != '.jpg' or checksum(jpg) != expected or survey['sheet'] != expected):
        raise ValueError('Unverified survey or contact sheet')
    for j, item in enumerate(survey['times']):
        frame = frame_at(item['t'])
        if (frame != 24+75*j or item['pts'] != frame*STRIDE
                or Fraction(item['request']) != Fraction(frame, FPS)):
            raise ValueError(('Unexpected thumbnail clock', j))


def prior_ranges(pins):
    """Match both older plans to their exact source PTS receipts."""
    logs = {24: D/'review/024/windows-bd9991f50754846f.json',
            85: D/'review/085/contact-1aed4a8c32b2c540/frames.json'}
    first = read(logs[24], '6ab97f5accfda96bcdc9c52826134b240adfab2aeb511a4a26d86f33523c26ce')
    second = read(logs[85], '5179c509e3b67d21d5eac2a8b737c717a185a183f0328b980640b468c924003b')
    if (first['header']['video'] != SOURCE or second['source'] != SOURCE
            or first['scale'] != '1/15360' or second['scale'] != SCALE):
        raise ValueError('Unexpected replay in prior receipts')
    records = {24: {r['shot']: r['pts'] for r in first['items']},
               85: {name: s['pts'] for name, s in second['shots'].items()}}
    paths = {}
    occupied = []
    for path in sorted((P/'plans').glob('[0-9][0-9][0-9].json')):
        plan = read(path)
        for label, shot in plan.get('gameShots', {}).items():
            if shot.get('clip') != CLIP and shot.get('sha256') != SOURCE:
                continue
            n = int(path.stem)
            if n == 110:
                raise ValueError('A locked 110 edit supersedes these candidates')
            if n not in records or checksum(path) != pins[path.as_posix()]:
                raise ValueError(('Recheck later use of the replay', n, label))
            if shot['clip'] != CLIP or shot['sha256'] != SOURCE:
                raise ValueError('Replay identity changed in an older plan')
            lo, hi = frame_at(shot['start']), frame_at(shot['end'])
            pts = records[n].pop(label)
            if (pts != list(range(lo*STRIDE, hi*STRIDE, STRIDE))
                    or (n == 85 and pts != shot['cuts'][0]['pts'])
                    or (n == 24 and shot['ptsSha'] != checksum(logs[n]))):
                raise ValueError(('Changed source timestamps', n, label))
            occupied.append(dict(n=n, shot=label, frames=[lo, hi]))
            paths[path] = checksum(path)
    if any(records.values()):
        raise ValueError('Incomplete prior plan coverage')
    return sorted(occupied, key=lambda entry: entry['frames'][0]), {
        **{p.relative_to(P).as_posix(): h for p, h in paths.items()},
        **{f.relative_to(D).as_posix(): checksum(f) for f in logs.values()}}


def crop_check(x, observations):
    """Project thumbnail boxes into a 1080 square. These are approximate locations."""
    if type(x) is not int or not 0 <= x <= 840 or x % 2:
        raise ValueError('Invalid square crop')
    for row in observations:
        for anchor in row['areas'].values():
            left, top, right, bottom = anchor['box']
            if not (x <= left*6 < right*6 <= x+1080 and 0 <= top < bottom <= 180):
                raise ValueError('Proposed crop would hide a visual cue')


def features(image, index, shot):
    """Loose location hints only, in the original 320x180 thumbnail coordinates."""
    x0, y0 = (index % 4)*320, (index//4)*200
    pixels = image.load()

    def region(y1, y2, accept):
        found = [(x, y) for y in range(y1, y2) for x in range(96 if shot == 'G1' else 25, 280)
                 if accept(*pixels[x0+x, y0+y])]
        if not found:
            raise ValueError(('Review this thumbnail', index))
        xs, ys = zip(*found)
        return dict(box=[min(xs), min(ys), max(xs)+1, max(ys)+1])

    if shot == 'G1':
        return dict(orange=region(0, 89, lambda r, g, b: r > 132 and r > 1.85*g and r > 2.6*b and g > 38),
                    water=region(96, 176, lambda r, g, b: r > 153 and r > 1.14*g and b > 95))
    return dict(disc=region(0, 97, lambda r, g, b: r > 245 and g > 245 and b > 230))


def candidate(window, pick, occupied, survey, image):
    shot = window['shot']
    lo, hi, x, indices, cues = pick
    left, right = window['frames']
    if ([frame_at(t) for t in window['seconds']] != [left, right]
            or not left <= lo < hi <= right):
        raise ValueError('Outside the existing lead')
    if any(lo < b and a < hi for a, b in (old['frames'] for old in occupied)):
        raise ValueError('Candidate overlaps prior footage')
    anchors = []
    for j in indices:
        item = survey['times'][j]
        if not lo*STRIDE <= item['pts'] < hi*STRIDE:
            raise ValueError('Missing a reviewed thumbnail')
        anchors.append(dict(index=j, seconds=item['t'], pts=item['pts'], frame=item['pts']//STRIDE,
                            areas=features(image, j, shot)))
    if [a['seconds'] for a in anchors] != window['samples']:
        raise ValueError('No longer covers the lead observations')
    crop_check(x, anchors)
    return dict(shot=shot, cues=cues, leadFrames=window['frames'], frames=[lo, hi],
                seconds=[lo/FPS, hi/FPS], nominalCount=hi-lo, nominalPtsBounds=[lo*STRIDE, hi*STRIDE],
                proposedViewport=[x, 0, 1080, 1080], anchors=anchors, confirmed=False,
                gapBefore=lo-max(c['frames'][1] for c in occupied if c['frames'][1] <= lo),
                gapAfter=min(c['frames'][0] for c in occupied if c['frames'][0] >= hi)-hi)


def survey():
    spec = read(P/'drafts/110-pilot.json', PLAN)
    lead = read(P/spec['candidateFile'], spec['study'])
    pins = lead['hashes']
    source, = lead['gameCandidates']
    meta = D/source['metadata']
    evidence = D/'game'/CLIP/'evidence.json'
    sheet_log = D/source['survey']
    jpg = sheet_log.with_suffix('.jpg')
    doc, replay, log = [read(path, pins[path.as_posix()]) for path in (meta, evidence, sheet_log)]
    video, = replay['probe']['streams']
    if (any(v != CLIP for v in (lead['id'], spec['clip'], source['id'], doc['id'], replay['id']))
            or source['sha256'] != SOURCE or replay['sha256'] != SOURCE
            or source['evidence'] != checksum(evidence)
            or replay['author'] != doc['author'] or replay['license'] != doc['license']
            or video['codec_type'] != 'video' or video['avg_frame_rate'] != '60/1'
            or (video['width'], video['height']) != (1920, 1080)):
        raise ValueError('Check source metadata')
    check_sheet(log, jpg, pins[jpg.as_posix()])
    prior, receipts = prior_ranges(pins)
    with Image.open(jpg) as image:
        if image.mode != 'RGB' or image.size != (1280, 3200) or image.format != 'JPEG':
            raise ValueError('Unexpected sheet geometry')
        windows = [candidate(w, PICKS[w['shot']], prior, log, image) for w in source['searchWindows']]
    if ([w['shot'] for w in windows] != list(PICKS) or windows[0]['frames'][1] > windows[1]['frames'][0]
            or any(w['cues'] != [c['id'] for c in spec['lines'] if c['shot'] == w['shot']] for w in windows)):
        raise ValueError('Check shot order, cues and duplicate use')
    inputs = {'drafts/110-pilot.json': PLAN, spec['candidateFile']: spec['study'],
              **{p.relative_to(D).as_posix(): checksum(p) for p in (meta, evidence, sheet_log, jpg)},
              **receipts, 'survey110.py': checksum(Path(__file__))}
    return dict(inputs=inputs, source=dict(id=CLIP, recordedSha256=SOURCE, title=doc['title'],
                url=replay['url'], author=doc['author'], license=doc['license'], sourceAudio=False,
                dimensions=[1920,1080], fps=FPS, scale=SCALE, stride=STRIDE, sheetFrames=len(log['times'])),
                excluded=prior, candidates=windows)


def check_record():
    result = read(RESULT)
    if any(result.get(k) != v for k, v in survey().items()):
        raise ValueError('Changed inputs, windows or observations')
    if (result['n'] != 110 or result['code'] != 'B58' or not result['localReviewOnly']
            or any(result[k] is not False for k in ('continuousReview', 'sourceRehashed',
                   'decoded', 'visualApproval', 'publicApproval', 'humanApproved', 'uploaded'))
            or any(not result['notes'][shot]['holds'] for shot in PICKS)):
        raise ValueError('Candidate record must preserve unresolved checks and review scope')
    return result


if __name__ == '__main__':
    if sys.argv[1:] == ['preview']:
        print(json.dumps(survey(), ensure_ascii=False))
    elif sys.argv[1:] in ([], ['check']):
        report = check_record()
        print('Sheet and metadata only', checksum(RESULT), len(report['excluded']), 'old ranges')
        for w in report['candidates']:
            print(w['shot'], w['frames'], w['seconds'], w['proposedViewport'])
    else:
        raise SystemExit('Choose preview or check')
