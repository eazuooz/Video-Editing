"""Local #118 only. inspect → package → board118 player → review → record.

No ASR launch, new encode or board installation. The browser and the three
editorial passes are separate evidence from the 18 mixed take checks.
"""
from hashlib import sha256
from pathlib import Path
import wave

import assembly118 as assembly
import dashboard
import finish118 as finish
import mixed118 as mixed
from board130 import FILES, canonical, encode, hashes, keep
from clock130 import require
from game118 import PLAN, COVER, binding
from revised_release import STAGES, _copy, _extend, _mapping, _text, _windows, sha_bytes
from series import O, P, Q, W, read, sha


N = 118
SOURCE = Path(__file__)
LISTEN = P/'trials/118-final-listen-v1.json'
SOURCE_PINS = {
    **assembly.PINS,
    'assembly118.py':'3dbe2828e2d5d7a65553a85734bbef0675eb476a219f5235bc9ac52e9dcc00d6',
    'finish118.py':'4a569a129accf890020be796d593b9dc4fdee7eb56a5386d0cf52f93e8412ed9',
    'encode118.py':'7308632a7e9ab02b647a861bcec475968fb24fa69b1dc1782e6f21e10b332e03',
    'mixed118.py':'ece8ba38f0eeab41f6ff6cb3feb99bca92ab1015a9d57b5a94f221e45b8e75aa',
    'board130.py':'0d63eda1d2d8a10f421151fdb02c5aadaa567199ab18542eae167bfbce66c171',
    'revised_release.py':'934d24b8f6daa115155ea0471d515eaeeef97bf2a2dde8e6ac95de0a22c7a91e',
    'trials/118-lead.json':'3f5ce1577902dad32ac3b7a5d8a816da68f014a6ba248885c62ceb48f3e0d52b',
    'drafts/118-lesson-v2.json':'f4240775f0d3813f9b38cf1f8298c9cfb7748c3bdfaf41741bbc7a69e5d1fb25',
    'trials/118-inset-audit-v1.json':binding.INSET_SHA,
    'trials/118-inset-pilot-review-v1.json':'8ca5c659b764dc0f6689197daa66dc856202c710e0d1322317b0e5d6da054b60',
}
PREP = {
    'reference-survey.json':'9a2d7217e73c1938efa6513a718afba42002a8c74347f88627f42a93dd52df2e',
    'pilot.json':assembly.view.PILOT,
    binding.RAW.name:binding.studies.PROOF[N],
    assembly.view.overlap.EXTRA.name+'-native-audit.json':assembly.view.REPORT,
    assembly.game.RECEIPT.name:assembly.game.COPY,
    **{name+'/proof.json':pin for name,pin in assembly.view.PROOFS.values()},
}


def _edition(n,key):
    import board118
    require(type(n) is int and n==N and key==board118.INPUTS[:20] and board118.PINS[N]==PLAN
            and board118.SCOPE[N][0]=='B71' and board118.SCOPE[N][2]==67
            and Path(board118.__file__).resolve()==P/'board118.py','Wrong local desk edition')
    return board118.Edition(n,key)


def _source_study(plan):
    require(__debug__ and all(sha(binding.local(P/k,P))==v for k,v in SOURCE_PINS.items())
            and all(sha(canonical(binding.Q/k))==v for k,v in PREP.items()),
            'Changed B71 study, capture or assembly')
    lead = read(P/'trials/118-lead.json')
    study = lead['referenceStudy']
    ref = plan['reference']
    survey = read(binding.Q/'reference-survey.json')['B71']
    require(lead['n']==plan['n']==N and lead['code']==plan['code']==survey['ref']=='B71'
            and study['url']==ref['url'] and study['videoSeconds']==ref['videoSec']==35.166667
            and len(survey['times'])==ref['samples']==study['sheetFrames']==64
            and ref['audioSec']==35.201458 and ref['words']==85 and ref['sourceReviewRow']==N
            and survey==study['sources'] and survey['source']==ref['videoRecordSha']
            and study['survey']==PREP['reference-survey.json'] and lead['fullAudioReviewedByAssistant']
            and not lead['continuousReferenceVideoReviewed']
            and plan['story']==SOURCE_PINS['drafts/118-lesson-v2.json']
            and plan['gameStudy']==binding.FIELD_SHA and plan['guide']['sha256']==binding.INSET_SHA,
            'Changed reference, guide, or extent of observation')
    field = read(binding.REVIEW)
    require(Path(field['log'])==binding.FIELD/'frames.json' and sha(canonical(Path(field['log'])))==
            field['proof']==plan['sourceProof'] and field['clip']==plan['clip']==assembly.game.CLIP
            and field['source']==plan['gameShots']['G1']['sha256'] and not field['sourceAudio'],
            'Wrong local source or trial')
    return {**SOURCE_PINS, **{'review/118/'+k:v for k,v in PREP.items()},
            'gameStudy':field['proof'],'gameSource':field['source'],'referenceVideo':survey['source'],
            'referenceAudio':survey['audio'],
            'referenceTranscript':survey['transcript'],'referenceSheet':survey['sheet']}


def _audio_rows(job,audit,log):
    rows = mixed.spans(job)
    require(len(rows)==len(log['observations'])==len(audit['records'])==18
            and _text(*log['observations']), 'Expected 18 listening notes')
    for wanted,record in zip(rows,audit['records'],strict=True):
        require(all(record[k]==v for k,v in wanted.items()) and record['voiceOverResidual']>0,
                'Wrong take span or buried narration')
    joins = audit['levels']['joins']
    require(len(joins)==17 and all(j['flag'] is False and abs(j['db'])<3 and
            (j['before'],j['after'],j['sample48'],j['cue'])==
            (a['take'],b['take'],2*b['startSample'],b['cues'][0])
            for a,b,j in zip(rows[:-1],rows[1:],joins,strict=True)), 'Check the 17 mixed joins')
    pending = {r['take'] for r in audit['records'] if r['holds']} | {
        r['take'] for r in audit['levels']['review']}
    require(audit['listenAgain']==[i for r in rows if r['take'] in pending for i in r['cues']],
            'Incomplete listening queue')


def check_audio(ed,decoded_sha,listen_sha):
    q = ed.qa
    root = canonical(q/'mix-readback')
    log,proof,job,audit,meta = map(read,(LISTEN,q/'decoded.json',q/'timeline.json',
                                         root/'audit.json',root/'job.json'))
    require(sha(LISTEN)==listen_sha and ed.n==log['n']==proof['n']==audit['n']==meta['n']==N
            and log['audit']==sha(root/'audit.json') and log['holds']==[]
            and log['decoded']==audit['decoded']==meta['decoded']==decoded_sha==sha(q/'decoded.json')
            and _text(log['method'],log['levels'],log['limitations'])
            and all(log[k] is False for k in ('humanListening','realtimePlayback','humanApproved','publicUseConfirmed')),
            'Wrong listening record or unresolved concern')
    mon = audit['monitor']
    require(sha(canonical(q/'timeline.json'))==assembly.CLOCK and audit['plan']==proof['plan']==meta['plan']==PLAN
            and audit['voice']==job['voice']==meta['voice'] and audit['voiceAudit']==job['audit']==meta['audit']
            and audit['files']['job.json']==sha(root/'job.json') and meta['files']==proof['files']
            and meta['inputs']==proof['inputs']==sha(q/'inputs.json') and proof['inputs'][:20]==ed.key
            and mon==meta['monitor']==read(q/'listening-source.json') and mon['decoded']==decoded_sha
            and mon['file']==proof['files']['captioned.mp4'] and mon['source']==sha(Path(mixed.__file__))
            and mon['rate']==24000 and audit['automatic'] is True and audit['humanApproved'] is False
            and audit['localReviewOnly'] is True, 'Changed narration, edition or monitor')
    _audio_rows(job,audit,log)
    expected = {'input.json','job.json','mix.asr-review.json','mix.asr-review.txt',
                *(f'asr/m{i:03}.json' for i in range(1,19))}
    require(set(audit['files'])==expected and all(sha(canonical(root/k))==v for k,v in audit['files'].items()),
            'Check mixed recognition evidence')
    wav = canonical(q/'listen-24k.wav')
    total = proof['samples48']
    with wave.open(str(wav),'rb') as w:
        require(w.getparams()[:5]==(1,2,24000,total//2,'NONE'),'Wrong monitor format')
        pcm = w.readframes(w.getnframes())
    require(len(pcm)==total==mon['samples48']==audit['samples48']==job['samples48']
            and sha(wav)==mon['pcm'] and sha256(pcm).hexdigest()==log['pcm']==mon['pcmBytes']==proof['audio']['mono24'],
            'Changed mixed narration')
    _windows(pcm,log['windows'])
    return audit


def _certificate(ed,proof,decoded_sha,listen_sha):
    q = ed.qa
    pins = _source_study(read(ed.plan))
    for k in ('inputs','timeline','selected','audit','listening','levels','subtitles','english',
              'preview/proof','encoded','decoded','mix-readback/audit','mix-readback/job','listening-source'):
        pins[k+'.json'] = sha(canonical(q/(k+'.json')))
    for k in ('copy','final-listen','preview-review'):
        path = 'trials/118-'+k+'-v1.json'
        pins[path] = sha(binding.local(P/path,P))
    pins['board118.py'] = sha(binding.local(P/'board118.py',P))
    meta = read(q/'inputs.json')
    require(proof['preview']==pins['trials/118-preview-review-v1.json']
            and proof['copy']==pins['trials/118-copy-v1.json'] and proof['encoded']==pins['encoded.json']
            and proof['english']==pins['english.json']==meta['english']
            and proof['subtitles']==pins['subtitles.json']==meta['subtitles']
            and proof['verifier']==pins['finish118.py'] and read(q/'encoded.json')['source']==pins['encode118.py']
            and proof['inputs']==pins['inputs.json'] and pins['timeline.json']==meta['clock']==assembly.CLOCK
            and proof['plan']==pins['plans/118.json']==PLAN and pins['decoded.json']==decoded_sha
            and pins['trials/118-final-listen-v1.json']==listen_sha and pins['trials/118-selected-listen-v1.json']
            ==read(q/'listening.json')['listen'] and set(meta['programs'])==set(assembly.PROGRAMS)
            and all(sha(binding.local(P/k,P))==v for k,v in meta['programs'].items())
            and set(proof['files'])==FILES and proof['images']
            and all(Path(k).name==k and sha(canonical(q/k))==v for k,v in proof['images'].items()),
            'Changed final frames or source')
    pins.update(meta['programs'])
    mixed.selection(q,read(q/'timeline.json'))
    return dict(n=N,edition=ed.key,plan=PLAN,decoded=decoded_sha,listen=listen_sha,evidence=pins,
                files=proof['files'],localReviewOnly=True,humanApproved=False,uploaded=False,source=sha(SOURCE))


def inspect(a,decoded_sha,listen_sha):
    bundle = a.inputs()
    q,_,_,_,_ = mixed.paths(bundle)
    ed = _edition(bundle[2]['n'],bundle[0][:20])
    ed.sources()
    require(q==ed.qa and sha(q/'decoded.json')==decoded_sha and not ed.folder.exists()
            and not ed.receipt.exists(),'Existing release or wrong edition')
    d = read(q/'decoded.json')
    proof = finish.checked(a,d['preview'],d['encoded'],d['copy'],decoded_sha=decoded_sha)
    check_audio(ed,decoded_sha,listen_sha)
    return _certificate(ed,proof,decoded_sha,listen_sha)


def package(a,decoded_sha,listen_sha):
    """Only validate an existing audit. Keep partial staging and all prior files."""
    sealed = inspect(a,decoded_sha,listen_sha)
    ed = _edition(N,sealed['edition'])
    phase = 'package-118'
    # Before rename the narration scope requires an absent output. After
    # rename verify the sealed package instead, still inside the same lease.
    require(type(a) is assembly.Assembly and a.n == N and a._phase is None, 'Wrong desk assembly')
    with assembly.shared.Assembly.resource(a,phase):
        a.owned(phase)
        q,source,_,root,_ = mixed.paths(a.inputs())
        require(q==ed.qa and (root/'audit.json').is_file() and
                inspect(a,decoded_sha,listen_sha)==sealed, 'Check completed 118 audit')
        report = mixed.run(a,decoded_sha,start=False)
        require(report==check_audio(ed,decoded_sha,listen_sha),'Mixed audit changed')
        staging = canonical(W/f'package118-{ed.key}')
        a.owned(phase)
        _copy(source,staging,sealed['files'])
        ed.sources()
        require(inspect(a,decoded_sha,listen_sha)==sealed and {p.name for p in staging.iterdir()}==FILES,
                'Different inputs during staging')
        keep(q/'package.json',encode(sealed))
        a.owned(phase)
        require(not ed.folder.exists() and not ed.folder.is_symlink() and not ed.receipt.exists(),
                'Output already exists')
        staging.rename(ed.folder)
        assembly.shared.owned(phase)
        require(not ed.receipt.exists() and {f.name for f in ed.folder.iterdir()} == FILES
                and read(q/'package.json') == sealed
                and all(sha(canonical(ed.folder/k))==v for k,v in sealed['files'].items()),'Changed package')
    return sealed


def _desk(plan,job,proof):
    """Trace every on-screen tick to its own clipboard pose. Serial 0 of extra is calibration."""
    layout = finish.LAYOUT[N]
    require(layout._validate(job)==plan and proof['coverage']==dict(game=520,unity=6995,sourceAudio=False)
            and (job['gameFrames'],job['engineFrames'],job['frames'])==(520,6995,7515)
            and finish._window(job,plan,COVER)==(proof['cover'],proof['edits']),'Wrong cover or game cuts')
    routes,bank = layout.resolve()
    pilot = read(binding.RAW)
    extra = read(binding.Q/(layout.overlap.EXTRA.name+'-native-audit.json'))
    assets = pilot['inputs']['assets']
    require(extra['mesh']==pilot['mesh'] and extra['inputs']['pilot']==PREP[binding.RAW.name]
            and pilot['inputs']['entry']==extra['inputs']['entry'][1]
            and all(k in assets for k in plan['assetSelection']['inputs'])
            and len(plan['experiments'])==15,'Different clipboard capture')
    used = {}
    steps = []
    for v,experiment in enumerate(plan['experiments'],1):
        name = f'D{v}'
        group = [c for c in job['cues'] if c['shot']==name]
        require(group and experiment['shot']==name and experiment['engine']=='Unity'
                and experiment['cues']==[c['id'] for c in group] and
                experiment['recording']==extra['inputs']['entry'][1], 'Changed desk exercise')
        for c in group:
            i = c['id']
            require(c['clockFrames']==assembly.clock.ticks(c) and layout.desk.VIEWS[i]==v,
                    'Wrong ordered desk movement')
            for t in set(c['clockFrames']):
                key = routes[i,t]
                native = bank[key]
                require(native.trace['id']==i and key!=('extra',0), 'Unrelated desk frame')
                used[native.path] = native.digest
        steps.append(dict(shot=name,cues=experiment['cues'],
                          cutFrames=[group[0]['start'],group[-1]['start']+group[-1]['count']]))
    require(used and sum(b-a for a,b in (s['cutFrames'] for s in steps))==job['engineFrames'],
            'Incomplete desk coverage')
    return dict(steps=steps,nativeImages=len(used),assetHashes=assets,
                imageManifest=sha_bytes({p.as_posix():used[p] for p in sorted(used)}))


DEPENDENCIES = (
    ('plans/118.json','trials/118-lead.json','review/118/reference-survey.json','gameStudy',
     'trials/118-revision-field-v1.json','timeline.json'),
    ('trials/118.json','trials/118-inset-audit-v1.json','trials/118-revised-inset-reading-v1.json',
     'trials/118-overlap-reading-v1.json','trials/118-preview-review-v1.json','preview/proof.json',
     'timeline.json','english.json','decoded.json'),
    ('trials/118-selected-listen-v1.json','trials/118-final-listen-v1.json','levels.json',
     'mix-readback/audit.json','decoded.json','package.json','player-playback.json'))


def _documents(ed,proof,job,playback,evidence,viewer,passes,version,audio_review,visual_review):
    q = ed.qa
    plan = read(ed.plan)
    require(_text(version,audio_review,visual_review,viewer['viewerQuestion'],viewer['answer'],viewer['limitations'])
            and viewer['continuousReferencePlayback'] is False and viewer['tests']
            and all(_text(t['expect'],t['seen']) for t in viewer['tests']) and len(passes)==3
            and all(_text(r['observations'],r['actions'],r['recheck']) for r in passes)
            and viewer['observedFrames'] and all(type(i) is int and 0<=i<job['frames']
            and all(f'decoded-{size}-{i:04}.jpg' in proof['images'] for size in ('phone','full'))
            for i in viewer['observedFrames']), 'Missing viewer notes or unverified decoded sample')
    require(playback['decoded']==job['frames'] and playback['rate']==1 and playback['dropped']==0
            and playback['outputMuted'] is True and evidence['player-playback.json']==playback['sha256'],
            'Different playback receipt')
    desk = _desk(plan,job,proof)
    rows = [dict(passes[0],referenceMap=_mapping(plan,job,passes[0])),
            _extend(passes[1],desk=desk),passes[2]]
    notes = [{k:r[k] for k in ('observations','actions','recheck')} for r in rows]
    view = _extend(viewer,n=N,edition=ed.key,plan=PLAN,passes=notes,evidence=evidence,holds=[],
                   humanApproved=False,humanListening=False,assistantListening=True,uploaded=False,
                   localReviewOnly=True,publicUseConfirmed=False)
    files = proof['files']
    reports,reviews = [],[]
    for i,(text,stage,keys) in enumerate(zip(rows,STAGES,DEPENDENCIES,strict=True),1):
        if i==1:
            text = _extend(text,sourceLabel='B71',gameWindows=proof['edits'],continuousReferencePlayback=False)
        row = dict({'pass':i},captionedSha=files['captioned.mp4'],
                   sources=[sha_bytes(view),*(evidence[k] for k in keys)],**notes[i-1])
        report = _extend(text,**row,checkId=stage,status='pass',realTimePlayback=False,userApproved=False)
        reports.append(report)
        reviews.append(dict(row,evidenceSha=sha_bytes(report)))
    receipt = dict(n=N,planSha=PLAN,versionKey=ed.key,version=version,frames=job['frames'],
                   duration=job['frames']/60,unityFrames=job['engineFrames'],unityImages=desk['nativeImages'],
                   gameFrames=job['gameFrames'],title=read(ed.copy)['ko']['title'],reviews=reviews,
                   files=files,holds=[],viewerPolicy='video-end-to-end-review-v1',voiceRevision=job['voice'],
                   sound=read(q/'levels.json')['final'],browserPlayback=dict(proof=playback['sha256'],
                   automatic=True,frames=playback['decoded'],rate=playback['rate'],dropped=playback['dropped'],
                   browserOutputMuted=playback['outputMuted'],callbacks=playback['callbacks']),
                   audioReview=audio_review,visualReview=visual_review,
                   englishCorrections=read(q/'english.json')['corrections'],realtimePlayback=False,
                   humanListening=False,humanApproved=False,publicUseConfirmed=False,releaseApproved=False,
                   assistantListening=True,localReviewOnly=True,uploaded=False)
    dashboard.check_review_evidence(receipt,reports,view,sha_bytes(view))
    return {ed.viewer:view,**{q/f'pass-{i}.json':r for i,r in enumerate(reports,1)},ed.receipt:receipt}


def review(n,key,listen_sha,viewer,passes,*,version,audio_review,visual_review):
    ed = _edition(n,key)
    ed.sources()
    q = ed.qa
    proof,job = read(q/'decoded.json'),read(q/'timeline.json')
    decoded_sha = sha(q/'decoded.json')
    check_audio(ed,decoded_sha,listen_sha)
    sealed = _certificate(ed,proof,decoded_sha,listen_sha)
    require(read(canonical(q/'package.json'))==sealed,'Changed package evidence')
    playback = ed.replay('player',decoded_sha,ed.package(decoded_sha))
    evidence = dict(sealed['evidence'])
    evidence.update({'package.json':sha(q/'package.json'),'player-playback.json':playback['sha256']})
    return _documents(ed,proof,job,playback,evidence,viewer,passes,version,audio_review,visual_review)


def record(n,key,listen_sha,viewer,passes,*,receipt_sha,version,audio_review,visual_review):
    import board118
    ed = _edition(n,key)
    docs = review(n,key,listen_sha,viewer,passes,version=version,audio_review=audio_review,
                  visual_review=visual_review)
    require(sha_bytes(docs[ed.receipt])==receipt_sha and hashes(O)==board118.previous(n),
            'Confirm the exact receipt and predecessor board')
    for path,value in docs.items():
        root = P if path.is_relative_to(P) else ed.qa
        require(path.resolve()==root.resolve()/path.relative_to(root) and not path.is_symlink() and
                (not path.exists() or sha(path)==sha_bytes(value)), 'Different review already exists')
    for path,value in docs.items():
        if not path.exists():
            with path.open('xb') as f:
                f.write(encode(value))
        require(sha(path)==sha_bytes(value), 'Changed during review')
    ed.deliverable(receipt_sha)
    return docs[ed.receipt]
