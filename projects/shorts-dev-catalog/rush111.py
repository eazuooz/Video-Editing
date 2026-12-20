"""Decode three non-overlapping concertina excerpts at source speed and remove the player label."""
from fractions import Fraction
from io import BytesIO
from pathlib import Path
import sys
import time

from PIL import Image, ImageDraw
import scene_windows as field
import flight111 as f
import clock111 as clock
import run_remaining as queue
import assembly100 as jobs
from flight111 import ROOT, require
from series import D,O,P,W,guard,read,reserve,sha,disk

pilot=f.film.pilot
WAIT=W/'rush111-wait.json'
VIDEO=D/'game'/f.GAME/'game-avc-137.mp4'
GATE_SHA='e9592bc7920314683ee2533f2cdb1a9c18cb51d94b1f4799baad9d63ffb14711'
WINDOWS={'G1':('open',39,65),'G2':('open',91,128),'G3':('fold',57,97)}
# Hide the player label that enters the sky at the top of G2. Keep the
# timing, aspect ratio, and whole lower section of the shot unchanged.
VEIL=164


def review():
    gate=f.checked(f.GATE,GATE_SHA)
    plan,voice,_,_,parts,flags=f.recording()
    require(gate['flags']==flags and gate['listened'] and gate['acceptedRaw'] and not gate['holds']
            and not gate['humanApproved'] and not gate['publicUseConfirmed'] and gate['localReviewOnly'],
            'Check listening receipt')
    f.raw.verify_copy(111,gate,voice,parts)
    job=clock.packets()
    require(job==f.checked(ROOT/gate['timingPath'],gate['timing'])
            and clock.path(job)==ROOT/gate['timingPath'] and sha(W/job['score'])==job['scoreSha']
            and all(job[k]==gate[k] for k in ('n','plan','voice','audit','frames','nativeImages',
                                             'engineFrames','gameFrames','uniqueGameFrames','scoreSha')),
            'Changed source or timeline')
    return job


def layout(job,log):
    rows=[]
    for c in job['cues']:
        if c['shot'] not in WINDOWS:
            continue
        key=c['shot']
        k,a,b=WINDOWS[key]
        require(c['window']==k and c['id']==f.GAMES[key][0] and c['count']==len(c['sourcePts'])==2*(b-a)
                and not c['sourceAudio'] and c['scale']=='1/30000' and not c['sourceOffset'],'Game cut changed')
        for j,pts in enumerate(c['sourcePts']):
            index=a+j//2
            require(log['shots'][k]['pts'][index]==pts,'Wrong source frame')
            rows.append(dict(shot=key,window=k,id=c['id'],frame=c['start']+j,sourceIndex=index,
                             sourcePts=pts,file=f'{k}-{index:03}.png',phase=j%2))
    expected=[(k,i,r)for k,a,b in WINDOWS.values()for i in range(a,b)for r in (0,1)]
    require([(r['window'],r['sourceIndex'],r['phase'])for r in rows]==expected and len(rows)==206
            and len({r['sourcePts'] for r in rows})==len(set(r['file'] for r in rows))==103
            and len({r['frame']for r in rows})==206,'Missing, shuffled or replayed game frame')
    return rows


def prepare():
    job=review()
    log=f.checked(f.REPORT,f.REPORT_SHA)
    source=VIDEO
    require(sha(source)==f.SOURCE==log['source'] and log['evidence']==sha(source.parent/'evidence.json')
            and not log['sourceAudio'] and log['localReviewOnly']
            and sha(Path(field.__file__))=='504a5f72bfdb405d8c35fbde2f962dd1bd3e3a6a391d33f966fa1138762c225c',
            'Game, decoder or credit changed')
    name='rush111-'+sha(Path(__file__))[:12]+'-'+sha(clock.path(job))[:12]
    root=W/name
    meta=dict(voice=f.VOICE,plan=f.PLAN,voiceGate=GATE_SHA,base=root.as_posix(),timing=sha(clock.path(job)),
              fullFrameLog=f.REPORT_SHA,source=log['source'],credit=log['credit'],evidence=log['evidence'],
              impl=sha(Path(__file__)),decoder=sha(Path(field.__file__)),sourceAudio=False,
              sourceTimeBase=[1,30000],originalFrameRate=[30000,1001],outputRate=60,unique=103,outputSlots=206,
              nameplate=dict(shot='G2',topPixels=VEIL,width=984),roundedPairsPerClip=True,
              publicApproved=False,localReviewOnly=True)
    return root,ROOT/(name+'.json'),meta,layout(job,log),log


def decode(log):
    import av
    with av.open(str(VIDEO)) as media:
        video=field.stream(media)
        video.thread_count=2
        require(video.time_base==Fraction(1,30000),'Changed video clock')
        for key,(k,a,b) in WINDOWS.items():
            shot=log['shots'][k]
            x,y,w,h=shot['viewport']
            media.seek(max(0,shot['before'][0]-30000),stream=video,backward=True)
            for i,frame in field.checked_frames(media.decode(video),shot,video.time_base):
                if not a<=i<b:
                    continue
                image=frame.to_image()
                crop=image.crop((x,y,x+w,y+h))
                require(image.mode=='RGB' and w==h and f.digest(image.tobytes())==shot['fullFrameHashes'][i]
                        and f.digest(crop.tobytes())==shot['pixels'][i],'Picture differs from reviewed original')
                tile=crop.resize((984,984),Image.Resampling.LANCZOS)
                if key=='G2':
                    tile.paste('#0c1822',(0,0,984,VEIL))
                yield k,i,frame.pts,tile


def selected(k,i):
    return any(shot==k and i in (a,b-1) for shot,a,b in WINDOWS.values()) or not i%4


def verify(root,receipt,meta,rows):
    doc=read(receipt)
    require(all(doc[k]==v for k,v in meta.items()) and len(list(root.glob('*.png')))==103
            and len(doc['frames'])==206 and root.parent==W and root==root.resolve(),'Check extracts')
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
    pilot.once(receipt,dict(meta,sheet=f.digest(buf.getvalue()),samples=samples,
                              frames=[dict(r,sha256=hashes[r['file']])for r in rows]))
    verify(root,receipt,meta,rows)
    print(receipt,sha(receipt),len(samples),flush=True)


def once(key):
    payload=prepare()
    require(payload[0].name==key and not payload[0].exists(),'Check key and previous attempts')
    g=guard()
    identity=f.film.voice106.session(g)
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        limit=time.monotonic()+21600
        while jobs.permitted(g) and time.monotonic()<limit:
            require(111 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(111)
                    and f.film.voice106.session(g)==identity and not (O/'111').exists(),'Scope changed')
            if jobs.studies.idle(g):
                disk()
                require(prepare()==payload,'Changed selection')
                if jobs.studies.idle(g):
                    with reserve('concertina111-game'):
                        extract(payload)
                        return
            time.sleep(11)
        raise RuntimeError('Check session and resources')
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
