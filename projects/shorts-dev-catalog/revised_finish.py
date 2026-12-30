"""Read both 115/116 masters on the exact local assembly clock.

inspect(a, review_sha, encoded_sha, copy_sha) only verifies documents and files.
run(...) reserves decode-<episode> once. checked(...) rechecks the recorded result.
These are automatic comparisons, separate from watching or listening to the edit.
"""
from contextlib import ExitStack
from hashlib import sha256
import json
import math
from pathlib import Path
import re

import av
import numpy as np
from PIL import Image, ImageDraw

import catalog_decode as check
import catalog_edit as edit
import compose115
import compose116
import mixed130
import revised_encode as encoder
from revised_game import PINS, STEP, require
from revised_sound import check_credits
from series import P, read, sha
from verify103_terms import check_clock, check_ink, keep, mae, picture

SOURCE = Path(__file__)
TOOLS = {
    'catalog_decode.py': '7631512d304d6a9219ba8576b63c76799712cfc0d70d43e1dd4c1be2c173e427',
    'catalog_edit.py': '443e958356e4c817b517ccf3f68af690107cf80737a7c61ee7d8378c0ca13e94',
    'verify103_terms.py': 'f1bc9edae3b77a681ecd22d4e9dea0c461af26354d22fd00ae367dd17eb4db74',
    'mixed130.py': 'f1f876d3efabb46aaa8d5b673c477cb92e24f5927999080a8e386d03132d2017',
    'voice130.py': '8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
}
LAYOUT = {115: compose115, 116: compose116}
METRICS = {'error', 'correlation', 'luma', 'colour', 'tile', 'title'}
FLAGS = dict(decodedListening=False, fullPlayback=False, localReviewOnly=True,
             publicUseConfirmed=False, humanApproved=False, registered=False)
SQUARE = np.s_[396:1380, 48:1032]


def _window(job, plan, cover):
    """Find one and only one matching frame inside the three *edited* source cuts."""
    require(type(cover) is int and cover >= 0, 'Expected a source frame number')
    windows, matches = [], []
    for shot in ('G1', 'G2', 'G3'):
        slot = plan['gameShots'][shot]
        cut, = slot['cuts']
        cues = [c for c in job['cues'] if c['shot'] == shot]
        times = [t for c in cues for t in c['sourcePts']]
        require(times and all(len(c['sourcePts']) == c['count'] for c in cues)
                and all(type(t) is int and t % STEP == 0 for t in times)
                and times == list(range(times[0], times[-1]+STEP, STEP))
                and cut['pts'][0] <= times[0] <= times[-1] <= cut['pts'][-1]
                and cut['timeBase'] == [1,15360], 'Incorrect game window '+shot)
        windows.append(dict(shot=shot, clip=slot['clip'], firstPts=times[0],
                            endPts=times[-1]+STEP, viewport=cut['viewport']))
        for c in cues:
            if cover*STEP in c['sourcePts']:
                at = c['start'] + c['sourcePts'].index(cover*STEP)
                matches.append(dict(frame=at, pts=cover*STEP, scale='1/15360', sourceFrame=cover,
                                    shot=shot, clip=slot['clip']))
    require(len(matches) == 1, 'Missing or ambiguous cover in the final game cuts')
    return matches[0], windows


def metadata(job, copy_sha):
    n = job['n']
    require(type(n) is int and n in LAYOUT and job['plan'] == PINS[n], 'Unknown lesson')
    plan_file = P/f'plans/{n}.json'
    copy_file = P/f'trials/{n}-copy-v1.json'
    require(sha(plan_file) == PINS[n] and sha(copy_file) == copy_sha, 'Check locked plan or copy')
    plan, doc = read(plan_file), read(copy_file)
    require(plan['n'] == doc['n'] == n and plan['status'] == 'locked' and doc['plan'] == job['plan']
            and doc['localReviewOnly'] is True and all(doc[k] is False for k in
            ('publicUseConfirmed','approved','uploaded')), 'Check local copy scope')
    check_credits(doc)
    for lang, title in (('ko','title'), ('en','titleEn')):
        text = doc[lang]['description']
        require(doc[lang]['title'] == plan[title] and len(plan[title]) <= 100
                and plan[title].count('#') == 5 and plan['reference']['url'] in text
                and 'VoxCPM2' in text and 'CC BY' in text
                and all(slot['credit'][k] in text for slot in plan['gameShots'].values()
                        for k in ('url','author')), 'Check title or attribution '+lang)
    cover, edits = _window(job, plan, doc['coverSourceFrame'])
    return doc, cover, edits


def _texts(doc):
    return {f'{key}.{lang}.txt': (doc[lang][key]+'\n').encode()
            for lang in ('ko','en') for key in ('title','description')}


def _extras(dest, title, doc, panel):
    require(panel.size == (984,984) and panel.mode == 'RGB', 'Wrong game cover')
    cover = Image.new('RGB', (1080,1920), 'black')
    cover.paste(panel, (48,758))
    draw = ImageDraw.Draw(cover)
    for line,y,size,color in zip(title, (582,690), (60,51), (edit.white,edit.gold), strict=True):
        require(edit.text(draw,540,y,line,size,color,875) >= 40, 'Check the lowered title')
    path = dest/'cover.jpg'
    files = {path.name: picture(path, cover, quality=97, subsampling=0)}
    with Image.open(path) as saved:
        require(saved.size == cover.size and saved.mode == 'RGB'
                and mae(np.asarray(saved), np.asarray(cover)) < 5, 'Changed cover')
    for name, data in _texts(doc).items():
        keep(dest/name, data)
        files[name] = sha256(data).hexdigest()
    return files


def _sound(media, dest, samples):
    master = mixed130.decode(media/'master.m4a', samples)
    require(len(master[0]) == samples and 0 <= master[1]-samples < 1024, 'Incorrect audio length')
    for variant in edit.VARIANTS:
        require(mixed130.decode(dest/(variant+'.mp4'), samples) == master, 'Changed AAC in '+variant)
    return dict(samples48=samples, decodedSamples48=master[1], mono24=sha256(master[0]).hexdigest())


def _compare(full, stack, cue, burned, reactions):
    game = 'sourcePts' in cue
    ref = stack[SQUARE]
    stats = check.check_frame(full, stack, burned, cue['id'] in reactions, ref, None, (), game)
    if not game:
        # check_frame already checks the two label strips, margins and each camera.
        # Also check the moving marks inside each camera independently.
        for top in (60,552):
            area = np.s_[top:top+432:2, 60:924:2]
            check_ink(full[SQUARE][area], ref[area])
    return stats


def _sample(qa, n, full):
    image = Image.fromarray(full)
    phone = image.resize((375,667), Image.Resampling.LANCZOS)
    saved = {}
    for size, im in (('full',image),('phone',phone)):
        name = f'decoded-{size}-{n:04}.jpg'
        saved[name] = picture(qa/name, im, quality=94, subsampling=0)
    return saved


def _decode(a, b, preview, cover):
    _, _, job, rows, _, qa, _, dest = b
    n = job['n']
    images, records = {}, {}
    previous = panel = None
    games = {c['start']+i for c in job['cues'] if 'sourcePts' in c for i in range(c['count'])}
    with ExitStack() as ctx:
        reel, video = ctx.enter_context(a.editor(job,rows))
        streams = {v: check.stream_frames(ctx.enter_context(av.open(str(dest/(v+'.mp4')))), job['frames'])
                   for v in edit.VARIANTS}
        for at, cue, stack in encoder.stacks(job, reel, preview):
            if at % 300 == 0:
                a.owned(f'decode-{n}')
                print('Check', n, at, cue['id'], flush=True)
            if previous is not stack:
                data = np.asarray(stack)
                previous = stack
            on = cue['captionStart'] <= at < cue['captionEnd']
            rec = records.setdefault(str(cue['id']), dict(first=at, count=0, visible=0, clean={}, captioned={}))
            rec['count'] += 1
            rec['visible'] += int(on)
            for name, stream in streams.items():
                f = next(stream, None)
                require(f is not None, ('Truncated movie',name,at))
                check_clock(f, at)
                full = f.reformat(format='rgb24', src_colorspace='ITU709').to_ndarray()
                try:
                    stats = _compare(full, data, cue, name == 'captioned' and on, LAYOUT[n].REACTIONS)
                except ValueError as err:
                    raise ValueError((name,at,cue['id'],str(err))) from err
                for key, v in stats.items():
                    require(math.isfinite(v), ('Nonfinite quality metric', name, at, key))
                    choose = min if key == 'correlation' else max
                    rec[name][key] = choose(rec[name].get(key,[v,at]), [v,at])
                if name == 'clean' and at == cover['frame']:
                    require(cue['shot'] == cover['shot'] and cue['sourcePts'][at-cue['start']] == cover['pts'],
                            'Cover outside the selected source frame')
                    panel = Image.fromarray(full[SQUARE].copy())
                if name == 'captioned' and at in preview:
                    images.update(_sample(qa,at,full))
        require(all(next(stream,None) is None for stream in streams.values()) and panel is not None
                and video.seen == games and len(games) == job['gameFrames'], 'Wrong playback coverage')
    return records, images, panel


def _evidence(job, preview, qa, dest, rec, doc, result):
    require(set(result['checks']) == {str(c['id']) for c in job['cues']}, 'Missing cue checks')
    for c in job['cues']:
        entry = result['checks'][str(c['id'])]
        require(entry['first'] == c['start'] and entry['count'] == c['count']
                and entry['visible'] == c['captionEnd']-c['captionStart'], 'Bad caption clock')
        for variant in edit.VARIANTS:
            values = entry[variant]
            require(set(values) == METRICS and all(math.isfinite(v) and type(at) is int
                    and c['start'] <= at < c['start']+c['count'] for v,at in values.values()),
                    'Missing or displaced frame quality measurement')
    images = result['images']
    files = result['files']
    require(set(images) == {f'decoded-{size}-{at:04}.jpg' for at in preview for size in ('full','phone')}
            and all((qa/k).resolve() == qa.resolve()/k and sha(qa/k) == v for k,v in images.items()),
            'Missing or changed review images')
    expected = {**rec['files'], 'cover.jpg': files.get('cover.jpg')}
    expected.update({name:sha256(data).hexdigest() for name,data in _texts(doc).items()})
    require(files == expected
            and set(f.name for f in dest.iterdir()) == set(files)
            and all((dest/k).resolve() == dest.resolve()/k and sha(dest/k) == v for k,v in files.items()),
            'Changed local review assets')
    audio = result['audio']
    require(audio['samples48'] == job['samples48'] and 0 <= audio['decodedSamples48']-job['samples48'] < 1024
            and re.fullmatch('[a-f0-9]{64}', audio['mono24']), 'Wrong decoded audio record')


def _inputs(a, review_sha, encoded_sha, copy_sha):
    require(__debug__ and all(sha(P/name) == digest for name,digest in TOOLS.items()), 'Check decoder sources')
    b = a.inputs()
    pin, _, job, _, _, qa, _, dest = b
    rec = encoder.checked(a, review_sha)
    encoder._local(qa, encoder.Q/str(rec['n'])/('edition-'+rec['inputs'][:20]))
    require(rec['inputs'] == pin and rec['dest'] == dest.as_posix() and sha(qa/'encoded.json') == encoded_sha
            and read(qa/'encoded.json') == rec and read(qa/'timeline.json') == job
            and sha(qa/'preview/proof.json') == rec['proof'], 'Different encoded edition')
    preview = {r['n']:r['rgb'] for r in read(qa/'preview/proof.json')['frames']}
    doc, cover, edits = metadata(job, copy_sha)
    unity = job['frames']-job['gameFrames']
    require(unity == job.get('engineFrames',unity) > 0, 'Wrong Unity coverage')
    header = dict(n=job['n'], inputs=pin, encoded=encoded_sha, preview=review_sha, plan=job['plan'],
                  frames=job['frames'], samples48=job['samples48'], subtitles=sha(qa/'subtitles.json'),
                  english=sha(qa/'english.json'), verifier=sha(SOURCE), coverage=dict(game=job['gameFrames'],
                  unity=unity, sourceAudio=False), copy=copy_sha, cover=cover, edits=edits, **FLAGS)
    return b, preview, rec, doc, header


def inspect(a, review_sha, encoded_sha, copy_sha):
    return _inputs(a, review_sha, encoded_sha, copy_sha)[-1]


def checked(a, review_sha, encoded_sha, copy_sha, *, decoded_sha=None):
    """Read-only. Supply the accepted decoded_sha when consuming a prior proof."""
    b, preview, rec, doc, header = _inputs(a, review_sha, encoded_sha, copy_sha)
    _, _, job, _, _, qa, _, dest = b
    require(read(qa/'decode-start.json') == header, 'Changed decoder ticket')
    raw = (qa/'decoded.json').read_bytes()
    if decoded_sha is not None:
        require(sha256(raw).hexdigest() == decoded_sha, 'Different decode proof')
    result = json.loads(raw)
    require(all(result[k] == v for k,v in header.items()), 'Changed decoder receipt')
    _evidence(job, preview, qa, dest, rec, doc, result)
    return result


def _fresh(qa, dest):
    require(not any(p.exists() or p.is_symlink() for p in (qa/'decode-start.json',qa/'decoded.json'))
            and not any(qa.glob('decoded-*.jpg')) and set(p.name for p in dest.iterdir()) == encoder.FILES,
            'Inspect prior decode or partial work')


def run(a, review_sha, encoded_sha, copy_sha):
    args = (a, review_sha, encoded_sha, copy_sha)
    b, preview, rec, doc, header = _inputs(*args)
    pin, _, job, _, _, qa, media, dest = b
    phase = f"decode-{job['n']}"
    _fresh(qa,dest)
    with a.resource(phase):
        a.owned(phase)
        _fresh(qa,dest)
        require(a.inputs()[0] == pin and sha(qa/'encoded.json') == encoded_sha
                and encoder._proof(a,b,review_sha) == preview and metadata(job,copy_sha)[0] == doc,
                'Inputs changed while waiting')
        encoder._write(qa/'decode-start.json',header)
        audio = _sound(media, dest, job['samples48'])
        checks, images, panel = _decode(a, b, preview, header['cover'])
        a.owned(phase)
        files = {**rec['files'], **_extras(dest, LAYOUT[job['n']].TITLE, doc, panel)}
        result = dict(header, audio=audio, checks=checks, images=images, files=files)
        require(_inputs(*args)[-1] == header == read(qa/'decode-start.json'), 'Source changed during checks')
        _evidence(job, preview, qa, dest, rec, doc, result)
        a.owned(phase)
        encoder._write(qa/'decoded.json', result)
        print('Decoded', sha(qa/'decoded.json'), flush=True)
        return result
