"""Survey the pinned Leaper recording by packet PTS. Only --survey decodes video."""
import argparse
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import av

from production_scope import excluded
from series import D, O, P, Q, read, reserve, sha, store


CLIP = 'uTkS3WUUzvs'
SOURCE = D/'game'/CLIP/'game.mp4'
EVIDENCE = SOURCE.with_name('evidence.json')
LEAD = P/'trials/106-game-candidates.json'
EVIDENCE_SHA = '1b518f95d2eef861492aeec5985643a88f6e92768a6a304ee613925ce843722a'
LEAD_SHA = 'eeaccf327a269d923d1eec6b888d2a94f110297aae4ed8007c1f9380f0efcb28'
PTS_SHA = '8070a2c36a03be027ae17507b49b179f5a655c77d5cd91e060409336ff016a68'
SAMPLE_SHA = 'f7d9b3d181ae3dac3e142d982d8134f30953f7a0acc66eae45fb389732e40e6b'
SCALE = 1000
COLS, ROWS = 6, 9
PER_PAGE = COLS * ROWS
WIDTH, HEIGHT, LABEL = 304, 171, 21


def source():
    assert sha(LEAD) == LEAD_SHA and sha(EVIDENCE) == EVIDENCE_SHA
    evidence, lead = read(EVIDENCE), read(LEAD)
    first = lead['candidates'][0]
    assert evidence['id'] == lead['preferred'] == first['id'] == CLIP
    assert first['metadata'] == sha(Q/'leads/106'/(CLIP+'.json'))
    assert all(first[k] == evidence[k] for k in ('url', 'author', 'title', 'license'))
    assert evidence['name'] == SOURCE.name and not evidence['publicUseConfirmed']
    assert sha(SOURCE) == evidence['sha256']
    return evidence['sha256']


def active():
    assert 106 in read(O/'status.json')['remaining'] and 106 not in excluded()
    assert not (P/'delivery/106.json').exists() and not (O/'106/captioned.mp4').exists()
    assert not (P.parent/'shorts-dev-claude/records/106.json').exists()
    assert not (D.parents[1]/'shorts-dev-claude/v1/output/106').exists()


def digest(values):
    return sha256(json.dumps(values, separators=(',', ':')).encode('ascii')).hexdigest()


def stream(media):
    video, = media.streams
    assert video.type == 'video' and video.codec_context.name == 'vp9'
    assert (video.width, video.height) == (1920, 1080)
    assert video.time_base == Fraction(1, SCALE) and video.start_time == 0
    assert video.duration == 264497
    return video


def nearest(pts, target):
    right = bisect_left(pts, target)
    if right == len(pts) or (right and target-pts[right-1] <= pts[right]-target):
        return pts[right-1]
    return pts[right]


def timing():
    # Index the original presentation clock. Packet duration is zero for some packets.
    with av.open(str(SOURCE)) as media:
        video = stream(media)
        duration = video.duration
        packets = [(p.pts, p.duration) for p in media.demux(video) if p.size]
    pts = [t for t, _ in packets]
    assert len(pts) == 15854 and digest(pts) == PTS_SHA
    steps = Counter(b-a for a, b in zip(pts, pts[1:]))
    assert steps == {16: 5020, 17: 10833}
    targets = range(0, duration, SCALE)
    samples = [nearest(pts, t) for t in targets]
    assert len(samples) == len(set(samples)) == 265 and digest(samples) == SAMPLE_SHA
    clock = dict(scale=SCALE, durationTicks=duration, packetCount=len(pts),
                 firstPts=pts[0], lastPts=pts[-1], indexSha=PTS_SHA,
                 deltaCounts={str(k): v for k, v in steps.items()},
                 zeroDurationPackets=sum(d == 0 for _, d in packets),
                 selection='Nearest PTS to each whole second, earlier on ties',
                 sampleCount=len(samples), sampleSha=SAMPLE_SHA,
                 maxErrorTicks=max(abs(s-t) for s, t in zip(samples, targets)))
    return clock, pts, samples


def pages(pts, samples):
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.load_default(size=15)
    selected = set(samples)
    result = []
    with av.open(str(SOURCE)) as media:
        video = stream(media)
        video.thread_count = 2
        count = 0
        for number, frame in enumerate(media.decode(video)):
            assert frame.time_base == video.time_base and frame.pts == pts[number]
            count += 1
            if frame.pts not in selected:
                continue
            cell = len(result) % PER_PAGE
            if cell == 0:
                page = Image.new('RGB', (WIDTH*COLS, (HEIGHT+LABEL)*ROWS), '#101722')
                draw = ImageDraw.Draw(page)
            assert frame.pts == samples[len(result)]
            rgb = frame.to_image()
            assert rgb.mode == 'RGB' and rgb.size == (1920, 1080)
            x, y = cell % COLS * WIDTH, cell // COLS * (HEIGHT+LABEL)
            page.paste(rgb.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS), (x, y))
            second, ms = divmod(frame.pts, SCALE)
            label = f'{second//60:02d}:{second%60:02d}.{ms:03d}    PTS {frame.pts}'
            draw.text((x+5, y+HEIGHT+1), label, fill='white', font=font)
            result.append([frame.pts, sha256(rgb.tobytes()).hexdigest()])
            if cell == PER_PAGE-1 or len(result) == len(samples):
                data = BytesIO()
                page.save(data, format='JPEG', quality=93, subsampling=0)
                start = len(result)-cell-1
                yield start, result[start:], data.getvalue()
        assert count == len(pts) and len(result) == len(samples)


def verify(record, expected, samples):
    info = read(record)
    assert all(info[k] == v for k, v in expected.items())
    assert len(info['pages']) == 5
    for i, page in enumerate(info['pages']):
        start = i*PER_PAGE
        assert page['path'] == f'leaper-{i+1:02d}.jpg' and page['firstTargetSecond'] == start
        assert sha(record.parent/page['path']) == page['sha256']
        assert [t for t, h in page['ptsRgb'] if len(h) == 64] == samples[start:start+PER_PAGE]
    print(record, sha(record), flush=True)


def survey():
    method = sha(Path(__file__))
    folder = Q/'106'/('leaper-'+method[:16])
    record = folder/'contacts.json'
    active()
    with reserve('game-observation-106'):
        active()
        fingerprint = source()
        clock, pts, samples = timing()
        expected = dict(**clock, source=fingerprint, evidence=EVIDENCE_SHA, lead=LEAD_SHA,
                        clip=CLIP, method=method, columns=COLS, rows=ROWS, packetPts=pts,
                        rgbHash='SHA256 of original 1920x1080 RGB24 bytes',
                        publicUseConfirmed=False, selected=False, continuousPlayback=False,
                        humanApproved=False, videoComplete=False)
        if record.exists():
            verify(record, expected, samples)
            return
        folder.mkdir(parents=True, exist_ok=True)
        sheets = []
        for start, pics, data in pages(pts, samples):
            dest = folder/f'leaper-{len(sheets)+1:02d}.jpg'
            # Resume incomplete runs only when any surviving pages match exactly.
            if not dest.exists():
                with dest.open('xb') as output:
                    output.write(data)
            checksum = sha256(data).hexdigest()
            assert sha(dest) == checksum
            sheets.append(dict(path=dest.name, sha256=checksum, firstTargetSecond=start, ptsRgb=pics))
            print(dest, len(pics), checksum, flush=True)
        assert len(sheets) == 5 and sha(Path(__file__)) == method and source() == fingerprint
        store(record, dict(**expected, pages=sheets))
        verify(record, expected, samples)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--survey', action='store_true', help='decode under the series resource guard')
    if parser.parse_args().survey:
        survey()
    else:
        print(source(), json.dumps(timing()[0], sort_keys=True))
