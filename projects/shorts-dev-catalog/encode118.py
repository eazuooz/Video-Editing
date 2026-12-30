"""Local v3 paired masters for the reviewed 118 skribbl.io revision.

The episode assembly owns inputs(), verify(bundle) including the selected voice,
samples(job), captions(job), resource(phase), owned(phase) and editor(job, rows).
Call inspect(assembly, review_sha) before make(assembly, review_sha). checked()
validates the recorded result without starting an encoder. No publication.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

import catalog_edit as edit
from clock130 import require
from game118 import PLAN
PINS = {118: PLAN}
from series import A, D, P, Q, W, read, sha

SOURCE = Path(__file__)
FILES = {'ko.srt', 'en.srt', 'clean.mp4', 'captioned.mp4'}
PIXELS = 1080*2160*3


def _local(path, expected):
    """Allow the D: junction itself, never an alternate edition or a nested link."""
    canonical = D.resolve()/expected.relative_to(D)
    require(path in (expected, canonical) and path.resolve() == canonical, 'Check edition path')
    return path


def _proof(a, b, review):
    pin, meta, job, rows, pcm, qa, media, dest = b
    n, key = job['n'], pin[:20]
    require(__debug__ and type(n) is int and n in PINS and job['plan'] == meta['plan'] == PINS[n]
            and re.fullmatch('[0-9a-f]{64}', pin) and job['fps'] == 60 and
            job['frames'] == (job['samples48']+799)//800 and job['sourceAudio'] is False and
            job['localReviewOnly'] is True, 'Not the reviewed local timeline')
    _local(qa, Q/str(n)/('edition-'+key))
    _local(media, A/str(n)/key)
    _local(dest, W/(f'edition{n}-'+key))
    a.verify(b)  # Must include the accepted full mix and the selected voice listening audit.
    require(sha(qa/'inputs.json') == pin and read(qa/'inputs.json') == meta and
            sha(qa/'timeline.json') == meta['clock'] and read(qa/'timeline.json') == job and
            sha(qa/'subtitles.json') == meta['subtitles'], 'Changed assembly')
    subs, en = a.captions(job)
    require(read(qa/'subtitles.json') == subs and read(qa/'english.json') == en and
            en['holds'] == [] and len(subs) == len(job['cues']), 'Check bilingual sidecars')
    for s, c in zip(subs, job['cues'], strict=True):
        require((s['id'], s['ko'], s['start'], s['end']) ==
                (c['id'], c['ko'], c['captionStart'], c['captionEnd']) and s['en'].strip(),
                'Changed measured subtitle or empty translation')
    notes = P/f'trials/{n}-preview-review-v1.json'
    folder = qa/'preview'
    require(sha(notes) == review, 'Inspect the exact screen review')
    study = read(notes)
    require(study['n'] == n and study['edition'] == pin and study['holds'] == [] and
            study['localReviewOnly'] is True and study['humanApproved'] is False and
            study['preview'] == sha(folder/'proof.json') and study['levels'] == sha(qa/'levels.json'),
            'Unresolved screen review or changed preview')
    proof = read(folder/'proof.json')
    frames = proof['frames']
    expected = list(a.samples(job))
    require(proof['pin'] == pin and proof['levels'] == study['levels'] and
            read(qa/'levels.json')['aac'] == sha(media/'master.m4a') and
            [r['n'] for r in frames] == expected == sorted(set(expected)) and
            {r['id'] for r in frames} == {c['id'] for c in job['cues']}, 'Incomplete preview')
    for r in frames:
        c = job['cues'][r['id']-1]
        require(c['id'] == r['id'] and c['shot'] == r['shot'] and
                c['start'] <= r['n'] < c['start']+c['count'] and
                re.fullmatch('[0-9a-f]{64}', r['rgb']), 'Misplaced preview frame')
    require(proof['sheets'] and all(Path(k).name == k and k.endswith('.png') and
            sha(folder/k) == v for k,v in proof['sheets'].items()), 'Changed preview sheets')
    return {r['n']: r['rgb'] for r in frames}


def inspect(a, review):
    """Return the exact preview hashes, keyed by output frame. No encoder."""
    return _proof(a, a.inputs(), review)


def stacks(job, reel, preview):
    """Preserve every game PTS. Reuse only an identical, consecutive demo state."""
    n = 0
    for cue in job['cues']:
        require(cue['start'] == n and cue['count'] > 0, 'Shifted scene')
        previous = None
        for i in range(cue['count']):
            if cue['shot'].startswith('G'):
                key = n
            else:
                value = cue.get('resultFrame')
                key = (cue['clockFrames'][i], n >= cue['anchorFrame'],
                       value is not None and n >= value, cue['captionStart'] <= n < cue['captionEnd'])
            if key != previous:
                stack = reel.pair(n)
                require(stack.size == (1080,2160) and stack.mode == 'RGB', 'Wrong paired shape')
                previous = key
            if n in preview:
                rgb = edit.captioned(stack).tobytes()
                require(sha256(rgb).hexdigest() == preview[n], f'Different reviewed frame {n}')
            yield n, cue, stack
            n += 1
    require(n == job['frames'], 'Incomplete visual coverage')


def _write(path, obj):
    with path.open('xb') as stream:
        stream.write((json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode())


def _ticket(b, review):
    pin, meta, job, rows, pcm, qa, media, dest = b
    return dict(n=job['n'], inputs=pin, plan=job['plan'], source=sha(SOURCE), preview=review,
                proof=sha(qa/'preview/proof.json'), levels=sha(qa/'levels.json'),
                args=edit.encode_args(dest, media/'master.m4a'))


def checked(a, review):
    """Rehash both masters and exact measured sidecars. Leave decode QA separate."""
    b = a.inputs()
    _proof(a, b, review)
    pin, meta, job, rows, pcm, qa, media, dest = b
    ticket = _ticket(b, review)
    require(read(qa/'encode-start.json') == ticket, 'Check the encoder receipt')
    rec = read(qa/'encoded.json')
    require(all(rec[k] == v for k,v in ticket.items() if k != 'args') and
            rec['start'] == sha(qa/'encode-start.json') and rec['dest'] == dest.as_posix() and
            rec['frames'] == job['frames'] and rec['samples48'] == job['samples48'] and
            rec['gameFrames'] == job['gameFrames'] and rec['gameFrames'] <= rec['runs'] <= job['frames']
            and rec['localReviewOnly'] is True and rec['humanApproved'] is False and
            set(rec['files']) == FILES and all(sha(dest/f) == rec['files'][f] for f in FILES),
            'Changed paired masters')
    subs = read(qa/'subtitles.json')
    for lang in ('ko','en'):
        require((dest/(lang+'.srt')).read_bytes() == edit.sidecar(subs,lang).encode(), 'Changed sidecar')
    levels = read(qa/'levels.json')
    require(rec['masterPackets'] == levels['masterPackets'], 'Changed master packets')
    edit.check_pair(levels['final'], levels['masterPackets'], rec['audio'])
    return rec


def _stream(a, phase, job, reel, args, preview, worker, guard):
    runs, last = 0, None
    with subprocess.Popen(args, stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW) as out:
        try:
            worker.update(child=guard.identity(out.pid))
            for n, cue, frame in stacks(job, reel, preview):
                if n % 600 == 0:
                    a.owned(phase)
                    print(n, cue['id'], cue['shot'], flush=True)
                if frame is not last:
                    pixels = frame.tobytes()
                    last = frame
                    runs += 1
                require(len(pixels) == PIXELS and out.stdin.write(pixels) == PIXELS, 'Short frame')
        finally:
            out.stdin.close()
        require(out.wait() == 0, 'Encoding failed')
    return runs


def _fresh(qa, dest, session):
    paths = [dest, qa/'encode-start.json', qa/'encoded.json', qa/'decoded.json']
    if session is not None:
        paths.append(session)
    require(all(not p.exists() and not p.is_symlink() for p in paths), 'Check prior encoder or output')


def make(a, review):
    """One guarded paired encode. Retain all partial evidence on any failure."""
    b = a.inputs()
    pin, meta, job, rows, pcm, qa, media, dest = b
    preview = _proof(a, b, review)
    n = job['n']
    phase = f'encode-{n}'
    session = W/f'encode{n}-session.json'
    _fresh(qa, dest, session)
    ticket = _ticket(b, review)
    game_frames = {c['start']+i for c in job['cues'] if c['shot'].startswith('G')
                   for i in range(c['count'])}
    require(len(game_frames) == job['gameFrames'] > 0, 'Wrong game coverage')
    with a.resource(phase):
        g, lock = a.owned(phase)
        worker = g.SingleWorker(path=session)
        worker.acquire()
        try:
            with a.editor(job, rows) as (reel, reader):
                _fresh(qa, dest, None)
                require(a.inputs()[0] == pin and _proof(a,b,review) == preview and
                        _ticket(b,review) == ticket and not g.busy_reason(own_token=lock['token']),
                        'Changed input or resource')
                a.owned(phase)
                _write(qa/'encode-start.json', ticket)
                dest.mkdir()
                subs = read(qa/'subtitles.json')
                for lang in ('ko','en'):
                    with (dest/(lang+'.srt')).open('xb') as out:
                        out.write(edit.sidecar(subs,lang).encode())
                runs = _stream(a, phase, job, reel, ticket['args'], preview, worker, g)
                require(reader.seen == game_frames, 'Changed game playback coverage')
            a.owned(phase)
            levels = read(qa/'levels.json')
            audio = {k: dict(packets=edit.audio_hash(dest/(k+'.mp4')), levels=edit.measure(dest/(k+'.mp4')))
                     for k in edit.VARIANTS}
            edit.check_pair(levels['final'], levels['masterPackets'], audio)
            require(a.inputs()[0] == pin and _ticket(b,review) == ticket == read(qa/'encode-start.json')
                    and _proof(a,b,review) == preview, 'Source changed while encoding')
            a.owned(phase)
            rec = {k:v for k,v in ticket.items() if k != 'args'}
            rec.update(start=sha(qa/'encode-start.json'), frames=job['frames'], samples48=job['samples48'],
                       dest=dest.as_posix(), files={k:sha(dest/k) for k in sorted(FILES)}, runs=runs,
                       masterPackets=levels['masterPackets'], gameFrames=len(game_frames), audio=audio,
                       localReviewOnly=True, humanApproved=False)
            _write(qa/'encoded.json', rec)
            return checked(a, review)
        finally:
            worker.close()
