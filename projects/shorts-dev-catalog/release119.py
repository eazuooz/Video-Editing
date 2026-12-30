"""TABS #119 local review. inspect → package → board119 player → review → record.

Static research and capture sources are pinned here. The issued inputs and
clock pin the selected recordings and corrected cut. Nothing in this module
starts a new ASR run, performs an upload or installs a board update.
"""
from hashlib import sha256
from pathlib import Path
import wave

import compose119
import dashboard
import mixed_pick119 as mixed
import ticks119
from board130 import FILES, canonical, encode, hashes, keep
from clock130 import require
from game119 import PLAN, COVER, binding
from revised_release import STAGES, _copy, _extend, _mapping, _text, _windows, sha_bytes
from series import O, P, W, read, sha


N = 119
SOURCE = Path(__file__)
LISTEN = P/'trials/119-final-listen-v1.json'
ALIGNMENT = 'trials/119-alignment-v1.json'
REQUIRED = {*mixed.PROGRAMS, ALIGNMENT, 'encode119.py'}
SOURCE_PINS = {
    'plans/119.json':'55b0d3519adb60ebac2c56adc7e6147d0b4d4c30c75fef621ba1d5ab839cec43',
    'trials/119.json':'389176902ce6b637cce2784956590d9474503bd8a97ac62b7a285bab70da5760',
    'trials/119-model-check-f45665188fb99102.json':'11c2599e5167ad128d2486ccaf5aa5c070bce15d386795a5c27c1cedd22d81a7',
    'trials/119-native-sample-review-v2.json':'705341aaf1aa61cd4c16fcb9bf6f9efd3df8f20cabadbe3a364a4ce7d6c7b5f3',
    'trials/119-arm-review-v1.json':'d7e95d9549502b7c3706c8e4d9f3c940d9038a9c194c4fcd56663241acd4c862',
    'trials/119-support-review-v1.json':'547cb8347b5977554265d9e3aaed4276d105913d60732e3a44e954d5cfc852d6',
    'trials/119-landing-selection-v1.json':'8f093b478b9bb7009a5727022025e8799d1780418962b0068b72137b312bc9df',
    'trials/119-revision-field-v1.json':'a273566a4ea517d3996deb945078b08b00ec13884f3f8c9ea70af9d31aadfa54',
    'trials/119-lead.json':'e7fd6e784c76cbb4e9ed3b64e8f10b22d8d8aa55a65f1da62c61d8ab24603173',
    'trials/119-raw-listen-v1.json':'695a8f5c7a4811d6f93717535da18ef246ff59e1d3386751266645ce1e23b995',
    'trials/119-copy-v1.json':'f29fb2b93cc1ba32cadc0857b755cc3f821817df95fca5d135f862d1dd01364c',
    'drafts/119-motion-v3.json':'b5b9d056ca34f999c0ca63e1d8112c046f8e98efa5e58ad1a30e74f47d10e9f9',
    'drafts/119-revision-20261230.json':'b7dc2a36de03d75787f75a0adc6fea09e7dc4676c18352d0dfe32beee4bb89d1',
    'board119.py':'8399647cdd5a6aaaf55696da790f621945d8a18d92dc56f6b9bbaef05e2acade',
    'mixed_pick119.py':'67cde4f2a4cbe6a6f004fe45fbc17bc8aafad8d5e18e6a68615f4d3b45d31db2',
    'sound_pick119.py':'550671cc63b13e3a2c0d20b9a32a9f235dba9b5eb808df3bc9e9ef6c3d667719',
    'probe119.cjs':'987825b6f016054cbed5160061ded468da652fe1985b3e7282ab3bff17de89bf',
    'revised_release.py':'934d24b8f6daa115155ea0471d515eaeeef97bf2a2dde8e6ac95de0a22c7a91e',
    'board130.py':'0d63eda1d2d8a10f421151fdb02c5aadaa567199ab18542eae167bfbce66c171',
    'game119.py':'d288d10d1e16b3453fdcd7b302cf899f5906dcfa35785b42e101a752f737787f',
    'compose119.py':'0f1624cc653b3f4d15c3884c1db095b48b48c29e229050f7106b6a916b43f26c',
    'guide_body119.py':'e1f75fdd14c40a27e4a15acb930112c594a2e43126aec9769af36e40d0821bd9',
    'ticks119.py':'d02d81d1969d320e8c81d84c6cdaccf0b028729cbb8ce890cf4ef989e3ac5717',
    'encode119.py':'b568c7fedac69cfa3355134ef1c47775c96866d0e57d4a7219b689ca40f6c00b',
    'finish119.py':'b01d2ce94b085dbe6a0e419ba3ce5bbb69180b9e04525be643b974ff49e4208a',
    'clock119.py':'55137d26a763e56176d2bcc075264d323e37258ecae6a1ce4b0f84a8b2351a41',
    'voice119.py':'aac232f0d1759a87ecee15d83d0ef891fef3d636f84f174c5907fcf28837c48f',
    'support119.py':'1fefb22fcda7b5e8fa944d34e125f76506d827b242c0000fb6dad4dd4bd708b4',
    'bind119.py':'622fe42e71002abdf6cb06cdb124866b4cffbaadcb9764a159c1f7cbf7af35d5',
}
PREP = {
    'reference-survey.json':'f299d1ecb205745e96d0ea06b952a631c484f8c1ea083180b50a27792d2fd407',
    'pilot.json':'5d86328bcd255818efc28699279648bc4a84f940c6ba61eb89eeafbb81051342',
    'impact119-lesson-v2.json':'6a9abd4c127b91d64ae31e21a98816efc8e0769fa248565ada0a612e10c4c2a9',
    'impact119v3-1802c4f145d92800-check.json':'1f38e8565eae9043fcf96a97696ff05080895902b3bad29c6728cf7452f62fbf',
    'impact119v3-f45665188fb99102-native-audit.json':'068ef843f2528c262e156ce4a3c7e76595d41fd46ad234ed85f1fe0e544bbabd',
    'local-source-aa1e939d18490a2f.json':'8d0b8d545b948ba40c16db58679c2917ed82e835c37779d847598ba6ca3432c7',
    'support119-88c91fc7dda32048/proof.json':'91825ebeed4778320d45205c3e03195bf07f8f0933aecee260a48b5690cf63cc',
    'landing-323-b7f2b49e419fdfaa/frames.json':'88bad57e6d0fcde1a4de65c3ed91ea0f222a277a5e5ec24240d79c70ac766e13',
    'revision-source-ColqWCqbJhs-5721427f11f541ea/frames.json':'43bf23480077581b6e94c338704ee72803938faafe9fbe09e615c182f9ed895a',
}


def _edition(n,key):
    import board119
    require(type(n) is int and n==N and board119.PINS[N]==PLAN and
            board119.SCOPE[N]==('B73','래그돌 물리',67) and
            Path(board119.__file__).resolve()==P/'board119.py','Wrong local TABS edition')
    return board119.Edition(n,key)


def _source_study(plan):
    require(__debug__ and all(sha(binding.local(P/k,P))==v for k,v in SOURCE_PINS.items())
            and all(sha(canonical(binding.Q/k))==v for k,v in PREP.items()),
            'Changed B73 study, capture or assembly source')
    lead = read(P/'trials/119-lead.json')
    study = lead['referenceStudy']
    ref = plan['reference']
    survey = read(binding.Q/'reference-survey.json')['B73']
    require(lead['n']==plan['n']==N and lead['code']==plan['code']==survey['ref']=='B73'
            and study['url']==ref['url'] and study['videoSeconds']==ref['videoSec']==34.5
            and len(survey['times'])==ref['samples']==study['sheetFrames']==64
            and ref['audioSec']==34.5745 and ref['words']==61 and ref['sourceReviewRow']==N
            and survey==study['sources'] and survey['source']==ref['videoRecordSha']
            and study['survey']==PREP['reference-survey.json'] and lead['fullAudioReviewedByAssistant']
            and not lead['continuousReferenceVideoReviewed']
            and plan['story']==SOURCE_PINS['drafts/119-revision-20261230.json'],
            'Changed reference or extent of observation')
    field,ending = read(binding.STUDY),read(binding.ENDING)
    landing, = [s for s in ending['studies'] if s['scout']==323]
    require(ending['candidate']['scout']==323 and binding.D/landing['proof']==
            binding.Q/'landing-323-b7f2b49e419fdfaa/frames.json'
            and landing['sha256']==PREP['landing-323-b7f2b49e419fdfaa/frames.json']
            and Path(field['log'])==binding.FIELD/'frames.json'
            and field['proof']==PREP['revision-source-ColqWCqbJhs-5721427f11f541ea/frames.json']
            and plan['gameEvidence']==dict(study=binding.FIELD_PIN,ending=binding.END_PIN,
                receipt=binding.COPY_PIN,frames=field['proof'])
            and field['clip']==ending['clip']==plan['clip']==binding.CLIP
            and field['source']==ending['source']==plan['gameSource']['videoRecordSha']
            and all(s['sha256']==field['source'] for s in plan['gameShots'].values())
            and field['sourceAudio'] is ending['sourceAudio'] is plan['sourceAudio'] is False,
            'Wrong TABS source or scout')
    return {**SOURCE_PINS, **{'review/119/'+k:v for k,v in PREP.items()},
            'gameStudy':field['proof'],'gameSource':field['source'],'endingStudy':landing['sha256'],
            'referenceVideo':survey['source'],'referenceAudio':survey['audio'],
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
    require(sha(canonical(q/'timeline.json'))==ed.clock and audit['plan']==proof['plan']==meta['plan']==PLAN
            and audit['voice']==job['voice']==meta['voice'] and audit['voiceAudit']==job['audit']==meta['audit']
            and audit['files']['job.json']==sha(root/'job.json') and meta['files']==proof['files']
            and meta['inputs']==proof['inputs']==sha(q/'inputs.json') and proof['inputs'][:20]==ed.key
            and mon==meta['monitor']==read(q/'listening-source.json') and mon['decoded']==decoded_sha
            and mon['file']==proof['files']['captioned.mp4'] and mon['source']==sha(Path(mixed.__file__))
            and meta['driver']==mon['source'] and mon['rate']==24000 and audit['automatic'] is True and audit['humanApproved'] is False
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


def _programs(meta,job,edition,declared):
    programs = meta['programs']
    require(REQUIRED<=programs.keys() and set(programs)==set(declared)
            and all(programs[k]==SOURCE_PINS[k] for k in programs.keys() & SOURCE_PINS.keys())
            and all(sha(binding.local(P/k,P))==v for k,v in programs.items()),
            'Missing or changed TABS assembly programs, alignment or selected listening')
    # This verifies the actual edition, corrected narration, full clock and PCM hash.
    mixed._programs(meta,job,edition)
    return programs


def _certificate(ed,proof,decoded_sha,listen_sha):
    import assembly119 as assembly
    q = ed.qa
    pins = _source_study(read(ed.plan))
    for k in ('inputs','timeline','selected','audit','listening','levels','subtitles','english',
              'preview/proof','encoded','decoded','mix-readback/audit','mix-readback/job','listening-source'):
        pins[k+'.json'] = sha(canonical(q/(k+'.json')))
    for k in ('final-listen','preview-review'):
        path = 'trials/119-'+k+'-v1.json'
        pins[path] = sha(binding.local(P/path,P))
    meta,job = read(q/'inputs.json'),read(q/'timeline.json')
    programs = _programs(meta,job,ed.inputs,assembly.PROGRAMS)
    mixed._decoded(proof,job,pins['encoded.json'],ed.inputs,{**pins,**programs})
    require(proof['preview']==pins['trials/119-preview-review-v1.json']
            and proof['english']==pins['english.json']==meta['english']
            and proof['subtitles']==pins['subtitles.json']==meta['subtitles']
            and read(q/'encoded.json')['source']==pins['encode119.py']
            and proof['inputs']==pins['inputs.json']==ed.inputs
            and pins['timeline.json']==meta['clock']==ed.clock==assembly.CLOCK
            and proof['plan']==pins['plans/119.json']==PLAN and pins['decoded.json']==decoded_sha
            and pins['trials/119-final-listen-v1.json']==listen_sha
            and programs['trials/119-selected-listen-v1.json']==read(q/'listening.json')['listen']
            and set(proof['files'])==FILES and proof['images']
            and all(Path(k).name==k and sha(canonical(q/k))==v for k,v in proof['images'].items()),
            'Changed final frames or source')
    pins.update(programs)
    mixed.selection(q,job)
    return dict(n=N,edition=ed.key,plan=PLAN,decoded=decoded_sha,listen=listen_sha,evidence=pins,
                files=proof['files'],localReviewOnly=True,humanApproved=False,uploaded=False,source=sha(SOURCE))


def inspect(a,decoded_sha,listen_sha):
    import finish_pick119 as finish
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
    import assembly119 as assembly
    sealed = inspect(a,decoded_sha,listen_sha)
    ed = _edition(N,sealed['edition'])
    phase = 'package-119'
    # Before rename the narration scope requires an absent output. After
    # rename verify the sealed package instead, still inside the same lease.
    require(type(a) is assembly.Assembly and a.n == N and a._phase is None, 'Wrong TABS assembly')
    with assembly.shared.Assembly.resource(a,phase):
        a.owned(phase)
        q,source,_,root,_ = mixed.paths(a.inputs())
        require(q==ed.qa and (root/'audit.json').is_file() and
                inspect(a,decoded_sha,listen_sha)==sealed, 'Check completed 119 audit')
        report = mixed.run(a,decoded_sha,start=False)
        require(report==check_audio(ed,decoded_sha,listen_sha),'Mixed audit changed')
        staging = canonical(W/f'package119-{ed.key}')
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


def _physics(plan,job):
    """Audit 15 experiments against the actual word clock and the four-camera traces.

    Equal states may share a PNG between two cues. The verified route, not
    the cue ID recorded at first capture, determines which pose was used.
    """
    routes,bank,archive = compose119.resolve()
    pilot = read(binding.RAW)
    extra = read(binding.Q/'impact119v3-f45665188fb99102-native-audit.json')
    assets = pilot['inputs']['assets']
    note = read(P/'trials/119-model-check-f45665188fb99102.json')
    arm = read(P/'trials/119-arm-review-v1.json')
    support = read(P/'trials/119-support-review-v1.json')
    require(extra['inputs']['pilot']==PREP[binding.RAW.name] and len(bank)==1377
            and len(routes)==3660 and len(archive)==18 and len(plan['experiments'])==15
            and all(k in assets for k in plan['assetSelection']['inputs'])
            and extra['physicsFlags']==note['physicsFlags'] and len(note['physicsFlags'])==2
            and arm['plan']==support['plan']==PLAN and support['proofSha']==PREP['support119-88c91fc7dda32048/proof.json']
            and plan['guideEvidence']['solverHz']==120 and len(job['cues'])==67
            and [c['id'] for c in job['cues']]==list(range(1,68)), 'Different TABS model or trial')
    used,steps,landmarks = {},[],[]
    for v,experiment in enumerate(plan['experiments'],1):
        name = f'D{v}'
        group = [c for c in job['cues'] if c['shot']==name]
        require(group and experiment['shot']==name and experiment['engine']=='Unity'
                and experiment['cues']==[c['id'] for c in group] and
                experiment['recording']==extra['inputs']['entry'][1], 'Changed TABS exercise')
        end = group[0]['start']
        for c in group:
            i = c['id']
            sweep = c['clockFrames']
            require(c['start']==end and len(sweep)==c['count'] and sweep==ticks119.ticks(c),
                    f'Wrong sequence at cue {i}')
            end += c['count']
            if str(i) in arm['selection']:
                require(routes[i,sweep[c['anchorFrame']-c['start']]]==('pilot',arm['selection'][str(i)]),
                        'Wrong elbow or shoulder landmark')
            for k in set(sweep):
                native = bank[routes[i,k]]
                require(len(native.cameras)==4,'Missing camera comparison')
                used[native.path] = native.digest
        steps.append(dict(shot=name,cues=experiment['cues'],cutFrames=[group[0]['start'],end]))
    for event in plan['guideEvidence']['landmarks']:
        i = event['id']
        c = job['cues'][i-1]
        seen = [j for j,k in enumerate(c['clockFrames']) if k in event['positions']]
        require(seen, f'Missed physics landmark at cue {i}, tick {event["physicsTick"]}')
        slot = routes[i,c['clockFrames'][seen[0]]]
        require(bank[slot].cameras[1]['time']==event['physicsTick'] and
                bank[slot].digest==bank[tuple(event['source'])].digest, 'Different trial moment')
        landmarks.append(dict(cue=i,physicsTick=event['physicsTick'],source=list(slot),
                              cutFrames=[c['start']+seen[0],c['start']+seen[-1]+1]))
    require(len(landmarks)==18 and used and
            sum(b-a for a,b in (s['cutFrames'] for s in steps))==job['engineFrames'],
            'Incomplete TABS coverage')
    return dict(steps=steps,landmarks=landmarks,nativeImages=len(used),assetHashes=assets,
                originalPhysicsFlags=note['physicsFlags'],
                imageManifest=sha_bytes({p.as_posix():used[p] for p in sorted(used)}))


def _cuts(plan,job,proof):
    import finish_pick119 as finish
    require(proof['coverage']==dict(game=job['gameFrames'],unity=job['engineFrames'],sourceAudio=False)
            and job['gameFrames']+job['engineFrames']==job['frames'] and job['sourceAudio'] is False
            and proof['cover']['frame'] is None and proof['cover']['sourceFrame']==COVER==8662
            and proof['cover']['independent'] is True
            and finish._window(job,plan,COVER)==(proof['cover'],proof['edits']),
            'Wrong independent cover or gameplay windows')


DEPENDENCIES = (
    ('plans/119.json','trials/119-lead.json','review/119/reference-survey.json','gameStudy','endingStudy',
     'trials/119-revision-field-v1.json','trials/119-landing-selection-v1.json','timeline.json'),
    ('trials/119.json','trials/119-model-check-f45665188fb99102.json','trials/119-native-sample-review-v2.json',
     'trials/119-arm-review-v1.json','trials/119-support-review-v1.json','trials/119-preview-review-v1.json',
     'preview/proof.json',ALIGNMENT,'timeline.json','english.json','decoded.json'),
    ('trials/119-selected-listen-v1.json','trials/119-final-listen-v1.json','levels.json',
     'mix-readback/audit.json','decoded.json','package.json','player-playback.json'))


def _documents(ed,proof,job,playback,evidence,viewer,passes,version,audio_review,visual_review):
    q = ed.qa
    plan = read(ed.plan)
    require(_text(version,audio_review,visual_review,viewer['viewerQuestion'],viewer['answer'],viewer['limitations'])
            and viewer['continuousReferencePlayback'] is False and viewer['tests']
            and all(row.get('holds',[])==[] for row in [viewer,*passes])
            and all(_text(t['expect'],t['seen']) for t in viewer['tests']) and len(passes)==3
            and all(_text(r['observations'],r['actions'],r['recheck']) for r in passes)
            and viewer['observedFrames'] and all(type(i) is int and 0<=i<job['frames']
            and all(f'decoded-{size}-{i:04}.jpg' in proof['images'] for size in ('phone','full'))
            for i in viewer['observedFrames']), 'Missing viewer notes or unverified decoded sample')
    require(playback['decoded']==job['frames'] and playback['rate']==1 and playback['dropped']==0
            and playback['outputMuted'] is True and evidence['player-playback.json']==playback['sha256'],
            'Different playback receipt')
    _cuts(plan,job,proof)
    physics = _physics(plan,job)
    rows = [dict(passes[0],referenceMap=_mapping(plan,job,passes[0])),
            _extend(passes[1],physics=physics),passes[2]]
    notes = [{k:r[k] for k in ('observations','actions','recheck')} for r in rows]
    view = _extend(viewer,n=N,edition=ed.key,plan=PLAN,passes=notes,evidence=evidence,holds=[],
                   humanApproved=False,humanListening=False,assistantListening=True,uploaded=False,
                   localReviewOnly=True,publicUseConfirmed=False)
    files = proof['files']
    reports,reviews = [],[]
    for i,(text,stage,keys) in enumerate(zip(rows,STAGES,DEPENDENCIES,strict=True),1):
        if i==1:
            text = _extend(text,sourceLabel='B73',gameWindows=proof['edits'],continuousReferencePlayback=False)
        row = dict({'pass':i},captionedSha=files['captioned.mp4'],
                   sources=[sha_bytes(view),*(evidence[k] for k in keys)],**notes[i-1])
        report = _extend(text,**row,checkId=stage,status='pass',realTimePlayback=False,userApproved=False)
        reports.append(report)
        reviews.append(dict(row,evidenceSha=sha_bytes(report)))
    receipt = dict(n=N,planSha=PLAN,versionKey=ed.key,version=version,frames=job['frames'],
                   duration=job['frames']/60,unityFrames=job['engineFrames'],unityImages=physics['nativeImages'],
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
    import board119
    ed = _edition(n,key)
    docs = review(n,key,listen_sha,viewer,passes,version=version,audio_review=audio_review,
                  visual_review=visual_review)
    require(sha_bytes(docs[ed.receipt])==receipt_sha and hashes(O)==board119.previous(n),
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
