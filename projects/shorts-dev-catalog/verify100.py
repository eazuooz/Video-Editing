"""100. Validate decoded clean and captioned frames against the approved input clock."""
import csv
from fractions import Fraction
import hashlib
from io import BytesIO
import math
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

import edit100_v3 as e
import cue100 as cue
import film100
import layout100
import score100
import framing100
from series import D, P, read, reserve, sha, source, store, prev, v3


TICKS = {i: 30 if i in cue.HOLDS else 60 for i in score100.VIEWS}
GAME_IDS = (1, 9, 23, 35, 44, 51, 56, 60)
MOVIES = ('captioned', 'clean')
ENCODED = {'captioned.mp4', 'clean.mp4', 'ko.srt', 'en.srt'}
EXTRAS = {'cover.jpg', 'title.ko.txt', 'title.en.txt', 'description.ko.txt', 'description.en.txt'}
# Local coordinates in material(), not in the full-height master.
CAMERAS = ((60, 60, 864, 432), (60, 552, 864, 432))
GAME_VIEWS = ((108, 58, 768, 432), (82, 544, 820, 440))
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
    doc = read(e.qa/'encoded.json')
    require(__debug__ and e.pins == read(e.qa/'inputs.json') and e.pins['sources'] == e.source_pins()
            and doc['plan'] == e.h == sha(P/'plans/100.json') and doc['dest'] == e.dest.as_posix()
            and doc['frames'] == e.timeline['frames'] and doc['approved'] is False, 'Changed assembly')
    for key, name in [('source', 'edit100_v3.py'), ('annotation', 'assist100.py'), ('framing', 'framing100.py'), ('simulation', 'score100.py')]:
        require(doc[key] == e.pins['sources'][name], name)
    require(doc['patch'] == e.pins['patch'] == sha(e.qa/'patch.json'), 'Changed G2/G3')
    require(set(doc['files']) == ENCODED and
            all(sha(e.dest/name) == digest for name, digest in doc['files'].items()), 'Changed master')
    levels = read(e.qa/'levels.json')
    require(levels['aac'] == sha(e.media/'master.m4a') and levels['frames'] == doc['frames']*800
            and levels['plan'] == e.h, 'Mix does not belong to both masters')
    segments = e.split()
    require(read(e.qa/'subtitles.json') == segments, 'Review subtitle record changed')
    for lang in ('ko', 'en'):
        text = (e.dest/(lang+'.srt')).read_text('utf8')
        require(check_srt(text, segments, lang) == doc['frames'], 'Short subtitle track')
    return doc


def trace(folder):
    with (Path(folder)/'trace.csv').open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == film100.HEADER, 'Projection header changed')
        flat = list(reader)
    require(len(flat) % 2 == 0, 'Missing projection')
    return [flat[j:j+2] for j in range(0, len(flat), 2)]


def centres_of(parts, state, idx):
    require(len(parts) == 2, 'Expected both Unity panels')
    points = []
    for j, row in enumerate(parts):
        require(int(row['panel']) == j and int(row['frame']) == idx and
                all(int(row[k]) == state[k] for k in ('id', 'view', 'tick')),
                (idx, j, 'wrong projection'))
        x0, y0, width, height = CAMERAS[j]
        for key in 'pqr':
            x = float(row[key+'X'])
            y = float(row[key+'Y']) - j*540
            require(12 <= x <= 1068 and 12 <= y <= 528, (idx, key, 'off camera'))
            points.append((round(x0 + x*width/1080), round(y0 + y*height/540)))
    return np.array(points, dtype=int)


def game_match(row, c, local):
    shot, j = c['shot'], local//2
    box = list(framing100.box_for(shot, j))
    require(row['frame'] == c['start']+local and row['shot'] == shot and row['id'] == c['id']
            and row['sourceIndex'] == j and row['detailBox'] == box
            and row['sourcePts'] == c['sourcePts'][local] == c['sourcePts'][local ^ 1],
            (shot, local, 'mismatched source time or detail framing'))
    # Compare the four corners of the tracked rectangle on the wide image
    # plus the corresponding centre and quarter points in the enlarged crop.
    l, t, r, b = box
    return [(108+round(.4*x), 58+round(.4*y)) for x in (l, r) for y in (t, b)] + [
        (287, 764), (492, 764), (697, 764)]


def report_state(state):
    return dict(state)


def check_passages(sample):
    """Check the actual end ticks, including the nine tick-30 holds."""
    for i, tick in TICKS.items():
        check = sample(i)
        require(all(check[key] == val for key, val in score100.pose(i, tick).items()),
                (i, 'wrong final pose'))
    a, b = sample(2), sample(3)
    require(not a['hideWheels'] and b['hideWheels'] and a['bank'] == b['bank'] > 0, 'Hidden wheels')
    require(sample(12)['road'] == [0, .08, 0, 0] and sample(14)['force'] == [2943, 4863, 2943, 2943]
            and sample(17)['bank'] == 0 < sample(17)['pitch'], 'Curb and suspension')
    require(sample(19)['travel'] == sample(22)['travel'] and
            sample(26)['circle'] > 0 == sample(26)['ray'] and sample(27)['ray'] == .08,
            'Travel and contact')
    require(sample(34)['rolling'] == 12 and sample(34)['travel'] == 10 and sample(41)['lateral'] == 1
            and math.isclose(sample(43)['lateral'], .6), 'Slip comparison')
    require(math.isclose(sample(48)['bank'], 3*sample(48)['assistBank']) and
            (sample(50)['speed'], sample(50)['assistSpeed']) == (6, 8), 'Assists')
    require((sample(57)['contacts'], sample(59)['contacts']) == (1, 5)
            and sample(62)['beam'] == 1 and sample(66)['beam'] == sample(70)['beam'] == .9
            and sample(70)['load'] == 0, 'Tire and permanent set')


def check_event(i, state):
    key = i, state['tick']
    if key in ((21, 5), (21, 15)):
        require(state['damper'][1] * (-1 if key[1] == 5 else 1) > 0, (key, 'damper polarity'))
    if key in ((27, 19), (27, 20)):
        require(state['ray'] == (0 if key[1] == 19 else .08), (key, 'curb crossing'))
    if key in ((63, 36), (63, 37)):
        require((state['rest'] == 1 if key[1] == 36 else state['rest'] < 1), (key, 'yield'))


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
        # A 12 px source margin can become 9.6 px at the displayed size.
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


def compare_audio(file, count):
    digest, samples = hashlib.sha256(), 0
    with av.open(str(file)) as media:
        stream, = media.streams.audio
        duration = float(stream.duration*stream.time_base)
        require(stream.codec_context.sample_rate == 48000 and len(stream.layout.channels) == 2
                and stream.codec_context.name == 'aac', 'Expected stereo AAC at 48 kHz')
        for packet in media.decode(stream):
            require(packet.pts is not None and packet.pts*packet.time_base == Fraction(samples, 48000),
                    ('Unexpected audio time', samples))
            digest.update(packet.to_ndarray().tobytes())
            samples += packet.samples
    require(0 <= samples-count*800 < 1024 and abs(duration-count/60) < .001, 'Wrong audio length')
    return dict(duration=duration, decodedAudio=digest.hexdigest(), decodedSamples=samples)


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
    require(k in MOVIES and len(segments) == 70, 'Unknown edition or cue count')
    file = e.dest/(k+'.mp4')
    count = e.timeline['frames']
    require(sha(Path(e.engine['folder'])/'trace.csv') == e.engine['trace'], 'Changed projections')
    rows = trace(e.engine['folder'])
    require(len(rows) == e.timeline['nativeImages'] == len(e.engine['hashes']), 'Pose count')
    sides = dict.fromkeys(TICKS, 0)
    entries, gate, shots = {}, {}, {}
    checks, changes, low, flags = [], [], [], []
    worst_raw = worst_luma = worst_patch = (0., -1)
    panels, seen, used, event_frames = {}, set(), set(), {}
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
                require(c['count'] == 204 and shot == cue.GAMES[GAME_IDS.index(i)], 'Bad insert')
                shots[shot] = dict(id=i, first=start, last=end-1, firstPts=c['sourcePts'][0],
                                   lastPts=c['sourcePts'][-1], scale='1/1000', frames=0,
                                   worstPatch=0., worstLuma=0.)
            else:
                require(shot == f'D{score100.VIEWS[i]}', 'Bad Unity shot')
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
                    centres = game_match(row, c, local)
                    key = ('G', row['sha256'])
                    if local % 2 == 0:
                        require(row['sourcePts'] not in seen, 'Reused source exposure')
                        seen.add(row['sourcePts'])
                    else:
                        require(key == ref_key, 'Different pixels for paired source exposure')
                else:
                    part, f, index = c['views'][local]
                    tick = cue.tick_for(i, local, c['count'], c['edges'])
                    require(part == shot and f == local and tick == c['clockFrames'][local]
                            and 0 <= index < len(rows) and n not in e.gameIndex, 'Wrong pose or time')
                    key = ('D', index)
                    state = score100.pose(i, tick)
                    centres = centres_of(rows[index], state, index)
                    if index not in used:
                        check_event(i, state)
                        if tick in score100.EXTRA.get(i, ()):
                            event_frames[f'{i}-{tick}'] = n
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
                if i in (2, 70):
                    require(mae(full[1386:1474, 496:584], base[1386:1474, 496:584]) < 10,
                            (k, n, 'reaction'))
                # Include the changing model measurements and both headings.
                for band in (slice(0, 58), slice(492, 544 if game else 552)):
                    require(mae(rgb[band, ::2], ref[band, ::2]) < 8, (k, n, 'changed annotation'))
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
                    item = shots[shot]
                    item['frames'] += 1
                    games += 1
                    item['worstPatch'] = max(item['worstPatch'], max(colour))
                    item['worstLuma'] = max(item['worstLuma'], max(luma))
                    require(max(colour) < 15 and max(luma) < 12, (k, n, shot, colour, luma))
                else:
                    require(max(colour) < 13 and max(luma) < 10, (k, n, i, tick, colour, luma))
                    worst_raw = max(worst_raw, (max(raw), n))
                    worst_luma = max(worst_luma, (max(luma), n))
                    worst_patch = max(worst_patch, (max(colour), n))
                    if max(raw) >= 17:
                        flags.append([i, n, tick, centres[raw.index(max(raw))].tolist(),
                                      max(raw), max(luma), max(colour)])
                    x, y0 = centres[0].tolist()
                    probe = f'{i}-centre'
                    if probe not in entries or entries[probe][1] < err:
                        entries[probe] = [n, err, x, y0, corr]
                    dots += len(centres)
                    sides[i] += 1
                    if n == end-1:
                        require(tick == TICKS[i], (i, 'bad final tick'))
                        gate[str(i)] = dict(frame=n, tick=tick, point=[x, y0],
                            measurement=dict(markers=len(centres), centres=centres.tolist(),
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
        require(next(frames, None) is None and n == count and len(checks) == 210, 'Video duration')
    measured = sum(sides.values())
    require(used == set(range(len(rows))) and len(entries) == len(gate) == len(sides) == 62 and
            all(sides[i] == e.cues[i-1]['count'] for i in sides) and
            measured == e.timeline['engineFrames'] and dots == measured*6, 'Unity coverage')
    require(games == len(e.gameIndex) == e.timeline['gameFrames'] == 1632 and
            len(seen) == e.timeline['uniqueGameFrames'] == 816 and n == measured+games and
            len(shots) == 8 and len(panels) == 140, 'Missing game frames or panels')
    require(set(event_frames) == {f'{i}-{t}' for i, ticks in score100.EXTRA.items() for t in ticks},
            'Missing pilot event in the final clock')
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
                  gameShots=shots, panels=panels, events=event_frames, nativeImages=len(used),
                  **compare_audio(file, n))
    store(e.qa/(k+'-audit.json'), result)
    print(k, n, result['anchorMax'], result['decodedSamples'], flush=True)
    return result


def metadata_text(lang, template, plan, ref, game):
    require(lang in ('ko', 'en'), 'Unknown language')
    ko = lang == 'ko'
    title = (plan['title']+' #빔엔지 #게임개발 #유니티 #자동차 #물리' if ko else
             'Why Do Cars Tilt and Crumple in BeamNG.drive? #BeamNG #GameDev #Unity #Cars #Physics')
    require(title.count('#') == 5 and len(title) <= 100, 'Title length or tag count')
    intro = ('바퀴가 보이지 않아도 우편차가 기우는 이유는 뭘까요? 직접 만든 모형으로 턱을 넘을 때 스프링에 걸리는 힘을 살펴보고, 충돌한 뒤에도 차체가 찌그러진 채로 남는 이유를 알아봅니다.'
             if ko else 'Why does our mail van still tilt when we hide the wheels? Watch the springs react to a curb, then see how changing the distance between two points can leave a permanent dent.')
    sign, heading, audio = (('주제 참고 영상', '게임 화면 출처', '배경음악　') if ko else
                            ('Topic references', 'Gameplay sources', 'Music　'))
    note = ('공식 영상에서 여덟 구간을 원래 속도로 발췌했습니다. 원음을 빼고 같은 순간의 확대 화면과 해설, 자막을 더했습니다. 우편차와 타이어의 수치는 원리를 설명하기 위해 직접 만든 Unity 모형의 값입니다.'
            if ko else 'Eight excerpts from the official video play at their original speed. We removed the source audio and added synchronized close-ups, narration and captions. The measurements come from our own simplified Unity models.')
    credit = game['author']+' · '+game['title']+'\n'+game['url']
    require(credit in plan['notes'][0] and game['id'] == plan['clip'] == 'FPX2qRQAnBo'
            and game['license'] is None and game['publicUseConfirmed'] is False, 'Gameplay credit')
    header = template.split('\n\n', 1)[1].split(sign)[0]
    music = audio+template.split(audio, 1)[1].strip()
    desc = (intro+'\n\n'+header+sign+'\n'+ref['channel']+' · '+ref['url']+'\n\n'+heading+'\n'+
            credit+'\n'+note+'\n\n'+('기술 자료' if ko else 'Technical sources')+'\n'+
            '\n'.join(plan['docs'])+'\n\n'+music)
    require(all(desc.count(t) == 1 for t in (credit, game['title'], game['url'], ref['url'], MUSIC_URL))
            and all(desc.splitlines().count(url) == 1 for url in plan['docs'])
            and desc.endswith('Nimbus — Eveningland / YouTube Audio Library\n'+MUSIC_URL),
            'Source or final music credit')
    return title, desc


def meta():
    study = read(P/'trials/100-game-study.json')
    lead = read(P/'trials/100-lead.json')
    game = read(D/'game'/e.plan['clip']/'evidence.json')
    require(sha(P/'trials/100-lead.json') == study['candidate'] and game == study['source'] and
            lead['terms'] == 'https://www.beamng.com/game/about/faq/' and lead['terms'] in e.plan['docs']
            and all(lead[k] == game[k] for k in ('id', 'author', 'title', 'url', 'license'))
            and all(g['sha256'] == game['sha256'] and g['sourceAudio'] is False
                    for g in e.plan['gameShots'].values()), 'Gameplay attribution')
    for lang in ('ko', 'en'):
        name = 'description.'+lang+'.txt'
        template = v3/'output/01'/name
        require(sha(template) == read(prev/'delivery.json')['01']['files'][name], 'Credit template')
        title, desc = metadata_text(lang, template.read_text('utf-8-sig'), e.plan, source('B45'), game)
        keep(e.dest/('title.'+lang+'.txt'), (title+'\n').encode())
        keep(e.dest/name, (desc+'\n').encode())
    # The middle exposure of the opening game insert. Retain both the original
    # view and the inset, without inheriting an unrelated caption or title.
    idx = e.cues[0]['start']+102
    row = e.gameIndex[idx]
    require(row['shot'] == 'G1' and row['sourceIndex'] == 51 and
            row['sourcePts'] == e.plan['gameShots']['G1']['cuts'][0]['pts'][51], 'Cover provenance')
    with av.open(str(e.dest/'clean.mp4')) as media:
        stream, = media.streams.video
        stream.thread_count = 2
        media.seek(int(Fraction(idx, 60)/stream.time_base), stream=stream, backward=True)
        frame = next(f for f in media.decode(stream) if f.pts*f.time_base >= Fraction(idx, 60))
        check_clock(frame, idx)
        rgb = frame.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray()[396:1380, 48:1032]
        require(mae(rgb, np.asarray(e.material(e.cues[0], idx))) < 10, 'Cover image changed')
        cover = Image.new('RGB', (1080, 1920), layout100.navy)
        cover.paste(Image.fromarray(rgb), (48, 758))
    draw = ImageDraw.Draw(cover)
    layout100.text(draw, 540, 582, layout100.title[0], 60, layout100.white, 875)
    layout100.text(draw, 540, 690, layout100.title[1], 51, layout100.gold, 875)
    digest = picture(e.dest/'cover.jpg', cover, quality=97, subsampling=0)
    return dict(cover=digest, frame=idx, sourcePts=row['sourcePts'], shot='G1', terms=lead['terms'],
                category='Gaming', gameTitle='BeamNG.drive', publicUseConfirmed=False)


def run():
    require(__debug__, 'Enable assertions for the project input checks')
    with reserve('qa-100'):
        e.configure()
        doc = validate_encoded()
        pin = sha(e.qa/'encoded.json')
        segments = e.split()
        a, b = [test_movie(k, segments) for k in MOVIES]
        soundtrack = compare_audio(e.media/'master.m4a', doc['frames'])
        require(a['decodedAudio'] == b['decodedAudio'] == soundtrack['decodedAudio']
                and a['frames'] == b['frames'] and a['events'] == b['events'], 'Master mismatch')
        metadata = meta()
        files = {f.name: sha(f) for f in e.dest.iterdir() if f.is_file()}
        require(set(files) == ENCODED | EXTRAS and sha(e.qa/'encoded.json') == pin and
                validate_encoded() == doc and all(audit['verifier'] == sha(Path(__file__))
                for audit in (a, b)), 'Changed input or unexpected deliverable')
        store(e.qa/'validation.json', dict(encodedSha=pin, captioned=sha(e.qa/'captioned-audit.json'),
              clean=sha(e.qa/'clean-audit.json'), audio=a['decodedAudio'], files=files,
              metadata=metadata, userApproved=False))
    print('Decoded both', sha(e.qa/'validation.json'), flush=True)


if __name__ == '__main__':
    run()
