"""Audit both Unity passes on the 113 edit clock without running Unity."""
import json
import sys
import time
from pathlib import Path

from PIL import Image
import film113 as film
import pilot113_v2 as screen
from series import P, Q, W, disk, guard, read, reserve, sha

SOURCE='f619b437e6c1df9eb35e7330d5ee71cccabf7d3756f6bf833eaed6f1f33e5cc0'
NATIVE='af1b980120f10bfd3561aef781c14eed9748cb0c2da8b4bd46372af69a6355d7'
PILOT='1cadbb8325e43a7e3263aa34bb91e7a30ea221d75db70081e7e8afb9837e0ca3'
DRIVER=Path(__file__)
ROOT=Q/'113'
WAIT=W/'readback113-wait.json'
ACTIVE=W/'readback113-worker.json'
check=film.require


def bank(folder,frames):
    children={p.name for p in folder.glob('*.png')}
    check(children==set(frames)=={f'{i:05}.png' for i in range(len(frames))},'Frame set changed')
    groups=[[] for _ in frames]
    for line in (folder/'trace.jsonl').read_text('utf-8-sig').splitlines():
        row=json.loads(line)
        i=row['serial']
        check(type(i) is int and 0<=i<len(frames) and row['column']==len(groups[i]),'Camera order')
        groups[i].append(row)
    axis=screen.orientation((folder/'axis.csv').read_text('utf-8-sig'))
    mesh=screen.calibration((folder/'geometry.csv').read_text('utf-8-sig'))
    return folder,frames,groups,axis,mesh


def locate(layout,rows,banks):
    seen=set()
    for (kind,j),row in zip(layout,rows,strict=True):
        folder,frames,groups,axis,mesh=banks[kind]
        check(type(j) is int and 0<=j<len(frames) and (kind,j) not in seen,'Repeated or invalid pose')
        seen.add((kind,j))
        group=groups[j]
        check(len(group)==len(row['panels']) and all(
            (p['id'],p['frame'],p['tick'])==(row['id'],row['frame'],row['tick']) for p in group),
            'Wrong camera for model instant')
        path=folder/f'{j:05}.png'
        yield path,frames[path.name],group,mesh
    check(len(seen)==sum(len(v[1]) for v in banks.values()),'Unreferenced pose')


def inputs():
    k,meta,settings,_=film.checked(SOURCE)
    folder=W/(screen.PREFIX+k)
    proof=ROOT/(folder.name+'-native.json')
    check(sha(proof)==NATIVE and sha(film.clock.source.PROOF)==PILOT,'Changed capture')
    rec=read(proof)
    earlier=read(film.clock.source.PROOF)
    check(rec['inputs']==sha(ROOT/(folder.name+'-attempt.json')) and not rec['flags'] and
          read(ROOT/(folder.name+'-attempt.json'))==meta and rec['traceCount']==646 and
          all(sha(folder/name)==h for name,h in rec['logs'].items()) and
          sha(folder.with_suffix('.jsonl'))==meta['score'] and
          folder.with_suffix('.txt').read_bytes()==settings,'Camera inputs')
    banks={'pilot':bank(Path(earlier['capture']),earlier['frames']),
           'film':bank(folder,rec['frames'])}
    check(banks['pilot'][3:]==banks['film'][3:] and banks['film'][3]==rec['axis'],'Changed orientation or geometry')
    job,rows,data=film.clock.build(*film.clock.recordings())
    check(job==read(ROOT/meta['timingPath']) and len(rows)==meta['all']==641,'Timeline changed')
    return meta,job,rows,data,list(locate(meta['layout'],rows,banks))

def inspect(i,shot,source,entry,flags):
    kind,serial=source
    path,digest,trace,mesh=entry
    check(sha(path)==digest,'PNG changed')
    result=dict(source=source,index=i,sha256=digest,panels=[],
                **{k:shot[k] for k in screen.IDENTITY})
    with Image.open(path) as pic:
        check(pic.format=='PNG' and pic.size==(1080,1080),'Image format')
        rgb=pic.convert('RGB')
        small=rgb.resize((375,375),Image.Resampling.LANCZOS)
        try:
            result['contrastPixels375']=screen.compare_controls(shot,pic)
        except ValueError as e:
            flags.append([i,'controls',str(e)])
    for j,log in enumerate(trace):
        panel=screen.match(shot,serial,j,log,mesh)
        for name,test,pixels in [('phone',screen.pixels375,small),('shoeColours',screen.shoes,rgb)]:
            try:
                if name=='phone':
                    panel[name]=test(shot,j,pixels)
                else:
                    panel[name]=test(shot,j,panel,pixels)
            except ValueError as e:
                flags.append([i,j,name,str(e)])
        result['panels'].append(panel)
    return result,small


def verify():
    driver=sha(DRIVER)
    meta,job,rows,data,mapping=inputs()
    out=ROOT/('readback-'+driver[:16])
    out.mkdir(exist_ok=True)
    film.tank.write_once(out/'poses.jsonl',data)
    flags,probes,images=[],[],{}
    for i,(shot,src,entry) in enumerate(zip(rows,meta['layout'],mapping,strict=True)):
        row,small=inspect(i,shot,src,entry,flags)
        probes.append(row)
        if i%16==0:
            sheet=Image.new('RGB',(1500,1500),'#0d1724')
        sheet.paste(small,(i%4*375,i//4%4*375))
        if i%16==15 or i==len(rows)-1:
            name=f'sheet-{i//16:02}.png'
            images[name]=screen.save_sheet(sheet,out/name)
    check(len(probes)==641 and len(images)==41 and sum(len(r['panels']) for r in probes)==898,'Panel count')
    check(sha(out/'poses.jsonl')==job['scoreSha'] and sha(DRIVER)==driver and sha(film.INPUT)==SOURCE,'Changed source')
    report=dict(driver=driver,camera=SOURCE,native=NATIVE,study=PILOT,timing=meta['timing'],score=job['scoreSha'],
                probes=probes,flags=flags,sheets=images,visualReview=False,humanApproved=False)
    film.tank.once(out/'report.json',report)
    print(out.name,sha(out/'report.json'),len(probes),len(flags),flags[:4])
    check(not flags,'Inspect controls, shoe markers and gauges at phone width')


def idle(g):
    return (film.slot.base.permitted(g) and not (W/'finish114-wait.json').exists()
            and not list(film.queue.ready(113)) and not list(film.queue.ready(114))
            and not any(p!=ACTIVE for p in W.glob('*worker.json')) and not g.LEASE.exists()
            and not read(film.queue.session)['child'] and not read(film.queue.state)['job']
            and not any(p!=film.queue.session for p in W.glob('*-session.json')) and not g.busy_reason())


def once():
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while film.slot.base.permitted(g):
            if not idle(g) or not film.slot.clear(g):
                time.sleep(10)
                continue
            ticket=g.SingleWorker(path=ACTIVE)
            ticket.acquire()
            try:
                if idle(g):
                    disk()
                    with reserve('basin113-screen-check'):
                        verify()
                    return
            finally:
                ticket.close()
    finally:
        wait.close()


if __name__=='__main__':
    if sys.argv[1:]==['--once',NATIVE]:
        once()
    elif len(sys.argv)==1:
        print('Source pairs',len(inputs()[-1]))
    else:
        raise SystemExit('Inspect, then --once with the native proof SHA')
