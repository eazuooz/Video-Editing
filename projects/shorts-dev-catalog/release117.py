"""Local 117 bridge from verified decoder and blind readback to the PC board.

inspect(a, decoded_sha, listen_sha) and review(...) are read-only.
package(...) checks the completed mix (never starts ASR), installs only the
nine files, then stops. Use board117 --player before review / record.
Assembly.scope closes once O/n exists, so the later checks use immutable QA
and the installed files. No destructive cleanup, upload or public approval.
"""
from hashlib import sha256
from pathlib import Path
import shutil
import wave

import board117 as board
import finish117 as finish
import mixed117 as mixed
from board117 import P, Q, W, PINS, canonical, require, read, sha

STAGES = ('viewer-question-and-answer', 'demonstration-counterexample', 'final-output-and-regression')
SCENES = {117:19}


def sha_bytes(doc):
    return sha256(board.encode(doc)).hexdigest()


def _text(*values):
    return all(isinstance(v,str) and v.strip() for v in values)


def _windows(pcm, windows):
    """Windows may overlap or revisit words. Their union must cover the full mono PCM."""
    end = 0
    for w in windows:
        a,b = w['start'],w['end']
        require(type(a) is type(b) is int and 0 <= a <= end and a < b <= len(pcm)//2 and
                sha256(pcm[a*2:b*2]).hexdigest() == w['sha256'], 'Gap or changed listening window')
        end = max(end,b)
    require(end*2 == len(pcm) > 0, 'Unheard or truncated tail')


def check_audio(edition, decoded_sha, listen_sha):
    n, q = edition.n,edition.qa
    listen = P/f'trials/{n}-final-listen-v1.json'
    root = canonical(q/'mix-readback')
    log, proof, audit, meta = map(read,(listen,q/'decoded.json',root/'audit.json',root/'job.json'))
    require(sha(listen) == listen_sha and log['n'] == audit['n'] == proof['n'] == meta['n'] == n and
            log['audit'] == sha(root/'audit.json') and log['holds'] == [] and
            log['decoded'] == audit['decoded'] == meta['decoded'] == decoded_sha == sha(q/'decoded.json')
            and _text(log['method'],log['levels'],log['limitations']) and
            all(log[k] is False for k in ('humanListening','realtimePlayback','humanApproved','publicUseConfirmed')),
            'Wrong listening record or unresolved hold')
    mon = audit['monitor']
    require(len(audit['records']) == len(log['observations']) == SCENES[n] and _text(*log['observations'])
            and audit['plan'] == proof['plan'] == meta['plan'] == PINS[n] and
            audit['files']['job.json'] == sha(root/'job.json') and meta['files'] == proof['files']
            and meta['inputs'] == proof['inputs'] == sha(q/'inputs.json') and proof['inputs'][:20] == edition.key
            and mon == meta['monitor'] == read(q/'listening-source.json') and mon['decoded'] == decoded_sha
            and mon['file'] == proof['files']['captioned.mp4'] and mon['source'] == sha(Path(mixed.__file__))
            and audit['automatic'] is True and audit['humanApproved'] is False and audit['localReviewOnly'] is True,
            'Changed monitor, take list or edition')
    ids = [f's{i+1:02}' for i in range(SCENES[n])]
    joins = audit['levels']['joins']
    require([r['take'] for r in audit['records']] == ids and
            [(j['before'],j['after']) for j in joins] == list(zip(ids,ids[1:])) and
            all(j['flag'] is False and abs(j['db']) < 3 for j in joins), 'Check audio joins')
    for name,pin in audit['files'].items():
        require(not Path(name).is_absolute() and '..' not in Path(name).parts and
                sha(canonical(root/name)) == pin, 'Changed mixed readback '+name)
    wav = canonical(q/'listen-24k.wav')
    total = proof['samples48']
    with wave.open(str(wav),'rb') as w:
        require(w.getparams()[:5] == (1,2,24000,total//2,'NONE'), 'Wrong listening source')
        pcm = w.readframes(w.getnframes())
    require(len(pcm) == total == mon['samples48'] == audit['samples48'] and sha(wav) == mon['pcm']
            and sha256(pcm).hexdigest() == log['pcm'] == mon['pcmBytes'] == proof['audio']['mono24'],
            'Changed AAC downmix or samples')
    _windows(pcm,log['windows'])
    return audit


def _evidence(ed, proof, decoded_sha, listen_sha):
    """The reviewed sources retain their original locations and revisions."""
    n,q = ed.n,ed.qa
    files = ['inputs.json','timeline.json','selected.json','audit.json','listening.json',
             'levels.json','subtitles.json','english.json','preview/proof.json','encoded.json',
             'decoded.json','mix-readback/audit.json','mix-readback/job.json','listening-source.json']
    pins = {k:sha(canonical(q/k)) for k in files}
    import resume_decode117 as recovery
    driver = '0ad29acc722dd1e44c4509da2bf4d2ee66b9911e06f6ef945e68976f75b69965'
    pins['resume_decode117.py'] = sha(P/'resume_decode117.py')
    pins['decode-start.json'] = sha(canonical(q/'decode-start.json'))
    require(proof['recovery'] == recovery.DRIVER == driver == pins['resume_decode117.py']
            and pins['decode-start.json'] == recovery.TICKET, 'Different comparison path')
    preview = {r['n'] for r in read(q/'preview/proof.json')['frames']}
    stop, _, images = recovery.resume(q,preview)
    require(stop == 7200 and images.items() <= proof['images'].items(), 'Check comparison history')
    for mark in q.glob('resume-check-*.json'):
        pins[mark.name] = sha(canonical(mark))
    for name in ('copy','selected-listen','final-listen','preview-review','revision-field',
                 'shutter-guide-review','ruler-visual','field-review','shutter-cards-review'):
        path = f'trials/{n}-{name}-v1.json'
        pins[path] = sha(P/path)
    lead = f'trials/{n}-lead.json'
    pins[lead] = sha(P/lead)
    require(pins[lead] == 'f960c1a5cd9cf4b68adc8c6560402c1dd97d7788e5a8fb9ae1f9678c31d7be8d' and
            read(P/lead)['referenceStudy']['url'] == read(ed.plan)['reference']['url'],
            'Check original full soundtrack and timestamp study')
    pins[f'plans/{n}.json'] = sha(ed.plan)
    require(proof['preview'] == pins[f'trials/{n}-preview-review-v1.json'] and
            proof['copy'] == pins[f'trials/{n}-copy-v1.json'] and
            proof['encoded'] == pins['encoded.json'] and proof['english'] == pins['english.json']
            and proof['subtitles'] == pins['subtitles.json'] and proof['verifier'] == sha(Path(finish.__file__))
            and proof['plan'] == pins[f'plans/{n}.json'] == PINS[n] and pins['decoded.json'] == decoded_sha
            and pins[f'trials/{n}-final-listen-v1.json'] == listen_sha and
            pins[f'trials/{n}-selected-listen-v1.json'] == read(q/'listening.json')['listen']
            and set(proof['files']) == board.FILES and proof['images'] and
            all(Path(k).name == k and sha(canonical(q/k)) == v for k,v in proof['images'].items()),
            'Different reviewed frames, captions or edition')
    return pins


def _certificate(ed, proof, decoded_sha, listen_sha):
    pins = _evidence(ed,proof,decoded_sha,listen_sha)
    return dict(n=ed.n, edition=ed.key, plan=PINS[ed.n], decoded=decoded_sha, listen=listen_sha,
                evidence=pins, files=proof['files'], localReviewOnly=True, humanApproved=False,
                uploaded=False, source=sha(Path(__file__)))


def inspect(a, decoded_sha, listen_sha):
    """Preflight only, before the standalone player exists."""
    bundle = a.inputs()
    q,dest,_,_,_ = mixed.paths(bundle)
    ed = board.Edition(bundle[2]['n'],bundle[0][:20])
    ed.sources()
    require(q == ed.qa and sha(q/'decoded.json') == decoded_sha and not ed.folder.exists()
            and not ed.receipt.exists(), 'Check prior output or different edition')
    d = read(q/'decoded.json')
    proof = finish.checked(a,d['preview'],d['encoded'],d['copy'],decoded_sha=decoded_sha)
    check_audio(ed,decoded_sha,listen_sha)
    return _certificate(ed,proof,decoded_sha,listen_sha)


def _copy(source, staging, files):
    require(set(files) == board.FILES, 'Unexpected package files')
    staging.mkdir(exist_ok=True)
    require({p.name for p in staging.iterdir()} <= board.FILES, 'Foreign staging file')
    for name,pin in files.items():
        src, target = canonical(source/name), canonical(staging/name)
        if not target.exists():
            with src.open('rb') as inp, target.open('xb') as out:
                shutil.copyfileobj(inp,out,2**20)
        require(sha(target) == pin, 'Different staged file '+name)


def package(a, decoded_sha, listen_sha):
    """Guard all checks that read AAC packets. Never launch a new readback."""
    sealed = inspect(a,decoded_sha,listen_sha)
    ed = board.Edition(sealed['n'],sealed['edition'])
    phase = f'package-{ed.n}'
    with a.resource(phase):
        a.owned(phase)
        b = a.inputs()
        qa,source,_,root,_ = mixed.paths(b)
        require(qa == ed.qa and (root/'audit.json').is_file() and
                inspect(a,decoded_sha,listen_sha) == sealed, 'Recheck prior mixed audit')
        report = mixed.run(a,decoded_sha,start=False)
        require(report == check_audio(ed,decoded_sha,listen_sha), 'Mixed audit changed')
        staging = canonical(W/f'package{ed.n}-{ed.key}')
        a.owned(phase)
        _copy(source,staging,sealed['files'])
        ed.sources()
        require(not ed.folder.exists() and not ed.receipt.exists() and
                inspect(a,decoded_sha,listen_sha) == sealed and
                {p.name for p in staging.iterdir()} == board.FILES, 'Different inputs during staging')
        # Seal the exact files before the atomic rename. No installed or playback claim here.
        board.keep(qa/'package.json', board.encode(sealed))
        a.owned(phase)
        require(not ed.folder.exists() and not ed.folder.is_symlink(), 'Output already exists')
        staging.rename(ed.folder)
        require(all(sha(canonical(ed.folder/name)) == pin for name,pin in sealed['files'].items()),
                'Installed files differ from staging')
    return sealed


def _mapping(plan, job, first):
    reference = plan['reference']
    duration = reference.get('videoSeconds', reference.get('videoSec'))
    require(first['referenceDuration'] == duration and duration > 0, 'Use the reference video duration')
    result = []
    end, index = 0,0
    for group in first['referenceMap']:
        a,b = group['ref']
        ids = group['cues']
        require(a == end < b <= duration and ids and ids[0] == index+1 and
                ids[0] <= ids[-1] <= len(job['cues']) and
                (len(ids) == 2 or ids == list(range(ids[0],ids[-1]+1))) and
                _text(group['sourceMeaning'],group['revision']), 'Reference gap or cue order')
        cues = job['cues'][ids[0]-1:ids[-1]]
        frames = [cues[0]['start'],cues[-1]['start']+cues[-1]['count']]
        require(group.get('cutFrames',frames) == frames, 'Wrong reference cut')
        result.append(dict(group,cues=list(range(ids[0],ids[-1]+1)),cutFrames=frames))
        end, index = b,ids[-1]
    require(end == duration and index == len(job['cues']) and result[-1]['cutFrames'][1] == job['frames'],
            'Reference or lesson tail not covered')
    return result


def _extend(doc, **values):
    for k,v in values.items():
        require(k not in doc or doc[k] == v, 'Conflicting field '+k)
    return dict(doc,**values)


def _documents(ed, proof, job, playback, evidence, viewer, passes, version, audio_review, visual_review):
    n,q = ed.n,ed.qa
    plan = read(ed.plan)
    require(_text(version,audio_review,visual_review,viewer['viewerQuestion'],viewer['answer'],
                  viewer['limitations']) and type(viewer['continuousReferencePlayback']) is bool
            and viewer['tests'] and all(_text(t['expect'],t['seen']) for t in viewer['tests'])
            and len(passes) == 3 and all(_text(r['observations'],r['actions'],r['recheck']) for r in passes)
            and all(type(i) is int and 0 <= i < job['frames'] for i in viewer.get('observedFrames',[])),
            'Missing viewer or pass detail')
    mapping = _mapping(plan,job,passes[0])
    rows = [dict(passes[0],referenceMap=mapping), *passes[1:]]
    notes = [{k:r[k] for k in ('observations','actions','recheck')} for r in rows]
    view = _extend(viewer,n=n,edition=ed.key,plan=PINS[n],passes=notes,evidence=evidence,holds=[],
                   humanApproved=False,humanListening=False,assistantListening=True,uploaded=False,
                   localReviewOnly=True,publicUseConfirmed=False)
    dependencies = (
        [f'plans/{n}.json', f'trials/{n}-lead.json',f'trials/{n}-revision-field-v1.json',
         f'trials/{n}-field-review-v1.json','timeline.json'],
        [f'trials/{n}-shutter-guide-review-v1.json',f'trials/{n}-ruler-visual-v1.json',
         f'trials/{n}-shutter-cards-review-v1.json',f'trials/{n}-preview-review-v1.json',
         'preview/proof.json','timeline.json','english.json','decoded.json'],
        [f'trials/{n}-selected-listen-v1.json',f'trials/{n}-final-listen-v1.json','levels.json',
         'mix-readback/audit.json','decoded.json','package.json','player-playback.json'])
    files = proof['files']
    reports,reviews = [],[]
    for i,(text,stage,keys) in enumerate(zip(rows,STAGES,dependencies,strict=True),1):
        src = [sha_bytes(view)]+[evidence[k] for k in keys]
        if i == 1:
            text = _extend(text,sourceLabel=board.SCOPE[n][0],gameWindows=proof['edits'],
                           continuousReferencePlayback=view['continuousReferencePlayback'])
        row = dict({'pass':i},captionedSha=files['captioned.mp4'],sources=src,**notes[i-1])
        report = _extend(text,**row,checkId=stage,status='pass',realTimePlayback=False,userApproved=False)
        reports.append(report)
        reviews.append(dict(row,evidenceSha=sha_bytes(report)))
    layout = finish.LAYOUT[n]
    model, bank = layout.resolve()
    images = set()
    for c in job['cues']:
        for offset,t in enumerate(c.get('clockFrames',[])):
            frame = c['start']+offset
            first = frame >= c['firstFrame'] if c.get('firstFrame') is not None else None
            state = layout.guides.resolve(model,c['id'],t,frame>=c['anchorFrame'],first=first)
            for source in (state['primary'],state['prior']):
                if source is not None:
                    images.add(bank[source].path)
    require(images and job['engineFrames']+job['gameFrames'] == job['frames'] and
            proof['coverage'] == dict(game=job['gameFrames'],unity=job['engineFrames'],sourceAudio=False),
            'Game or demonstration coverage changed')
    receipt = dict(n=n,planSha=PINS[n],versionKey=ed.key,version=version,frames=job['frames'],
                   duration=job['frames']/60,unityFrames=job['engineFrames'],unityImages=len(images),
                   gameFrames=job['gameFrames'],title=read(ed.copy)['ko']['title'],reviews=reviews,
                   files=files,holds=[],viewerPolicy='video-end-to-end-review-v1',voiceRevision=job['voice'],
                   sound=read(q/'levels.json')['final'],browserPlayback=dict(proof=playback['sha256'],
                   automatic=True,frames=playback['decoded'],rate=playback['rate'],dropped=playback['dropped'],
                   browserOutputMuted=playback['outputMuted'],callbacks=playback['callbacks']),
                   audioReview=audio_review,visualReview=visual_review,
                   englishCorrections=read(q/'english.json')['corrections'],realtimePlayback=False,
                   humanListening=False,humanApproved=False,publicUseConfirmed=False,releaseApproved=False,
                   assistantListening=True,localReviewOnly=True,uploaded=False)
    board.dashboard.check_review_evidence(receipt,reports,view,sha_bytes(view))
    return {ed.viewer:view,**{q/f'pass-{i}.json':r for i,r in enumerate(reports,1)},ed.receipt:receipt}


def review(n,key,listen_sha,viewer,passes,*,version,audio_review,visual_review):
    """Read-only. Return viewer, three edition-specific pass records, and delivery."""
    ed = board.Edition(n,key)
    ed.sources()
    q = ed.qa
    proof,job = read(q/'decoded.json'),read(q/'timeline.json')
    decoded_sha = sha(q/'decoded.json')
    check_audio(ed,decoded_sha,listen_sha)
    sealed = _certificate(ed,proof,decoded_sha,listen_sha)
    require(read(q/'package.json') == sealed,'Changed package evidence')
    assets = ed.package(decoded_sha)
    playback = ed.replay('player',decoded_sha,assets)
    evidence = dict(sealed['evidence'])
    evidence.update({'package.json':sha(q/'package.json'),'player-playback.json':playback['sha256']})
    return _documents(ed,proof,job,playback,evidence,viewer,passes,version,audio_review,visual_review)


def record(n,key,listen_sha,viewer,passes,*,receipt_sha,version,audio_review,visual_review):
    """Persist exactly the reviewed documents. Separate board staging still follows."""
    ed = board.Edition(n,key)
    docs = review(n,key,listen_sha,viewer,passes,version=version,audio_review=audio_review,
                  visual_review=visual_review)
    require(sha_bytes(docs[ed.receipt]) == receipt_sha and board.hashes(board.O) == board.previous(n),
            'Confirm the exact receipt and predecessor board')
    for path,value in docs.items():
        root = P if path.is_relative_to(P) else ed.qa
        require(path.resolve() == root.resolve()/path.relative_to(root) and not path.is_symlink() and
                (not path.exists() or sha(path) == sha_bytes(value)), 'Different review already exists')
    for path,value in docs.items():
        if not path.exists():
            with path.open('xb') as f:
                f.write(board.encode(value))
        require(sha(path) == sha_bytes(value), 'Changed during review')
    ed.deliverable(receipt_sha)
    return docs[ed.receipt]
