"""Guarded channel narration for the catalog revisions that have a verified local binding."""
import hashlib
import json
import sys
import wave
from importlib import import_module
from pathlib import Path

import voice130 as base
from voice130 import VOX, WORKER, digest, save, require, check_active, for_asr
from series import D, O, P, Q, R, W, disk, guard, read, sha
from production_scope import production_order

# episode: (module, number of cues, number of unbroken passages)
LOCKS = {115: ('bind115',47,15), 116: ('bind116',51,16)}


def binding(n):
    require(n in LOCKS,'Unknown lesson')
    binder = import_module(LOCKS[n][0])
    require(Path(binder.__file__).resolve()==P/(LOCKS[n][0]+'.py') and
            binder.HOME.resolve()==D.resolve()/'audio'/str(n),'Changed lock source or audio directory')
    return binder


def scope(n):
    status = read(O/'status.json')
    require(__debug__ and n in status['remaining']==production_order(status['newReady']) and
            not (O/str(n)).exists() and not (P/f'delivery/{n}.json').exists() and
            not any((Q/str(n)).glob('voice-*.json')) and
            WORKER.resolve()==D.resolve()/'work/worker.json' and
            not (W/'remaining98.stop').exists(), 'Check episode scope and existing work')


def validate(n,doc,lines):
    _,count,passages=LOCKS[n]
    scenes=doc['scenes']
    require(doc['n']==n and len({s['shot'] for s in scenes})==len(scenes)==passages and
            [s['id'] for s in scenes]==[f's{i+1:02}' for i in range(passages)] and
            [c['id'] for c in lines]==list(range(1,count+1)), 'Wrong narration scope')
    for s in scenes:
        require(s['cues'] and all(c['shot']==s['shot'] for c in s['cues']) and
                s['text']==' '.join(c['ko'].strip() for c in s['cues']) and
                hashlib.sha256(s['text'].encode()).hexdigest()==s['textSha'], 'Changed phrase')
    require([c for s in scenes for c in s['cues']]==lines,'Narration order or translation changed')


def inspect(n):
    disk()
    scope(n)
    binder=binding(n)
    record=binder.inspect_locked()
    plan=read(binder.PLAN)
    require(plan['status']=='locked' and plan['n']==n and plan['scriptLocked']
            and plan['approvedForNarration'] and plan['localReviewOnly']
            and record['planSha']==sha(binder.PLAN) and record['pilotSha']==sha(binder.PILOT)
            and sha(P/'voice130.py')=='8da83b96523c5ce13cba6b213ba462a90b1741c94c5c56663bcabafb8b4075a1',
            'Check lock status and recording helpers')
    validate(n,record,plan['lines'])
    profile=base.channel()
    require(record['channel']['profile']==profile['profile'] and record['channel']['driver']==profile['driver'],
            'Unexpected channel voice')
    return dict(record,channel=profile,bindingSha=sha(Path(binder.__file__)),adapter=sha(Path(__file__)))


def verify(n,doc):
    binder=binding(n)
    require(binder.verify_locked()==binder.inspect_locked() and inspect(n)==doc,'Lock changed')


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
    save(dest/'result.json',dict(n=doc['n'],inputSha=sha(dest/'request.json'),fingerprint=digest(doc),
        takesSha=sha(native/'takes.json'),scriptSha=sha(blind/'input.json'),items=items,needsReview=held,
        nativeRate=48000,asrRate=24000,independentAsr=False,cueTimes=False,listened=False,approved=False))


def once(key,doc):
    n=doc['n']
    binder=binding(n)
    HOME=binder.HOME
    require(doc is not None and digest(doc)==key and not any(HOME.glob('*')),'Check fingerprint or prior work')
    verify(n,doc)
    g = guard()
    base.field.idle(g)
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
            scope(n)
            require(sha(binder.PLAN)==doc['planSha'] and sha(binder.PILOT)==doc['pilotSha'],'Input changed')
        before()
        require(inspect(n)==doc and not any(HOME.glob('*')),'Check prior recording or changed lock')
        dest = HOME/('vox-'+key[:16])
        dest.mkdir(parents=True)
        save(dest/'request.json',doc)
        native = dest/'native'
        jobs = [(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes']]
        held = vox.record(jobs,native,before=before)
        before()
        require(inspect(n)==doc and read(dest/'request.json')==doc,'Recording inputs changed')
        stage(doc,dest,vox,held)
        print(dest/'result.json',sha(dest/'result.json'),'needs review',held,flush=True)
        return 3 if held else 0
    finally:
        worker.close()



if __name__=='__main__':
    require(len(sys.argv) in (2,4),'Use an episode number for review, then --once and the inspected fingerprint')
    number=int(sys.argv[1])
    request=inspect(number)
    if len(sys.argv)==2:
        print(number, request['planSha'], len(request['scenes']), 'shots, existing',
              any(binding(number).HOME.glob('*')), 'key',digest(request))
    else:
        require(sys.argv[2]=='--once','Expected --once')
        sys.exit(once(sys.argv[3],request))
