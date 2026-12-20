"""110. Verify two replay candidates. Only --extract opens the silent source.

A contact record certifies decoded timing and pixel provenance only. It never
selects footage or establishes the visual interpretation of a coloured region.
"""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

import survey110 as survey
from production_scope import excluded
from series import D, O, P, Q, read, reserve, sha, store


BASE = Q/'110'
SOURCE = D/'game'/survey.CLIP/'game.mp4'
EVIDENCE = SOURCE.with_name('evidence.json')
CANDIDATES = survey.RESULT
CANDIDATES_SHA = '73e4495ee98303f6e05b94e2e628f942b1e5c88c1696cc92a7fbfa32bd64faec'
FPS, SCALE, STEP = survey.FPS, survey.SCALE, survey.STRIDE
TOTAL, GUARD = 4773, 6
SHEETS = [('review', 'sheet'), ('wide', 'wideSha'), ('detail', 'detailSha'), ('edges', 'edgesSha')]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def active():
    require(__debug__ and 110 not in excluded() and 110 in read(O/'status.json')['remaining']
            and not (P/'delivery/110.json').exists() and not (O/'110/captioned.mp4').exists()
            and not (P/'plans/110.json').exists()
            and not (P.parent/'shorts-dev-claude/records/110.json').exists()
            and not (D.parents[1]/'shorts-dev-claude/v1/output/110').exists(),
            '110 is no longer open for local candidate review')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode('ascii')).hexdigest()


def detail_marks(count, anchors):
    """Include every previous thumbnail time, both boundaries and the largest intervening gaps."""
    marks = {0, count-1, *anchors}
    require(count >= 12 and len(marks) <= 12 and min(marks) == 0 and max(marks) == count-1,
            'Invalid detail intervals')
    while len(marks) < 12:
        ordered = sorted(marks)
        a, b = max(zip(ordered, ordered[1:]), key=lambda pair: pair[1]-pair[0])
        marks.add((a+b)//2)
    return sorted(marks)


def window(item, prior, index):
    name = item['shot']
    first, end = item['frames']
    start, stop = item['leadFrames']
    require(type(first) is int and type(end) is int and
            0 <= start <= first-GUARD < first < end < end+GUARD <= stop <= TOTAL,
            'Missing boundary context')
    for old in prior:
        a, b = old['frames']
        require(0 <= a < b <= TOTAL and (first-GUARD >= b or end+GUARD <= a),
                (name, 'candidate or context overlaps prior footage', old))
    lo, hi, x, observed, cues = survey.PICKS[name]
    require((first, end) == (lo, hi) and item['nominalCount'] == end-first and
            item['nominalPtsBounds'] == [first*STEP, end*STEP] and
            [survey.frame_at(v) for v in item['seconds']] == [first, end] and
            item['proposedViewport'] == [x, 0, 1080, 1080] and item['confirmed'] is False and
            item['cues'] == cues, (name, 'changed candidate'))
    require(item['gapBefore'] == first-max(p['frames'][1] for p in prior if p['frames'][1] <= first)
            and item['gapAfter'] == min(p['frames'][0] for p in prior if p['frames'][0] >= end)-end,
            'Changed separation from earlier uses')
    anchors = item['anchors']
    require([a['index'] for a in anchors] == observed, 'Different thumbnail evidence')
    survey.crop_check(x, anchors)
    hints = []
    for a in anchors:
        t = index['times'][a['index']]
        require(t['pts'] == a['pts'] == a['frame']*STEP and first <= a['frame'] < end
                and t['t'] == a['seconds'] and survey.frame_at(t['t']) == a['frame'],
                (name, 'anchor moved'))
        boxes = {}
        for key, area in a['areas'].items():
            l, u, r, b = area['box']
            boxes[key] = [6*l-x, 6*u, 6*r-x, 6*b]
        hints.append(dict(index=a['index'], local=a['frame']-first, pts=a['pts'],
                          approximateCropBoxes=boxes))
    return dict(shot=name, cues=cues, confirmed=False, firstFrame=first, endExclusive=end,
                start=first/FPS, end=end/FPS, viewport=item['proposedViewport'],
                anchors=hints, expectedPts=list(range(first*STEP, end*STEP, STEP)),
                detailIndices=detail_marks(end-first, [a['local'] for a in hints]))


def prepare():
    """Read pinned metadata and hash the old sheet. Do not open or decode media."""
    require(__debug__ and sha(CANDIDATES) == CANDIDATES_SHA, 'Revisit the 110 candidate study')
    data = read(CANDIDATES)
    require(data['n'] == 110 and data['code'] == 'B58' and data['localReviewOnly'] is True and
            all(data[k] is False for k in ('decoded', 'sourceRehashed', 'continuousReview',
                'visualApproval', 'publicApproval', 'humanApproved', 'uploaded')), 'Review status')
    for name, value in data['inputs'].items():
        base = D if name.startswith(('review/', 'game/')) else P
        require(sha(base/name) == value, 'Changed input '+name)
    draft = survey.read(P/'drafts/110-pilot.json', survey.PLAN)
    lead = survey.read(P/draft['candidateFile'], draft['study'])
    info, = lead['gameCandidates']
    evidence = read(EVIDENCE)
    stream, = evidence['probe']['streams']
    recorded = data['source']
    require(recorded['id'] == draft['clip'] == info['id'] == evidence['id'] == survey.CLIP
            and info['sha256'] == evidence['sha256'] == recorded['recordedSha256'] == survey.SOURCE
            and info['evidence'] == sha(EVIDENCE) and evidence['name'] == SOURCE.name
            and evidence['publicUseConfirmed'] is False and recorded['sourceAudio'] is False
            and all(recorded[k] == evidence[k] for k in ('author', 'url', 'title', 'license'))
            and [stream['width'], stream['height']] == recorded['dimensions'] == [1920, 1080]
            and stream['codec_type'] == 'video' and stream['avg_frame_rate'] == '60/1'
            and survey.frame_at(evidence['probe']['format']['duration']) == TOTAL, 'Source identity')
    report = D/info['survey']
    index = read(report)
    image = report.with_suffix('.jpg')
    survey.check_sheet(index, image, lead['hashes'][image.as_posix()])
    prior, pins = survey.prior_ranges(lead['hashes'])
    require(prior == data['excluded'] and Counter(p['n'] for p in prior) == {24: 4, 85: 6}
            and all(data['inputs'][name] == sig for name, sig in pins.items()), 'Prior cuts changed')
    cuts = {}
    for item, search in zip(data['candidates'], info['searchWindows'], strict=True):
        name = item['shot']
        question = draft['gameCandidates'][name]
        require(search['shot'] == name and search['frames'] == item['leadFrames']
                and question['confirmed'] is False and question['clip'] == survey.CLIP and
                item['cues'] == [c['id'] for c in draft['lines'] if c['shot'] == name],
                'Wrong search bounds or cues')
        cut = window(item, prior, index)
        cut.update(observe=question['observe'], notes=data['notes'][name]['use'],
                   holds=data['notes'][name]['holds'])
        require(cut['holds'], 'Visual and narration checks are still pending')
        cuts[name] = cut
    require(list(cuts) == ['G1', 'G2'] and
            cuts['G1']['endExclusive']+2*GUARD <= cuts['G2']['firstFrame'] and
            len({pts for c in cuts.values() for pts in c['expectedPts']}) == 564,
            'Missing or overlapping candidates')
    return cuts


def video_stream(media):
    require(len(media.streams) == 1, 'Expected exactly one silent video stream')
    video, = media.streams
    require(video.type == 'video' and (video.width, video.height) == (1920, 1080)
            and video.time_base == Fraction(1, SCALE) and video.average_rate == video.base_rate == FPS,
            'Expected silent full HD, 60 fps on the original clock')
    return video


def check_packets(values):
    # Packet order can differ from display order. Validate the entire set,
    # then verify the original *decoded* order independently, without sorting.
    expected = list(range(0, TOTAL*STEP, STEP))
    require(len(values) == TOTAL and all(type(p) is int for p in values)
            and sorted(values) == expected, 'Unexpected or duplicate packet PTS')
    return dict(packetCount=TOTAL, firstPts=expected[0], lastPts=expected[-1],
                presentationSha=digest(expected), demuxOrderSha=digest(values))


def checked_frames(frames, expected):
    """Yield (local index, frame) with six context samples on each side."""
    require(len(expected) >= 12 and all(type(t) is int for t in expected)
            and expected[0] % STEP == 0 and all(y-x == STEP for x, y in zip(expected, expected[1:]))
            and expected[0] >= GUARD*STEP and expected[-1]+GUARD*STEP < TOTAL*STEP,
            'Invalid candidate clock')
    first = expected[0]-GUARD*STEP
    stop = expected[-1]+(GUARD+1)*STEP
    want = first
    for frame in frames:
        require(frame.time_base == Fraction(1, SCALE) and type(frame.pts) is int,
                'Missing PTS or altered clock')
        if want == first and frame.pts < first:
            continue
        require(frame.pts == want, f'Expected {want}, decoded {frame.pts}')
        yield (want-expected[0])//STEP, frame
        want += STEP
        if want == stop:
            return
    raise ValueError('Missing end of candidate or trailing context')


def save(page, path):
    buffer = BytesIO()
    page.save(buffer, format='JPEG', quality=94, subsampling=0)
    data = buffer.getvalue()
    if not path.exists():
        with path.open('xb') as target:
            target.write(data)
    require(sha(path) == sha256(data).hexdigest(), 'Keep existing contact sheet '+str(path))
    return sha(path)


def metadata(cut):
    return {k: v for k, v in cut.items() if k != 'expectedPts'}


def context_indices(count):
    return [*range(-GUARD, GUARD), *range(count-GUARD, count+GUARD)]


def duplicates(hashes):
    return [i for i in range(1, len(hashes)) if hashes[i] == hashes[i-1]]


def boundary_matches(handles, raw, pixels):
    before, after = handles[GUARD-1:GUARD+1]
    return {name: dict(full=h['full'] == raw[i], crop=h['crop'] == pixels[i])
            for name, h, i in [('entry', before, 0), ('exit', after, -1)]}


def inspect(media, video, cut, folder):
    from PIL import Image, ImageChops, ImageDraw, ImageStat

    expected, name = cut['expectedPts'], cut['shot']
    count = len(expected)
    x, y, w, h = cut['viewport']
    context = context_indices(count)
    grids = {'review': (18, 110, 110, count), 'wide': (3, 512, 288, 12),
             'detail': (3, 420, 420, 12), 'edges': (GUARD, 288, 162, len(context))}
    pages = {k: Image.new('RGB', (cols*width, (height+18)*((total+cols-1)//cols)), '#111d30')
             for k, (cols, width, height, total) in grids.items()}

    def paste(field, slot, picture, label, colour='white'):
        cols, width, height, _ = grids[field]
        u, v = slot % cols*width, slot//cols*(height+18)
        target = pages[field]
        target.paste(picture.resize((width, height), Image.Resampling.LANCZOS), (u, v))
        ImageDraw.Draw(target).text((u+2, v+height+1), label, fill=colour)

    pts, raw, pixels, handles, differences = [], [], [], [], []
    previous = None
    media.seek(max(0, expected[0]-GUARD*STEP-SCALE), stream=video, backward=True)
    for j, frame in checked_frames(media.decode(video), expected):
        full = frame.to_image()
        require(full.mode == 'RGB' and full.size == (1920, 1080), 'Native geometry changed')
        crop = full.crop((x, y, x+w, y+h))
        full_sha, crop_sha = (sha256(pic.tobytes()).hexdigest() for pic in (full, crop))
        small = full.convert('L').resize((96, 54), Image.Resampling.BOX)
        if previous is not None:
            delta = ImageStat.Stat(ImageChops.difference(previous, small)).mean[0]
            differences.append([j, round(delta, 5)])
        previous = small
        inside = 0 <= j < count
        label = f'{name} {j:+04}  PTS {frame.pts}  {frame.pts/SCALE:.4f}s'
        if j in context:
            paste('edges', context.index(j), full, ('IN  ' if inside else 'OUT  ')+label,
                  'white' if inside else '#ffce85')
        if not inside:
            handles.append(dict(local=j, pts=frame.pts, full=full_sha, crop=crop_sha))
            continue
        pts.append(frame.pts)
        raw.append(full_sha)
        pixels.append(crop_sha)
        paste('review', j, crop, f'{name} +{j:03}  {frame.pts}')
        if j in cut['detailIndices']:
            slot = cut['detailIndices'].index(j)
            paste('wide', slot, full, label)
            paste('detail', slot, crop, label)
    require(pts == expected and len(handles) == 2*GUARD, 'Incomplete decoded window')
    result = dict(**metadata(cut), pts=pts, pixels=pixels, fullFrameHashes=raw,
                  adjacentEqualCrops=duplicates(pixels), adjacentEqualFrames=duplicates(raw),
                  boundaryMatches=boundary_matches(handles, raw, pixels),
                  context=handles, edgeIndices=context, fullLumaDelta96x54=differences)
    for field, hashed in SHEETS:
        path = folder/f'{name}-{field}.jpg'
        result[field], result[hashed] = path.name, save(pages[field], path)
    return result


def verify(folder, identity, cuts):
    report = read(folder/'frames.json')
    shots = report['shots']
    require(all(report[k] == v for k, v in identity.items()) and set(shots) == set(cuts)
            and report['shotsSha'] == digest(shots), 'Changed inspection or method')
    for name, cut in cuts.items():
        row = shots[name]
        expected = cut['expectedPts']
        count = len(expected)
        require(all(row[k] == v for k, v in metadata(cut).items()) and row['pts'] == expected
                and row['confirmed'] is False, 'Candidate or PTS changed')
        for field, flag in [('pixels', 'adjacentEqualCrops'), ('fullFrameHashes', 'adjacentEqualFrames')]:
            require(len(row[field]) == count and row[flag] == duplicates(row[field])
                    and all(re.fullmatch('[0-9a-f]{64}', h) for h in row[field]), 'RGB record incomplete')
        require(row['edgeIndices'] == context_indices(count) and
                [v['local'] for v in row['context']] == [*range(-GUARD, 0), *range(count, count+GUARD)]
                and all(v['pts'] == expected[0]+v['local']*STEP and
                        all(re.fullmatch('[0-9a-f]{64}', v[k]) for k in ('full', 'crop'))
                        for v in row['context']), 'Missing context')
        require(row['boundaryMatches'] == boundary_matches(row['context'], row['fullFrameHashes'],
                row['pixels']) and [j for j, _ in row['fullLumaDelta96x54']] ==
                list(range(1-GUARD, count+GUARD)), 'Missing changes between neighbours')
        for field, hashed in SHEETS:
            require(row[field] == f'{name}-{field}.jpg' and sha(folder/row[field]) == row[hashed],
                    'Contact sheet changed')


def run(extract=False):
    cuts = prepare()
    for name, cut in cuts.items():
        print(name, 'nominal', cut['start'], cut['end'], len(cut['expectedPts']), cut['viewport'],
              flush=True)
    if not extract:
        return
    active()
    method = sha(Path(__file__))
    folder = BASE/('contact-'+method[:16])
    output = folder/'frames.json'
    with reserve('observations-110'):
        import av
        active()
        require(prepare() == cuts and method == sha(Path(__file__)), 'Changed while waiting')
        study = survey.check_record()
        require(sha(SOURCE) == survey.SOURCE, 'Different source pixels')
        with av.open(str(SOURCE)) as media:
            video = video_stream(media)
            clock = check_packets([p.pts for p in media.demux(video) if p.size])
        identity = dict(n=110, clip=survey.CLIP, source=survey.SOURCE, sourceRehashed=True,
                        evidence=sha(EVIDENCE), plan=survey.PLAN, survey=CANDIDATES_SHA,
                        method=method, inputs=study['inputs'], excluded=study['excluded'],
                        credit=study['credit'], pending=study['pending'], clock=clock,
                        scale=SCALE, rate=FPS, step=STEP, guardFrames=GUARD, sourceAudio=False,
                        dimensions=[1920, 1080], decoded=True, selected=False, confirmed=False,
                        localReviewOnly=True, continuousReview=False, continuousPlayback=False,
                        humanApproved=False, publicUseConfirmed=False, publicApproval=False,
                        visualApproval=False, uploaded=False, videoComplete=False,
                        rgbHash='SHA256 of RGB24 bytes before JPEG. pixels is the proposed viewport.',
                        difference='Mean absolute change from previous 96x54 luma sample by local index.',
                        edgeKey='OUT rows are context only. IN rows contain the first and last six frames.')
        if not output.exists():
            folder.mkdir(exist_ok=True, parents=True)
            with av.open(str(SOURCE)) as media:
                video = video_stream(media)
                video.thread_count = 2
                shots = {key: inspect(media, video, cut, folder) for key, cut in cuts.items()}
            active()
            require(sha(SOURCE) == survey.SOURCE and method == sha(Path(__file__)) and
                    prepare() == cuts, 'Changed while decoding')
            store(output, dict(**identity, shots=shots, shotsSha=digest(shots)))
        verify(folder, identity, cuts)
    print(output, sha(output), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', action='store_true', help='Decode review windows inside reserve')
    run(parser.parse_args().extract)
