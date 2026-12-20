"""Observe four disjoint candidate excerpts. Does not select or modify a story."""
from fractions import Fraction
from pathlib import Path
import sys
import time

import assembly106 as slot
import run_remaining as queue
import scene_windows as field
from series import D,P,Q,W,O,read,sha,store,guard,disk,reserve

REVIEW=P/'trials/113-water-survey-v1.json'
PIN='6907432de0ebb231ee4d2132091250a3285c23203c8bcf2020f7d6a00ffaee71'
METHOD='504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
CLIP='RXNSOx_heI4'
ROOT=Q/'113'
SOURCE=D/'game'/CLIP
WAIT=W/'tide113-wait.json'
ACTIVE=W/'tide113-worker.json'
require=field.require


def requests(windows,duration):
    require(set(windows)=={'dive','rings','wake','turn'},'Unexpected survey')
    cuts={}
    previous=0
    for name in ('dive','rings','wake','turn'):
        start,end,x=windows[name]
        require(0<previous+.2<=start<end<=duration-.2,'Range or context')
        require(0<=x<=840 and type(x) is int and x%2==0,'Framing')
        cuts[name]=dict(shot=name,start=start,end=end,viewport=[x,0,1080,1080],confirmed=False)
        previous=end
    return cuts


def inputs():
    require(__debug__ and sha(REVIEW)==PIN and sha(P/'scene_windows.py')==METHOD,'Review changes')
    doc=read(REVIEW)
    require(doc['clip']==CLIP and doc['localReviewOnly'] and not doc['sourceAudio'],'Silent local scope')
    require(sha(P/'drafts/113-story-v1.json')==doc['story'] and sha(P/'trials/113-lead.json')==doc['lead'],'Story')
    require(sha(SOURCE/'evidence.json')==doc['evidence'],'Media evidence')
    e=read(SOURCE/'evidence.json')
    require(e['id']==CLIP and e['muted'] and e['sha256']==doc['source'] and
            e['name']=='game-avc-299.mp4' and not e['publicUseConfirmed'],'Wrong source')
    for name,r in doc['survey'].items():
        p=ROOT/name
        require(sha(p)==r['sha'] and sha(p.with_suffix('.jpg'))==r['sheet'],'Survey')
    for p in (P/'plans').glob('[0-9][0-9][0-9].json'):
        require(all(g['clip']!=CLIP for g in read(p).get('gameShots',{}).values()),'Inspect prior use')
    return e,requests(doc['windows'],float(e['probe']['format']['duration']))


def eligible():
    return (113 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(113)
            and not any(p.exists() for p in [P/'plans/113.json',P/'delivery/113.json',O/'113']))


def capture(key,dest):
    import av
    e,items=inputs()
    src=SOURCE/e['name']
    require(eligible() and sha(src)==e['sha256'] and not dest.exists(),'Inspect prior result or changed source')
    with av.open(str(src)) as media:
        video=field.stream(media)
        require(video.time_base==Fraction(1,15360) and video.average_rate==60,'Clock')
        timing=field.clock([p.pts for p in media.demux(video) if p.size],video.time_base,video.start_time)
    cuts={k:field.window(v,timing,[]) for k,v in items.items()}
    require(all(all(b-a==256 for a,b in zip(c['pts'],c['pts'][1:])) for c in cuts.values()),'Stop for VFR')
    proof=dict(n=113,clip=CLIP,driver=key,source=e['sha256'],survey=PIN,method=METHOD,clock=timing,
               sourceAudio=False,sourceRehashed=True,decoded=True,**field.FLAGS)
    dest.mkdir()
    with av.open(str(src)) as media:
        video=field.stream(media)
        video.thread_count=2
        shots={k:field.inspect(media,video,k,cut,dest) for k,cut in cuts.items()}
    require(eligible() and inputs()==(e,items) and sha(src)==e['sha256'] and sha(Path(__file__))==key,'Changed')
    store(dest/'frames.json',dict(proof,shots=shots,shotsSha=field.digest(shots)))
    field.verify(dest,proof,cuts)
    print('Check four windows',dest,sha(dest/'frames.json'),flush=True)


def once(key):
    inputs()
    dest=ROOT/('tide-'+key[:16])
    require(eligible() and not dest.exists() and sha(Path(__file__))==key,'Check preflight')
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while slot.base.permitted(g):
            if ((W/'voice114-wait.json').exists() or not slot.clear(g)
                    or any(j[0]==114 and j[1] in ('speech_review.py','catalog_monitor.py') for j in queue.ready(114))):
                time.sleep(12)
                continue
            job=g.SingleWorker(path=ACTIVE)
            job.acquire()
            try:
                if (any(p!=ACTIVE for p in W.glob('*worker.json')) or g.LEASE.exists()
                        or read(queue.session)['child'] or not slot.base.permitted(g) or g.busy_reason()):
                    time.sleep(2)
                    continue
                disk()
                with reserve('silent-water-113'):
                    capture(key,dest)
                return
            finally:
                job.close()
    finally:
        wait.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        print(key,list(inputs()[1]))
    elif sys.argv[1:]==['--once',key]:
        once(key)
    else:
        raise SystemExit('Review inputs or use --once with the driver hash')
