"""Build the two silent Minecraft inserts against the measured recording. No source audio or rate change."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import flight110 as flight
import gameview110 as guides
import raw110
import run_remaining as queue
import select110 as select
from flight110 import ROOT, GATE, require
from series import O, P, W, disk, read, reserve, sha, store

TOTAL=sum(flight.TOTALS.values())


def original():
    raw110.launch()
    shots,log=flight._records()
    require(sha(select.SOURCE)==log['source'] and sha(select.SOURCE.parent/'evidence.json')==log['evidence']
            and sha(P/'select110.py')==log['method'] and sha(P/'rush100.py')=='a99bc7c53a6068be1aeed278470c23c4bc5826481a92e32d0865c13c0eebb263'
            and sha(P/'gameview110.py')=='ce86ffdedbce908674f869c637fd49d7c744ad0c7d2d8f7fe4ce8bd993f9e6be',
            'Recheck game, measurements and labels')
    info=guides.study()
    require(info['localReviewOnly'] and not info['originalAudio'] and not info['publicUseConfirmed'],
            'Local insert only')
    return log,info


def layout(job,shots):
    flight.check_clock(job)
    rows=[]
    for c in job['cues']:
        if c['shot'] not in flight.GAMES:
            continue
        name=c['shot']
        for j,pts in enumerate(c['sourcePts']):
            index=c['sourceOffset']+j
            require(shots[name]['pts'][index]==pts,'Position changed')
            frame=c['start']+j
            rows.append(dict(shot=name,id=c['id'],frame=frame,file=f'{frame:06}.jpg',sourceIndex=index,
                             sourcePts=pts,marked=guides.focus(name,index) is not None))
    require(len(rows)==TOTAL==len({r['sourcePts'] for r in rows})==len({r['frame'] for r in rows}),
            'Lost a frame or duplicated one')
    return rows


def prepare():
    log,info=original()
    review=raw110.verify()
    job=flight.reviewed()
    rows=layout(job,log['shots'])
    name='rush110-'+sha(Path(__file__))[:12]+'-'+review['timing'][:12]
    root=W/name
    meta=dict(plan=job['plan'],timing=review['timing'],voice=job['voice'],voiceGate=review['gate'],
              impl=sha(Path(__file__)),base=root.as_posix(),publicApproved=False,realtimePlayback=False,
              decision=dict(source=log['clip'],sourceSha=log['source'],evidence=log['evidence'],
                            originalAudio=False,scale='1/15360',speed=1,outputRate='60/1',
                            fullFrameLog=flight.LOG_SHA,markers=info))
    return root,ROOT/(name+'.json'),meta,rows,log


def pictures(log):
    import av
    with av.open(str(select.SOURCE)) as media:
        video=select.video_stream(media)
        video.thread_count=2
        for name in flight.GAMES:
            pts=log['shots'][name]['pts']
            media.seek(max(0,pts[0]-select.GUARD*select.STEP-select.SCALE),stream=video,backward=True)
            for j,frame in select.checked_frames(media.decode(video),pts):
                if 0<=j<len(pts):
                    img=guides.panel(frame.to_image(),name,j,frame.pts)
                    require(img.mode=='RGB' and img.size==(984,984),'Wrong game area')
                    yield name,j,frame.pts,img,guides.focus(name,j) is not None


def verify(root,receipt,meta,rows):
    doc=read(receipt)
    require(root==root.resolve() and root.parent==W and sha(receipt.with_suffix('.jpg'))==doc['sheetSha']
            and len(doc['frames'])==len(rows)==len(list(root.glob('*.jpg')))==TOTAL
            and all(flight._same(doc[k],v) for k,v in meta.items()),'Recheck extract')
    for row,out in zip(rows,doc['frames'],strict=True):
        file=root/row['file']
        require(all(flight._same(out[k],v) for k,v in row.items())
                and file.resolve()==file and sha(file)==out['sha256'],'Game frame changed')
    require(doc['previews']==[r for r in doc['frames'] if r['preview']],'Review edges changed')
    print(receipt,sha(receipt),TOTAL,len(doc['previews']),flush=True)


def render():
    from PIL import ImageChops, ImageStat
    from rush100 import sheet
    require(__debug__ and 110 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(110)
            and not (P/'delivery/110.json').exists() and not (O/'110').exists(),'Recheck scope')
    with reserve('rush110'):
        disk()
        root,receipt,meta,rows,limits=prepare()
        if root.exists() or receipt.exists() or receipt.with_suffix('.jpg').exists():
            raise FileExistsError('Inspect existing 110 panels')
        assert root.resolve()==root and root.parent==W
        root.mkdir()
        trace=[]
        previous=None
        for row,(name,j,t,image,on) in zip(rows,pictures(limits),strict=True):
            assert (name,j,t,on)==(row['shot'],row['sourceIndex'],row['sourcePts'],row['marked'])
            out=BytesIO()
            image.save(out,format='JPEG',quality=97,subsampling=0)
            raw=out.getvalue()
            with (root/row['file']).open('xb') as stream:
                stream.write(raw)
            gray=image.crop((60,60,924,924)).convert('L').resize((96,96))
            diff=None if not j else round(ImageStat.Stat(ImageChops.difference(previous,gray)).mean[0],3)
            previous=gray
            edge=(not j or j==flight.TOTALS[name]-1 or j in limits['shots'][name]['detailIndices']
                  or trace[-1]['marked']!=on or trace[-1]['id']!=row['id'] or (diff or 0)>25)
            if j and (trace[-1]['marked']!=on or trace[-1]['id']!=row['id']):
                trace[-1]['preview']=True
            trace.append(dict(row,sha256=sha256(raw).hexdigest(),change=diff,preview=edge))
        assert len(trace)==TOTAL
        previews=[row for row in trace if row['preview']]
        digest=sheet(root,receipt.with_suffix('.jpg'),previews)
        assert prepare()==(root,receipt,meta,rows,limits)
        store(receipt,dict(meta,frames=trace,previews=previews,sheetSha=digest))
        verify(root,receipt,meta,rows)


if __name__=='__main__':
    if sys.argv[1:]==['--render']:
        render()
    elif not sys.argv[1:]:
        log,info=original()
        print(log['clip'],info['measurements'])
        if GATE.is_file():
            root,record,meta,rows,_=prepare()
            if record.exists():
                verify(root,record,meta,rows)
    else:
        raise SystemExit('Read only or --render for reviewed 110')
