"""103. Decode two local masters against the locked flight, atmosphere and voice clock."""
import csv
from fractions import Fraction
import hashlib
from io import BytesIO
import math
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

import cue103 as cue
import edit103_terms as e
import film103
import flight103
import guide103
import layout103
import score103
from series import D, P, read, reserve, sha, source, store, prev, v3


TICKS = {i: 30 if i in cue.HOLDS else 60 for i in score103.VIEWS}
GAME_IDS = {1:'G1', 2:'G2', 54:'G3', 55:'G3'}
MOVIES = ('captioned', 'clean')
ENCODED = {'captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt'}
EXTRAS = {'cover.jpg', 'title.ko.txt', 'title.en.txt', 'description.ko.txt', 'description.en.txt'}
# Local coordinates in material(), not in the full-height master.
CAMERAS = ((60, 60, 864, 432), (60, 552, 864, 432))
GAME_VIEWS = ((60, 60, 864, 864),)
MUSIC_URL = 'https://www.youtube.com/watch?v=ZOc84gXN-lg'


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def check_srt(raw, segments, token):
    end = 0
    blocks = raw.rstrip('\n').split('\n\n')
    for i, (block, row) in enumerate(zip(blocks, segments, strict=True), 1):
        require(row['id'] == i and row['start'] == end < row['end']
                and block.splitlines() == [str(i), e.stamp(end)+' --> '+e.stamp(row['end']), row[token]],
                (token, i, 'subtitle boundary or text changed'))
        end = row['end']
    return end


def validate_encoded():
    if not hasattr(e, 'qa'):
        e.configure()
    e.unchanged()
    doc = read(e.qa/'encoded.json')
    require(__debug__ and e.pins == read(e.qa/'inputs.json') and e.pins['sources'] == e.source_pins()
            and doc['plan'] == e.h == e.pins['plan'] == sha(P/'plans/103.json')
            and e.pins['n'] == e.plan['n'] == 103 and e.plan['status'] == 'locked'
            and e.pins['voiceGate'] == sha(e.GATE) and doc['dest'] == e.dest.as_posix()
            and doc['frames'] == e.timeline['frames'] and doc['approved'] is False, 'Changed assembly')
    for key, name in [('source', 'edit103_terms.py'), ('annotation', 'guide103.py'), ('simulation', 'score103.py')]:
        require(doc[key] == e.pins['sources'][name], name)
    require(set(doc['files']) == ENCODED and
            all(sha(e.dest/name) == digest for name, digest in doc['files'].items()), 'Changed master')
    levels = e.verify_mix()
    e.check_pair(levels['final'], doc['masterPackets'], doc['audio'])
    require(levels['aac'] == doc['aac'] and e.pins['voice'] == e.timeline['voice']
            and e.pins['timing'] == sha(e.root/read(e.GATE)['timingPath']), 'Mix or timeline changed')
    e.preview_check()
    review = read(e.qa/'preview-check.json')
    require(review['preview'] == sha(e.qa/'preview.json') and review['holds'] == []
            and review['levels'] == sha(e.qa/'levels.json') and review['inputs'] == doc['inputs']
            == sha(e.qa/'inputs.json'), 'Recheck the previews')
    segments = e.split()
    english = e.english_report(segments, e.plan['lines'])
    require(read(e.qa/'subtitles.json') == segments and read(e.qa/'english.json') == english
            and not english['holds'], ('Subtitle timing or reading rate', english['holds']))
    for lang in ('ko', 'en'):
        text = (e.dest/(lang+'.srt')).read_text('utf8')
        require(text == e.sidecar(segments, lang) and check_srt(text, segments, lang) == doc['frames'],
                ('Wrong subtitle track', lang))
    return doc


def projection(x, y):
    """1080-square source pixel to the two 864 x 432 inserts, with a 60 px gap."""
    require(0 <= x < 1080 and 0 <= y < 1080, ('off camera', x, y))
    side, local = divmod(math.floor(y), 540)
    return (60+round(.8*(math.floor(x)+.5)-.5), 60+492*side+round(.8*(local+.5)-.5))


def trace_rows(records, poses):
    """Probe count varies with occlusion, the D4 swatch and the D6 control."""
    stream = iter(records)
    groups = []
    for idx, state in enumerate(poses):
        checks = []
        for _ in film103.probes(state):
            row = next(stream, None)
            require(row and set(row) == set(film103.HEADER), (idx, 'short or malformed trace'))
            data = {key:int(val) for key,val in row.items()}
            require(data['frame'] == idx and data['panel'] == data['y']//540
                    and all(data[key] == state[key] for key in ('id','view','tick')),
                    (idx, 'wrong projection or time'))
            checks.append([data['x'], data['y'], [data[k] for k in 'rgb'],
                           [data['expected'+k] for k in 'RGB'], data['error']])
        film103.verify_probes(state, checks)
        groups.append(checks)
    require(next(stream, None) is None, 'Extra probe')
    return groups


def trace():
    path = Path(e.engine['folder'])/'trace.csv'
    require(sha(path) == e.engine['trace'], 'Changed sky probes')
    poses = [score103.pose(i, t) for i in TICKS for t in cue.ticks(i)]
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == film103.HEADER, 'Projection header changed')
        result = trace_rows(reader, poses)
    errors = [p[-1] for group in result for p in group]
    require(len(errors) == e.engine['pixelChecks'] and max(errors) == e.engine['maxError']
            and len(result) == e.timeline['nativeImages'] == len(e.engine['hashes']) == 1971,
            'Wrong native coverage')
    return poses, result


def locations(state, checks):
    """Native measured sky pixels first, then the marked horizon and section geometry."""
    centres = [projection(x,y) for x,y,*_ in checks]
    sky = guide103.sky_for(state)
    for _,x,y in guide103.markers(state):
        point = projection(x,y)
        if point not in centres:
            centres.append(point)
    if state['view'] == 6:
        # Both views redraw terrain even though the lower sky remains fixed.
        x,y = sky['upperTangent']
        centres.extend([projection(x,y), projection(x,540+y)])
    else:
        x,y = sky['camera']
        centres.append(projection(x,540+y))
        if state['view'] == 5:
            x,y = sky['tangent']
            centres.append(projection(x,540+y))
    return centres


def report_state(state):
    sky = guide103.sky_for(state)
    return dict(state, **{key:sky[key] for key in ('gasKmA','gasKmB','hitB','hitC','rgbA','rgbB',
                                                   'shown','rgb')},
                marks=[name for name,_,_ in guide103.markers(state)],
                labels=list(guide103.labels(state)))


def check_passages(sample):
    for i, tick in TICKS.items():
        require(all(sample(i)[k] == v for k,v in score103.pose(i,tick).items()), (i, 'bad final pose'))
    for i in (8, 14, 20, 53):
        s = sample(i)
        require(s['height'] == 75 and s['gasKmA'] == 0 and s['rgbA'] == [0,0,0]
                and not s['hitB'] and round(s['gasKmB'],1) == 523.5 and s['rgbB'] == [97,141,187],
                (i, 'fixed camera or blue ray'))
    require(sample(26)['shown'] == 0 and sample(26)['rgb'] == [0,0,0]
            and [sample(i)['shown'] for i in range(27,32)] == [8,16,24,32,32]
            and sample(31)['rgb'] == sample(31)['rgbB'], 'Accumulated colour')
    require(sample(33)['hitC'] and sample(33)['marks'][-1] == 'ground'
            and sample(38)['marks'][-1] == 'tangent', 'Ground to horizon')
    require(sample(40)['height'] == 2 and sample(40)['rgbA'] == [115,163,207]
            and sample(43)['height'] == 24 and sample(43)['rgbA'] == [29,49,76]
            and sample(43)['marks'] == ['circle','circle'], 'Ascent and frozen control')
    require(sample(49)['height'] == 75 and sample(49)['gasKmA'] == 0
            and sample(53)['marks'] == ['circle','diamond'], 'Return to both directions')


EVENTS = {(28,30), (48,30), (49,0)}


def check_event(state):
    pair = state['id'],state['tick']
    if pair == (28,30):
        require(state['shown'] == 12 and state['rgb'] == [42,67,100], 'Twelve-point sum')
    if pair == (48,30):
        require(state['height'] < 70 and round(state['gasKmA'],1) == 11.1
                and state['rgbA'] == [0,0,0], 'Black while still in air')
    if pair == (49,0):
        require(state['height'] > 70 and state['gasKmA'] == 0, 'Camera above the air')


def game_match(row, c, local, cut, offset):
    shot = c['shot']
    index = offset//2
    require(GAME_IDS.get(c['id']) == shot and c['scale'] == '1/90000' and c['count']%2 == 0
            and 0 <= local < c['count'] and c['sourceOffset']+local == offset
            and c['sourceOffset']%2 == 0 and offset < cue.TOTALS[shot]
            and row['frame'] == c['start']+local and row['shot'] == shot and row['id'] == c['id']
            and row['sourceIndex'] == index and 'views' not in c
            and row['sourcePts'] == c['sourcePts'][local] == c['sourcePts'][local ^ 1]
            == cut['pts'][index] == cut['pts'][0]+index*3000, (shot, local, 'changed flight'))
    marked = shot == 'G2' or (shot == 'G3' and index < 108)
    return flight103.screen_points(cut), cut['probeMedian9x9'][index], marked


def check_marks(rgb, centres, marked):
    """The ring and diamond are absent in G1 and in the last twelve G3 exposures."""
    for j, (x,y) in enumerate(centres):
        band = rgb[y-28:y-14,x-4:x+5].astype(np.int16)
        r,g,b = band.transpose(2,0,1)
        ink = (r>190)&(g>180)&(b>170) if j == 0 else (r>170)&(g>125)&(r-b>65)
        require(bool(np.count_nonzero(ink) >= 9) == marked, (x, y, 'flight mark'))


def sample_colours(rgb, centres, targets, limit):
    """Use unobscured centres. Compare after scaling, chroma subsampling and compression."""
    values, errors = [], []
    for (x,y), target in zip(centres, targets, strict=True):
        patch = rgb[y-1:y+2,x-1:x+2]
        require(patch.shape == (3,3,3), 'Off-screen sample')
        value = np.median(patch, axis=(0,1)).astype(int).tolist()
        errors.append(max(abs(a-b) for a,b in zip(value,target,strict=True)))
        values.append(value)
    require(max(errors) <= limit, ('Decoded sky colour', values, targets, errors))
    return values, max(errors)


def near_limb(state):
    # Only D7 moves the horizon across the *unmarked* second sky probe.
    # Its 3x3 displayed patch can include ground. Validate the single native
    # ray in trace_rows, then compare these mixed pixels to the filtered image.
    if state['view'] != 7:
        return False
    sky = guide103.sky_for(state)
    return not sky['hitB'] and abs(sky['upperTangent'][1]-sky['pixelB'][1]) < 5


def check_ink(actual, expected):
    """Catch missing digits and small marks which whole-panel MAE can hide."""
    require(actual.shape == expected.shape and actual.size > 0, 'Short annotation')
    delta = actual.astype(np.int16)-expected
    # Compare luma to avoid treating 4:2:0 coloured edges as missing strokes.
    luma = (delta[...,0]*27+delta[...,1]*92+delta[...,2]*9)/128.
    require(np.count_nonzero(np.abs(luma) > 85) < 10, 'Annotation stroke changed')


def check_clock(frame, n):
    require(frame.pts is not None and frame.pts*frame.time_base == Fraction(n, 60)
            and frame.format.name == 'yuv420p' and frame.width == 1080 and frame.height == 1920,
            (n, 'unexpected decoded frame'))


def chroma_reference(rgb):
    # x=48 and y=396 are even. The panel starts on a 4:2:0 cell boundary.
    require(rgb.shape == (984, 984, 3), 'Unexpected square')
    frame = av.VideoFrame.from_ndarray(rgb.astype(np.uint8), format='rgb24')
    native = frame.reformat(format='yuv420p', dst_colorspace='ITU709')
    return native.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray().astype(np.int16)


def patch_errors(rgb, ref, native, centres):
    patches = []
    for x, y in centres:
        radius = min(12, x, y, ref.shape[1]-x-1, ref.shape[0]-y-1)
        require(radius >= 9, ('short marker patch', x, y))
        roi = np.s_[y-radius:y+radius+1, x-radius:x+radius+1]
        actual = rgb[roi].astype(np.int16)
        diff = actual-ref[roi]
        patches.append((float(np.abs(diff).mean()),
                        float(np.abs(diff @ np.array([.2126, .7152, .0722])).mean()),
                        float(np.abs(actual-native[roi]).mean())))
    return patches


def mae(a, b):
    return float(np.abs(a.astype(np.int16)-b).mean())


def compare_view(actual, expected, box):
    x, y, w, h = box
    part = np.s_[y:y+h:4, x:x+w:4]
    a, b = actual[part], expected[part]
    require(a.shape == b.shape == ((h+3)//4, (w+3)//4, 3), 'Incomplete camera')
    err = mae(a, b)
    u, v = a.mean(2), b.mean(2)
    u -= u.mean()
    v -= v.mean()
    scale = math.sqrt(float((u*u).sum()*(v*v).sum()))
    require(scale > u.size, 'Flat or missing camera')
    corr = float((u*v).sum()/scale)
    return err, corr


def check_tile(actual, expected, captioned):
    # Test the subtitle area on every frame. A missing white card and residual
    # captions in the clean export are independent errors, even on short lines.
    bright = np.count_nonzero(actual[::5, ::5, 1] > 160)
    require((bright > 85) == captioned, 'Caption presence changed')
    err = mae(actual[::2, ::2], expected[::2, ::2])
    # The mostly black tile makes global MAE insensitive to a single missing
    # letter. Check large local changes in the text strokes separately.
    delta = actual[::2, ::2, 1].astype(np.int16)-expected[::2, ::2, 1]
    changed = np.count_nonzero(np.abs(delta) > 85)
    require(err < 6 and changed < 10, ('Wrong caption image', err, changed))
    return err


def narration():
    """Rebuild exact sample placement and gain from the 55 reviewed mono takes."""
    expected = np.zeros(e.timeline['frames']*400, np.float32)
    levels = e.verify_mix()
    for c, item in zip(e.cues, levels['items'], strict=True):
        path = e.A/'103'/c['file']
        require(sha(path) == c['sha256'], (c['id'], 'voice take changed'))
        take, rate = e.sf.read(path, dtype='float32')
        require(rate == 24000 and e.place_take(expected,c,take) == item,
                (c['id'], 'wrong gain or voice placement'))
    pcm, rate = e.sf.read(e.media/'voice.wav', dtype='float32')
    require(rate == 24000 and np.array_equal(expected, pcm), 'Assembled narration differs')
    return pcm, levels['items']


def compare_speech(mono, voice, takes):
    """Check each aligned take against the decoded mix after background ducking."""
    result = []
    require(len(mono) == len(voice), 'Narration clock')
    last = 0
    for i,take in enumerate(takes, 1):
        a,b = take['startSample'],take['endSample']
        require(take['id'] == i and last <= a < b <= len(voice) and b-a == take['samples'],
                (i, 'overlapping or short voice'))
        u,v = voice[a:b].astype(np.float64),mono[a:b].astype(np.float64)
        power = math.sqrt(float((u*u).sum()*(v*v).sum()))
        require(power > 0 and np.isfinite(power), (i, 'silent audio'))
        corr = float((u*v).sum())/power
        require(corr > .50, (i, 'missing or displaced narration', corr))
        result.append(dict(id=i, start=a, end=b, correlation=round(corr,6)))
        last = b
    return result


def compare_audio(file, count, speech=None):
    digest, samples = hashlib.sha256(), 0
    blocks = []
    with av.open(str(file)) as media:
        stream, = media.streams.audio
        duration = float(stream.duration*stream.time_base)
        require(stream.codec_context.sample_rate == 48000 and len(stream.layout.channels) == 2
                and stream.codec_context.name == 'aac', 'Expected stereo AAC at 48 kHz')
        for packet in media.decode(stream):
            require(packet.pts is not None and packet.pts*packet.time_base == Fraction(samples, 48000),
                    ('Unexpected audio time', samples))
            block = packet.to_ndarray()
            require(packet.samples > 0 and block.shape == (2,packet.samples)
                    and np.isfinite(block).all(), 'Invalid stereo AAC output')
            digest.update(block.tobytes())
            samples += packet.samples
            if speech is not None:
                blocks.append(block.mean(0))
    require(0 <= samples-count*800 < 1024 and abs(duration-count/60) < .001, 'Wrong audio length')
    result = dict(duration=duration, decodedAudio=digest.hexdigest(), decodedSamples=samples)
    if speech is not None:
        result['takes'] = compare_speech(np.concatenate(blocks)[:count*800:2], *speech)
    return result


def keep(path, data):
    if not path.exists():
        with path.open('xb') as out:
            out.write(data)
    require(path.read_bytes() == data, f'Existing QA file differs at {path}')


def picture(path, image, **opts):
    buf = BytesIO()
    image.save(buf, format='JPEG' if path.suffix == '.jpg' else 'PNG', **opts)
    keep(path, buf.getvalue())
    return sha(path)


def test_movie(k, segments):
    require(k in MOVIES and len(segments) == 55, 'Unknown edition or cue count')
    file = e.dest/(k+'.mp4')
    count = e.timeline['frames']
    poses, rows = trace()
    require(sha(cue.lock.LOG) == e.timeline['fullFrameLog'], 'Flight record changed')
    cuts = read(cue.lock.LOG)['shots']
    for name, cut in cuts.items():
        require(len(flight103.indices(name, cut)) == cue.TOTALS[name], 'Changed flight length')
    sides = dict.fromkeys(TICKS, 0)
    entries, gate, shots = {}, {}, {}
    checks, changes, low, flags = [], [], [], []
    worst_raw = worst_luma = worst_patch = worst_colour = (0., -1)
    panels, seen, used, events = {}, set(), set(), {}
    edge_frames = []
    samples = {}
    sheet = Image.new('RGB', (6*180, math.ceil(len(segments)/6)*320))
    minimum, dots, n, games, title_max, tile_max = 255., 0, 0, 0, 0., 0.
    prior = ref_key = None
    with av.open(str(file)) as media:
        require(len(media.streams) == 2 and len(media.streams.audio) == 1, 'Unexpected streams')
        stream, = media.streams.video
        require(stream.codec_context.name == 'h264' and stream.average_rate == 60
                and stream.duration*stream.time_base == Fraction(count, 60), 'Wrong video stream')
        require(all(int(getattr(stream.codec_context, field)) == 1
                    for field in ('color_primaries', 'color_trc', 'colorspace')), 'Expected BT.709')
        stream.thread_count = 3
        frames = iter(media.decode(stream))
        for c, sub in zip(e.cues, segments, strict=True):
            i, shot = c['id'], c['shot']
            start, end = sub['start'], sub['end']
            require(i == sub['id'] and start == n == c['start'] and end == start+c['count'],
                    (i, 'shifted cue'))
            middle = (start+end)//2
            game = shot in cue.GAMES
            require(game == (i in GAME_IDS), (i, 'wrong scene'))
            if game:
                require(shot == GAME_IDS[i], (i, 'bad insert'))
                item = shots.setdefault(shot, dict(ids=[], first=start, firstPts=c['sourcePts'][0],
                    scale='1/90000', frames=0, marked=0, worstPatch=0., worstLuma=0., worstColour=0.))
                require(start == item['first']+item['frames'], 'Flight interrupted')
                item['ids'].append(i)
                item.update(last=end-1, lastPts=c['sourcePts'][-1])
            else:
                require(shot == f'D{score103.VIEWS[i]}', 'Bad Unity shot')
            base = np.asarray(e.label(c, sub))
            expected_tile = base[1920:2160] if k == 'captioned' else base[1480:1720]
            for local in range(c['count']):
                frame = next(frames, None)
                require(frame is not None, ('Truncated master', n))
                check_clock(frame, n)
                if n % 1000 == 0:
                    print(k, n, count, flush=True)
                if game:
                    row = e.gameIndex[n]
                    centres, targets, marked = game_match(row, c, local, cuts[shot], item['frames'])
                    key = ('G', row['sha256'])
                    if local % 2 == 0:
                        require(row['sourcePts'] not in seen, 'Reused flight exposure')
                        seen.add(row['sourcePts'])
                    else:
                        require(key == ref_key, 'Different pixels for paired source exposure')
                else:
                    part, f, index = c['views'][local]
                    tick = cue.tick_for(i, local, c['count'], c['edges'])
                    require(part == shot and f == local and tick == c['clockFrames'][local]
                            and 0 <= index < len(rows) and n not in e.gameIndex, 'Wrong sky exposure')
                    key = ('D', index)
                    state = poses[index]
                    require(state == score103.pose(i,tick), 'Shifted sky pose')
                    centres = locations(state, rows[index])
                    targets = [r[3] for r in rows[index]]
                    used.add(index)
                if key != ref_key:
                    ref = np.asarray(e.material(c, n), dtype=np.int16)
                    native = chroma_reference(ref)
                    ref_key = key
                full = frame.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray()
                rgb = full[396:1380, 48:1032]
                tile = full[1480:1720]
                tile_max = max(tile_max, check_tile(tile, expected_tile, k == 'captioned'))
                title_err = mae(full[:384:4, ::4], base[:384:4, ::4])
                title_max = max(title_max, title_err)
                require(title_err < 6, (k, n, 'title', title_err))
                check_ink(full[:384:3, ::3], base[:384:3, ::3])
                for area in (np.s_[384:1380:3,:48:3], np.s_[384:1380:3,1032::3],
                             np.s_[1380:1480:3,::3], np.s_[1720::3,::3]):
                    check_ink(full[area], base[area])
                if i in (2, 55):
                    require(mae(full[1386:1474, 496:584], base[1386:1474, 496:584]) < 10,
                            (k, n, 'reaction'))
                # The game attribution is above a single square. The sky model
                # has a separate heading above each of two rectangular views.
                for band in (slice(0,60), slice(924,984) if game else slice(492,552)):
                    require(mae(rgb[band, ::2], ref[band, ::2]) < 8, (k,n,'changed annotation'))
                    check_ink(rgb[band, ::2], ref[band, ::2])
                if not game:
                    for shape,u,v in guide103.markers(state):
                        x,y0 = projection(u,v)
                        area = np.s_[y0-20:y0+21,x-20:x+21]
                        check_ink(rgb[area], ref[area])
                    if near_limb(state):
                        x,y0 = centres[1]
                        targets[1] = np.median(native[y0-1:y0+2,x-1:x+2],axis=(0,1)).astype(int).tolist()
                        edge_frames.append(n)
                values, error = sample_colours(rgb, centres[:len(targets)], targets, 25 if game else 18)
                if game:
                    check_marks(rgb, centres, marked)
                    item['marked'] += int(marked)
                    item['worstColour'] = max(item['worstColour'], error)
                else:
                    worst_colour = max(worst_colour,(error,n))
                    if (i,tick) in EVENTS and f'{i}-{tick}' not in events:
                        event = report_state(state)
                        check_event(event)
                        events[f'{i}-{tick}'] = dict(frame=n, state=event)
                    if 27 <= i <= 30:
                        samples.setdefault(str(state['count']), dict(frame=n, rgb=targets[-1]))
                plane = frame.planes[0]
                y = np.frombuffer(plane, np.uint8).reshape(-1, plane.line_size)
                pane = y[396:1380:10, 48:1032:10].astype(np.float32)
                sd = float(pane.std())
                minimum = min(sd, minimum)
                if prior is not None:
                    changes.append(float(np.abs(pane-prior).mean()))
                prior = pane
                views = []
                for j, box in enumerate(GAME_VIEWS if game else CAMERAS):
                    err, corr = compare_view(rgb, ref, box)
                    require(err < 13 and corr > .94, (k, n, shot, j, err, corr))
                    views.append((err, corr))
                    row_key = f'{i}-{j}'
                    summary = panels.setdefault(row_key, dict(count=0, maxError=0., minCorrelation=1.))
                    summary['count'] += 1
                    summary['maxError'] = max(summary['maxError'], err)
                    summary['minCorrelation'] = min(summary['minCorrelation'], corr)
                err = max(v[0] for v in views)
                corr = min(v[1] for v in views)
                if sd <= 20:
                    overall = mae(rgb, ref)
                    require(overall < 10, (k, n, 'low contrast', overall))
                    low.append([n, overall, corr])
                raw, luma, colour = zip(*patch_errors(rgb, ref, native, centres), strict=True)
                if game:
                    item['frames'] += 1
                    games += 1
                    item['worstPatch'] = max(item['worstPatch'], max(colour))
                    item['worstLuma'] = max(item['worstLuma'], max(luma))
                    require(max(colour) < 15 and max(luma) < 12, (k,n,shot,colour,luma))
                else:
                    require(max(colour) < 13 and max(luma) < 10, (k,n,i,tick,colour,luma))
                    worst_raw = max(worst_raw, (max(raw), n))
                    worst_luma = max(worst_luma, (max(luma), n))
                    worst_patch = max(worst_patch, (max(colour), n))
                    if max(raw) >= 17:
                        flags.append([i,n,tick,centres[raw.index(max(raw))],max(raw),max(luma),max(colour)])
                    x, y0 = centres[0]
                    probe = f'{i}-centre'
                    if probe not in entries or entries[probe][1] < err:
                        entries[probe] = [n, err, x, y0, corr]
                    dots += len(targets)
                    sides[i] += 1
                    if n == end-1:
                        require(tick == TICKS[i], (i, 'bad final tick'))
                        gate[str(i)] = dict(frame=n, tick=tick, point=[x,y0],
                            measurement=dict(markers=len(centres), centres=centres, decoded=values,
                                             worstLocal=max(colour), **report_state(state)))
                if n in (start, middle, end-1):
                    errors = [mae(full[:384], base[:384]), mae(rgb, ref), mae(tile, expected_tile)]
                    require(all(v < limit for v, limit in zip(errors, (6, 10, 6))), (k, n, errors))
                    checks.append([n, *errors])
                if n == middle:
                    thumb = Image.fromarray(full)
                    sheet.paste(thumb.resize((180, 320), Image.Resampling.LANCZOS),
                                ((i-1)%6*180, (i-1)//6*320))
                    if k == 'captioned':
                        picture(e.qa/f'encoded-{n}.png', thumb.resize((375, 667), Image.Resampling.LANCZOS))
                n += 1
        require(next(frames, None) is None and n == count and len(checks) == 165, 'Video duration')
    measured = sum(sides.values())
    require(used == set(range(len(rows))) and len(entries) == len(gate) == len(sides) == 51 and
            all(sides[i] == e.cues[i-1]['count'] for i in sides) and
            measured == e.timeline['engineFrames'] and dots >= measured, 'Incomplete sky coverage')
    require(games == len(e.gameIndex) == e.timeline['gameFrames'] == 630 and
            len(seen) == e.timeline['uniqueGameFrames'] == 315 and n == measured+games and
            len(shots) == 3 and len(panels) == 106, 'Missing game frames or views')
    for name, marked in zip(cue.GAMES, (0,180,216), strict=True):
        item = shots[name]
        require(item['ids'] == list(cue.INSERTS[name]) and item['frames'] == cue.TOTALS[name]
                and item['marked'] == marked, (name, 'wrong marked duration or cut'))
    require(set(events) == {f'{i}-{t}' for i,t in EVENTS}
            and list(map(int,samples)) == list(range(33)), 'Missing sky events')
    check_passages(lambda i: gate[str(i)]['measurement'])
    digest = picture(e.qa/(k+'-decoded.jpg'), sheet, quality=96)
    result = dict(verifier=sha(Path(__file__)), directRgb=worst_raw, directLuma=worst_luma,
                  rawFlags=flags, worstPatch=worst_patch, file=sha(file), motionFrames=measured,
                  colorSamples=dots, projectedPixels=entries, projectedSamples=measured, landmarks=gate,
                  sectionFramesChecked=measured, sideFrames=sides, frames=n, fps=60, width=1080,
                  height=1920, sheet=digest, checks=checks, anchorMax=[max(r[j] for r in checks)
                  for j in (1, 2, 3)], minimumSd=minimum, lowContrastCompared=low,
                  meanChange=round(float(np.mean(changes)), 3), captionMismatch=[],
                  titleMax=title_max, captionMax=tile_max, gameFrames=games, gameSamples=len(seen),
                  gameShots=shots, panels=panels, events=events, nativeImages=len(used),
                  worstColour=worst_colour, mixedEdgeFrames=edge_frames, accumulation=samples,
                  **compare_audio(file, n))
    store(e.qa/(k+'-audit.json'), result)
    print(k, n, result['anchorMax'], result['decodedSamples'], flush=True)
    return result


def credits(plan):
    study = read(cue.lock.STUDY)
    lead = read(P/'trials/103-lead.json')
    path = D/'game'/plan['clip']/'evidence.json'
    game = read(path)
    ref = source('B49')
    require(sha(cue.lock.STUDY) == cue.lock.STUDY_SHA == plan['contactStudy']
            and study['lead'] == sha(P/'trials/103-lead.json') and sha(path) == study['evidence']
            and study['source'] == game['sha256'] and study['code'] == 'B49'
            and game['id'] == study['clip'] == plan['clip'] == 'P6AXKrVGwjM'
            and all(lead[k] == game[k] for k in ('author','title','url','id','license','channel'))
            and all(ref[k] == lead['referenceStudy'][k] for k in ('url','channel'))
            and game['silentVideoOnly'] and game['localReviewOnly']
            and game['publicUseConfirmed'] is False and lead['terms'].startswith('https://')
            and set(plan['gameShots']) == set(cue.GAMES)
            and all(g['sha256'] == game['sha256'] and g['clip'] == game['id']
                    and g['sourceAudio'] is False and g['publicApproval'] is False
                    for g in plan['gameShots'].values()), 'Gameplay attribution')
    return ref, game, lead['terms']


def metadata_text(lang, template, plan, ref, game, terms):
    require(lang in ('ko', 'en'), 'Unknown language')
    ko = lang == 'ko'
    title = (plan['title']+' #커벌 #게임개발 #유니티 #우주 #빛산란' if ko else
             'Why Is the Horizon Blue in Kerbal Space Program? #KSP #GameDev #Unity #Space #Sky')
    require(title.count('#') == 5 and len(title) <= 100, 'Title length or tag count')
    intro = ('로켓 위는 캄캄한데 지평선에는 왜 파란 띠가 남을까요? 직접 만든 모형 행성에서 카메라를 고정하고 위와 아래를 봅니다. 두 방향에서 햇빛이 공기에 흩어져 카메라로 들어오는 양을 비교해 보세요.'
             if ko else 'Why is there a blue rim on the horizon when the sky above the rocket looks black? On our model planet, we aim one camera in two directions and compare how much sunlight the air scatters toward it.')
    sign, heading, audio = (('주제 참고 영상','게임 화면 출처','배경음악　') if ko else
                            ('Topic references','Gameplay sources','Music　'))
    note = ('녹화본 세 구간을 원래 속도로 발췌해 소리 없이 화면 중앙을 잘랐습니다. 위치 표시와 해설, 자막을 더했습니다. 모형 행성의 고도와 색은 별도로 만든 Unity 시연의 계산값입니다. 게임 화면의 공개 및 수익화 조건은 별도 확인이 필요합니다.'
            if ko else 'Three silent excerpts at original speed, cropped and edited with markers, commentary and captions. Heights and colors in the diagrams come from our independent Unity model. Public use and monetization of the gameplay still require review.')
    require(game['author'] == 'jungletek' and game['license'] ==
            'Creative Commons Attribution license (reuse allowed)' and game['publicUseConfirmed'] is False
            and game['url'] == 'https://www.youtube.com/watch?v='+plan['clip'], 'Recording credit')
    credit = game['author']+' · '+game['title']+'\n'+game['url']+'\n'+game['license']
    header = template.split('\n\n', 1)[1].split(sign)[0]
    music = audio+template.split(audio, 1)[1].strip()
    desc = (intro+'\n\n'+header+sign+'\n'+ref['channel']+' · '+ref['url']+'\n\n'+heading+'\n'+
            credit+'\n'+note+'\n'+terms+'\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+
            '\n'.join(plan['docs'])+'\n\n'+music)
    require(all(desc.count(t) == 1 for t in (credit,game['title'],game['url'],ref['url'],terms,MUSIC_URL))
            and all(desc.splitlines().count(url) == 1 for url in plan['docs'])
            and desc.endswith('Nimbus — Eveningland / YouTube Audio Library\n'+MUSIC_URL),
            'Source or final music credit')
    return title, desc


def cover_row(cues, game_index, cut):
    # Middle of G3, independently of where the final two lines split the shot.
    idx = cues[53]['start']+120
    row = game_index[idx]
    c = cues[row['id']-1]
    centres, targets, marked = game_match(row, c, idx-c['start'], cut, 120)
    require(marked and row['shot'] == 'G3' and row['sourceIndex'] == 60
            and row['sourcePts'] == 243*90000, 'Cover provenance')
    return idx, row, c, centres, targets


def meta():
    ref, game, terms = credits(e.plan)
    for lang in ('ko','en'):
        name = 'description.'+lang+'.txt'
        template = v3/'output/01'/name
        require(sha(template) == read(prev/'delivery.json')['01']['files'][name], 'Credit template')
        title, desc = metadata_text(lang, template.read_text('utf-8-sig'), e.plan, ref, game, terms)
        keep(e.dest/('title.'+lang+'.txt'), (title+'\n').encode())
        keep(e.dest/name, (desc+'\n').encode())
    cut = read(cue.lock.LOG)['shots']['G3']
    idx, row, c, centres, targets = cover_row(e.cues, e.gameIndex, cut)
    with av.open(str(e.dest/'clean.mp4')) as media:
        stream, = media.streams.video
        stream.thread_count = 2
        media.seek(int(Fraction(idx, 60)/stream.time_base), stream=stream, backward=True)
        frame = next(f for f in media.decode(stream) if f.pts*f.time_base >= Fraction(idx, 60))
        check_clock(frame, idx)
        rgb = frame.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray()[396:1380, 48:1032]
        require(mae(rgb, np.asarray(e.material(c, idx))) < 10, 'Cover image changed')
        check_marks(rgb, centres, True)
        sample_colours(rgb, centres, targets, 25)
        cover = Image.new('RGB', (1080,1920), guide103.INK)
        cover.paste(Image.fromarray(rgb), (48,758))
    draw = ImageDraw.Draw(cover)
    layout103.text(draw, 540, 582, layout103.title[0], 60, layout103.white, 875)
    layout103.text(draw, 540, 690, layout103.title[1], 51, layout103.gold, 875)
    digest = picture(e.dest/'cover.jpg', cover, quality=97, subsampling=0)
    with Image.open(e.dest/'cover.jpg') as saved:
        require(saved.size == cover.size and saved.mode == 'RGB'
                and mae(np.asarray(saved), np.asarray(cover)) < 5, 'Cover verification')
    return dict(cover=digest, frame=idx, sourcePts=row['sourcePts'], shot='G3', scale='1/90000',
                category='Gaming', gameTitle='Kerbal Space Program', terms=terms, license=game['license'],
                localReviewOnly=True, publicUseConfirmed=False)


def run():
    require(__debug__, 'Enable assertions for the project input checks')
    with reserve('qa-103'):
        e.configure()
        doc = validate_encoded()
        pin = sha(e.qa/'encoded.json')
        driver = sha(Path(__file__))
        inputs = {name:sha(e.qa/name) for name in ('inputs.json','preview-check.json','levels.json')}
        credits(e.plan)
        segments = e.split()
        soundtrack = compare_audio(e.media/'master.m4a', doc['frames'], narration())
        require(len(soundtrack['takes']) == 55, 'Missing voice comparisons')
        a,b = [test_movie(k, segments) for k in MOVIES]
        require(a['decodedAudio'] == b['decodedAudio'] == soundtrack['decodedAudio']
                and a['decodedSamples'] == b['decodedSamples'] == soundtrack['decodedSamples']
                and a['frames'] == b['frames'] and a['events'] == b['events']
                and a['accumulation'] == b['accumulation']
                and a['mixedEdgeFrames'] == b['mixedEdgeFrames'], 'Master mismatch')
        metadata = meta()
        files = {f.name: sha(f) for f in e.dest.iterdir() if f.is_file()}
        require(set(files) == ENCODED | EXTRAS and sha(e.qa/'encoded.json') == pin
                and validate_encoded() == doc and e.inputs()[-1] == e.pins
                and all(sha(e.qa/name) == h for name,h in inputs.items())
                and a['verifier'] == b['verifier'] == sha(Path(__file__)) == driver,
                'Changed input or unexpected deliverable')
        store(e.qa/'validation.json', dict(encodedSha=pin, captioned=sha(e.qa/'captioned-audit.json'),
              clean=sha(e.qa/'clean-audit.json'), audio=a['decodedAudio'], files=files,
              inputs=inputs, narration=soundtrack['takes'], metadata=metadata, userApproved=False))
    print('Decoded both', sha(e.qa/'validation.json'), flush=True)


if __name__ == '__main__':
    run()
