"""Re-read reviewed lines of 106 only. Keep the pilot and original WAVs intact."""
import copy
import sys
import time

import catalog_reuse
import catalog_revise
import narrate
import rawcheck106 as raw
import voice106 as first
from series import P, W, disk, guard, read, sha

LISTEN = P/'trials/106-original-listening.json'
EDIT = P/'trials/106-voice-edit-1.json'
OLD = P/'drafts/106-voice-1.json'
START = first.ROOT/'pickup-106-voice-1-start.json'
DONE = first.ROOT/'pickup-106-voice-1.json'
PLAN = '72c634a088115e324bac6f521e8c65521e2441fca9b8ad6087c035869e17e5eb'
TRIAL = '760faf9671251683ed286c0ef78dc133c2654c6cd493b39a36d97479069a1c9b'
PINS = {'catalog_revise.py':'75484bcfcb72126fa31358b9f2180c0ae1df170b10af61f08d1b99dbb4ea23bd',
        'catalog_reuse.py':'6261066d6f9911cf60c2a580e39b791b9b269552c957ea995a441e76a196fe0f',
        'rawcheck106.py':'5ca98fea18b1f7c67ae2028519560b2a9528b4b3b3421e3714948c7475ad5522'}


def proposal(plan,lines):
    new=copy.deepcopy(plan)
    ids=list(map(int,lines))
    if ids!=sorted(set(ids)) or 29 not in ids or not 1<=ids[0]<=ids[-1]<=62:
        raise ValueError('Check the numbered retakes including the missing height')
    for i in ids:
        item=new['lines'][i-1]
        ko,en=lines[str(i)]
        if item['id']!=i or ko==item['ko'] or not all(t and t==' '.join(t.split()) for t in (ko,en)):
            raise ValueError(('Check new wording',i))
        item.update(ko=ko,en=en)
    ko,en=lines['29']
    if not all(s in t for t,words in ((ko,('삼십','오십')),(en,('30','50'))) for s in words):
        raise ValueError('Keep both measurements')
    return new


def check(key):
    if not __debug__ or sha(LISTEN)!=key:
        raise ValueError('Check listening record')
    first.scope()
    assert first.sources(raw.SOURCE_SHA)==PLAN==sha(first.PLAN)
    assert all(sha(P/k)==v for k,v in PINS.items()) and sha(first.TRIAL)==TRIAL
    assert sha(first.ROOT/'pilot.json')==read(first.TRIAL)['pilotSha']
    assert not any(f.exists() for f in (EDIT,OLD,START,DONE,raw.GATE,
        first.ROOT/'bridge-voice-1.json',first.ROOT/'trial-voice-1.json',first.ROOT/'pickup-voice-1.json'))
    spec=read(LISTEN)
    assert spec['driver']==sha(P/'pickup106.py') and spec['test']==sha(P/'test_pickup106.py')
    assert spec['n']==106 and spec['revision']==1 and spec['priorPlan']==spec['plan']==PLAN
    assert spec['acceptedRaw'] is spec['humanApproved'] is False and spec['listened'] is True
    assert spec['reviewed']==list(range(1,63)) and spec['reason'].strip() and spec['extraListens']
    plan,voice=raw.launch(spec)
    assert voice==narrate.verify(106,PLAN) and voice['profile']==first.profile()
    assert spec['samples']==voice['samples']
    audit,_,parts=raw.raw(spec,plan,voice)
    folder=first.ROOT/('monitor-'+spec['voice'][:20])
    monitor=raw.checked(folder/'inputs.json',spec['monitor'])
    data=raw.pcm(folder/'line-monitor.wav',spec['rawMonitor'],spec['samples']+61*raw.GAP)
    raw.listening(spec,monitor,data,parts)
    candidate=proposal(plan,spec['lines'])
    narrate.check(106,candidate,narrate.inventory())
    ids=list(map(int,spec['lines']))
    assert set(ids)<=set(spec['additionalChecks'])
    for row in audit['items']:
        if row['id'] not in ids:
            assert not row['overlapsOrInvalid'] and not row['clip']
        else:
            ko=candidate['lines'][row['id']-1]['ko']
            assert not (first.DEST/f"106-{row['id']:03}-{raw.digest(ko.encode())[:18]}.wav").exists()
    target=first.digest(first.serialized(candidate))
    assert target==spec['newPlan'] and not narrate.proofpath(106,target).exists()
    return dict(spec,firstListening=key),ids


def start(key,g,identity):
    spec,ids=check(key)
    archive=first.ARCHIVE.read_bytes()
    assert first.digest(archive)==first.ENGINE and 'render_narration' not in sys.modules
    first.restore103.bind(archive)
    disk()
    if not first.clear(g,identity) or g.busy_reason():
        raise RuntimeError('Resource status changed before revision')
    first.create(START,dict(source=spec['driver'],input=key,ids=ids,at=time.time()))
    first.create(EDIT,spec)
    catalog_revise.revise(106,spec)
    assert sha(first.PLAN)==spec['newPlan']
    if not first.clear(g,identity) or g.busy_reason():
        raise RuntimeError('Inspect revised plan before narration')
    narrate.run(106)
    catalog_reuse.carry(106)
    target=spec['newPlan']
    voice=sha(narrate.proofpath(106,target))
    reuse=first.ROOT/('blind-'+voice[:20])/'reuse.json'
    rec=read(reuse)
    assert rec['newIds']==ids and len(rec['unchanged'])==62-len(ids)
    assert narrate.verify(106,target)['profile']==first.profile()
    first.create(DONE,dict(plan=target,voice=voice,retakes=ids,reused=62-len(ids),
                           original=spec['voice'],reuse=sha(reuse),edit=sha(EDIT),
                           acceptedRaw=False,humanApproved=False))


def once(key):
    check(key)
    g=guard()
    identity=first.session(g)
    assert not first.WAIT.exists() and not first.ACTIVE.exists()
    ticket=g.SingleWorker(path=first.WAIT)
    ticket.acquire()
    try:
        end=time.monotonic()+first.MAX_WAIT
        while time.monotonic()<end:
            if identity!=first.session(g):
                raise RuntimeError('Catalog changed')
            if not first.priority() and first.assembly100.studies.idle(g):
                worker=g.SingleWorker(path=first.ACTIVE)
                worker.acquire()
                try:
                    if (first.acknowledged(g,identity,end) and read(first.WAIT)==ticket.record
                            and read(first.ACTIVE)==worker.record and first.clear(g,identity) and not g.busy_reason()):
                        return start(key,g,identity)
                finally:
                    worker.close()
            time.sleep(12)
        raise TimeoutError('No suitable pickup window')
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==2:
        print('Ready for pickup',check(sys.argv[1])[1])
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Use original listening SHA-256, optionally preceded by --once')
