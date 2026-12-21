"""Measure both independent game windows on their original 29.63 Hz presentation clock."""
from fractions import Fraction
from pathlib import Path
import sys
import time

import assembly106 as slot
import run_remaining as queue
import sand115
import sand_time115 as native
import scene_windows as field
from series import D,P,Q,W,O,read,sha,store,guard,disk,reserve

REVIEW=P/'trials/115-game-candidates-v2.json'
PIN='09e52701365064abe09f20144c3fd16b393a0d590231b335c8cad4ec76929a0b'
METHOD='504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
CLIP=sand115.CLIP
ROOT=Q/'115'
SOURCE=D/'game'/CLIP
WAIT=W/'water115-wait.json'
ACTIVE=W/'water115-worker.json'
require=field.require


def inputs():
    require(__debug__ and sha(REVIEW)==PIN and sha(P/'scene_windows.py')==METHOD,'Review changes')
    doc=read(REVIEW)
    src=read(native.PROOF)
    check=doc['candidate']
    require(sha(native.PROOF)==check['evidence'] and check['clockCode']==sha(P/'sand_time115.py')
            and doc['priorProbe']==sha(sand115.RESULT) and check['source']==sha(sand115.LEAD)
            and sand115.inputs()['id']==src['id']==CLIP and src['muted'] and not src['publicUseConfirmed']
            and src['license']==sand115.CC and sha(native.SHEET)==doc['sheet']
            and src['clock']==sha(native.SURVEY)==doc['survey'],'Clip source changed')
    require(doc['pilotReview']==sha(P/'trials/115-guide-review-v2.json')
            and sha(P/'drafts/115-pilot.json')==doc['draft'],'Draft changed')
    cuts={}
    for k,(a,b,x) in doc['planned'].items():
        require(.3<a<b<native.COUNT/native.RATE-1 and x%2==0 and 0<=x<=840,'Cut')
        cuts[k]=dict(shot=k,start=a,end=b,viewport=[x,0,1080,1080],confirmed=False)
    require(cuts['bowl']['end']+1<cuts['spread']['start'],'Overlap')
    return src,cuts


def eligible():
    return (115 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(115)
            and not any(p.exists() for p in [P/'plans/115.json',P/'delivery/115.json',O/'115']))


def capture(key,dest):
    import av
    e,items=inputs()
    src=SOURCE/e['name']
    require(eligible() and sha(src)==e['sha256'] and not dest.exists(),'Inspect prior result or changed source')
    with av.open(str(src)) as media:
        video=field.stream(media)
        require(video.time_base==native.SCALE and video.average_rate==native.RATE,'Clock')
        timing=field.clock([p.pts for p in media.demux(video) if p.size],video.time_base,video.start_time)
    require(timing['packetPts']==list(range(0,native.COUNT*400,400)),'Source timeline')
    cuts={k:field.window(v,timing,[]) for k,v in items.items()}
    require(all(all(b-a==400 for a,b in zip(c['pts'],c['pts'][1:])) for c in cuts.values()),'Stop for VFR')
    proof=dict(n=115,clip=CLIP,driver=key,source=e['sha256'],survey=PIN,method=METHOD,clock=timing,
               sourceAudio=False,sourceRehashed=True,decoded=True,**field.FLAGS)
    dest.mkdir()
    with av.open(str(src)) as media:
        video=field.stream(media)
        video.thread_count=2
        shots={k:field.inspect(media,video,k,cut,dest) for k,cut in cuts.items()}
    require(eligible() and inputs()==(e,items) and sha(src)==e['sha256'] and sha(Path(__file__))==key,'Changed')
    store(dest/'frames.json',dict(proof,shots=shots,shotsSha=field.digest(shots)))
    field.verify(dest,proof,cuts)
    print('Check two windows',dest,sha(dest/'frames.json'),flush=True)


def once(key):
    inputs()
    dest=ROOT/('water-'+key[:16])
    require(eligible() and not dest.exists() and sha(Path(__file__))==key,'Check preflight')
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while slot.base.permitted(g):
            if not slot.clear(g):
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
                with reserve('silent-water-115'):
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
