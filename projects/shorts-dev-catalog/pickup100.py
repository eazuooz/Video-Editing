"""One supervised pickup for the five reviewed lines. Never duplicate ASR or accept a recording."""
import sys
import time
import wave
import hashlib
import catalog_revise
import catalog_reuse
import run_remaining as queue
import narrate
import guide103
from series import A, P, Q, W, guard, read, sha, store, disk

BASE=Q/'100'
LISTEN=P/'trials/100-original-listening.json'
EDIT=P/'trials/100-voice-edit-1.json'
TRACE=BASE/'pickup-100-2013135e-start.json'
CHANGES=[14,40,47,54,69]
PINS={'catalog_revise.py':'75484bcfcb72126fa31358b9f2180c0ae1df170b10af61f08d1b99dbb4ea23bd',
      'catalog_reuse.py':'6261066d6f9911cf60c2a580e39b791b9b269552c957ea995a441e76a196fe0f',
      'guide103.py':'38461cfbee2cad06e7928354d5a4637a2289f6b36a4e58b76d95a19bd291aae9',
      'trials/100-original-listening.json':'2013135e3160a1fcd08477caaa852ed83585633cdc70201763b21ada6e257a86'}


def check_sources():
    if not __debug__:raise RuntimeError('Checks required')
    for name,key in {**PINS,**read(P/'trials/remaining98-programs.json')}.items():
        if sha(P/name)!=key:raise ValueError(name+' changed')
    spec=read(LISTEN)
    if [int(k) for k in spec['lines']]!=CHANGES:raise ValueError('Changed selection')
    if TRACE.exists() or EDIT.exists() or sha(P/'plans/100.json')!=spec['priorPlan']:
        raise ValueError('Existing pickup or later edition')
    voice=narrate.proofpath(100,spec['priorPlan'])
    assert sha(voice)==spec['voice']
    for i in (100,103):
        if queue.sibling_exists(i) or (P/f'delivery/{i}.json').exists():
            raise ValueError('Existing sibling or review')
    return spec


def evidence(spec):
    key=spec['voice'][:20]
    audit=BASE/('blind-'+key)/'audit.json'
    inputs=BASE/('monitor-'+key)/'inputs.json'
    copy=inputs.parent/'line-monitor.wav'
    a=read(audit)
    m=read(inputs)
    assert a['plan']==m['plan']==spec['priorPlan']
    assert a['voice']==m['voice']==spec['voice']
    old=narrate.verify(100,spec['priorPlan'])
    assert len(a['items'])==len(m['segments'])==len(old['items'])==70
    assert spec['starts']==m['starts'] and m['betweenTakes']==6000
    assert sha(copy)==m['monitor']==spec['expectedMonitor']
    with wave.open(str(copy),'rb') as w:
        assert w.getparams()[:4]==(1,2,24000,spec['pcmSamples'])
        for h in spec['monitorSlices']:
            assert hashlib.sha256(w.readframes(240000)).hexdigest()==h
        assert not w.readframes(1)
    for row,take in zip(a['items'],old['items'],strict=True):
        assert row['sha256']==take['sha256'] and row['id']==take['id']
    return dict(spec,audit=sha(audit),monitor=sha(inputs),firstListening=sha(LISTEN))


def run_once():
    spec=check_sources()
    g=guard()
    waiting=g.SingleWorker(path=W/'pickup100-wait.json')
    waiting.acquire()
    try:
        while not queue.stop.exists():
            if not queue.session.exists() or not g.alive(read(queue.session)):
                raise RuntimeError('Original queue stopped')
            state=read(queue.state)
            if state['mode']=='waiting-for-verified-inputs':
                if not {100,103}.issubset(state['remaining']):return
                if any(a['job'][0]==100 and a['job'][1] in ('catalog_monitor.py','speech_review.py')
                       and a['status']!='ended' for a in state['attempts']):
                    raise RuntimeError('Review previous voice job')
                if not list(W.glob('*worker.json')) and not g.busy_reason():break
            time.sleep(18)
        else:return
        active=g.SingleWorker(path=W/'pickup100-worker.json')
        active.acquire()
        try:
            disk()
            assert spec==check_sources()
            assert read(queue.state)['mode'] in ('waiting-for-verified-inputs','waiting-for-current-worker')
            data=evidence(spec)
            if queue.stop.exists():return
            store(TRACE,dict(sha=sha(P/'pickup100.py'),old=data['voice'],lines=CHANGES))
            store(EDIT,data)
            catalog_revise.revise(100,data)
            if queue.stop.exists():return
            narrate.run(100)
            catalog_reuse.carry(100)
            h=sha(P/'plans/100.json')
            assert len(narrate.verify(100,h)['items'])==70
            v=sha(narrate.proofpath(100,h))
            proof=read(BASE/('blind-'+v[:20])/'reuse.json')
            assert len(proof['unchanged'])==65 and proof['newIds']==CHANGES
            store(BASE/'pickup-100-2013135e-result.json',dict(plan=h,voice=v,retakes=CHANGES,
                  old=data['voice'],unchanged=65,acceptedRaw=False,humanReview=False))
            if not queue.stop.exists() and not queue.sibling_exists(103):
                guide103.save_overview()
        finally:active.close()
    finally:waiting.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once']:run_once()
    elif sys.argv[1:]==[]:
        print('Heard',check_sources()['voice'],'pickup',CHANGES)
    else:raise SystemExit('Use --once or no arguments')
