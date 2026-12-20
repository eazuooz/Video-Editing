"""Isolate three crowd passages with exact original timing and disjoint source context."""
import argparse
from pathlib import Path
from fractions import Fraction
from series import D, P, Q, read, reserve, sha, store
from scene_windows import active, bounds, disjoint, clock, digest, FLAGS, GUARD, inspect, require, stream, verify, window

DRAFT = P/'drafts/128-pilot.json'
NOTES = P/'trials/128-lead.json'
DRAFT_PIN = 'ed3aabc10d130cca170474d49a19b3c358376c2d68f0cf4196867432742b4504'
NOTE_PIN = 'ad12e9ff4cf602f601d6edcf1fa443d5876400acca9c7f99ee1a5bafd4b7c357'
ANALYZER = '504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
VIDEO = D/'game/Co0KPUs1ASo/game.mp4'


def plan_crops(items,prior,draft):
    require([row['shot'] for row in items]==['G1','G2','G3'],'Three crowd windows expected')
    cuts={}
    for item in items:
        shot=item['shot']
        lo,hi=bounds(item)
        disjoint(lo,hi,[*prior,*cuts.values()])
        x,y,w,h=item['viewport']
        require(all(type(val)==int for val in (x,y,w,h)) and w==h==1000 and y==0 and 0<=x<=420,
                'Avoid camera inset or UI')
        ids=[r['id'] for r in draft['lines'] if r['shot']==shot]
        require(ids and not draft['gameCandidates'][shot]['confirmed'],'Unexpected candidate')
        # Align the proposed left edge to the preceding even column for 4:2:0.
        cuts[shot]=dict(item,cues=ids,confirmed=False,proposedX=x,viewport=[x-x%2,y,w,h])
    return cuts


def prepare(n):
    require(__debug__ and n==128 and sha(DRAFT)==DRAFT_PIN and sha(NOTES)==NOTE_PIN,
            'Expected the reviewed aisle draft')
    active(n)
    study,doc=read(NOTES),read(DRAFT)
    require(sha(P/'scene_windows.py')==ANALYZER and sha(P/'trials/128-source-listen-v1.json')==study['sourceReview'],'Updated inputs')
    for sheet in study['sampledEvidence']:
        file=Q/sheet['path']
        require(sha(file)==sheet['sha256'] and sha(file.with_suffix('.jpg'))==sheet['sheet'],'Changed overview')
    evidence=VIDEO.with_name('evidence.json')
    clip=read(evidence)
    require(sha(evidence)==study['hashes']['media']
            and clip['sha256']==study['hashes']['file'] and study['id']==doc['clip']==clip['id']
            and doc['study']==NOTE_PIN and not study['publicUseConfirmed'], 'Unexpected original')
    prior=[]
    for f in sorted((P/'plans').glob('???.json')):
        for name,item in read(f).get('gameShots',{}).items():
            if item['clip']==clip['id']:
                prior.append(dict(n=int(f.stem),shot=name,start=item['start'],end=item['end']))
    require(prior==study['avoid'] and len(prior)==4,'Review previous cuts')
    cuts=plan_crops(study['windows'],prior,doc)
    record=dict(n=n,clip=clip['id'],source=clip['sha256'],evidence=sha(evidence),draft=DRAFT_PIN,
                manifest=NOTE_PIN,method=sha(Path(__file__)),analyzer=ANALYZER,
                credit={k:clip[k] for k in ('url','author','title','license')},
                excluded=prior,guardFrames=GUARD,sourceAudio=False,dimensions=[1920,1080],**FLAGS)
    return record,cuts


def output(record):
    return Q/'128'/('field-'+digest(record)[:16])/'frames.json'


def run(n,extract=False):
    record,requests=prepare(n)
    path=output(record)
    print(n,path,len(requests),flush=True)
    if not extract:return
    with reserve('inspect-128'):
        import av
        require(prepare(n)==(record,requests) and sha(VIDEO)==record['source'], 'Study changed')
        with av.open(str(VIDEO)) as media:
            track=stream(media)
            times=clock([p.pts for p in media.demux(track) if p.size],track.time_base,track.start_time)
        cuts={k:window(v,times,record['excluded']) for k,v in requests.items()}
        require([len(v['pts']) for v in cuts.values()]==[216,204,240], 'Check exact 60 Hz windows')
        proof=dict(record,clock=times,sourceRehashed=True,decoded=True,
                   units='Start inclusive, end exclusive, PTS in the source time base',
                   rgbHash='SHA256 of uncompressed RGB24 before JPEG',
                   duplicateIndex='Second of an identical pair relative to start')
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=False)
            with av.open(str(VIDEO)) as media:
                track=stream(media)
                require(track.time_base==Fraction(*times['timeBase']), 'Clock changed')
                track.thread_count=2
                shots={k:inspect(media,track,k,v,path.parent) for k,v in cuts.items()}
            require(prepare(n)==(record,requests) and sha(VIDEO)==record['source'], 'Inputs changed')
            store(path,dict(proof,shots=shots,shotsSha=digest(shots)))
        verify(path.parent,proof,cuts)
        print(n,sha(path),sum(len(c['pts']) for c in cuts.values()),flush=True)


def follow(n):
    import time
    import harbour_queue as fleet
    from series import W,guard
    g=guard()
    prepared,requests=prepare(n)
    path=output(prepared)
    job=dict(n=n,kind='frames',entry='inspect_aisle',
             proof=path.relative_to(Q/str(n)).as_posix(),count=len(requests))
    ticket=g.SingleWorker(path=W/'aisle128-wait.json')
    ticket.acquire()
    try:
        while fleet.prior.allowed(g):
            if fleet.prior.started(job):
                return
            if (fleet.wait.exists() or fleet.fleet_queue.WAIT.exists() or fleet.prior.WAIT.exists()
                    or not fleet.prior.idle(g)):
                time.sleep(15)
                continue
            worker=g.SingleWorker(path=W/'aisle128-worker.json')
            worker.acquire()
            try:
                if (any(f!=worker.path for f in W.glob('*worker.json')) or g.LEASE.exists()
                        or g.busy_reason()):
                    continue
                fleet.prior.labs.prior.earlier.inputs(n)
                if not fleet.prior.allowed(g) or fleet.prior.started(job):
                    return
                require(prepare(n)==(prepared,requests),'Inputs changed while waiting')
                store(fleet.prior.launch_file(job),dict(job=job,driver=sha(Path(__file__)),at=time.time()))
                run(n,True)
                print('Verified source grids',fleet.prior.validate(job))
                return
            finally:
                worker.close()
    finally:
        ticket.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('number',type=int,choices=[128])
    modes=cli.add_mutually_exclusive_group()
    modes.add_argument('--extract',action='store_true')
    modes.add_argument('--once',action='store_true')
    args=cli.parse_args()
    if args.once:follow(args.number)
    else:run(args.number,args.extract)
