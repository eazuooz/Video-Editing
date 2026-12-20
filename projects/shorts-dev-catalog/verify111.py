"""Check both views against each original motion sample and the V2 projection rules."""
from pathlib import Path
import json
import sys
import time

from PIL import Image, ImageStat

import film111 as film
from series import W, guard, read, reserve, sha

pilot=film.pilot
KEY='1a2c474dd51e7719'
ROOT=film.ROOT
REPORT=ROOT/('concertina111-film-'+KEY+'-checked.json')
WAIT=W/'verify111-wait.json'


def sources(job):
    key,folder,take,_,_=job
    assert key==KEY and read(ROOT/(folder.name+'-attempt.json'))==take
    assert sha(folder.with_suffix('.jsonl'))==take['score']
    assert sha(folder.with_suffix('.txt'))==take['settings']
    assert (folder/'done.txt').read_text('utf8').strip()==f"{take['engine']['version']} {take['count']}"
    earlier=read(film.lock111.PROOF)
    assert sha(folder/'geometry.txt')==earlier['geometry']
    assert pilot.calibration((folder/'geometry.txt').read_text('utf-8-sig'))==earlier['meshes']
    assert len(list(folder.glob('*.png')))==take['count']
    panes={}
    for kind,root,count in [('pilot',Path(earlier['capture']),140),('take',folder,take['count'])]:
        with (root/'trace.jsonl').open(encoding='utf-8-sig') as f:
            trace=[json.loads(line) for line in f]
        assert len(trace)==2*count
        panes[kind]=(root,trace)
    return panes


def select(rows):
    result=set()
    bycue={}
    for i,row in enumerate(rows):
        bycue.setdefault(row['id'],[]).append(i)
    for values in bycue.values():
        result.update((values[0],values[len(values)//2],values[-1]))
    result.update(i for i,r in enumerate(rows) if r['group']=='slide' and .001<r['wristGap']<.9)
    return result


def inspect(job):
    key,folder,take,_,_=job
    panes=sources(job)
    rows,fresh,links=film.score.split()
    assert [list(v) for v in links]==take['links']
    samples=select(rows)
    sheets={}
    flags=[]
    entries=[]
    ordered=[]
    for i,(shot,(kind,index)) in enumerate(zip(rows,links,strict=True)):
        root,trace=panes[kind]
        path=root/f'{index:05}.png'
        info=dict(frame=i,origin=kind,indexInOrigin=index,sha256=sha(path),
                  **{k:shot[k] for k in pilot.IDENTITY})
        for panel,name in enumerate(('wide','detail')):
            try:
                info[name]=pilot.match_trace(shot,index,panel,trace[2*index+panel])
            except ValueError as exc:
                flags.append([i,name,str(exc)])
        with Image.open(path) as img:
            assert img.size==(1080,1080) and img.format=='PNG'
            tile=img.convert('RGB').resize((375,375),Image.Resampling.LANCZOS)
        for _,y,width,h in pilot.ref.PANELS:
            pane=tile.crop((0,y*375//width,375,(y+h)*375//width))
            if ImageStat.Stat(pane.convert('L')).stddev[0]<8:
                flags.append([i,y,'contrast'])
        try:
            info['marks375']=pilot.marks(shot,tile)
        except ValueError as exc:
            flags.append([i,str(exc)])
        if i in samples:
            j=len(ordered)
            if j%9==0:
                sheet=Image.new('RGB',(1125,1125),'#0d1724')
            sheet.paste(tile,(j%3*375,j//3%3*375))
            ordered.append(i)
            if j%9==8 or len(ordered)==len(samples):
                dest=ROOT/f'concertina111-film-{key}-sheet-{j//9:02}.png'
                sheets[dest.name]=pilot.sheet_file(sheet,dest)
        entries.append(info)
    assert len(ordered)==len(samples)
    report=dict(n=111,plan=take['plan'],key=key,method=sha(Path(__file__)),pilot=take['pilot'],
                attempts=sha(ROOT/(folder.name+'-attempt.json')),geometry=sha(folder/'geometry.txt'),
                trace=sha(folder/'trace.jsonl'),native=entries,newCount=len(fresh),panels=len(rows)*2,
                indices=ordered,sheets=sheets,flags=flags,visualReview=False,humanApproved=False)
    pilot.once(REPORT,report)
    print('Inspected',len(entries),'flags',len(flags),flags[:3],sha(REPORT),flush=True)
    if flags:
        raise ValueError('Inspect trace and image evidence')


def once():
    g=guard()
    identity=film.voice106.session(g)
    worker=g.SingleWorker(path=WAIT)
    worker.acquire()
    try:
        folder=W/('concertina111-v2-'+KEY)
        limit=time.monotonic()+21600
        while time.monotonic()<limit and film.assembly100.permitted(g):
            if REPORT.exists() or identity!=film.voice106.session(g):
                raise RuntimeError('Check report and queue')
            if not film.WAIT.exists() and not film.ACTIVE.exists():
                if not (folder/'done.txt').exists():
                    raise RuntimeError('No completed take. Check the film job')
                if film.assembly100.studies.idle(g):
                    with reserve('concertina111-verify'):
                        inspect(film.prepare())
                    return
            time.sleep(11)
        raise RuntimeError('Check resource availability')
    finally:
        worker.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once',KEY]:
        once()
    elif not sys.argv[1:]:
        print('Validation only',KEY,REPORT.exists())
    else:
        raise SystemExit('Check without arguments or use --once with the camera identity')
