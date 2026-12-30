"""Two Forza shot comparisons. The previous voice book remains read-only."""
from pathlib import Path
import os, sys, subprocess
import hashlib

import readback117_118 as checked
blind = checked._reader
from revised_voice import require
from series import A, P, W, R, guard, approved, reserve, read, sha
voice=blind.voice
IDS=['s12','s16']
NOTES=P/'trials/117-raw-levels-v1.json'
HOME=A/'117'
ORIGINAL=HOME/'vox-675826d214d74106'
BOOK=ORIGINAL/'native/takes.json'
PLAN=P/'plans/117.json'


def inspect():
    bundle=checked.inputs(117)
    root,doc,v,meta=bundle
    require(sha(NOTES)=='200ae3291a41f54913be8f21cbe5f93a358ebee1c73db581ed8869296420bb66','Check listening study')
    notes=read(NOTES)
    require(sha(P/'trials/117-raw-listen-v1.json')==notes['initialListening']
            and set(notes['localDrops'])==set(IDS),'Check first listening and level review')
    require(root.parent==ORIGINAL and meta['voice']==notes['voice'] and sha(root/'audit.json')==notes['audit']
            and sha(root/'job.json')==notes['job'] and blind.audit(*bundle)==read(root/'audit.json')
            and voice.digest(doc)==v['fingerprint'] and notes['n']==117 and notes['pickups']==IDS
            and len(notes['comments'])==19 and not notes['acceptedRaw'],'Check initial take selection')
    data=b''.join(blind.pcm(ORIGINAL/r['asrFile'],r['asrSha'],r['asrSamples'],24000) for r in v['items'])
    end=0
    for window in notes['windows']:
        a,b=window['start'],window['end']
        require(0<=a<=end and a<b<=len(data)//2 and
                hashlib.sha256(data[2*a:2*b]).hexdigest()==window['sha256'],'Check listening evidence')
        end=max(b,end)
    require(end*2==len(data),'Missing ending')
    book=read(BOOK)
    new=dict(doc,scenes=[s for s in doc['scenes'] if s['id'] in IDS],predecessor=meta['voice'],
             startAfter={k:book[k]['last'] for k in IDS},study=sha(NOTES),driver=sha(Path(__file__)))
    require([s['id'] for s in new['scenes']]==IDS and new['startAfter']==dict.fromkeys(IDS,1),
            'Changed take selection')
    key=voice.digest(new)
    return key,HOME/('pickup-'+key[:16]),new,doc


def record(pin,base,doc,full):
    def fresh():
        require(pin==voice.digest(doc) and not base.exists() and not any(HOME.glob('pickup-*')),
                'Existing or changed pickup')
    fresh()
    voice.verify(117,full)
    g=guard()
    voice.base.field.idle(g)
    worker=g.SingleWorker(path=voice.WORKER)
    worker.acquire()
    try:
        sys.path.insert(0,str(voice.VOX))
        import channel_voice as vox
        require(Path(vox.__file__).resolve()==voice.VOX/'channel_voice.py' and
                vox.CONFIG==read(voice.VOX/'voice.json') and not g.busy_reason() and
                approved.headroom()[0]>=9216,'Vox profile or resources changed')
        vox.reserve(P.name,wait=0)
        token=read(g.LEASE)['token']
        def before():
            voice.check_active(g,worker,token)
            voice.scope(117)
            require(sha(PLAN)==full['planSha'] and sha(NOTES)==doc['study']
                    and sha(Path(__file__))==doc['driver'],'Source changed')
        before()
        require(voice.inspect(117)==full,'Changed voice input')
        fresh()
        native=base/'native'
        native.mkdir(parents=True)
        voice.save(base/'request.json',doc)
        book=read(ORIGINAL/'native/takes.json')
        # No recorded files live in this new folder yet. The prior book only
        # lets the channel engine start from its next untried seed.
        voice.save(native/'takes.json',{k:book[k] for k in IDS})
        jobs=[(s['id'],s['text'],native/(s['id']+'.wav')) for s in doc['scenes']]
        held=vox.record(jobs,native,before=before)
        before()
        updated=read(native/'takes.json')
        require(all(updated[k]['seed']>book[k]['last'] and sha(native/(k+'.wav'))!=sha(
            ORIGINAL/'native'/(k+'.wav')) for k in IDS),'No new take')
        require(voice.inspect(117)==full and read(base/'request.json')==doc,'Changed during recording')
        voice.shared.stage(doc,base,vox,held)
        print(base,sha(base/'result.json'),held,flush=True)
    finally:
        worker.close()


def input_check(key,base,doc):
    result=read(base/'result.json')
    root=base/'asr'
    require(result['fingerprint']==key==voice.digest(doc) and read(base/'request.json')==doc
            and sha(base/'request.json')==result['inputSha'] and sha(base/'native/takes.json')==result['takesSha']
            and result['scriptSha']==sha(root/'input.json') and read(root/'input.json')==
            dict(scenes=[dict(id=k,lines=['']) for k in IDS]),'Wrong pickup')
    for k,r in zip(IDS,result['items'],strict=True):
        require(k==r['id'] and r['file']==f'native/{k}.wav' and r['asrFile']==f'asr/chunks/{k}-scene.wav',
                'Unexpected recording')
        require(voice.for_asr(blind.pcm(base/r['file'],r['sha256'],r['samples'],48000))==
                blind.pcm(base/r['asrFile'],r['asrSha'],r['asrSamples'],24000),'Wrong recognition input')
    return result


def recognize(key,base,doc,full):
    result=input_check(key,base,doc)
    root=base/'asr'
    pin=sha(base/'result.json')
    manifest=P/'voice-settings'/('117-pickup-'+pin[:20]+'.json')
    cfg=dict(slug=P.name,paths=dict(script=(root/'input.json').as_posix()),
             tts=dict(outputDir=root.as_posix(),filenameStem='voice',tailRatioThreshold=.07,tailDecayMsThreshold=70))
    g=guard()
    require(not manifest.exists() and set(p.name for p in root.iterdir())=={'chunks','input.json'},'Check previous ASR')
    voice.verify(117,full)
    voice.base.field.idle(g)
    with reserve('asr'):
        lease=read(g.LEASE)
        require(all(g.ours(r) and g.alive(r) and r['pid']==os.getpid() for r in
                (lease,read(voice.WORKER))) and lease['phase']=='asr' and not (W/'remaining98.stop').exists()
                and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists() and
                not any(p!=voice.WORKER for p in W.glob('*worker.json')) and not any(W.glob('*-wait.json')),
                'Check other users')
        require(set(p.name for p in root.iterdir())=={'chunks','input.json'} and not manifest.exists()
                and input_check(key,base,doc)==result and sha(base/'result.json')==pin
                and voice.inspect(117)==full and not g.busy_reason(own_token=lease['token'])
                and approved.headroom()[0]>=9216,'Check previous review or changed resources')
        for path in W.glob('*-session.json'):
            r=read(path)
            require(g.ours(r) and not g.alive(r) and not g.alive(r.get('child')), 'Another session')
        voice.save(manifest,cfg)
        voice.save(root/'job.json',dict(voice=pin,input=key,driver=sha(Path(__file__)),script=sha(manifest),
                  runner=sha(blind.RUNNER),model=str(blind.speech.model),ids=IDS))
        subprocess.run([blind.PYTHON,'-B','-u','-X','utf8',blind.RUNNER,'--project',P.name,
                        '--manifest',manifest.relative_to(R),'--model',blind.speech.model,'--device','cuda'],
                        cwd=R,env=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1'),
                        creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        report=read(root/'voice.asr-review.json')
        require(report['complete'] and report['sceneCount']==len(IDS) and
                input_check(key,base,doc)==result and sha(base/'result.json')==pin,'Incomplete ASR')
        for k,r,item in zip(IDS,result['items'],report['scenes'],strict=True):
            raw=read(root/'asr'/(k+'.json'))
            require(k==item['scene']==raw['scene'] and item['expected']=='' and
                    item['audio_sha256']==raw['audio_sha256']==r['asrSha'] and
                    item['recognized']==raw['text'],'Wrong blind take')
            print(k,raw['text'],sha(root/'asr'/(k+'.json')),flush=True)
        print(sha(root/'voice.asr-review.json'),flush=True)


if __name__=='__main__':
    bundle=inspect()
    key,base,_,_=bundle
    if len(sys.argv)==1:
        print(key,base,base.exists())
    else:
        require(len(sys.argv)==3 and key==sys.argv[2],'Review input fingerprint')
        {'--record':record,'--asr':recognize}[sys.argv[1]](*bundle)
