"""Two short observational cuts. Open rings only on the measured line tip, in the detail view."""
from io import BytesIO
from pathlib import Path
import sys
import time

from PIL import Image,ImageDraw

import clock114 as clock
import float114 as tip
import readback114 as native
from float114 import focus,require
from series import O,P,W,disk,guard,read,reserve,sha


WAIT=W/'rush114-wait.json'
ROOT=clock.ROOT
RECORD=clock.source.DETAIL
RINGS={'G1':(24,72),'G2':(48,90)}
DETAIL=(984,394)
Y=984-DETAIL[1]


def layout(job,log,tips):
    rows=[]
    seen=set()
    for cue in job['cues']:
        if 'sourcePts' not in cue:
            continue
        name=cue['shot']
        start,stop,_=clock.CUTS[name]
        require(cue['window']==name and cue['id'] in focus.CUES[name] and cue['scale']=='1/90000'
                and not cue['sourceAudio'] and len(cue['sourcePts'])==cue['count'],'Game slot')
        for j,pts in enumerate(cue['sourcePts']):
            offset=cue['sourceOffset']+j
            i=start+offset//2
            require(start<=i<stop and pts==log['shots'][name]['pts'][i],'Source clock')
            rule=tips['shots'][name][i]
            lo,hi=RINGS[name]
            show=lo<=i<hi
            require(rule['index']==i and rule['pts']==pts,'Absent observation')
            if show:
                require(rule['hold'] is None and rule['point'] and
                        focus.clearance(tip.VIEWS[name],rule['point']) is None,'Occluded or ambiguous float')
            frame=cue['start']+j
            require(frame not in seen,'Repeated output frame')
            seen.add(frame)
            rows.append(dict(shot=name,frame=frame,id=cue['id'],sourceIndex=i,sourcePts=pts,phase=offset%2,
                             point=rule['point'] if show else None,file=f'{name}-{i:03}.png'))
    require([(r['shot'],r['sourceIndex'],r['phase'])for r in rows]==[
        (s,i,p)for s,(a,b,_) in clock.CUTS.items()for i in range(a,b)for p in (0,1)]
        and len(rows)==job['gameFrames']==320 and len({r['sourcePts']for r in rows})==160
        and sum(r['point'] is not None for r in rows)==180,'Game coverage')
    return rows


def prepare():
    require(__debug__ and 114 in tip.slot.base.queue.scope_check(read(O/'status.json'))
            and not tip.slot.base.queue.sibling_exists(114) and not (O/'114').exists()
            and not (P/'delivery/114.json').exists(),'Check current scope')
    job,_,_=clock.build(*clock.recordings())
    timing=clock.path(job)
    require(job==read(timing) and sha(timing)==read(native.film.INPUT)['parameters']['timing']
            and sha(native.film.INPUT)==native.SOURCE,'Timing mismatch')
    s=clock.source.pinned(clock.source.REVIEW,clock.source.REVIEW_SHA)
    log=clock.source.pinned(focus.REPORT,focus.REPORT_SHA)
    tips=clock.source.pinned(RECORD,s['detail'])
    require(not s['sourceAudio'] and not tips['sourceAudio'] and
            s['source']==focus.SOURCE_SHA==tips['source']==log['source'] and
            s['evidence']==sha(focus.SOURCE.parent/'evidence.json') and
            tips['driver']==sha(P/'float114.py') and all(sha(p)==v for p,v in tip.PINS.items()) and
            sha(P/'scene_windows.py')==focus.METHOD and tips['views']=={k:list(v)for k,v in tip.VIEWS.items()}
            and {k:tuple(x['ring'])for k,x in s['slots'].items()}==RINGS,'Reviewed source changed')
    impl=sha(Path(__file__))
    name='rush114-'+impl[:12]+'-'+sha(timing)[:12]
    root=W/name
    meta=dict(n=114,base=root.as_posix(),source=focus.SOURCE_SHA,credit=s['credit'],evidence=s['evidence'],
              voice=clock.VOICE,plan=clock.PLAN,timing=sha(timing),voiceGate=clock.GATE,impl=impl,
              driver=tips['driver'],observation=clock.source.REVIEW_SHA,tips=s['detail'],report=focus.REPORT_SHA,
              sourceTimeBase=[1,90000],originalFrameRate=[30000,1001],outputRate=60,sourceAudio=False,
              marks=90,unique=160,outputSlots=320,localReviewOnly=True,publicApproved=False)
    return root,ROOT/(name+'.json'),meta,layout(job,log,tips),log,tips


def panel(wide,patch,name,point):
    require(wide.size==(1920,1080) and patch.size==(300,120),'Native dimensions')
    tile=Image.new('RGB',(984,984),'#091929')
    tile.paste(wide.resize((984,554),Image.Resampling.LANCZOS),(0,0))
    tile.paste(patch.resize(DETAIL,Image.Resampling.NEAREST),(0,Y))
    if point is not None:
        l,t,r,b=tip.VIEWS[name]
        require(focus.clearance((l,t,r,b),point) is None,'Ring placement')
        x=round((point[0]+.5-l)*984/(r-l)-.5)
        y=Y+round((point[1]+.5-t)*394/(b-t)-.5)
        pen=ImageDraw.Draw(tile)
        for radius,width,col in [(55,15,'#152033'),(52,10,'#ffe26c')]:
            pen.arc((x-radius,y-radius,x+radius,y+radius),115,380,fill=col,width=width)
    return tile


def decode(log,tips,rows):
    import av
    with av.open(str(focus.SOURCE)) as media:
        stream=focus.field.stream(media)
        require(stream.time_base==focus.BASE and stream.start_time==log['clock']['streamStartPts'],'Packet clock')
        stream.thread_count=1
        for name,(a,b,_) in clock.CUTS.items():
            cut=log['shots'][name]
            media.seek(max(0,cut['before'][0]-90000),stream=stream,backward=True)
            for i,pts,image in focus.rgb_images(media.decode(stream),cut):
                if not a<=i<b:
                    continue
                detail,point,why=tip.measure(image,name)
                require(tips['shots'][name][i]==dict(index=i,pts=pts,point=point,hold=why,
                        crop=focus.digest_rgb(detail)),'Float or detail mismatch')
                row=next(rows)
                require((name,pts,i)==(row['shot'],row['sourcePts'],row['sourceIndex']),'Wrong panel')
                yield row,panel(image,detail,name,row['point'])


def verify(root,path,meta,rows):
    receipt=read(path)
    require(all(receipt[k]==v for k,v in meta.items()),'Changed receipt')
    hashes={p.name:sha(p)for p in root.glob('*.png')}
    require(len(hashes)==160 and len(receipt['sheets'])==8 and
            all(sha(ROOT/k)==v for k,v in receipt['sheets'].items()) and
            receipt['frames']==[dict(r,sha256=hashes[r['file']])for r in rows],'Changed frame')
    return receipt


def extract(payload):
    root,path,meta,rows,log,tips=payload
    require(not path.exists() and not root.exists() and sha(focus.SOURCE)==meta['source'],'Check media')
    root.mkdir()
    sheets,hashes={},{}
    for j,(row,image) in enumerate(decode(log,tips,iter(rows[::2]))):
        if j%20==0:
            sheet=Image.new('RGB',(5*336,4*336))
        sheet.paste(image.resize((336,336),Image.Resampling.LANCZOS),((j%5)*336,(j%20)//5*336))
        buf=BytesIO()
        image.save(buf,format='PNG',compress_level=1)
        hashes[row['file']]=focus.write_new(root/row['file'],buf.getvalue())
        if j%20==19:
            dest=path.with_name(path.stem+f'-{j//20:02}.jpg')
            buf=BytesIO()
            sheet.save(buf,format='JPEG',quality=96,subsampling=0)
            sheets[dest.name]=focus.write_new(dest,buf.getvalue())
    require(len(hashes)==160 and sha(focus.SOURCE)==meta['source'] and prepare()==payload,'Postflight changed')
    data=dict(meta,sheets=sheets,frames=[dict(r,sha256=hashes[r['file']])for r in rows])
    focus.write_new(path,focus.json_bytes(data))
    verify(root,path,meta,rows)
    print(path.name,sha(path),len(sheets))


def once(key):
    g=guard()
    waiter=g.SingleWorker(path=WAIT)
    waiter.acquire()
    try:
        while tip.slot.base.permitted(g):
            if native.WAIT.exists() or not native.idle(g) or not tip.slot.clear(g):
                time.sleep(10)
                continue
            payload=prepare()
            require(payload[0].name==key and not payload[0].exists(),'Check previous selection')
            if tip.slot.clear(g) and native.idle(g):
                disk()
                with reserve('tank114-game'):
                    extract(payload)
                return
    finally:
        waiter.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        root,path,meta,rows,_,_=prepare()
        print(root.name,len(rows))
        if path.exists():
            verify(root,path,meta,rows)
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Inspect or --once with checked key')
