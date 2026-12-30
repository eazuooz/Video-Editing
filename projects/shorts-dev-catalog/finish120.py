"""Tetris Effect #120. Decode both delivered masters under the assembly guard.

inspect checks inputs only. checked revalidates an existing receipt. Only run
starts a paired decode. The poster uses its own reader, independent of playback.
The source PTS are milliseconds, including both 16 ms and 17 ms packets.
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
import compose120
import clock120
import encode120 as encoder
import sound_pick120 as sound
import game120 as game
from clock130 import require
from game120 import PLAN
from series import P, read, sha
from verify103_terms import check_clock, check_ink, compare_view, mae

from finish117 import FLAGS, METRICS, SQUARE, TOOLS as COMMON, _sound, _extras, _sample, _evidence
from finish118 import _compare as _square


SOURCE = Path(__file__)
PINS = {120: PLAN}
LAYOUT = {120: compose120}
COPY = encoder.TOOLS['trials/120-copy-v1.json']
TOOLS = {
    **COMMON, **compose120.SOURCES, **encoder.TOOLS,
    'finish117.py':'abd05567065fb3e3cc036167210e531a323f05c8dc48062f4eb59b799aeb8b31',
    'finish118.py':'4a569a129accf890020be796d593b9dc4fdee7eb56a5386d0cf52f93e8412ed9',
    'compose120.py':'e43647853bab7388bf41c83ed8f7bf6aa3e201e91d4f3cd5ea8f9736a1b52dd4',
    'encode120.py':'a880f55c75442cffd5cac7e09eb8730884ca2305883cca83f6f9846eb82ac323',
    'trials/120-lead.json':'901f163406ef01cc13587c79edf2872694695854a45d456ec1096071970a7dc2',
}
# Each camera is 486 high with its own 54 px label before the 1080 → 984 resize.
CELLS = ((0,49,984,443),(0,541,984,443))


def _poster(plan,log):
    row = game.cover_row(plan,log)
    cut, = plan['gameShots'][row['shot']]['cuts']
    return row,dict(row,viewport=cut['viewport'],independent=True)


def _window(job,plan,cover):
    require(type(cover) is int and cover==game.COVER,'Expected the G1a bar at frame 9581')
    log = game._records(plan)
    rows = game.index(job,plan,log)
    windows = []
    for shot,name in game.WINDOWS.items():
        cues = [c for c in job['cues'] if c['shot']==shot]
        entries = [rows[shot,p] for c in cues for p in c['sourcePts']]
        first,last = entries[0],entries[-1]
        cut, = plan['gameShots'][shot]['cuts']
        require(cut['window']==name and cut['timeBase']==[1,1000]
                and [r['frame'] for r in entries]==list(range(cues[0]['start'],cues[0]['start']+len(entries)))
                and all(a['endPts']==b['pts'] and a['sourceFrame']+1==b['sourceFrame']
                        for a,b in zip(entries,entries[1:])), 'Discontinuous game exposure '+shot)
        windows.append(dict(shot=shot,clip=game.CLIP,window=name,scale='1/1000',
                            firstPts=first['pts'],endPts=last['endPts'],viewport=cut['viewport']))
    return _poster(plan,log)[1],windows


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
    sound.check_credits(doc)
    lead_file = P/'trials/120-lead.json'
    require(sha(game.binding.local(lead_file,P))==plan['study']==TOOLS['trials/120-lead.json'],
            'Changed B74 source study')
    reference = read(lead_file)['referenceStudy']['url']
    for lang, title in (('ko','title'), ('en','titleEn')):
        text = doc[lang]['description']
        require(doc[lang]['title'] == plan[title] and len(plan[title]) <= 100
                and plan[title].count('#') == 5 and reference in text and all(url in text for url in plan['docs'])
                and 'VoxCPM2' in text and 'CC BY' in text
                and all(slot['credit'][k] in text for slot in plan['gameShots'].values()
                        for k in ('url','author','title')), 'Check title or attribution '+lang)
    cover, edits = _window(job, plan, doc['coverSourceFrame'])
    return doc, cover, edits


def _compare(full,stack,cue,burned,reactions):
    """Check the page, both native views, and each full-width line of text."""
    stats = _square(full,stack,cue,burned,reactions)
    check_ink(full[300:396],stack[300:396])
    if cue['shot'] in game.WINDOWS:
        require('sourcePts' in cue and 'clockFrames' not in cue,'Wrong game layout')
        return stats
    require('sourcePts' not in cue and 'clockFrames' in cue
            and cue['shot']==f"D{clock120.motion.VIEWS[cue['id']]}",'Wrong token layout')
    actual,ref = full[SQUARE],stack[SQUARE]
    for x,y,w,h in CELLS:
        band = np.s_[y-49:y,x:x+w]
        check_ink(actual[band],ref[band])
        require(mae(actual[band],ref[band])<8,'Changed token label')
        err,corr = compare_view(actual,ref,(x,y,w,h))
        require(err<13 and corr>.94,('Changed token camera',y,err,corr))
        stats['error'] = max(stats['error'],err)
        stats['correlation'] = min(stats['correlation'],corr)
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
    a.owned('decode-120')
    return records, images, _cover_panel(cover)


def _inputs(a, review_sha, encoded_sha, copy_sha):
    require(__debug__ and encoder.PINS==PINS and PLAN==compose120.PLAN==clock120.PLAN==sound.PLAN
            and all(sha(game.binding.local(P/name,P))==v for name,v in TOOLS.items()),
            'Check decoder sources')
    b = a.inputs()
    pin, _, job, _, _, qa, _, dest = b
    rec = encoder.checked(a, review_sha)
    encoder._local(qa, encoder.Q/str(rec['n'])/('edition-'+rec['inputs'][:20]))
    require(rec['inputs'] == pin and rec['source']==TOOLS['encode120.py']
            and rec['dest'] == dest.as_posix() and sha(qa/'encoded.json') == encoded_sha
            and read(qa/'encoded.json') == rec and read(qa/'timeline.json') == job
            and sha(qa/'preview/proof.json') == rec['proof'], 'Different encoded edition')
    preview = {r['n']:r['rgb'] for r in read(qa/'preview/proof.json')['frames']}
    require(b[1]['programs']['finish120.py']==sha(SOURCE)
            and b[1]['programs']['compose120.py']==sha(P/'compose120.py'),
            'Unpinned #120 decoder or composer')
    compose120._validate(job)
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
