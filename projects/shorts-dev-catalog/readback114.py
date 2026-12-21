"""Map both Unity passes to the edit clock. Test projected centres and actual colours before compositing."""
from io import BytesIO
from pathlib import Path
import sys
import time

import film114 as film
import pilot114_v3 as screen
from series import P,Q,W,guard,read,reserve,sha,disk


SOURCE='5598f179f54caae1a2ed33dbe0b13ef91b97e9be9cc113aa395448dda5ccb5a8'
NATIVE='9821fec2e72e063de93e017b8be9e9afe8a61d692f6fb62a9b6a0941db198b76'
STUDY='8fc35876108679d6e110f86616775522ddfb06886f67a6b017b505f43749a477'
DRIVER=Path(__file__)
ROOT=Q/'114'
WAIT=W/'readback114-wait.json'
ACTIVE=W/'readback114-worker.json'
check=film.require
pilot=screen.pilot


def locate(layout,rows,banks):
    seen=set()
    for (kind,j),row in zip(layout,rows,strict=True):
        folder,hashes,trace=banks[kind]
        check(type(j) is int and 0<=j<len(hashes) and (kind,j) not in seen,'Repeated or invalid source')
        pair=trace[2*j:2*j+2]
        check(len(pair)==2 and all((p['frame'],p['id'],p['tick'])==(j,row['id'],row['tick']) for p in pair),
              'Wrong shot on timeline')
        seen.add((kind,j))
        yield folder/f'{j:05}.png',hashes,pair
    check(len(seen)==sum(len(v[1]) for v in banks.values()),'Source pose lost')


def inputs():
    key,meta,_,_=film.checked(SOURCE)
    folder=W/('tank114-'+key)
    done=ROOT/(folder.name+'-native.json')
    check(sha(done)==NATIVE and sha(P/'recover_film114.py')==read(done)['receiptSource'],'Native proof')
    rec=read(done)
    check(not rec['flags'] and rec['inputs']==sha(ROOT/(folder.name+'-attempt.json')) and
          sha(folder.with_suffix('.jsonl'))==meta['score'],'Changed score')
    check(all(sha(folder/k)==h for k,h in rec['logs'].items()),'Native logs')
    saved=ROOT/('upright-'+sha(P/'pilot114_v3.py')[:16])/'check.json'
    check(sha(saved)==STUDY and not read(saved)['flags'],'Check pilot')
    _,_,trace,hashes=screen.inputs()
    check(hashes==read(saved)['frames'],'Changed pilot')
    banks={'pilot':(pilot.CAPTURE,hashes,trace),
           'film':(folder,rec['frames'],film.tank.lines(folder/'trace.jsonl'))}
    job,rows,data=film.clock.build(*film.clock.recordings())
    check(job==read(ROOT/meta['timingPath']) and len(rows)==meta['all']==1663,'Changed edit')
    return meta,job,rows,data,list(locate(meta['layout'],rows,banks))


def verify():
    meta,job,rows,data,mapping=inputs()
    driver=sha(DRIVER)
    out=ROOT/('readback-'+driver[:16])
    out.mkdir(exist_ok=True)
    film.tank.write_once(out/'poses.jsonl',data)
    flags,probes,sample,images=[],[],[],{}
    lamps={0:[],1:[]}
    thumbs=[]
    for i,((path,hashes,pair),row) in enumerate(zip(mapping,rows,strict=True)):
        rgb,result=screen.inspect(pair[0]['frame'],path.read_bytes(),row,pair,hashes)
        flags.extend([i,*problem] for problem in screen.checks114.coverage(row,pair))
        if min(result['contrast'])<7:
            flags.append([i,'Check panel contrast',result['contrast']])
        for lit,value in result['lamps']:
            lamps[lit].append(value)
        result.update(source=meta['layout'][i],index=i,sha256=hashes[path.name])
        probes.append(result)
        if row['tick'] in (0,15,30,45,60) or row['tick'] in film.score.EXTRA.get(row['id'],()):
            sample.append(i)
            thumbs.append(screen.view.panel(rgb,row,pair))
        if thumbs and (len(thumbs)==12 or i==len(rows)-1):
            name=f'sheet-{len(images):02}.png'
            buf=BytesIO()
            screen.guide114.contact_sheet(thumbs).save(buf,format='PNG')
            film.tank.write_once(out/name,buf.getvalue())
            images[name]=sha(out/name)
            thumbs=[]
    delta=pilot.lamp_separation(lamps,flags)
    check(len(probes)==1663 and len(sample)>=142 and not thumbs and sha(DRIVER)==driver,'Incomplete verification')
    check(sha(out/'poses.jsonl')==job['scoreSha'] and sha(film.INPUT)==SOURCE,'Changed inputs')
    check(all(sha(out/k)==s for k,s in images.items()),'Changed contact sheet')
    film.tank.record(out/'report.json',dict(driver=driver,camera=SOURCE,native=NATIVE,study=STUDY,
        timing=meta['timing'],score=job['scoreSha'],probes=probes,flags=flags,minLampDelta=delta,
        sample=sample,sheets=images,visualReview=False,humanApproved=False))
    print(out.name,sha(out/'report.json'),len(probes),len(sample),delta,len(flags),flags[:3])
    check(not flags,'Inspect native panel flags')


def idle(g):
    return (film.slot.base.permitted(g) and not (W/'pickup113-wait.json').exists()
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
                    with reserve('tank114-screen-check'):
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
