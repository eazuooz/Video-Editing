"""Check actual native frames for the new, silent game candidates. No approval or output edits."""
from fractions import Fraction
from pathlib import Path
import sys
import time
import more_footage111 as leads
import scene_windows as field
from series import D,P,Q,W,guard,read,reserve,sha,store

DRIVER=Path(__file__)
LEADS='88d4c87af51956141eee739237d83f4393545e200d9f2b81fa2552edba243609'
WINDOWS='504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c'
WORKER=W/'window111-worker.json'
WAIT=W/'window111-wait.json'
require=field.require


def prepare(n):
    field.active(n)
    require(__debug__ and n in (111,134) and sha(P/'more_footage111.py')==LEADS
            and sha(P/'scene_windows.py')==WINDOWS,'Unexpected video request')
    note=P/f'trials/{n}-silent-survey-v1.json'
    selection=read(note)
    key=selection['clip']
    row,=[r for r in leads.metadata() if r['n']==n and r['clip']==key]
    lead,fmt=leads.candidate(row)
    folder,start,result=leads.paths(row)
    receipt=folder/'evidence.json'
    info=read(receipt)
    source=folder/('game-avc-'+str(fmt['format_id'])+'.mp4')
    root=Q/str(n)
    sample,=root.glob('survey-'+key+'-*.json')
    record=read(result)
    require(selection['n']==n and selection['study']==leads.PIN and selection['result']==sha(result)
            and selection['localReviewOnly'] and not selection['selected'] and not selection['sourceAudio']
            and read(start)['driver']==LEADS and record['start']==sha(start) and record['status']=='sampled'
            and record['survey']==sha(sample) and sha(sample.with_suffix('.jpg'))==read(sample)['sheet']
            and record['evidence']==sha(receipt) and info['name']==source.name and source.resolve()==source
            and info['id']==key and info['study']==leads.PIN and info['muted'] and not info['publicUseConfirmed']
            and all(info[k]==v for k,v in row['credit'].items()) and info['license']==lead['license']
            and info['sha256']==read(sample)['file']==selection['source'],'Check survey and credit')
    requests=selection['windows']
    prior=[]
    for label,item in requests.items():
        x,y,w,h=item['viewport']
        a,b=field.bounds(item)
        field.disjoint(a,b,prior)
        require(label==item['shot'] and label.isalnum() and (b-a)<=9 and item['note']
                and 0<=x<=1920-w and 0<=y<=1080-h and w==h>=800,'Check shot bounds')
        prior.append(item)
    require(1<=len(requests)<=6 and all(sha(D/path)==v for path,v in selection['comparisons'].items()),
            'Check candidate comparisons')
    identity=dict(n=n,clip=key,driver=sha(DRIVER),source=info['sha256'],survey=sha(sample),note=sha(note),
                  evidence=sha(receipt),credit=row['credit'],requests=requests,dimensions=[1920,1080],
                  selected=False,publicUseConfirmed=False,continuousPlayback=False,localReviewOnly=True,
                  sourceAudio=False,humanApproved=False,uploaded=False)
    dest=root/('silent-'+field.digest(identity)[:16])
    return identity,source,dest


def check_media(identity,source,dest):
    import av
    n=identity['n']
    with reserve('silent-windows-'+str(n)):
        assert prepare(n)==(identity,source,dest) and sha(source)==identity['source']
        with av.open(str(source)) as media:
            video=field.stream(media)
            clock=field.clock([p.pts for p in media.demux(video) if p.size],video.time_base,video.start_time)
        cuts={k:field.window(v,clock,[]) for k,v in identity['requests'].items()}
        proof=dict(identity,clock=clock,sourceRehashed=True,decoded=True,
                   units='start <= display PTS * time base < end, in seconds',
                   rgbHash='SHA256 of RGB24 native frames and square crops before compression')
        dest.mkdir(exist_ok=False)
        store(dest/'inspection.json',identity)
        with av.open(str(source)) as media:
            video=field.stream(media)
            assert video.time_base==Fraction(*clock['timeBase'])
            shots={k:field.inspect(media,video,k,cut,dest) for k,cut in cuts.items()}
        assert prepare(n)==(identity,source,dest) and sha(source)==identity['source']
        store(dest/'frames.json',dict(proof,shots=shots,shotsSha=field.digest(shots)))
        field.verify(dest,proof,cuts)
        print(n,dest,sha(dest/'frames.json'),[(k,len(v['pts']))for k,v in cuts.items()],flush=True)


def once(n,key):
    spec=prepare(n)
    assert key==field.digest(spec[0]) and not spec[2].exists()
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while leads.scout.assembly.permitted(g):
            if (W/'voice112-wait.json').exists() or not leads.scout.assembly.studies.idle(g):
                time.sleep(13)
                continue
            worker=g.SingleWorker(path=WORKER)
            worker.acquire()
            try:
                if any(p!=WORKER for p in W.glob('*worker.json')) or g.busy_reason():
                    time.sleep(2)
                    continue
                if prepare(n)!=spec or spec[2].exists():
                    raise ValueError('Changed candidate')
                check_media(*spec)
                return
            finally:
                worker.close()
        raise RuntimeError('Queue paused')
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==2:
        data,_,folder=prepare(int(sys.argv[1]))
        print(folder,field.digest(data))
    elif len(sys.argv)==4 and sys.argv[2]=='--once':
        once(int(sys.argv[1]),sys.argv[3])
    else:
        raise SystemExit('Use episode and optional --once with reviewed request digest')
