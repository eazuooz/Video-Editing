"""130 only. Inspect the locked input first, then --once <fingerprint> records whole shots."""
import hashlib
from itertools import groupby
import json
import os
from pathlib import Path
import re
import sys
import wave

import corners130 as field
from corners130 import require
from series import A, D, O, P, Q, R, W, disk, guard, read, sha

PLAN, PILOT, TRIAL = P/'plans/130.json', Q/'130/pilot.json', P/'trials/130.json'
RAW = Q/'130/tap130-bba6dcdd10239b14-check.json'
HOME, WORKER = A/'130', W/'worker.json'
VOX = R/'voxcpm-tts'
PROFILE = 'f6d650be37ea5754272669f439837f76f12e76314acb4ce8a1418a6dd2474f6d'
DRIVER = 'b59b92c3973aa56e4c0c839519ceaf7336a29e8f5aca5e1c61f1c681db003be2'
REF = '502a0feff7b2323c5f208e2b5d1124e6ba7b82362c60d889435c0dff4c04a243'
WORDS = 'a22dbc1cc8a7d5bcaa8a412b5212439b86b51035bcaf692622374db48cffec20'


def digest(doc):
    return hashlib.sha256(json.dumps(doc, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def paragraphs(lines):
    expected = read(field.STORY)['lines']
    require(len(lines)==60 and [(r['id'],r['shot']) for r in lines]==
            [(r['id'],r['shot']) for r in expected], 'Pilot cue order changed')
    scenes = []
    for i,(shot,group) in enumerate(groupby(lines, key=lambda r:r['shot']),1):
        cues = list(group)
        for row in cues:
            require(row['ko'].strip() and re.search('[A-Za-z]',row['en']) and
                    re.fullmatch(r'[가-힣 .,!?…·“”‘’]+',row['ko']) and re.search('[가-힣]',row['ko']),
                    f"Check Korean pronunciation and captions at {row['id']}")
        text = ' '.join(r['ko'].strip() for r in cues)
        scenes.append(dict(id=f's{i:02}',shot=shot,text=text,cues=cues,
                           textSha=hashlib.sha256(text.encode()).hexdigest()))
    require(len(scenes)==len({s['shot'] for s in scenes})==21,'Expected 21 complete shots')
    return scenes


def scope():
    sibling = P.parent/'shorts-dev-claude'
    ctl = read(R/'shared/publishing/video-production-control.json')
    status = read(O/'status.json')
    require(__debug__ and ctl['shortsReferenceGameSwapPolicy']['upgrade']['id']=='shorts-reference-upgrade-v1'
            and read(P/'project.json')['slug']==P.name and sha(P/'queue.json')==field.QUEUE
            and 130 in status['remaining'] and 130 in field.production_order(status['newReady']),
            'Catalog scope or production policy changed')
    require(not any(p.exists() for p in (P/'delivery/130.json',O/'130',sibling/'records/130.json',
            D.parents[1]/'shorts-dev-claude/v1/output/130')) and not any(
            int(r['n'])==130 for r in read(sibling/'claims.json')['claims']), 'Check prior or sibling work')
    require(HOME.resolve()==D.resolve()/'audio/130' and WORKER.resolve()==D.resolve()/'work/worker.json'
            and not any((Q/'130').glob('voice-*.json')), 'Check storage or prior voice proof')


def channel():
    require(sha(VOX/'voice.json')==PROFILE and sha(VOX/'channel_voice.py')==DRIVER,
            'Review the changed channel voice')
    cfg = read(VOX/'voice.json')
    require(Path(sys.executable).resolve()==Path(cfg['python']).resolve()
            and sha(R/cfg['reference'])==REF and sha(R/cfg['referenceText'])==WORDS
            and not os.getenv('YAM_VOICE_CACHE_RECEIPT') and os.getenv('YAM_VOX_REPLAY')!='1',
            'Use the approved interpreter, voice and model')
    tools = [VOX/f for f in ('level.py','read_back.py','say_as.json')]
    tools += [R/'qwen3-tts/gpu_handoff_guard.py',P/'corners130.py',P/'narrate.py',
              P/'decisions.py',P/'series.py',P/'voice130.py']
    ear = Path.home()/'.cache/huggingface/hub/models--openai--whisper-large-v3-turbo/snapshots'
    weights = [Path(cfg['model'])/f for f in ('model.safetensors','audiovae.pth')]
    weights.append(next(ear.glob('*/model.safetensors')))
    return dict(profile=PROFILE,driver=DRIVER,reference=REF,referenceText=WORDS,
                dependencies={f.relative_to(R).as_posix():sha(f) for f in tools},
                weights={str(f):[f.stat().st_size,f.stat().st_mtime_ns] for f in weights})


def inspect():
    disk()
    scope()
    field.inputs()
    profile = channel()
    story = read(field.STORY)
    require(sha(RAW)==story['pilot'] and not read(RAW)['flags'],'Pilot evidence changed')
    if not PLAN.exists() or not PILOT.exists():
        return None
    h,p = sha(PLAN),sha(PILOT)
    x,probes = read(PLAN),read(PILOT)
    require(x['n']==130 and x['status']=='locked' and x['approvedForNarration'] is True
            and x['scriptLocked'] is True and x['localReviewOnly'] is True
            and probes['planSha']==h and set(probes['experiments'])=={f'D{i}' for i in range(1,19)}
            and all(r['engine']=='Unity' and r['matchesExplanation'] is True
                    for r in probes['experiments'].values()),'Check narration lock and pilot')
    require(set(x['gameShots'])=={'G1','G2','G3'} and all(
            r['clip']==field.CLIP and r['sha256']==story['video'] and r['localScopeChecked'] is True
            for r in x['gameShots'].values()),'Check CS2 evidence')
    if TRIAL.exists():
        trial = read(TRIAL)
        require(trial['n']==130 and trial['lockedPlan']==h and trial['pilotSha']==p,'Trial changed')
    return dict(n=130,planSha=h,pilotSha=p,rawPilot=story['pilot'],story=field.PIN,
                trial=sha(TRIAL) if TRIAL.exists() else None,channel=profile,scenes=paragraphs(x['lines']))


def verify_sources(doc):
    from narrate import locked
    x,h = locked(130)  # Read-only catalog checks. Never call the legacy synthesizer.
    require(h==doc['planSha'] and paragraphs(x['lines'])==doc['scenes'],'Changed source lock')
    raw = read(RAW)
    folder = Path(raw['capture'])
    require(folder==W/'tap130-bba6dcdd10239b14' and len(raw['frames'])==180
            and sha(folder/'trace.jsonl')==raw['trace'] and sha(folder/'geometry.txt')==raw['geometry']
            and all(sha(folder/f)==s for f,s in raw['frames'].items())
            and all(sha(R/f)==s for f,s in raw['inputs']['assets'].items()), 'Pilot files changed')


def check_active(g,worker,token):
    record = read(g.LEASE)
    owner = record['coordinator']
    require(record['project']==P.name and record['state']=='tts_running' and record['token']==token
            and owner['pid']==os.getpid() and 'createTime' in owner and g.alive(owner)
            and read(WORKER)==worker.record
            and not (W/'remaining98.stop').exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not any(W.glob('*-wait.json')) and not any(p!=WORKER for p in W.glob('*worker.json')),
            'Stop requested or exclusive ownership changed')
    for path in W.glob('*-session.json'):
        r = read(path)
        require(g.ours(r) and not g.alive(r) and not g.alive(r.get('child')),'Check another session')
    for proc in g.psutil.process_iter(['name']):
        name = (proc.info['name'] or '').lower()
        if name=='unity.exe' and 'unity hub' in proc.exe().lower() and 'serve' in proc.cmdline():
            continue
        require(name not in ('ffmpeg.exe','unity.exe') and not name.startswith('unrealeditor'),
                'An editor or encoder became active')


def for_asr(pcm):
    """Whole 48 kHz PCM16 to 24 kHz for blind ASR only. No edited boundaries."""
    import numpy as np
    from scipy.signal import resample_poly
    src = np.frombuffer(pcm,'<i2')
    require(len(src)>0 and len(src)%2==0 and 0<np.max(np.abs(src.astype('int32')))<32767,
            'Check native length, silence or clipping')
    dst = np.rint(resample_poly(src.astype('float64'),1,2))
    require(len(dst)*2==len(src) and 0<np.max(np.abs(dst))<32767,'Check 24 kHz copy')
    return dst.astype('<i2').tobytes()


def save(path, data):
    with path.open('x',encoding='utf8') as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write('\n')


def stage(doc,dest,vox,held):
    native,blind = dest/'native',dest/'asr'
    book = read(native/'takes.json')
    key = hashlib.sha256(json.dumps({k:vox.CONFIG[k] for k in
        ('id','model','lora','reference','cfg','steps')},sort_keys=True).encode()).hexdigest()[:12]
    names = [s['id'] for s in doc['scenes']]
    require(set(book)==set(names) and held==[k for k in names if book[k]['off']>1], 'Unknown readings')
    (blind/'chunks').mkdir(parents=True)
    items = []
    for scene in doc['scenes']:
        ident,text = scene['id'],scene['text']
        row = book[ident]
        require(row['text']==text and row['voice']==key and row['off']==min(
            vox.off(t,row['heard']) for t in (text,vox.aloud(text))), 'Read-back mismatch')
        src = native/(ident+'.wav')
        with wave.open(str(src)) as w:
            require((w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,48000),'Native format')
            samples = w.getnframes()
            pcm = w.readframes(samples)
            require(len(pcm)==2*samples,'Incomplete native audio')
        out = blind/'chunks'/(ident+'-scene.wav')
        data = for_asr(pcm)
        with out.open('xb') as dst, wave.open(dst,'wb') as w:
            w.setparams((1,2,24000,0,'NONE','not compressed'))
            w.writeframes(data)
        items.append(dict(id=ident,shot=scene['shot'],file=src.relative_to(dest).as_posix(),
                          samples=samples,sha256=sha(src),asrFile=out.relative_to(dest).as_posix(),
                          asrSamples=samples//2,asrSha=sha(out)))
    save(blind/'input.json',dict(scenes=[dict(id=k,lines=['']) for k in names]))
    save(dest/'result.json',dict(n=130,inputSha=sha(dest/'request.json'),fingerprint=digest(doc),
        takesSha=sha(native/'takes.json'),scriptSha=sha(blind/'input.json'),items=items,needsReview=held,
        nativeRate=48000,asrRate=24000,independentAsr=False,cueTimes=False,listened=False,approved=False))


def once(key,doc):
    require(doc is not None and digest(doc)==key and not any(HOME.glob('*')),'Check fingerprint or prior work')
    verify_sources(doc)
    g = guard()
    field.idle(g)
    worker = g.SingleWorker(path=WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve()==VOX/'channel_voice.py' and vox.CONFIG==read(VOX/'voice.json')
                and not g.busy_reason(), 'Voice profile changed or busy')
        # channel_voice owns the shared lease through exit. Do not nest series.reserve.
        vox.reserve(P.name,wait=0)
        token = read(g.LEASE)['token']
        def before():
            check_active(g,worker,token)
            scope()
            require(sha(PLAN)==doc['planSha'] and sha(PILOT)==doc['pilotSha'],'Input changed')
        before()
        require(inspect()==doc and not any(HOME.glob('*')),'Check prior recording or changed lock')
        dest = HOME/('vox-'+key[:16])
        dest.mkdir(parents=True)
        save(dest/'request.json',doc)
        native = dest/'native'
        jobs = [(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes']]
        held = vox.record(jobs,native,before=before)
        before()
        require(inspect()==doc and read(dest/'request.json')==doc,'Recording inputs changed')
        stage(doc,dest,vox,held)
        print(dest/'result.json',sha(dest/'result.json'),'needs review',held,flush=True)
        return 3 if held else 0
    finally:
        worker.close()


if __name__=='__main__':
    request = inspect()
    if len(sys.argv)==1:
        if request is None:
            print('Awaiting locked 130 plan and pilot. No recording started.')
        else:
            print('Plan',request['planSha'],'pilot',request['pilotSha'],'existing',any(HOME.glob('*')))
            for row in request['scenes']:
                print(row['id'],row['shot'],[l['id'] for l in row['cues']],row['text'])
            print('Fingerprint',digest(request))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        sys.exit(once(sys.argv[2],request))
    else:
        raise SystemExit('Inspect first, then --once <reviewed fingerprint>')
