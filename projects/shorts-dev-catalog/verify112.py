"""Audit both native mine cameras against the authored scene and the saved chunk."""
from io import BytesIO
import json
import struct
import sys
import time
from PIL import Image,ImageStat

import film112 as film
from film112 import ROOT,close,f,jobs,pilot,require
from series import P,W,disk,guard,read,reserve,sha

KEY='1d4393c83a8d5d1c'
SHOT=W/('mine-take112-'+KEY)
REPORT=ROOT/(SHOT.name+'-check.json')
WAIT=W/'verify112-wait.json'
ACTIVE=W/'verify112-worker.json'
POINTS=(*close.guide.original.KEYS,(55,0),(55,30),(55,60))


def sources():
    spec,path,settings,raw,code,origins=film.prepare()
    require(path==SHOT and read(ROOT/(path.name+'-start.json'))==spec and sha(film.TARGET)==spec['source']
            and path.with_suffix('.jsonl').read_bytes()==raw and path.with_suffix('.txt').read_bytes()==settings
            and all(sha(path.with_suffix('.inputs')/k)==v for k,v in spec['inputs'].items()),'Check native job')
    require((path/'done.txt').read_text('utf8').strip()==f"{spec['engine']['version']} {spec['count']}"
            and len(list(path.glob('*.png')))==spec['count'],'Incomplete take')
    require(list(struct.iter_unpack('<HB',(path/'B.edits.bin').read_bytes()))==close.score.reference()[2],
            'Restored chunk edits differ')
    old=close.guide.SOURCE
    check=read(close.guide.CHECK)
    require(sha(old/'prop.json')==check['prop'] and read(path/'prop.json')==read(old/'prop.json'),
            'Changed pickaxe')
    traces={}
    for tag,folder,count in [('new',path,spec['count']),('pilot',old,len(check['frames']))]:
        lines=(folder/'trace.jsonl').read_text('utf-8-sig').splitlines()
        require(len(lines)==2*count,'Trace length')
        traces[tag]=[json.loads(t) for t in lines]
    return spec,origins,traces,check['frames']


def read_pair(origin,traces):
    tag,i=origin
    require(tag in ('new','pilot') and 0<=i<len(traces[tag])//2,'Unknown camera')
    path=(SHOT if tag=='new' else close.guide.SOURCE)/f'{i:05}.png'
    return path,traces[tag][2*i:2*i+2]


def continuity(hashes):
    require(hashes[4,30][0]==hashes[7,30][0] and hashes[4,30][1]!=hashes[7,30][1],
            'Need equal work views and different maps for the A/B cut')
    ending=[hashes[55,t] for t in range(61)]
    require(len({a for a,b in ending})==61 and {b for a,b in ending}=={hashes[52,60][1]},
            'The last zoom must move over the restored map without changing it')


def verify():
    spec,origins,traces,kept=sources()
    rows=f.capture_inputs()[-1]
    frames=[]
    flagged=[]
    hashes={}
    handles={}
    guides={lang:{} for lang in ('ko','en')}
    prev=None
    for index,(row,origin) in enumerate(zip(rows,origins,strict=True)):
        tag,j=origin
        path,pair=read_pair(origin,traces)
        h=sha(path)
        if tag=='pilot':
            require(h==kept[path.name] and row['mode']==3,'Changed stone comparison')
            probe=close.checks.match(row,j,pair,prev)
        else:
            probe=close.match(row,j,pair,prev)
        prev=row
        key=close.key(row)
        with Image.open(path) as image:
            require(image.size==(1080,1080) and image.format=='PNG','Check camera size')
            rgb=image.convert('RGB')
        panels=[rgb.crop((0,y,1080,y+540)) for y in (0,540)]
        brightness=[round(ImageStat.Stat(x.convert('L')).stddev[0],3) for x in panels]
        if min(brightness)<5:
            flagged.append([index,*key,brightness])
        hashes[key]=[f.digest(x.tobytes())for x in panels]
        if key in ((47,16),(48,16)):
            handles[str(key[0])]=close.take.check_handle(rgb,row,pair[0])
        if key in POINTS:
            for lang,panels in guides.items():
                panels[key]=close.panel(rgb,row,pair,lang)
        frames.append(dict(shot=key,source=origin,sha256=h,contrast=brightness,state=probe,views=hashes[key]))
    require(not flagged and len(hashes)==1547 and set(handles)=={'47','48'},str(flagged[:6]))
    continuity(hashes)
    sheets={}
    for lang,panels in guides.items():
        for i in range(0,len(POINTS),16):
            seq=POINTS[i:i+16]
            sheet=close.guide.original.contact_sheet([panels[k]for k in seq])
            data=BytesIO()
            sheet.save(data,format='PNG')
            path=ROOT/(SHOT.name+f'-{lang}-{i//16}.png')
            pilot.write_once(path,data.getvalue())
            sheets[path.name]=sha(path)
    report=dict(spec=spec,trace=sha(SHOT/'trace.jsonl'),pilotTrace=sha(close.guide.SOURCE/'trace.jsonl'),
                edits=sha(SHOT/'B.edits.bin'),prop=sha(SHOT/'prop.json'),frames=frames,handles=handles,flags=flagged,
                samples=POINTS,sheets=sheets,driver=sha(P/'verify112.py'),visualReview=False,humanApproved=False)
    pilot.record(REPORT,report)
    print(REPORT,sha(REPORT),len(frames),handles,flush=True)


def once():
    require(not REPORT.exists() and film.prepare()[1]==SHOT,'Check capture first')
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while jobs.base.permitted(g):
            if film.WAIT.exists() or film.ACTIVE.exists() or not jobs.clear(g):
                time.sleep(11)
                continue
            worker=g.SingleWorker(path=ACTIVE)
            worker.acquire()
            try:
                if (not any(p!=ACTIVE for p in W.glob('*worker.json')) and not g.LEASE.exists()
                        and not g.busy_reason() and jobs.base.permitted(g)):
                    disk()
                    with reserve('mine112-validate'):
                        require((SHOT/'done.txt').exists() and not REPORT.exists() and read(ACTIVE)==worker.record,
                                'Camera incomplete or already checked')
                        verify()
                        return
            finally:
                worker.close()
            time.sleep(5)
        raise RuntimeError('Check pause')
    finally:
        ticket.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once',KEY]:
        once()
    else:
        print('Captured',len(list(SHOT.glob('*.png'))),'checked',REPORT.exists())
