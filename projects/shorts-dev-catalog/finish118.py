"""#118 paired-master checks. No changes to the recorded pictures or sound.

inspect(a, review_sha, encoded_sha, copy_sha) checks the proposed receipt.
run(...) is the only production path. checked(...) verifies a prior receipt.
The independent G1b poster is a separate read, never an extra picture in
either edit. Unity is one desk, not two separately cropped cameras.
"""
from contextlib import ExitStack, closing
from hashlib import sha256
import json
import math
from pathlib import Path

import av
import numpy as np
from PIL import Image

import catalog_decode as check
import catalog_edit as edit
import compose118
import game118 as game
from clock130 import require
from game118 import PLAN, STEP
from sound118 import check_credits
from series import P, read, sha
from verify103_terms import check_clock, check_ink, check_tile, compare_view, mae

# Share only invariant v3 operations (paired AAC, poster layout, sample files,
# receipt inventory). No #117 clock, camera logic, paths or launch functions.
from finish117 import FLAGS, METRICS, SQUARE, TOOLS as COMMON, _sound, _extras, _sample, _evidence

SOURCE = Path(__file__)
PINS = {118: PLAN}
LAYOUT = {118: compose118}
TOOLS = {
    **COMMON,
    'finish117.py': 'abd05567065fb3e3cc036167210e531a323f05c8dc48062f4eb59b799aeb8b31',
    'game118.py': 'e19abcd54e44257bb012c2c4d82be6e79611d2a85cab49802448c1d523d964ec',
    'compose118.py': '199d6f4178738361823af76f0acfffecd7288c3efd6adb8b24d5ccd0ef4ef824',
    'sound118.py': 'c3ed5579e1ad87e5db861634c6e7af14c61228c78298c1f8c37f1d6516262596',
}


def _poster(plan, log):
    row = game.cover_row(plan, log)
    # JSON uses x, y, width, height. The Reader uses left, top, right, bottom.
    return row, dict(row, viewport=plan['coverCandidate']['viewport'], independent=True)


def _window(job, plan, cover):
    require(type(cover) is int and cover == game.COVER, 'Expected the tight G1b cover')
    log = game._records(plan)
    rows = game.index(job, plan, log)
    windows = []
    for shot in ('G1','G2','G3'):
        cues = [c for c in job['cues'] if c['shot']==shot]
        entries = [rows[shot,p] for c in cues for p in c['sourcePts']]
        first, stop = entries[0]['pts'], entries[-1]['pts']+STEP
        cut, = plan['gameShots'][shot]['cuts']
        require(cut['timeBase']==[1,60000] and cut['window']==shot+'b'
                and [r['pts'] for r in entries]==list(range(first,stop,STEP))
                and [r['frame'] for r in entries]==list(range(cues[0]['start'],cues[0]['start']+len(entries))),
                'Discontinuous edit or changed crop '+shot)
        windows.append(dict(shot=shot,clip=game.CLIP,window=cut['window'],scale='1/60000',
                            firstPts=first,endPts=stop,viewport=cut['viewport']))
    return _poster(plan, log)[1], windows


def _cover_panel(cover):
    """Only inside the decode reservation, after editor has pinned the same source."""
    plan = game._read(game.binding.PLAN, PLAN)
    row, expected = _poster(plan, game._records(plan))
    require(cover==expected and row['frame'] is None, 'Changed independent cover')
    key = row['shot'],row['pts']
    with closing(game.Reader({key:row})) as reader:
        still = reader(*key)
        require(not reader.seen and still.size==(1080,1080) and still.mode=='RGB',
                'Poster must not count as an edited frame')
        return still.resize((984,984),Image.Resampling.LANCZOS)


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


def _compare(full, stack, cue, burned, reactions):
    """Check the actual 984² drawing, including the middle and enlarged detail cells."""
    require(full.shape==(1920,1080,3) and stack.shape==(2160,1080,3), 'Wrong v3 layout')
    tile = check_tile(full[1480:1720],stack[1920:2160] if burned else stack[1480:1720],burned)
    title = mae(full[:396:4,::4],stack[:396:4,::4])
    require(title<6,'Changed title or flashback')
    for area in (np.s_[:396:3,::3],np.s_[396:1380:3,:48:3],np.s_[396:1380:3,1032::3],
                 np.s_[1380:1480:3,::3],np.s_[1720:1920:3,::3]):
        check_ink(full[area],stack[area])
    if cue['id'] in reactions:
        require(mae(full[1386:1474,496:584],stack[1386:1474,496:584])<10, 'Reaction changed')
    actual, expected = full[SQUARE], stack[SQUARE]
    err,corr = compare_view(actual,expected,(0,0,984,984))
    require(err<13 and corr>.94, ('Changed square',err,corr))
    # Keep the local luma stroke test over the entire field. There is no
    # 60-pixel centre divider and no second-camera variance requirement.
    rgb,ref = actual[::2,::2], expected[::2,::2]
    delta = rgb.astype(np.int16)-ref
    signal = np.abs(27*delta[...,0]+92*delta[...,1]+9*delta[...,2])
    require(np.count_nonzero(signal>85*128)<10,'Drawing stroke or label changed')
    colour = float(np.abs(delta).mean())
    luma = float(signal.mean()/128)
    require(luma<10 and colour<13, ('Desk or game pixel mismatch',luma,colour))
    if np.std(actual[::10,::10,1])<=20:
        require(mae(actual,expected)<10,'Low contrast mismatch')
    return dict(error=err,correlation=corr,luma=luma,colour=colour,tile=tile,title=title)


def _decode(a, b, preview, cover):
    import encode118 as encoder
    _, _, job, rows, _, qa, _, dest = b
    n = job['n']
    images, records = {}, {}
    previous = None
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
                if name == 'captioned' and at in preview:
                    images.update(_sample(qa,at,full))
        require(all(next(stream,None) is None for stream in streams.values())
                and video.seen == games and len(games) == job['gameFrames'], 'Wrong playback coverage')
    a.owned('decode-118')
    return records, images, _cover_panel(cover)


def _inputs(a, review_sha, encoded_sha, copy_sha):
    import encode118 as encoder
    require(__debug__ and encoder.PINS==PINS and all(sha(P/name)==v for name,v in TOOLS.items()),
            'Check decoder sources')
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
    import encode118 as encoder
    require(not any(p.exists() or p.is_symlink() for p in (qa/'decode-start.json',qa/'decoded.json'))
            and not any(qa.glob('decoded-*.jpg')) and set(p.name for p in dest.iterdir()) == encoder.FILES,
            'Inspect prior decode or partial work')


def run(a, review_sha, encoded_sha, copy_sha):
    import encode118 as encoder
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
