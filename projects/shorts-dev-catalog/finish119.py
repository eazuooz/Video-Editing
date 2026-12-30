"""#119 paired-master checks. No changes to the recorded pictures or sound.

inspect(a, review_sha, encoded_sha, copy_sha) checks the proposed receipt.
run(...) is the only production path. checked(...) verifies a prior receipt.
The G2 poster is read separately and may also occur in the edit. Every
Unity panel includes four simultaneous 432px cells, including the two
labelled diagrams in the lower row of D7. Gameplay uses the full square.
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
import compose119
import clock119
import encode119 as encoder
import sound119
import game119 as game
from clock130 import require
from game119 import PLAN, STEP
from series import P, read, sha
from verify103_terms import check_clock, check_ink, compare_view, mae

from finish117 import FLAGS, METRICS, SQUARE, TOOLS as COMMON, _sound, _extras, _sample, _evidence
from finish118 import _compare as _square

SOURCE = Path(__file__)
PINS = {119: PLAN}
LAYOUT = {119: compose119}
COPY = 'f29fb2b93cc1ba32cadc0857b755cc3f821817df95fca5d135f862d1dd01364c'
TOOLS = {
    **COMMON, **compose119.SOURCES, **clock119.SOURCES, **sound119.TOOLS,
    'finish117.py': 'abd05567065fb3e3cc036167210e531a323f05c8dc48062f4eb59b799aeb8b31',
    'finish118.py': '4a569a129accf890020be796d593b9dc4fdee7eb56a5386d0cf52f93e8412ed9',
    'encode118.py': '7308632a7e9ab02b647a861bcec475968fb24fa69b1dc1782e6f21e10b332e03',
    'encode119.py': 'b568c7fedac69cfa3355134ef1c47775c96866d0e57d4a7219b689ca40f6c00b',
    'compose119.py': '0f1624cc653b3f4d15c3884c1db095b48b48c29e229050f7106b6a916b43f26c',
    'guide_body119.py': 'e1f75fdd14c40a27e4a15acb930112c594a2e43126aec9769af36e40d0821bd9',
    'impact119.py': 'e38caa9b4cc6feb5aa172d6fff2c7d15203009b1cb1fb1215047b583bbd35f7d',
    'sound119.py': '6ba8e9e7368d77101eb1de41eb0efb4c0f61592218fde678d482c22bcb7e8ccd',
}
CELLS = tuple((x,y,432,432) for y in (60,552) for x in (60,492))


def _poster(plan, log):
    row = game.cover_row(plan, log)
    # JSON uses x, y, width, height. The Reader uses left, top, right, bottom.
    return row, dict(row, viewport=plan['coverCandidate']['viewport'], independent=True)


def _window(job, plan, cover):
    require(type(cover) is int and cover == game.COVER, 'Expected wide G2 cover at 8662')
    log = game._records(plan)
    rows = game.index(job, plan, log)
    windows = []
    for shot in ('G1','G2','G3'):
        cues = [c for c in job['cues'] if c['shot']==shot]
        entries = [rows[shot,p] for c in cues for p in c['sourcePts']]
        first, stop = entries[0]['pts'], entries[-1]['pts']+STEP
        cut, = plan['gameShots'][shot]['cuts']
        require(cut['timeBase']==[1,60000] and cut['window']==shot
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
    require(sha(game.binding.local(plan_file,P)) == PINS[n] and
            sha(game.binding.local(copy_file,P)) == copy_sha == COPY, 'Check locked plan or copy')
    plan, doc = read(plan_file), read(copy_file)
    require(plan['n'] == doc['n'] == n and plan['status'] == 'locked' and doc['plan'] == job['plan']
            and doc['localReviewOnly'] is True and all(doc[k] is False for k in
            ('publicUseConfirmed','approved','uploaded')), 'Check local copy scope')
    sound119.check_credits(doc)
    for lang, title in (('ko','title'), ('en','titleEn')):
        text = doc[lang]['description']
        require(doc[lang]['title'] == plan[title] and len(plan[title]) <= 100
                and plan[title].count('#') == 5 and plan['reference']['url'] in text
                and 'VoxCPM2' in text and 'CC BY' in text
                and all(slot['credit'][k] in text for slot in plan['gameShots'].values()
                        for k in ('url','author','title')), 'Check title or attribution '+lang)
    cover, edits = _window(job, plan, doc['coverSourceFrame'])
    return doc, cover, edits


def _compare(full, stack, cue, burned, reactions):
    """Check the complete v3 page, then compare the four cells independently."""
    stats = _square(full, stack, cue, burned, reactions)
    if cue['shot'] in game.TARGETS:
        # The game still has no rings or arrows. Its identifying text is
        # between the title and the picture, not in the four model bands.
        require('sourcePts' in cue and 'clockFrames' not in cue,'Wrong game layout')
        check_ink(full[300:396],stack[300:396])
        return stats
    require('sourcePts' not in cue and 'clockFrames' in cue
            and cue['shot']==f"D{clock119.motion.VIEWS[cue['id']]}",'Wrong model layout')
    actual,ref = full[SQUARE],stack[SQUARE]
    for x,y,w,h in CELLS:
        # Include the full label at each column, and each 5 px centre divider.
        band = np.s_[y-60:y,x:x+w]
        check_ink(actual[band],ref[band])
        require(mae(actual[band],ref[band])<8,'Changed TABS label')
        err,corr = compare_view(actual,ref,(x,y,w,h))
        require(err<13 and corr>.94,('Changed TABS cell',x,y,err,corr))
        stats['error'] = max(stats['error'],err)
        stats['correlation'] = min(stats['correlation'],corr)
    for area in (np.s_[:,:60],np.s_[:,924:],np.s_[60:492,490:495],np.s_[552:984,490:495]):
        check_ink(actual[area],ref[area])
    return stats


def _decode(a, b, preview, cover):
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
    a.owned('decode-119')
    return records, images, _cover_panel(cover)


def _inputs(a, review_sha, encoded_sha, copy_sha):
    require(__debug__ and encoder.PINS==PINS and PLAN==compose119.PLAN==clock119.PLAN==sound119.PLAN
            and all(sha(game.binding.local(P/name,P))==v for name,v in TOOLS.items()),
            'Check decoder sources')
    b = a.inputs()
    pin, _, job, _, _, qa, _, dest = b
    rec = encoder.checked(a, review_sha)
    encoder._local(qa, encoder.Q/str(rec['n'])/('edition-'+rec['inputs'][:20]))
    require(rec['inputs'] == pin and rec['source']==TOOLS['encode119.py']
            and rec['dest'] == dest.as_posix() and sha(qa/'encoded.json') == encoded_sha
            and read(qa/'encoded.json') == rec and read(qa/'timeline.json') == job
            and sha(qa/'preview/proof.json') == rec['proof'], 'Different encoded edition')
    preview = {r['n']:r['rgb'] for r in read(qa/'preview/proof.json')['frames']}
    compose119._validate(job)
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
