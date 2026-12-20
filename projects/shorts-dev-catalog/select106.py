"""106 Leaper candidate checks. Only --extract decodes, under the project guard."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re

import survey106 as survey
from series import P, Q, read, reserve, sha, store


BASE = Q/'106'
STUDY = P/'trials/106-contact-study.json'
STUDY_SHA = 'f8ae68d5bfdfdfa4a90edd6dc6b8e5a8e599295240f8b6fda81ae6ed24340e00'
CONTACTS = BASE/'leaper-89fc05c3df31874c/contacts.json'
DRAFT = P/'drafts/106-pilot.json'
SCALE, GUARD = 1000, 6
CUES = {'G1': [1, 2], 'G2': [35], 'G3': [56, 57, 58]}
FLAGS = dict(selected=False, publicUseConfirmed=False, localReviewOnly=True, humanApproved=False,
             continuousPlayback=False, originalActionsVerified=False, videoComplete=False)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def audit(contact):
    """Verify the saved demux clock and every overview image before using a window."""
    pts = contact['packetPts']
    require(len(pts) == contact['packetCount'] == 15854 and contact['scale'] == SCALE and
            contact['indexSha'] == survey.digest(pts) == survey.PTS_SHA, 'Changed source clock')
    require(Counter(b-a for a, b in zip(pts, pts[1:])) == {16: 5020, 17: 10833},
            'Unexpected PTS spacing')
    require(len(contact['pages']) == 5, 'Incomplete survey')
    samples = []
    for i, page in enumerate(contact['pages']):
        require(page['path'] == f'leaper-{i+1:02d}.jpg' and
                sha(CONTACTS.parent/page['path']) == page['sha256'], 'Survey image changed')
        require(page['firstTargetSecond'] == len(samples) == i*survey.PER_PAGE,
                'Out of order survey')
        samples.extend(page['ptsRgb'])
    ticks = [t for t, h in samples if re.fullmatch('[0-9a-f]{64}', h)]
    require(len(ticks) == len(samples) == 265 and
            ticks == [survey.nearest(pts, t) for t in range(0, contact['durationTicks'], SCALE)]
            and survey.digest(ticks) == contact['sampleSha'] == survey.SAMPLE_SHA,
            'Missing or mistimed RGB anchors')
    return samples


def window(pts, samples, candidate):
    a, b = candidate['first'], candidate['stop']
    require(type(a) is int and type(b) is int and GUARD <= a < b <= len(pts)-GUARD,
            'Bad interval or missing guard frames')
    guarded = pts[a-GUARD:b+GUARD]
    require(all(type(t) is int for t in guarded) and
            all(y-x in (16, 17) for x, y in zip(guarded, guarded[1:])), 'Missing or repeated PTS')
    require([pts[a], pts[b-1], pts[b]] == [candidate[k] for k in ('startPts', 'lastPts', 'stopPts')],
            'Changed exclusive bounds')
    anchors = [[t, h] for t, h in samples if pts[a] <= t < pts[b]]
    require(len(anchors) >= 3 and [t for t, _ in anchors] == candidate['anchorPts']
            and all(t in guarded for t, _ in anchors), 'Missing in-window survey samples')
    x, y, w, h = candidate['viewport']
    require(all(type(n) is int and n % 2 == 0 for n in (x, y, w, h)) and
            x >= 0 and y >= 0 and w == h > 0 and x+w <= 1920 and y+h <= 1080, 'Invalid crop')
    return dict(**candidate, firstFrame=a, endExclusive=b, start=pts[a]/SCALE, end=pts[b]/SCALE,
                pts=pts[a:b], before=guarded[:GUARD], after=guarded[-GUARD:], anchors=anchors,
                detailIndices=[j*(b-a-1)//11 for j in range(12)])


def prepare():
    require(__debug__, 'Run with assertions enabled')
    require(sha(STUDY) == STUDY_SHA, 'Contact study changed')
    study = read(STUDY)
    require(sha(CONTACTS) == study['survey'] and BASE/study['overview'] == CONTACTS and
            sha(DRAFT) == study['draft'] and sha(P/'survey106.py') == study['surveyMethod'] and
            sha(P/'trials/106-reference-listening.json') == study['reference'], 'Inputs changed')
    contact, draft = read(CONTACTS), read(DRAFT)
    require(contact['source'] == study['source']['sha256'] == survey.source() and
            read(survey.EVIDENCE) == study['source'] and contact['method'] == study['surveyMethod']
            and contact['lead'] == study['candidate'] == draft['study'] == survey.LEAD_SHA
            and contact['evidence'] == study['media'] == survey.EVIDENCE_SHA
            and contact['clip'] == draft['clip'] == study['clip'] == survey.CLIP,
            'Different source recording or origin')
    require(all(contact[k] == v for k, v in study['clock'].items()) and
            all(study[k] is v for k, v in FLAGS.items()), 'Clock or review scope changed')
    require(all(not draft['gameCandidates'][k]['confirmed'] and
                [r['id'] for r in draft['lines'] if r['shot'] == k] == v for k, v in CUES.items()),
            'Unexpected game cues')
    require(not any(read(p).get('clip') == survey.CLIP for p in (P/'plans').glob('*.json')
                    if p.stem != '106'), 'Recording reused in another plan')
    samples = audit(contact)
    candidates = study['studyWindows']
    require([(r['shot'], r['cues']) for r in candidates] == list(CUES.items()), 'Unmatched cue')
    cuts = {c['shot']: window(contact['packetPts'], samples, c) for c in candidates}
    all_pts = [t for cut in cuts.values() for t in cut['pts']]
    require(len(all_pts) == len(set(all_pts)), 'Overlapping excerpts')
    return cuts


def checked_frames(frames, cut):
    """Allow seek preroll, then require exact decode order through the trailing guard."""
    expected = cut['before']+cut['pts']+cut['after']
    index = 0
    for frame in frames:
        require(frame.time_base == Fraction(1, SCALE) and type(frame.pts) is int, 'Bad video clock')
        if index == 0 and frame.pts < expected[0]:
            continue
        require(frame.pts == expected[index], f'Expected {expected[index]}, got {frame.pts}')
        if GUARD <= index < len(expected)-GUARD:
            yield frame
        index += 1
        if index == len(expected):
            return
    raise ValueError('Missing end of excerpt or trailing guard')


def save(image, path):
    buffer = BytesIO()
    image.save(buffer, format='JPEG', quality=94, subsampling=0)
    data = buffer.getvalue()
    if not path.exists():
        with path.open('xb') as target:
            target.write(data)
    digest = sha256(data).hexdigest()
    require(sha(path) == digest, f'Preserving different existing image {path}')
    return digest


SHEETS = (('review', 'sheet'), ('wide', 'wideSha'), ('detail', 'detailSha'))


def inspect(media, video, cut, folder):
    from PIL import Image, ImageDraw

    name = cut['shot']
    x, y, w, h = cut['viewport']
    anchors = dict(cut['anchors'])
    raw, pixels = [], []
    # One small square per input frame plus corresponding wide and detail views
    # at both endpoints and ten interior positions. Labels sit outside the image.
    grids = {'review': (18, 112, 112, len(cut['pts'])), 'wide': (3, 512, 288, 12),
             'detail': (3, 432, 432, 12)}
    sheets = {field: Image.new('RGB', (cols*width, (height+16)*((count+cols-1)//cols)), '#101722')
              for field, (cols, width, height, count) in grids.items()}

    def paste(field, item, picture, label):
        cols, width, height, _ = grids[field]
        u, v = item % cols*width, item//cols*(height+16)
        target = sheets[field]
        target.paste(picture.resize((width, height), Image.Resampling.LANCZOS), (u, v))
        ImageDraw.Draw(target).text((u+2, v+height), label, fill='white')

    media.seek(max(0, cut['before'][0]-SCALE), stream=video, backward=True)
    for i, frame in enumerate(checked_frames(media.decode(video), cut)):
        full = frame.to_image()
        require(full.size == (1920, 1080) and full.mode == 'RGB', 'Source geometry changed')
        digest = sha256(full.tobytes()).hexdigest()
        if frame.pts in anchors:
            require(digest == anchors[frame.pts], f'{name} RGB mismatch at {frame.pts}')
        view = full.crop((x, y, x+w, y+h))
        raw.append(digest)
        pixels.append(sha256(view.tobytes()).hexdigest())
        label = f'{name} +{i:03} {frame.pts}ms'
        paste('review', i, view, label)
        if i in cut['detailIndices']:
            mark = cut['detailIndices'].index(i)
            paste('wide', mark, full, label)
            paste('detail', mark, view, label)
    require(len(raw) == len(cut['pts']), 'Incomplete excerpt')
    shot = dict(**cut, fullFrameHashes=raw, pixels=pixels,
                adjacentEqualCrops=[j for j in range(1, len(raw)) if pixels[j-1] == pixels[j]])
    for field, hashed in SHEETS:
        path = folder/f'{name}-{field}.jpg'
        shot[field], shot[hashed] = path.name, save(sheets[field], path)
    return shot


def verify(folder, identity, cuts):
    record = read(folder/'frames.json')
    shots = record['shots']
    require(all(record[k] == v for k, v in identity.items()) and set(shots) == set(cuts)
            and survey.digest(shots) == record['shotsSha'], 'Changed inspection')
    for name, cut in cuts.items():
        shot = shots[name]
        require(all(shot[k] == v for k, v in cut.items()), 'Different observation window')
        for field in ('fullFrameHashes', 'pixels'):
            require(len(shot[field]) == len(cut['pts']) and
                    all(re.fullmatch('[0-9a-f]{64}', h) for h in shot[field]), 'Incomplete hashes')
        for t, h in cut['anchors']:
            require(shot['fullFrameHashes'][cut['pts'].index(t)] == h, 'Survey mismatch')
        for field, hashed in SHEETS:
            require(shot[field] == f'{name}-{field}.jpg' and sha(folder/shot[field]) == shot[hashed],
                    'Inspection sheet changed')


def run(extract=False):
    cuts = prepare()
    for name, cut in cuts.items():
        print(name, cut['start'], cut['end'], len(cut['pts']), 'frames',
              len(cut['anchors']), 'RGB anchors', flush=True)
    if not extract:
        return
    survey.active()
    method = sha(Path(__file__))
    folder = BASE/('contact-'+method[:16])
    output = folder/'frames.json'
    study = read(STUDY)
    identity = dict(**FLAGS, method=method, study=STUDY_SHA, survey=study['survey'], plan=study['draft'],
                    source=study['source']['sha256'], evidence=study['media'], scale=SCALE,
                    guardFrames=GUARD, viewportFormat='x y width height in original pixels',
                    rgbHash='SHA256 RGB24 row-major before JPEG, fullFrameHashes original, pixels crop')
    if not output.exists():
        with reserve('observations-106'):
            survey.active()
            require(sha(Path(__file__)) == method and prepare() == cuts, 'Changed during wait')
            if not output.exists():
                clock, pts, _ = survey.timing()
                require(pts == read(CONTACTS)['packetPts'] and
                        all(clock[k] == v for k, v in study['clock'].items()), 'Changed demux clock')
                folder.mkdir(exist_ok=True)
                with survey.av.open(str(survey.SOURCE)) as media:
                    video = survey.stream(media)
                    video.thread_count = 2
                    shots = {name: inspect(media, video, cut, folder) for name, cut in cuts.items()}
                survey.active()
                require(sha(Path(__file__)) == method and prepare() == cuts, 'Changed during decode')
                store(output, dict(**identity, shots=shots, shotsSha=survey.digest(shots)))
    verify(folder, identity, cuts)
    print(output, sha(output), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', action='store_true', help='Decode only under reserve')
    run(parser.parse_args().extract)
