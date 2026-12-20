"""Apply the exact reviewed 103 pickups only when the current voice audit is complete."""
import copy
import hashlib
import sys
import time
import wave

import catalog_revise
import catalog_reuse
import narrate
import assembly100
import run_remaining as queue
from series import A, O, P, Q, R, W, disk, guard, read, sha, store

ROOT=Q/'103'
LISTEN=P/'trials/103-original-listening.json'
EDIT=P/'trials/103-voice-edit-1.json'
TRACE=ROOT/'pickup-103-voice-1-start.json'
OLD='43b28877e8c23d9a35ba89ec55b16076432942d1379b27885e4cf10f08f72f1f'
PINS={'catalog_revise.py':'75484bcfcb72126fa31358b9f2180c0ae1df170b10af61f08d1b99dbb4ea23bd',
      'catalog_reuse.py':'6261066d6f9911cf60c2a580e39b791b9b269552c957ea995a441e76a196fe0f',
      'trials/103.json':'ed6200f12e5f2faa83dcc20d7e46632effe39853eb6f64b0e756bb600632e4c8'}


def check(spec_sha):
    if not __debug__ or sha(LISTEN)!=spec_sha:
        raise ValueError('Check listening record')
    for name,digest in {**PINS,**read(P/'trials/remaining98-programs.json')}.items():
        assert sha(P/name)==digest
    assert 103 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(103)
    assert not any(f.exists() for f in [EDIT,TRACE,P/'drafts/103-voice-1.json',P/'delivery/103.json',
           P/'trials/103-voice-gate.json',O/'103/captioned.mp4',ROOT/'pickup-voice-1.json'])
    assert not any((ROOT/name).exists() for name in ('pickup-103-voice-1.json','bridge-voice-1.json','trial-voice-1.json'))
    spec=read(LISTEN)
    assert spec['n']==103 and spec['revision']==1 and spec['priorPlan']==OLD==sha(P/'plans/103.json')
    assert not spec['acceptedRaw'] and not spec['humanApproved']
    assert spec['voice']==sha(narrate.proofpath(103,OLD))
    ids=[int(k) for k in spec['lines']]
    assert ids==sorted(set(ids)) and min(ids)>=1 and max(ids)<=55 and 29 in ids
    assert spec['reason'].strip() and spec['extraListens']
    candidate=copy.deepcopy(read(P/'plans/103.json'))
    for key,pair in spec['lines'].items():
        assert isinstance(pair,list) and len(pair)==2
        ko,en=pair
        i=int(key)
        row=candidate['lines'][i-1]
        assert str(i)==key and row['id']==i and ko.strip() and ko.strip()!=row['ko'].strip() and en.strip()
        name=f'103-{i:03}-'+hashlib.sha256(ko.encode()).hexdigest()[:18]+'.wav'
        assert not (A/'103'/name).exists()
        row.update(ko=ko,en=en)
    narrate.check(103,candidate,narrate.inventory())
    return spec


def evidence(spec):
    identity=spec['voice'][:20]
    audit=ROOT/('blind-'+identity)/'audit.json'
    track=ROOT/('monitor-'+identity)/'inputs.json'
    wav=track.parent/'line-monitor.wav'
    a=read(audit)
    assert sha(audit)==spec['audit'] and a['plan']==OLD and a['voice']==spec['voice']
    old=narrate.verify(103,OLD)
    assert old['profile']==read(A/'103/profile.json')
    assert a['runner']==sha(R/'qwen3-tts/review_project_narration.py') and a['model']==catalog_reuse.model.name
    assert all(sha(audit.parent/f)==digest for f,digest in a['files'].items())
    assert len(old['items'])==len(a['items'])==55
    parts=[]
    for take in old['items']:
        with wave.open(str(A/'103'/take['file']),'rb') as w:
            assert w.getparams()[:4]==(1,2,24000,take['samples'])
            parts.append(w.readframes(take['samples']))
    pcm=bytes(12000).join(parts)
    assert len(pcm)==spec['pcmSamples']*2
    assert spec['starts']==[i/24000 for i in range(0,len(pcm)//2,240000)]
    assert spec['monitorSlices']==[hashlib.sha256(pcm[i:i+480000]).hexdigest() for i in range(0,len(pcm),480000)]
    for listen in spec['extraListens']:
        combined=b''.join(parts[i-1] for i in listen['ids'])
        assert listen['spacingExcluded'] and hashlib.sha256(combined).hexdigest()==listen['pcm']
    for row,take in zip(a['items'],old['items'],strict=True):
        assert row['id']==take['id'] and row['sha256']==take['sha256']
        if str(take['id']) not in spec['lines']:
            key='c%03d'%take['id']
            src='asr/'+key+'.json'
            assert sha(audit.parent/src)==a['files'][src]
            item=read(audit.parent/src)
            assert item['scene']==key and item['audio_sha256']==take['sha256']
            assert not row['overlapsOrInvalid'] and not row['clip']
    if not track.exists():
        return None
    m=read(track)
    assert len(m['segments'])==55 and m['plan']==OLD and m['voice']==spec['voice']
    assert m['monitor']==sha(wav) and m['starts']==spec['starts'] and m['betweenTakes']==6000
    with wave.open(str(wav),'rb') as w:
        assert w.getparams()[:4]==(1,2,24000,spec['pcmSamples'])
        assert w.readframes(w.getnframes())==pcm
    return dict(spec,firstListening=sha(LISTEN),monitor=sha(track),expectedMonitor=sha(wav))


def run(spec_sha):
    spec=check(spec_sha)
    record=evidence(spec)
    changes=list(map(int,spec['lines']))
    g=guard()
    waiting=g.SingleWorker(path=W/'pickup103-wait.json')
    waiting.acquire()
    try:
        while assembly100.permitted(g):
            if not assembly100.studies.idle(g):
                time.sleep(14)
                continue
            active=g.SingleWorker(path=W/'pickup103-worker.json')
            active.acquire()
            try:
                disk()
                if not assembly100.permitted(g):return
                if (any(f!=W/'pickup103-worker.json' for f in W.glob('*worker.json'))
                    or g.LEASE.exists() or g.busy_reason()):continue
                assert read(queue.state)['mode'] in ('waiting-for-verified-inputs','waiting-for-current-worker')
                final=evidence(check(spec_sha))
                if not final:
                    raise ValueError('Listening copy missing after queue reported idle')
                assert record is None or record==final
                record=final
                store(TRACE,dict(source=sha(P/'pickup103.py'),input=spec_sha,ids=changes,at=time.time()))
                store(EDIT,record)
                catalog_revise.revise(103,record)
                if not assembly100.permitted(g):return
                narrate.run(103)
                catalog_reuse.carry(103)
                plan=sha(P/'plans/103.json')
                sig=sha(narrate.proofpath(103,plan))
                proof=narrate.verify(103,plan)
                reuse=read(ROOT/('blind-'+sig[:20])/'reuse.json')
                assert len(proof['items'])==55 and reuse['newIds']==changes
                assert len(reuse['unchanged'])==55-len(changes)
                store(ROOT/'pickup-103-voice-1.json',dict(plan=plan,voice=sig,retakes=changes,
                      unchanged=len(reuse['unchanged']),acceptedRaw=False,humanApproved=False))
                return
            finally:
                active.close()
    finally:
        waiting.close()


if __name__=='__main__':
    if len(sys.argv)==2:
        spec=check(sys.argv[1])
        print('Review',list(spec['lines']),'monitor matched' if evidence(spec) else 'waiting for matching monitor')
    elif len(sys.argv)==3 and sys.argv[1]=='--once':run(sys.argv[2])
    else:raise ValueError('Supply the checked listening SHA, optionally preceded by --once')
