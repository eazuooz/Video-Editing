"""Decode the selected Vintage Story frames once. Keep unique pictures separate from CFR slots."""
from fractions import Fraction
from io import BytesIO
from pathlib import Path
import sys
import time

from PIL import Image, ImageDraw

import film112 as film
import inspect112 as field
import verify112 as native
from film112 import ROOT, f, jobs, require, pilot
from series import P,W,guard,read,reserve,sha,disk

WAIT=W/'rush112-wait.json'
WINDOWS={'G1':(55,159),'G2a':(47,172),'G3':(0,77)}
FIRST_HOLE=19511492


def layout(job,log):
    rows=[]
    for c in job['cues']:
        if c['shot'] not in f.GAMES:
            continue
        k=c['window']
        shot=log['shots'][k]
        a,b=WINDOWS[k]
        require(len(c['sourcePts'])==c['count'] and not c['sourceAudio'] and c['scale']=='1/30000','Clock')
        for j,pts in enumerate(c['sourcePts']):
            offset=c['sourceOffset']+j
            index=a+offset//2
            require(index<b and shot['pts'][index]==pts,'Wrong source frame')
            rows.append(dict(shot=c['shot'],window=k,id=c['id'],frame=c['start']+j,sourceIndex=index,
                             sourcePts=pts,file=f'{k}-{index:03}.png',phase=offset%2))
    expected=[(k,i,r)for k,(a,b) in WINDOWS.items()for i in range(a,b)for r in (0,1)]
    require([(r['window'],r['sourceIndex'],r['phase'])for r in rows]==expected and len(rows)==612
            and len({r['sourcePts'] for r in rows})==len(set(r['file'] for r in rows))==306
            and len({r['frame']for r in rows})==612,'Missing, shuffled or replayed game frame')
    require([r['frame'] for r in rows if r['sourcePts']==FIRST_HOLE]==[3077,3078],'Hole moved')
    return rows


def prepare():
    job=film.review()
    log=f.checked(f.REPORT,f.REPORT_SHA)
    source=field.VIDEO
    require(sha(source)==f.SOURCE==log['source'] and log['evidence']==sha(source.parent/'evidence.json')
            and not log['sourceAudio'] and log['localReviewOnly'],'Game or credit changed')
    name='rush112-'+sha(Path(__file__))[:12]+'-'+sha(film.clock112.path(job))[:12]
    root=W/name
    meta=dict(voice=f.VOICE,plan=f.PLAN,voiceGate=film.GATE_SHA,base=root.as_posix(),timing=sha(film.clock112.path(job)),
              fullFrameLog=f.REPORT_SHA,source=log['source'],credit=log['credit'],evidence=log['evidence'],
              impl=sha(Path(__file__)),decoder=sha(Path(field.field.__file__)),sourceAudio=False,
              sourceTimeBase=[1,30000],originalFrameRate=[30000,1001],outputRate=60,unique=306,outputSlots=612,
              roundedPairsPerClip=True,publicApproved=False,localReviewOnly=True)
    return root,ROOT/(name+'.json'),meta,layout(job,log),log


def decode(log):
    import av
    with av.open(str(field.VIDEO)) as media:
        video=field.field.stream(media)
        video.thread_count=2
        require(video.time_base==Fraction(1,30000),'Changed video clock')
        for k,(a,b) in WINDOWS.items():
            shot=log['shots'][k]
            x,y,w,h=shot['viewport']
            media.seek(max(0,shot['before'][0]-30000),stream=video,backward=True)
            for i,frame in field.field.checked_frames(media.decode(video),shot,video.time_base):
                if not a<=i<b:
                    continue
                image=frame.to_image()
                crop=image.crop((x,y,x+w,y+h))
                require(image.mode=='RGB' and w==h and f.digest(image.tobytes())==shot['fullFrameHashes'][i]
                        and f.digest(crop.tobytes())==shot['pixels'][i],'Picture differs from reviewed original')
                yield k,i,frame.pts,crop.resize((984,984),Image.Resampling.LANCZOS)


def selected(k,i):
    a,b=WINDOWS[k]
    return (i in (a,b-1) or (k=='G1' and 90<=i<=125 and not i%3)
            or (k=='G2a' and (i in (127,128,129) or not i%7))
            or (k=='G3' and not i%12))


def verify(root,receipt,meta,rows):
    doc=read(receipt)
    require(all(doc[k]==v for k,v in meta.items()) and len(list(root.glob('*.png')))==306
            and len(doc['frames'])==612 and root.parent==W and root==root.resolve(),'Check extracts')
    hashes={}
    for row,actual in zip(rows,doc['frames'],strict=True):
        name=row['file']
        if name not in hashes:
            path=root/name
            require(path==path.resolve(),'Unexpected path')
            hashes[name]=sha(path)
        require(actual==dict(row,sha256=hashes[name]),'Frame identity changed')
    require(sha(receipt.with_suffix('.jpg'))==doc['sheet'] and
            doc['samples']==[r['file'] for r in rows[::2] if selected(r['window'],r['sourceIndex'])],'Check sheet')
    return doc


def extract(payload):
    root,receipt,meta,rows,log=payload
    require(not any(p.exists() for p in (root,receipt,receipt.with_suffix('.jpg'))) and root==root.resolve(),
            'Inspect previous extraction')
    root.mkdir()
    samples=[r['file'] for r in rows[::2] if selected(r['window'],r['sourceIndex'])]
    sheet=Image.new('RGB',(6*280,300*((len(samples)+5)//6)),'#152135')
    hashes={}
    for row,(k,i,t,image) in zip(rows[::2],decode(log),strict=True):
        require((k,i,t)==(row['window'],row['sourceIndex'],row['sourcePts']),'Mismatched insert')
        name=row['file']
        data=BytesIO()
        image.save(data,format='PNG',compress_level=1)
        pilot.write_once(root/name,data.getvalue())
        hashes[name]=f.digest(data.getvalue())
        if name in samples:
            n=samples.index(name)
            x,y=n%6*280,n//6*300
            sheet.paste(image.resize((280,280),Image.Resampling.LANCZOS),(x,y))
            ImageDraw.Draw(sheet).text((x+2,y+282),f'{k}  {i}    frame {row["frame"]}')
    buf=BytesIO()
    sheet.save(buf,format='JPEG',quality=96,subsampling=0)
    pilot.write_once(receipt.with_suffix('.jpg'),buf.getvalue())
    require(prepare()==payload,'Game, voice or camera changed')
    pilot.record(receipt,dict(meta,sheet=f.digest(buf.getvalue()),samples=samples,
                              frames=[dict(r,sha256=hashes[r['file']])for r in rows]))
    verify(root,receipt,meta,rows)
    print(receipt,sha(receipt),len(samples),flush=True)


def once(key):
    payload=prepare()
    require(payload[0].name==key and not payload[0].exists(),'Check key and previous attempts')
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while jobs.base.permitted(g):
            if native.WAIT.exists() or film.WAIT.exists() or not jobs.clear(g):
                time.sleep(11)
                continue
            worker=g.SingleWorker(path=jobs.ACTIVE)
            worker.acquire()
            try:
                if jobs.clear(g,True):
                    disk()
                    require(prepare()==payload and film.prepare()[1]==native.SHOT,'Changed selection')
                    if jobs.clear(g,True):
                        with reserve('mine112-game'):
                            extract(payload)
                            return
            finally:
                worker.close()
            time.sleep(7)
        raise RuntimeError('Check pause')
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        root,receipt,meta,rows,_=prepare()
        print(root.name,len(rows))
        if receipt.is_file():
            verify(root,receipt,meta,rows)
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Use --once with the reviewed insert key')
