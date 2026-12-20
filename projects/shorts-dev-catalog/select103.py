"""Select three silent flight excerpts for local inspection. No retiming or PTS repair."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from ascent103 import check_source, destination, key, lead, source
from series import P, Q, read, reserve, sha, store

BASE = Q / '103'
CONTACTS = BASE / 'ascent-0965ffab0d7d16b4/contacts.json'
PLAN = P / 'drafts/103-pilot.json'
SURVEY_SHA = '6e38079f227cd24e10d126496ef5a27ff2f1809b52b8197d42792b223a51f659'
PLAN_SHA = 'aba0ddee5ad9d116574f74c911f0898e5a8dc64e293d801ef9fef0a8ce0253fa'
INDEX_SHA = 'd9b0f9c11e3c453ab34c43b873ece571b2ad6f5316bc1f4089120c096ebdfc8f'
FPS, SCALE, STEP, GUARD = 30, 90000, 3000, 5
# Position and size in the actual 1920x1080 recording. Exclude the persistent
# grey panel ending near y=145, the top instrument and the dial below y=890.
VIEW = [600, 160, 720, 720]
# Each tuple gives the survey page, zero-based decoded offset and exclusive stop.
CUTS = {'G1': (151, 117, 222), 'G2': (201, 114, 204), 'G3': (238, 90, 210)}
NOTES = {
    'G1': '154.0~154.5초 표본에서 발사대와 기체가 벌어진다. 154.7초의 시각 오류를 넘겨 흰 분사와 파란 하늘, 탑이 내려가는 상승 직후를 쓴다. 최초 이탈 순간은 포함하지 않는다.',
    'G2': '기체 오른쪽 같은 세로선에서 위쪽 남색과 지평선 위 파랑을 함께 본다. 208초 부근의 중복 시각과 이웃을 빼기 위해 원래 탐색 범위보다 0.2초 일찍 시작한다.',
    'G3': '기울어지는 기체, 위쪽 검은 하늘과 아래 푸른 띠가 동시에 남는다. 기체 분리와 지도 전환 전이다.',
}
OTHER_PAGES = {
    174: '이미 바다 위를 지나며 상단이 어두워지기 시작한 중간 단계다.',
    224: '225~228.5초 표본의 왼쪽 위에 인물 안내창이 나타난다.',
    264: '상단 안내, 기체 분리와 지도로 바뀌는 장면이 섞인다.',
}
# Two tentative sample points in native pixels, to the right of the vehicle.
LOWER_Y = {'G1': 365, 'G2': 505, 'G3': 660}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit_page(page):
    raw = page['decodedPts']
    base = page['start'] * SCALE
    require(page['stop'] == page['start'] + 12 and len(raw) == page['decoded'] == 360,
            'Incomplete survey page')
    require(all(type(t) is int and base <= t < base + 12*SCALE and t % STEP == 0 for t in raw),
            'Invalid source timestamp')
    # Sorted order is used only to reproduce the packet statistics of survey103.
    # The actual excerpt below always keeps decode order.
    ordered = sorted(raw)
    gaps = [[i, (b-a)//STEP] for i, (a, b) in enumerate(zip(ordered, ordered[1:]), 1)
            if b-a != STEP]
    shifted = [[i, t] for i, t in enumerate(raw) if t != base + i*STEP]
    require(gaps == page['intervals'] and shifted == page['offGrid'], 'Survey anomalies changed')
    require([pair[0] for pair in page['ptsRgb']] == raw[::15], 'RGB sample timing changed')


def window(page, first, stop):
    """Use the original samples, including context on both sides of the interval."""
    raw = page['decodedPts']
    require(3*FPS <= stop-first <= 4*FPS and GUARD <= first and stop+GUARD <= len(raw),
            'Bad excerpt length or missing handles')
    left = page['start'] * SCALE + first*STEP
    right = page['start'] * SCALE + stop*STEP
    padded = raw[first-GUARD:stop+GUARD]
    unique = Counter(raw)
    require(padded == list(range(left-GUARD*STEP, right+GUARD*STEP, STEP))
            and all(unique[t] == 1 for t in padded), 'Discontinuous or repeated PTS in/near excerpt')
    return raw[first:stop]


def prepare():
    require(__debug__, 'Run without -O so source checks remain active')
    require(sha(CONTACTS) == SURVEY_SHA and sha(PLAN) == PLAN_SHA, 'Review changed inputs')
    data, draft = read(CONTACTS), read(PLAN)
    proof = check_source()
    require(proof['id'] == draft['clip'] == key and data['lead'] == sha(lead)
            and data['method'] == sha(P/'survey103.py'), 'Source or method mismatch')
    pins = read(lead)['sha256ByPath']
    for name in ('game.mp4', 'evidence.json'):
        original, staged = source/name, destination/name
        # check_source has already verified the sibling files against the original lead.
        expected = pins[original.as_posix()]
        require(not staged.samefile(original) and sha(staged) == expected, 'Staged copy changed: ' + name)
    require(data['source'] == proof['sha256'] and data['scale'] == SCALE
            and data['indexSha'] == INDEX_SHA and data['packetCount'] == 21365, 'Unexpected video clock')
    pages = data['pages']
    require([p['start'] for p in pages] == [151, 174, 201, 224, 238, 264], 'Missing survey pages')
    survey = {}
    for p in pages:
        require(sha(CONTACTS.parent/p['path']) == p['sha256'], 'Changed contact sheet')
        audit_page(p)
        survey[p['start']] = p
    shots = {}
    for name, (start, first, stop) in CUTS.items():
        page = survey[start]
        stamps = window(page, first, stop)
        anchors = [[t, h] for t, h in page['ptsRgb'] if t in stamps]
        require(len(anchors) >= 6, 'Insufficient survey anchors')
        shots[name] = dict(page=start, firstOffset=first, stopOffset=stop,
                           firstFrame=stamps[0]//STEP, endExclusive=stamps[-1]//STEP+1,
                           start=stamps[0]/SCALE, end=(stamps[-1]+STEP)/SCALE,
                           requested=draft['gameCandidates'][name]['rangeSeconds'],
                           pts=stamps, anchors=anchors, viewport=VIEW, notes=NOTES[name],
                           probes=[[1180, 230], [1180, LOWER_Y[name]]])
    return shots


def checked_frames(frames, pts):
    """Do not drop, sort, or fill an unexpected decoded frame at either boundary."""
    left = pts[0] - GUARD*STEP
    stop = pts[-1] + (GUARD+1)*STEP
    expected = left
    for frame in frames:
        t = frame.pts
        require(type(t) is int, 'Missing frame timestamp')
        if expected == left and t < left:
            continue
        require(t == expected, f'Expected timestamp {expected}, decoded {t}')
        if pts[0] <= t <= pts[-1]:
            yield frame
        expected += STEP
        if expected == stop:
            return
    raise ValueError('Decoder stopped before the trailing guard')


def save_sheet(sheet, path):
    buf = BytesIO()
    sheet.save(buf, format='JPEG', quality=94, subsampling=0)
    binary = buf.getvalue()
    if not path.exists():
        with path.open('xb') as f:
            f.write(binary)
    digest = sha256(binary).hexdigest()
    require(sha(path) == digest, 'Preserve existing sheet: ' + str(path))
    return digest


def inspect_shot(movie, video, name, cut, folder):
    from PIL import Image, ImageDraw, ImageStat

    pts = cut['pts']
    anchors = dict(cut['anchors'])
    x, y, w, h = cut['viewport']
    # Each of the 30 fps frames appears once, in order. The wide sheet preserves
    # the unmasked HUD and margins for detecting camera cuts or intruding UI.
    indices = [i*(len(pts)-1)//11 for i in range(12)]
    all_views = Image.new('RGB', (10*160, ((len(pts)+9)//10)*176))
    wide = Image.new('RGB', (3*512, 4*304))
    detail = Image.new('RGB', (3*384, 4*400))
    pixels, raw, colors = [], [], []
    movie.seek((cut['page']-2)*SCALE, stream=video, backward=True)
    for j, frame in enumerate(checked_frames(movie.decode(video), pts)):
        full = frame.to_image()
        require(full.mode == 'RGB' and full.size == (1920, 1080), 'Source format changed')
        digest = sha256(full.tobytes()).hexdigest()
        if frame.pts in anchors:
            require(digest == anchors[frame.pts], f'{name} RGB mismatch at {frame.pts}')
        crop = full.crop((x, y, x+w, y+h))
        raw.append(digest)
        pixels.append(sha256(crop.tobytes()).hexdigest())
        colors.append([list(ImageStat.Stat(full.crop((u-4, v-4, u+5, v+5))).median)
                       for u, v in cut['probes']])
        label = f'{name} +{j:03} {frame.pts/SCALE:.3f}s'
        pos = (160*(j % 10), 176*(j//10))
        all_views.paste(crop.resize((160, 160), Image.Resampling.LANCZOS), pos)
        ImageDraw.Draw(all_views).text((pos[0]+2, pos[1]+160), label, fill='white')
        if j in indices:
            i = indices.index(j)
            for grid, image, width, height in ((wide, full, 512, 288), (detail, crop, 384, 384)):
                u, v = width*(i % 3), (height+16)*(i//3)
                grid.paste(image.resize((width, height), Image.Resampling.LANCZOS), (u, v))
                ImageDraw.Draw(grid).text((u+2, v+height), label, fill='white')
    require(len(raw) == len(pts), 'Incomplete inspection')
    record = dict(**cut, detailIndices=indices, fullFrameHashes=raw, pixels=pixels,
                  probeMedian9x9=colors, adjacentEqualCrops=[i for i in range(1, len(pixels))
                  if pixels[i] == pixels[i-1]])
    for grid, field, hashed in ((all_views, 'review', 'sheet'), (wide, 'wide', 'wideSha'),
                                (detail, 'detail', 'detailSha')):
        dest = folder/f'{name}-{field}.jpg'
        record[field], record[hashed] = dest.name, save_sheet(grid, dest)
    return record


def verify_output(folder, identity, cuts):
    evidence = read(folder/'frames.json')
    require(all(evidence[k] == v for k, v in identity.items())
            and set(evidence['shots']) == set(cuts), 'Different review inputs')
    for name, cut in cuts.items():
        shot = evidence['shots'][name]
        require(all(shot[k] == v for k, v in cut.items()), 'Different shot plan')
        require(all(len(shot[k]) == len(cut['pts']) for k in ('pixels', 'fullFrameHashes', 'probeMedian9x9')),
                'Incomplete RGB records')
        for t, digest in cut['anchors']:
            require(shot['fullFrameHashes'][cut['pts'].index(t)] == digest, 'RGB anchor changed')
        for field, hashed in (('review', 'sheet'), ('wide', 'wideSha'), ('detail', 'detailSha')):
            require(shot[field] == f'{name}-{field}.jpg' and sha(folder/shot[field]) == shot[hashed],
                    'Review sheet changed')


def run(extract=False):
    cuts = prepare()
    for name, cut in cuts.items():
        print(name, cut['start'], cut['end'], len(cut['pts']), 'frames at 30 fps',
              len(cut['anchors']), 'RGB anchors', flush=True)
    if not extract:
        return
    method = sha(Path(__file__))
    folder = BASE/('contact-' + method[:16])
    output = folder/'frames.json'
    identity = dict(source=read(CONTACTS)['source'], survey=SURVEY_SHA, plan=PLAN_SHA,
                    method=method, scale=SCALE, rate=FPS, step=STEP, guardFrames=GUARD,
                    excludedPages={str(k): v for k, v in OTHER_PAGES.items()},
                    selected=False, continuousPlayback=False, publicUseConfirmed=False,
                    localReviewOnly=True, videoComplete=False)
    if not output.exists():
        with reserve('observations-103'):
            import av
            require(prepare() == cuts and sha(Path(__file__)) == method, 'Inputs changed while waiting')
            if not output.exists():
                folder.mkdir(exist_ok=True)
                with av.open(str(destination/'game.mp4')) as media:
                    video, = media.streams
                    require(video.type == 'video' and (video.width, video.height) == (1920, 1080)
                            and video.start_time == 0 and video.average_rate == FPS
                            and video.time_base == Fraction(1, SCALE), 'Source clock changed')
                    video.thread_count = 2
                    shots = {name: inspect_shot(media, video, name, cut, folder)
                             for name, cut in cuts.items()}
                store(output, dict(**identity, shots=shots))
    verify_output(folder, identity, cuts)
    print(output, sha(output))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', action='store_true', help='Decode and inspect under reserve')
    run(parser.parse_args().extract)
