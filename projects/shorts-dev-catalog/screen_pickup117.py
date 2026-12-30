"""One alternate reading of the screen-space explanation in 117, after two listens."""
from pathlib import Path
import os, sys, subprocess
import hashlib

import pickup117 as first
from revised_voice import require
from series import A, P, W, R, guard, approved, reserve, read, sha

blind, voice = first.blind, first.voice
IDS = ['s12']
NOTES = P/'trials/117-pickup-listen-v1.json'
HOME = A/'117'
ORIGINAL = HOME/'pickup-829bca2361a1f20b'
PLAN = P/'plans/117.json'


def inspect():
    require(sha(NOTES)=='08c3fb13a40fa664263519a2c3d9db67363eda5df61ef915881d3e0f10c94937',
            'Check the full second listen')
    note = read(NOTES)
    key,old,prev,full = first.inspect()
    rec = note['pickup']
    require(old==ORIGINAL and key==rec['key'] and rec['job']==sha(old/'asr/job.json')
            and rec['report']==sha(old/'asr/voice.asr-review.json') and rec['result']==sha(old/'result.json')
            and rec['book']==sha(old/'native/takes.json') and note['prior']==sha(first.NOTES)
            and note['pickups']==IDS and note['retain']==['s16'] and not note['acceptedRaw']
            and [r['id'] for r in note['items'] if r['drops']]==IDS,'Different first pickup')
    picked = first.input_check(key,old,prev)
    raw = read(first.ORIGINAL/'result.json')
    entries = {r['id']:(first.ORIGINAL,r) for r in raw['items']}
    entries.update({r['id']:(old,r) for r in picked['items']})
    played = []
    for (k,(root,r)),item in zip(entries.items(),note['items'],strict=True):
        require(k==item['id'] and sha(root/'asr/asr'/(k+'.json'))==item['asrSha'],'Changed raw transcript')
        played.append(blind.pcm(root/r['asrFile'],r['asrSha'],r['asrSamples'],24000))
    data = b''.join(played)
    end = 0
    for span in note['windows']:
        a,b = span['start'],span['end']
        require(0<=a<=end<b<=len(data)//2 and hashlib.sha256(data[2*a:2*b]).hexdigest()==span['sha256'],
                'Changed listen')
        end = b
    require(end*2==len(data) and not any(j['holds'] for j in note['joins']),'Check joins')
    book = read(old/'native/takes.json')
    scenes = [s for s in full['scenes'] if s['id'] in IDS]
    require(len(scenes)==1 and scenes[0]['text']==book['s12']['text'] and book['s12']['last']==2,
            'Changed text or seed')
    new = dict(full,scenes=scenes,predecessor=rec['result'],startAfter={'s12':2},
               study=sha(NOTES),driver=sha(Path(__file__)))
    fingerprint = voice.digest(new)
    return fingerprint,HOME/('screen-'+fingerprint[:16]),new,full


def record(pin,base,doc,full):
    def fresh():
        require(pin==voice.digest(doc) and not base.exists() and not any(HOME.glob('screen-*')) and list(HOME.glob('pickup-*'))==[ORIGINAL],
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
                    and sha(Path(__file__))==doc['driver'] and sha(ORIGINAL/'native/takes.json')==read(NOTES)['pickup']['book'],'Source changed')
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
    manifest=P/'voice-settings'/('117-screen-'+pin[:20]+'.json')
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
