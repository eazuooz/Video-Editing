"""Continue only the four known CS2 observations. Journal each range before yielding."""
from pathlib import Path
import sys
import corners130 as old
from corners130 import field, inputs, require, reserve, sha, read, store, guard, disk

FIRST='f4fe2d5059fd2ce6be66180f74865180e47fe70e42d044d9db6e9dd5526c9171'
DEST=old.ROOT/('corners-'+FIRST[:16])
PARTIAL={
    'door-detail.jpg':'ec32e0445ad8ab80e74d3935e337d5bd87a1dddf986349c6b2b8dae3ccbc4587',
    'door-edges.jpg':'7fad606e8af37271f6038eddc4686c34c889a87632c5e79e0fe3060bd9545a6a',
    'door-review.jpg':'ebcfc7c1da982a6654c0395ad2a0b615a0e182e46cd447ae6a101954cb0fbf51',
    'door-wide.jpg':'7d56a8377b95f0e410f4c226fbc45fa6c8ca3ab3edc7e15c33f8963c7e91055a',
}

def check(key):
    disk()
    old.eligible()
    require(sha(Path(__file__))==key and sha(old.DRIVER)==FIRST and
            DEST.resolve(strict=True)==old.D.resolve()/DEST.relative_to(old.D) and
            all(sha(DEST/k)==v for k,v in PARTIAL.items()),'Changed corner evidence')
    files={p.name for p in DEST.iterdir()}
    allowed=set(PARTIAL)
    for name in old.WINDOWS:
        receipt=DEST/(name+'.json')
        if not receipt.exists():
            break
        allowed.add(receipt.name)
        allowed.update(name+'-'+tag+'.jpg' for tag,_ in field.SHEETS)
    require(files==allowed and all(p.is_file() and p.resolve().parent==DEST.resolve()
                                   for p in DEST.iterdir()),'Inspect existing results')
    return inputs()

def observe(key,g):
    import av
    evidence,requests=check(key)
    source=old.SOURCE/evidence['name']
    require(source.resolve()==old.D.resolve()/source.relative_to(old.D)
            and sha(source)==evidence['sha256'],'Game file changed')
    with av.open(str(source)) as media:
        video=field.stream(media)
        require(video.time_base==old.BASE and video.average_rate==60,'Source clock')
        clock=field.clock([p.pts for p in media.demux(video) if p.size],old.BASE,video.start_time)
    cuts=old.windows(requests,clock)
    identity=dict(n=130,clip=old.CLIP,source=evidence['sha256'],method=old.METHOD,driver=FIRST,
                  continuation=key,priorSheets=PARTIAL,story=old.PIN,clock=clock,sourceAudio=False,
                  sourceRehashed=True,decoded=True,**field.FLAGS)
    shots={}
    for name,cut in cuts.items():
        saved=DEST/(name+'.json')
        old.idle(g,True)
        if not saved.exists():
            # The first contact sheets survived, but their per-frame log did not.
            # inspect() checks identical bytes for those four images without replacing them.
            with av.open(str(source)) as media:
                video=field.stream(media)
                video.thread_count=2
                row=field.inspect(media,video,name,cut,DEST)
            store(saved,dict(identity=field.digest(identity),shot=row))
        packet=read(saved)
        row=packet['shot']
        require(packet['identity']==field.digest(identity) and all(row[k]==v for k,v in cut.items())
                and all(sha(DEST/row[k])==row[h] for k,h in field.SHEETS),'Changed source window')
        shots[name]=row
        print(name,len(row['pts']),sha(saved),flush=True)
    require(check(key)==(evidence,requests) and sha(source)==evidence['sha256'],'Recheck footage')
    store(DEST/'frames.json',dict(identity,shots=shots,shotsSha=field.digest(shots)))
    field.verify(DEST,identity,cuts)
    print('frames',sha(DEST/'frames.json'),flush=True)

def run(key):
    check(key)
    g=guard()
    old.idle(g)
    work=g.SingleWorker(path=old.ACTIVE)
    work.acquire()
    try:
        with reserve('silent-corners-130'):
            old.idle(g,True)
            observe(key,g)
    finally:
        work.close()

if __name__=='__main__':
    if len(sys.argv)==1:
        pin=sha(Path(__file__))
        print(pin,list(check(pin)[1]))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        run(sys.argv[2])
    else:
        raise SystemExit('Check or --once with reviewed SHA')
