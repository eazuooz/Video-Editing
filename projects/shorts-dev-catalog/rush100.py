"""Mail van gameplay panels. Only --render may decode or write anything."""
import argparse
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import cue100 as cue
import timing100 as cadence
import vanfocus100 as focus
from production_scope import excluded
from series import D, O, P, Q, W, read, reserve, sha, store

BASE = Q/'100'
GATE = P/'trials/100-voice-gate.json'
PLAN = P/'plans/100.json'
STUDY = P/'trials/100-game-study.json'
CONTACT = BASE/'contact-11fe706e77afbdbf/frames.json'
FOCUS = BASE/'focus-5d8df2ba5c791a28/report.json'
INPUTS = P/'trials/100-observation-inputs.json'
CONTACT_SHA = '6f2b9e947dd267782854af5bcd3eca6ad8a220168fec38aea5b45ed2eaf8a98f'
FOCUS_SHA = 'f001e67bd19095ede7bc34556bdb7a55c94927b95997a68c54988df665fbea28'
METHOD = Path(__file__).resolve()


def locations():
    key = sha256((sha(GATE)+sha(METHOD)).encode('ascii')).hexdigest()[:16]
    name = 'rush100-'+key
    return W/name, BASE/(name+'.json')


def check_gate(gate, job, timing_sha, plan_sha, voice_sha):
    if (gate['n'] != 100 or gate['timing'] != timing_sha
            or gate['plan'] != plan_sha or job['plan'] != plan_sha
            or gate['voice'] != voice_sha or job['voice'] != voice_sha
            or gate.get('holds') or gate.get('reviewed', list(range(1, 71))) != list(range(1, 71))
            or any(gate[k] != job[k] for k in ('audit', 'scoreSha') if k in gate)):
        raise ValueError('Voice gate does not match the 100 plan, timing and recording')


def layout(plan, job, limits):
    """Assemble and validate the entire output index without touching pixels."""
    if (plan['n'] != 100 or plan['status'] != 'locked' or job['shortages']
            or (job['gameFrames'], job['uniqueGameFrames']) != (1632, 816)
            or len(plan['lines']) != 70 or set(plan['gameShots']) != set(cue.GAMES)
            or set(limits['shots']) != set(cue.GAMES)):
        raise ValueError('Expected eight locked windows and a complete timeline')
    rows, shots, pts = [], [], set()
    frame = 0
    for i, (line, c) in enumerate(zip(plan['lines'], job['cues'], strict=True), 1):
        name = line['shot']
        if (i != c['id'] or i != line['id'] or name != c['shot'] or c['start'] != frame
                or type(c['count']) is not int or c['count'] <= 0):
            raise ValueError((i, 'cue order or cut changed'))
        frame += c['count']
        if name not in cue.GAMES:
            if not name.startswith('D') or 'sourcePts' in c:
                raise ValueError((i, 'unexpected game footage'))
            continue
        shots.append(name)
        take = plan['gameShots'][name]
        raw = limits['shots'][name]
        clock = cue.timeline_clips(name, take, limits)
        if (take['clip'] != plan['clip'] or not take['localScopeChecked']
                or take['sourceAudio'] is not False or c['scale'] != '1/1000'
                or c['count'] != len(clock) or c['sourcePts'] != clock
                or raw['viewport'] != [420, 0, 1080, 1080] or pts.intersection(clock)):
            raise ValueError((name, 'source, audio, overlap or cadence mismatch'))
        pts.update(clock)
        for j, stamp in enumerate(raw['pts']):
            box = list(focus.box_for(100, name, j))
            l, t, r, b = box
            if (not 0 <= l < r <= 1920 or not 0 <= t < b <= 1080
                    or (r-l)*22 != (b-t)*41 or focus.upper[name] != (0, 0, 1920, 1080)):
                raise ValueError((name, j, 'inset or wide framing changed'))
            for f in (c['start']+2*j, c['start']+2*j+1):
                rows.append(dict(shot=name, id=i, frame=f, sourcePts=stamp,
                                 sourceIndex=j, detailBox=box, file=f'{f:06}.jpg'))
    if (tuple(shots) != cue.GAMES or frame != job['frames'] or len(pts) != 816
            or len(rows) != 1632 or frame-len(rows) != job['engineFrames']):
        raise ValueError('Missing or repeated insert')
    return rows


def reviewed_source():
    assert sha(INPUTS) == 'eebe607e2197808f44d567bea7aea4bc68954954ebd0f33bc4457169de147659'
    pins = read(INPUTS)['inputs']
    assert sha(STUDY) == '89d62d2c535b751f59a6c1ccf2a585707e66ecfa47fdd4961050efd8997e0355'
    assert sha(CONTACT) == CONTACT_SHA and sha(FOCUS) == FOCUS_SHA
    data, limits, panels = read(STUDY), read(CONTACT), read(FOCUS)
    study = P/'trials/100-shot-study.json'
    assert panels['prior'] == sha(study)
    assert panels['contact'] == read(study)['fullFrameLog'] == CONTACT_SHA
    assert panels['method'] == pins['vanfocus100.py'] == sha(P/'vanfocus100.py')
    assert limits['method'] == pins['select100.py'] == sha(P/'select100.py')
    assert limits['survey'] == sha(STUDY) and data['timing'] == sha(P/'timing100.py')
    source = data['source']
    game = D/'game'/source['id']
    assert sha(game/'evidence.json') == data['media'] and read(game/'evidence.json') == source
    file = game/source['name']
    assert sha(file) == source['sha256'] == limits['source'] == panels['full']
    for name, s in limits['shots'].items():
        assert sha(FOCUS.parent/(name+'.jpg')) == panels['sheets'][name]
        assert all(sha(CONTACT.parent/s[k]) == s[h] for k, h in
                   (('review', 'sheet'), ('detail', 'detailSha'), ('wide', 'wideSha')))
        assert len(s['pixels']) == len(s['fullFrameHashes']) == 102
    return data, limits, file


def prepare():
    if not __debug__:
        raise RuntimeError('Assertions are required for pinned production inputs')
    gate_sha = sha(GATE)
    gate = read(GATE)
    plan, plan_sha = read(PLAN), sha(PLAN)
    assert read(P/'trials/100.json')['lockedPlan'] == plan_sha
    voice = cue.proofpath(100, plan_sha)
    voice_sha = sha(voice)
    # Use the existing clock. cue.make() would be allowed to write a new one.
    path, = (p for p in BASE.glob('timing-'+voice_sha[:20]+'-*.json') if sha(p) == gate['timing'])
    job = read(path)
    check_gate(gate, job, sha(path), plan_sha, voice_sha)
    assert path.name == gate.get('timingPath', path.name)
    assert read(voice)['planSha'] == plan_sha and not job['shortages']
    assert job['audit'] == sha(BASE/('blind-'+voice_sha[:20])/'audit.json')
    assert job['implementation'] == sha(P/'cue100.py') and job['clock'] == sha(P/'timing100.py')
    assert job['fullFrameLog'] == CONTACT_SHA
    data, limits, file = reviewed_source()
    assert plan['clip'] == data['source']['id']
    rows = layout(plan, job, limits)
    decision = dict(crops={k: [c['viewport'] for c in v['cuts']] for k, v in plan['gameShots'].items()},
                    wide=[0, 0, 1920, 1080], detail='Per-frame XYXY detailBox from the same RGB frame',
                    scale='1/1000', speed=1, sourceAverageRate=data['clock']['rate'], outputRate='60/1',
                    placement='Measured PTS at output interval centres. Two frames per source image.',
                    source=plan['clip'], originalAudio=False, framing=FOCUS_SHA,
                    detailSource=sha(P/'vanfocus100.py'), study=sha(STUDY), fullFrameLog=CONTACT_SHA,
                    clock=job['clock'], timelineSource=job['implementation'], sourceSha=limits['source'])
    root, receipt = locations()
    meta = dict(plan=plan_sha, timing=gate['timing'], voice=voice_sha, voiceGate=gate_sha,
                impl=sha(METHOD), decision=decision, base=root.as_posix(),
                publicApproved=False, realtimePlayback=False)
    assert sha(GATE) == gate_sha
    return root, receipt, meta, rows, limits, file, data['clock']

def pictures(file, limits, clock):
    import av
    with av.open(str(file)) as src:
        video, = src.streams
        assert video.type == 'video' and (video.width, video.height) == (1920, 1080)
        assert video.time_base == Fraction(1, cadence.SCALE) and video.base_rate == 30
        assert clock == dict(scale=cadence.SCALE, start=video.start_time, duration=video.duration,
                             rate=str(video.average_rate), base=int(video.base_rate))
        video.thread_count = 2
        for name in cue.GAMES:
            s = limits['shots'][name]
            x, y, w, h = s['viewport']
            src.seek(s['pts'][0], stream=video, backward=True)
            index = 0
            for frame in src.decode(video):
                if frame.pts < s['pts'][0]:
                    continue
                assert frame.time_base == video.time_base and frame.pts == s['pts'][index]
                rgb = frame.to_image()
                assert sha256(rgb.tobytes()).hexdigest() == s['fullFrameHashes'][index]
                assert sha256(rgb.crop((x, y, x+w, y+h)).tobytes()).hexdigest() == s['pixels'][index]
                yield name, index, frame.pts, focus.panel(rgb, 100, name, index)
                index += 1
                if index == 102:
                    break
            assert index == 102


def sheet(root, dest, samples):
    from PIL import Image, ImageDraw
    canvas = Image.new('RGB', (4*304, 326*((len(samples)+3)//4)))
    pen = ImageDraw.Draw(canvas)
    for j, row in enumerate(samples):
        x, y = j%4*304, j//4*326
        with Image.open(root/row['file']) as img:
            canvas.paste(img.resize((304, 304), Image.Resampling.LANCZOS), (x, y))
        pen.text((x+6, y+306), f"{row['shot']}   {row['frame']}   PTS {row['sourcePts']}")
    with dest.open('xb') as output:
        canvas.save(output, format='JPEG', quality=96)
    return sha(dest)


def verify(root, receipt, meta, rows):
    doc = read(receipt)
    assert all(doc[k] == value for k, value in meta.items())
    assert sha(receipt.with_suffix('.jpg')) == doc['sheetSha']
    frames = doc['frames']
    for expected, frame in zip(rows, frames, strict=True):
        assert all(frame[k] == v for k, v in expected.items())
        assert sha(root/expected['file']) == frame['sha256']
    assert all(a['sha256'] == b['sha256'] for a, b in zip(frames[::2], frames[1::2], strict=True))
    assert doc['previews'] == [r for r in frames if r['preview']]
    print(receipt, sha(receipt), len(frames), len(doc['previews']), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render', action='store_true', help='write gated 984x984 gameplay panels')
    render = parser.parse_args().render
    root, receipt, meta, rows, limits, file, clock = prepare()
    if receipt.is_file():
        verify(root, receipt, meta, rows)
        return
    if not render:
        print('Verified timeline only', len(rows), receipt)
        return
    from PIL import ImageChops, ImageStat
    with reserve('rush100'):
        # Re-read gate, plan, voice, timing and media after any guard wait.
        assert prepare() == (root, receipt, meta, rows, limits, file, clock)
        assert 100 not in excluded() and 100 in read(O/'status.json')['remaining']
        assert not (P/'delivery/100.json').exists() and not (O/'100/captioned.mp4').exists()
        assert not (P.parent/'shorts-dev-claude/records/100.json').exists()
        assert not (D.parents[1]/'shorts-dev-claude/v1/output/100').exists()
        assert not root.exists() and not receipt.exists() and not receipt.with_suffix('.jpg').exists(), 'Preserve partial panel run'
        root.mkdir()
        trace, samples = [], []
        previous = None
        pairs = zip(rows[::2], rows[1::2], strict=True)
        for (a, b), (name, index, stamp, image) in zip(pairs, pictures(file, limits, clock), strict=True):
            assert image.size == (984, 984) and (name, index, stamp) == (a['shot'], a['sourceIndex'], a['sourcePts'])
            data = BytesIO()
            image.save(data, format='JPEG', quality=97, subsampling=0)
            payload = data.getvalue()
            digest = sha256(payload).hexdigest()
            gray = image.crop((108, 58, 876, 490)).convert('L').resize((96, 54))
            change = None if index == 0 else round(ImageStat.Stat(ImageChops.difference(previous, gray)).mean[0], 3)
            previous = gray
            # The integer 60 Hz frame pair is byte-identical. Encode only once.
            first = index == 0 or index in limits['shots'][name]['detailIndices'] or (change or 0) > 25
            for rec, delta, preview in ((a, change, first), (b, 0., index == 101)):
                target = root/rec['file']
                if rec is a:
                    with target.open('xb') as output:
                        output.write(payload)
                else:
                    # Each 30 Hz exposure stays immutable. Keep two 60 Hz names on one NTFS record.
                    assert a['sourcePts'] == b['sourcePts'] and b['frame'] == a['frame']+1
                    target.hardlink_to(root/a['file'])
                    assert target.samefile(root/a['file'])
                assert sha(target) == digest
                trace.append(dict(rec, sha256=digest, change=delta, preview=preview))
                if preview:
                    samples.append(trace[-1])
            if index == 101:
                print(name, len(trace), flush=True)
        assert len(trace) == 1632 and len({r['sourcePts'] for r in trace}) == 816
        signature = sheet(root, receipt.with_suffix('.jpg'), samples)
        assert sha(GATE) == meta['voiceGate'] and sha(PLAN) == meta['plan'] and sha(METHOD) == meta['impl']
        store(receipt, dict(**meta, frames=trace, previews=samples, sheetSha=signature))
        verify(root, receipt, meta, rows)


if __name__ == '__main__':
    main()
