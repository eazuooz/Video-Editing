"""Capture only unsampled V2 light states in the shared Unity project. Keep the pilot read-only."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image
import flight110 as flight
import raw110
from flight110 import attic, require, ROOT
from series import D,O,P,R,W,disk,guard,read,reserve,sha
import run_remaining as queue

FIRST='attic110-v2-553a5689e4706ac9'
PILOT=ROOT/(FIRST+'-check.json')
PILOT_SHA='e6d7e8a34340cb7a51a60d0db377bb418cab1436212f54b6ae51772df7788195'
GATE=flight.GATE
SOURCES=('film110.py','test_film110.py','cue110.py','clock110.py','flight110.py','pilot110_v2.py',
         'pilot110.py','shaft110.py','guide110_v2.py','raw110.py','catalog_raw.py',
         'rawcheck106.py','test_raw110.py')


def partition(rows,samples):
    index={(s['id'],s['tick']):i for i,s in enumerate(samples)}
    require(len(index)==len(samples)==108 and len(rows)==1074,'Unexpected pose counts')
    missing,origins=[],[]
    for pose in rows:
        k=(pose['id'],pose['tick'])
        if k in index:
            i=index.pop(k)
            require(flight._same(samples[i],pose),'Pilot and film poses differ')
            origins.append(('pilot',i))
        else:
            origins.append(('new',len(missing)))
            missing.append(pose)
    require(not index and len(missing)==966,'All 108 tested poses must be used')
    return origins,missing


def inputs():
    require(__debug__ and 110 in queue.scope_check(read(O/'status.json')) and not queue.sibling_exists(110)
            and not (O/'110').exists() and not (P/'delivery/110.json').exists(),'Recheck project scope')
    key,config,props,_=attic.prepare()
    report=flight._pinned(PILOT,PILOT_SHA)
    require('attic110-v2-'+key==FIRST and config==report['inputs'] and not report['flags']
            and Path(report['capture'])==W/FIRST and all(sha(attic.editor/k)==h for k,h in config['unity'].items()),
            'Unexpected Unity project, capture or guide')
    require(sha(P/'trials/110-observation-v2.json')==read(raw110.voice110.recording.source)['observation']
            and read(P/'trials/110-observation-v2.json')['pilotCheck']==PILOT_SHA,'Check the guide review')
    origins,missing=partition(flight.poses(),list(attic.pilot()))
    raw=''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in missing).encode()
    programs={name:sha(P/name) for name in SOURCES}
    spec=dict(pilot=PILOT_SHA,native=flight.NATIVE_SHA,missing=attic.digest(raw),count=len(missing),
              programs=programs,settings=attic.digest(props),engine=config['engine'])
    target=W/('attic110-v2-'+attic.digest(json.dumps(spec,sort_keys=True).encode())[:16])
    require(target!=W/FIRST and target.resolve().parent==W.resolve(),'Preserve the pilot directory')
    return spec,target,props,raw,origins,report


def frame_path(doc,index):
    origin,j=doc['origins'][index]
    require(origin in ('pilot','new'),'Unknown source')
    path=Path(doc['folders'][origin])/f'{j:05}.png'
    require(path.resolve().parent==Path(doc['folders'][origin]) and sha(path)==doc['hashes'][f'{index:05}.png'],
            'Changed light frame')
    return path


def verify(where,poses,config,geometry,existing=None):
    require((where/'done.txt').read_text('utf8').strip()==config['engine']['version']+' '+str(len(poses))
            and sha(where/'geometry.txt')==geometry and len(list(where.glob('*.png')))==len(poses),
            'Incomplete Unity output')
    trace=where/'trace.csv'
    with trace.open(encoding='utf-8-sig',newline='') as stream:
        data=list(csv.DictReader(stream))
    require(len(data)==5*len(poses) and len({row['flipped'] for row in data})==1,'Invalid trace')
    hashes,checks={},[]
    for j,s in enumerate(poses):
        file=where/f'{j:05}.png'
        hashes[file.name]=sha(file)
        record=attic.match_trace(s,j,data[5*j:5*j+5])
        with Image.open(file) as img:
            require(img.size==(1080,1080) and img.format=='PNG','Incorrect render size')
            rgb=img.convert('RGB')
        record.update(attic.guide.inspect(s,rgb,rgb.resize((375,375),Image.Resampling.LANCZOS)))
        checks.append(record)
    if existing:
        require(hashes==existing['frames'] and sha(trace)==existing['trace'],'Pilot images or trace changed')
    return dict(hashes=hashes,trace=sha(trace),checks=checks,flipped=data[0]['flipped'])


def capture(spec,target,props,raw,worker):
    marker=ROOT/(target.name+'-attempt.json')
    require(not marker.exists() and not list(W.glob(target.name+'*')),'Check earlier attempt and output')
    cache=json.loads(subprocess.check_output(['node','scripts/production-storage.cjs','--job',P.name,'v1'],
                                              cwd=R))['unityGiCache']
    require(Path(cache).resolve().is_relative_to(D.resolve()),'Use the project cache')
    require(not (R/attic.unity/'Temp/UnityLockfile').exists() and inputs()[:4]==(spec,target,props,raw),
            'Unity became busy or inputs changed')
    log=target.with_suffix('.log')
    args=[spec['engine']['editor'],'-batchmode','-quit','-projectPath',str(R/attic.unity),
          '-executeMethod','Yamyam110V2.AtticLab110.Run','-giCustomCacheLocation',cache,'-logFile',str(log)]
    attic.write_once(target.with_suffix('.txt'),props)
    attic.write_once(target.with_suffix('.jsonl'),raw)
    attic.once(marker,spec)
    proc=subprocess.Popen(args,env=dict(os.environ,ATTIC110_V2_KEY=target.name[-16:]),cwd=R,
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        worker.update(child=guard().identity(proc.pid))
    finally:
        rc=proc.wait()
    worker.update(child=None)
    require(rc==0 and log.is_file(),('Check Unity log',log.name))


def run(signature):
    require(sha(GATE)==signature,'Use reviewed listening evidence')
    disk()
    g=guard()
    worker=g.SingleWorker(path=W/'attic110-film-worker.json')
    worker.acquire()
    try:
        with reserve('attic110-film'):
            spec,target,props,raw,origins,pilot=inputs()
            review=raw110.verify()
            job=flight.reviewed()
            path=ROOT/('capture-film110-'+target.name[-16:]+'-'+review['timing'][:12]+'.json')
            require(not path.exists() and not queue.stop.exists() and g.alive(read(queue.session))
                    and not any(p.name not in ('worker.json','attic110-film-worker.json')
                                for p in W.glob('*worker.json')),'Check ongoing work')
            previous=verify(W/FIRST,list(attic.pilot()),spec,pilot['geometry'],pilot)
            require(sha(GATE)==signature and not queue.stop.exists(),'Changed review or session')
            if not (target/'done.txt').exists():
                capture(spec,target,props,raw,worker)
            require(read(ROOT/(target.name+'-attempt.json'))==spec and target.with_suffix('.txt').read_bytes()==props
                    and target.with_suffix('.jsonl').read_bytes()==raw,'Other native inputs')
            _,missing=partition(flight.poses(),list(attic.pilot()))
            fresh=verify(target,missing,spec,pilot['geometry'])
            require(fresh['flipped']==previous['flipped'] and review==raw110.verify() and inputs()[0]==spec,
                    'Changed project or orientation')
            records={'pilot':previous,'new':fresh}
            hashes={f'{k:05}.png':records[s]['hashes'][f'{j:05}.png'] for k,(s,j) in enumerate(origins)}
            folders={'pilot':(W/FIRST).as_posix(),'new':target.as_posix()}
            doc=dict(n=110,inputs=review,config=spec,shown=job['engineFrames'],nativeImages=len(hashes),
                     origins=origins,folders=folders,hashes=hashes,geometry=pilot['geometry'],probeCount=5*len(hashes),
                     traces={s:r['trace'] for s,r in records.items()},newChecks=fresh['checks'],
                     humanApproved=False,continuousPlayback=False,encoded=False)
            require(all(frame_path(doc,k).exists() for k in range(1074)),'Check assembled sequence')
            attic.once(path,json.loads(json.dumps(doc,allow_nan=False)))
            print(path,sha(path))
    finally:
        worker.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        spec,target,*_=inputs()
        print(target.name,spec['count'],'missing of 1074, listening evidence present',GATE.is_file())
    elif len(sys.argv)==3 and sys.argv[1]=='--capture':
        run(sys.argv[2])
    else:
        raise SystemExit('Read only or --capture with the exact 110 listening evidence digest')
