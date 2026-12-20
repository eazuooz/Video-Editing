"""Guarded 106 assembly, up to unencoded review images only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

import assembly103 as base
import catalog_edit as cut
import edit106 as edit
import revised106 as raw
import rush106
from series import O, P, Q, R, W, disk, guard, read, sha

ROOT=Q/'106'
SOURCE=P/'trials/106-assembly-source-v1.json'
WAIT=W/'assembly106-wait.json'
ACTIVE=W/'assembly106-worker.json'
PROGRAMS=tuple(sorted(set(edit.SCRIPTS)|set(cut.SHARED)|{
    'assembly106.py','assembly103.py','catalog_edit.py','run_remaining.py',
    'series.py','narrate.py','speech_review.py','study_queue.py',
    'queued_pilots.py','trials/remaining98-programs.json','test_rawcheck106.py',
    'test_edit106.py','test_assembly106.py'}))
STEPS=(('film106_v2.py',''),('rush106.py','--render'),('edit106.py','preview'),
       ('edit106.py','mix'),('edit106.py','inspection'))


def inventory():
    disk()
    cut.check_sources(106,edit.SCRIPTS)
    assert all(sha(P/k)==v for k,v in read(P/'trials/remaining98-programs.json').items())
    assert all(sha(P/k)==v for k,v in read(rush106.INPUT)['programs'].items())
    assert sha(rush106.INPUT)==raw.SOURCE_SHA
    return {k:sha(P/k) for k in PROGRAMS}


def check_record(record,programs,gate,gate_hash):
    if (record['n']!=106 or record['voiceGate']!=gate_hash or record['programs']!=programs
            or record['localReviewOnly'] is not True
            or any(record[k] is not False for k in ('humanApproved','encoded','publicUseConfirmed'))
            or any(record[k]!=gate[k] for k in ('plan','voice','audit','timing','scoreSha'))):
        raise ValueError('Review scope or approved voice changed')


def checked(key):
    if not __debug__ or sha(SOURCE)!=key:
        raise ValueError('Use the reviewed assembly hash')
    gate=read(edit.GATE)
    check_record(read(SOURCE),inventory(),gate,sha(edit.GATE))
    path=ROOT/gate['timingPath']
    assert path.resolve()==path and path.parent==ROOT and sha(path)==gate['timing']
    job=read(path)
    raw.verify(gate,job)
    plan=read(rush106.PLAN)
    subs=cut.segments(plan['lines'],job,edit.SHORT)
    if cut.english_report(subs,plan['lines'])['holds']:
        raise ValueError('Check subtitle reading times')
    assert job['gameFrames']==job['uniqueGameFrames']==762 and len(subs)==62
    assert not job['shortages'] and job['frames']==job['engineFrames']+762<=10800
    assert sha(SOURCE)==key and sha(edit.GATE)==read(SOURCE)['voiceGate']
    return job


def result(index,job):
    capture=base.single(ROOT.glob('capture-film106-*.json'))
    if index==0:
        if capture:
            rec=read(capture)
            assert rec['inputs']['timing']==sha(ROOT/read(edit.GATE)['timingPath'])
            assert rec['inputs']['voiceGate']==sha(edit.GATE) and rec['inputs']['plan']==job['plan']
            assert rec['config']['score']==job['scoreSha'] and rec['shown']==job['engineFrames']
            assert rec['inputs']['runner']==sha(P/'film106_v2.py') and rec['projectionChecks']==6*rec['shown']
            assert rec['trace']==sha(Path(rec['folder'])/'trace.csv')
        return capture
    folder,receipt=rush106.locations()
    if index==1:
        if not receipt.exists():
            return None
        doc=read(receipt)
        assert doc['base']==folder.as_posix() and doc['impl']==sha(P/'rush106.py')
        assert doc['voiceGate']==sha(edit.GATE) and doc['voice']==job['voice']
        assert doc['sheetSha']==sha(receipt.with_suffix('.jpg'))
        assert len(doc['frames'])==len({r['sourcePts'] for r in doc['frames']})==762
        return receipt
    qa=base.single(ROOT.glob('edition-*'))
    if qa is None:
        return None
    pins=read(qa/'inputs.json')
    identity=hashlib.sha256(json.dumps(pins,sort_keys=True).encode()).hexdigest()[:20]
    assert qa.name=='edition-'+identity and pins['n']==106
    assert pins['capture']==sha(capture) and pins['panels']==sha(receipt)
    assert pins['voiceGate']==sha(edit.GATE) and pins['sources']==cut.check_sources(106,edit.SCRIPTS)
    file=qa/('preview.json','levels.json','inspection.json')[index-2]
    if not file.exists():
        return None
    doc=read(file)
    if index==2:
        assert doc['sheet']==sha(qa/'proof.jpg') and not read(qa/'english.json')['holds']
        assert set(doc['images'])=={f'{k}-{i:02}.png' for k in ('check','phone') for i in range(62)}
        assert all(sha(qa/k)==v for k,v in doc['images'].items())
    elif index==3:
        assert doc['plan']==job['plan'] and doc['frames']==job['frames']*800
        assert doc['aac']==sha(cut.A/'106'/identity/'master.m4a')
        assert float(doc['final']['input_tp'])<=-1.5
    else:
        assert doc['samples']==edit.samples(job['cues'])
        assert doc['levels']==sha(qa/'levels.json') and doc['preview']==sha(qa/'preview.json')
        assert all(sha(qa/file)==h for file,h in doc['sheets'].items())
        assert not doc['humanApproved'] and not doc['encoded']
    return file


def clear(g,claimed=False):
    if not base.permitted(g) or any(W.glob('*103*-wait.json')) or (W/'voice106-wait.json').exists():
        return False
    if not claimed:
        return base.clear(g)
    state=read(base.queue.state)
    return (not g.LEASE.exists() and not state.get('job')
            and state['mode'] in ('waiting-for-current-worker','waiting-for-verified-inputs')
            and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
            and not any(f!=base.queue.session for f in W.glob('*-session.json'))
            and not any(f!=ACTIVE for f in W.glob('*worker.json'))
            and not g.busy_reason())


def launch(index,key,job,worker,g):
    program,mode=STEPS[index]
    prefix='assembly106-'+key[:16]+'-'+str(index)
    marker,done=[ROOT/(prefix+suffix+'.json') for suffix in ('-launch','-result')]
    earlier=[sha(result(i,job)) for i in range(index)]
    entry=dict(n=106,source=key,driver=sha(Path(__file__)),step=index,method=sha(P/program),
               mode=mode,gate=sha(edit.GATE),previous=earlier)
    if done.exists():
        record=read(done)
        path=result(index,job)
        assert read(marker)['inputs']==entry and record['launch']==sha(marker)
        assert record['result']==path.relative_to(ROOT).as_posix() and record['sha256']==sha(path)
        return True
    if marker.exists() or result(index,job):
        raise FileExistsError('Inspect existing assembly stage '+prefix)
    if index==1:
        panels,receipt=rush106.locations()
        if panels.exists() or receipt.with_suffix('.jpg').exists():
            raise FileExistsError('Inspect ARC panels')
    if index==2 and any(ROOT.glob('edition-*')):
        raise FileExistsError('Inspect earlier preview')
    assert checked(key)==job
    if not clear(g,True):
        return False
    args=[sys.executable,'-B','-u','-X','utf8',P/program]
    if mode:
        args.append(mode)
    base.write_once(marker,dict(inputs=entry,at=time.time()))
    proc=subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        worker.update(child=g.identity(proc.pid),step=index)
    finally:
        code=proc.wait()
    worker.update(child=None)
    if code:
        raise RuntimeError((program,mode,code))
    assert read(marker)['inputs']==entry and sha(SOURCE)==key and sha(edit.GATE)==entry['gate']
    path=result(index,job)
    assert path
    base.write_once(done,dict(launch=sha(marker),result=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
    print(time.ctime(),path,sha(path),flush=True)
    return True


def once(key):
    job=checked(key)
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for index in range(len(STEPS)):
            while base.permitted(g):
                if clear(g):
                    worker=g.SingleWorker(path=ACTIVE)
                    worker.acquire()
                    try:
                        if clear(g,True) and launch(index,key,job,worker,g):
                            break
                    finally:
                        worker.close()
                time.sleep(12)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Inputs',len(inventory()),'reviewed gate exists',edit.GATE.exists(),'scope record exists',SOURCE.exists())
        if SOURCE.exists():
            current=checked(sha(SOURCE))
            for i,entry in enumerate(STEPS):
                print(entry,result(i,current))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('No arguments to verify. Use --once and a reviewed SHA for assembly.')
