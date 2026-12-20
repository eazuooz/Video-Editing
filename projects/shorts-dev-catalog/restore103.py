"""Continue a locked revision after the shared CLI changed. Never rewrite the shared engine."""
import hashlib
import importlib.util
import subprocess
import sys
import time

import assembly100
import catalog_reuse
import narrate
import run_remaining as queue
from series import A, O, P, Q, R, W, approved, guard, prev, read, sha, store

commit='1602f8abd492bffda0766fbba01bae26578cbe42'
engine='cde46536ba7f4050b2677c3d8d12379d447675b353cf7b843441049abd7489dc'
plan='638afbbd582c955909dc26ebf6257d8b81f623c5f2822fb5e5445ebc60b132cf'
root=Q/'103'
marker=root/'voice-recovery-1.json'
revision=P/'trials/103-voice-edit-1.json'


def original():
    raw=subprocess.check_output(['git','show',commit+':qwen3-tts/render_narration.py'],cwd=R)
    source=raw.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
    if hashlib.sha256(source).hexdigest()!=engine:
        raise ValueError('Archived engine mismatch')
    return source


def bind(source):
    # Keep imports and model paths local to this interpreter.
    folder=W/'voices'/engine
    folder.mkdir(exist_ok=True,parents=True)
    file=folder/'render_narration.py'
    if not file.exists():
        with file.open('xb') as f:f.write(source)
    assert file.read_bytes()==source and sha(file)==engine and 'render_narration' not in sys.modules
    spec=importlib.util.spec_from_file_location('render_narration',file)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    for key in ('REFERENCE','REFERENCE_TEXT_PATH','MODEL_DIR'):
        setattr(mod,key,R/getattr(mod,key).relative_to(mod.ROOT))
    cfg=read(A/'103/profile.json')
    assert cfg['engine']==engine and cfg['model']==mod.MODEL_DIR.name and mod.MODEL_DIR.is_dir()
    assert cfg['reference']==sha(mod.REFERENCE) and cfg['referenceText']==sha(mod.REFERENCE_TEXT_PATH)


def check():
    if not __debug__:raise RuntimeError('Assertions required')
    assert 103 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(103)
    pins=read(P/'trials/remaining98-programs.json')
    assert all(sha(P/k)==v for k,v in pins.items())
    assert sha(P/'catalog_reuse.py')=='6261066d6f9911cf60c2a580e39b791b9b269552c957ea995a441e76a196fe0f'
    assert sha(revision)=='8a845485b08cc62df5d3b75fa94959de9ec1d24e4d99d0bc155b50510d891a2e'
    assert sha(P/'trials/103.json')=='93a0ff5d8e474167c7b5f22ec58c9cd5f81f66cb019367480d64bf36b9837b1e'
    assert not any(f.exists() for f in (W/'pickup103-worker.json',W/'pickup103-wait.json',
        P/'delivery/103.json',O/'103/captioned.mp4',marker,narrate.proofpath(103,plan)))
    edit=read(revision)
    assert sha(root/'pilot.json')==read(P/'trials/103.json')['pilotSha']
    picked=list(map(int,edit['lines']))
    assert read(root/'pilot.json')['revision']['ids']==picked and len(picked)==10
    current,h=narrate.locked(103)
    assert h==plan
    prior=narrate.proofpath(103,edit['priorPlan'])
    assert sha(prior)==edit['voice']
    profile=read(A/'103/profile.json')
    assert profile==read(prior)['profile'] and profile['engine']==engine
    assert all(profile[k]==v for k,v in read(prev/'voice.json')['config'].items() if k!='lines')
    for line,old in zip(current['lines'],read(prior)['items'],strict=True):
        i=line['id']
        f=A/'103'/old['file']
        assert i==old['id'] and sha(f)==old['sha256']
        key=hashlib.sha256(line['ko'].encode()).hexdigest()
        if i in picked:
            assert [line['ko'],line['en']]==edit['lines'][str(i)]
            assert not (A/'103'/f'103-{i:03}-{key[:18]}.wav').exists()
        else:
            assert old['textSha']==key
    return picked


def work():
    picked=check()
    bind(original())
    g=guard()
    ticket=g.SingleWorker(path=W/'restore103-wait.json')
    ticket.acquire()
    try:
        while assembly100.permitted(g):
            if not assembly100.studies.idle(g):
                time.sleep(8)
                continue
            task=g.SingleWorker(path=W/'restore103-worker.json')
            task.acquire()
            try:
                if any(p!=task.path for p in W.glob('*worker.json')):continue
                if not assembly100.permitted(g):return
                assert picked==check()
                if g.LEASE.exists() or g.busy_reason():continue
                store(marker,dict(at=time.time(),engine=engine,sourceCommit=commit,
                                  plan=plan,picked=picked,driver=sha(P/'restore103.py')))
                narrate.run(103)
                catalog_reuse.carry(103)
                sig=sha(narrate.proofpath(103,plan))
                result=read(root/('blind-'+sig[:20])/'reuse.json')
                assert result['newIds']==picked and len(result['unchanged'])==45
                store(root/'pickup-103-voice-1.json',dict(plan=plan,voice=sig,retakes=picked,
                      unchanged=45,acceptedRaw=False,humanApproved=False))
                print('New takes',picked,sig,flush=True)
                return
            finally:
                task.close()
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:work()
    elif sys.argv[1:]==['check']:
        print(check())
        bind(original())
        print('Engine and reference verified',engine)
    else:raise SystemExit('Expected check or --once')
