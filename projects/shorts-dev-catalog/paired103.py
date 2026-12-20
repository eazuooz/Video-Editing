"""Encode and check only the approved recut of 103. No review release or platform calls."""
from pathlib import Path
import sys
import subprocess
import time
import assembly103 as assembly
from series import W, P, Q, R, sha, read, store, guard, approved

ACTIVE=W/'paired103-worker.json'
WAIT=W/'paired103-wait.json'
STUDY=P/'trials/103-teaching-source-v1.json'
BASE='569b8ec8aefbedceb4882bba7198b1cea2a579ea22131bfbf18b261f5cce32a2'
STEPS=(
    ('edit103_terms.py','encoded.json'),
    ('verify103_terms.py','validation.json'),
    ('listen103.py','listening-source.json'),
    ('mix103.py','mix-readback/audit.json'),
    ('continuity103.py','continuity.json'),
    ('compare103_terms.py','compare.json'),
)


def sources():
    if not __debug__:
        raise ValueError('Enable checks')
    record = read(STUDY)
    assert record['assembly']==BASE and record['n']==103 and not record['humanApproved']
    pins=record['programs']
    assert all(sha(P/k)==v for k,v in pins.items()) and all(name in pins for name,_ in STEPS)
    assembly.check_scope(BASE)
    return pins


def checked(qa, fingerprint):
    assert qa.parent==assembly.ROOT/'terms' and len(fingerprint)==64
    proof = qa/'preview-check.json'
    assert sha(proof)==fingerprint
    doc = read(proof)
    assert doc['teachingSource']==sha(STUDY) and doc['holds']==[] and not doc['humanApproved']
    for name, file in [('preview','preview'),('inputs','inputs'),('levels','levels'),('labels','label-diff')]:
        assert doc[name]==sha(qa/(file+'.json'))
    job=read(assembly.TIMING)
    grid=assembly.result(4,job,BASE)
    assert sha(grid)==doc['inspection']==read(qa/'inputs.json')['priorInspection']
    assert read(qa/'label-diff.json')['preview']==doc['preview']
    assert len(read(qa/'label-diff.json')['checks'])==20
    assert read(qa/'inputs.json')['plan']==assembly.PINS['plan']
    assert doc['frames']==6327 and not read(qa/'english.json')['holds']


def check_result(qa,dest,i):
    doc=read(qa/STEPS[i][1])
    if i==0:
        assert doc['frames']==6327 and doc['inputs']==sha(qa/'inputs.json')
        assert not doc['approved'] and set(doc['files'])=={'clean.mp4','captioned.mp4','ko.srt','en.srt'}
        assert all(sha(dest/name)==value for name,value in doc['files'].items())
    if i==1:
        assert doc['encodedSha']==sha(qa/'encoded.json') and not doc['userApproved']
        assert all(sha(dest/name)==value for name,value in doc['files'].items())
    if i==2:
        assert doc['pcm']==sha(qa/'listen-24k.wav') and doc['file']==sha(dest/'captioned.mp4')
    if i==3:
        assert doc['copy']==sha(qa/'listen-24k.wav') and len(doc['records'])==55
    if i==4:
        assert len(doc['joins'])==54 and len(doc['readings'])==55 and not doc['humanListening']
    if i==5:
        assert len(doc['chapterChecks'])==20 and len(doc['referenceMap'])==14
        assert doc['sheet']==sha(qa/'compare.jpg') and doc['result']==sha(dest/'captioned.mp4')


def clean_start(qa,dest):
    for name,proof in STEPS:
        if (qa/proof).exists() or (qa/(name+'.start.json')).exists():
            raise FileExistsError('Inspect existing step '+name)
    assert set(f.name for f in dest.iterdir())=={'ko.srt','en.srt'}
    assert not any((qa/path).exists() for path in ('mix-readback','listen-24k.wav','captioned-audit.json','clean-audit.json'))
    assert not (P/'voice-settings'/('103-final-'+qa.name.removeprefix('edition-')+'.json')).exists()


def allowed(g):
    return (assembly.permitted(g) and not any(W.glob('*100*-wait.json'))
            and not assembly.WAIT.exists() and not assembly.ACTIVE.exists())


def run(fingerprint):
    if not __debug__:raise ValueError('Assertions required')
    sources()
    qa,= (assembly.ROOT/'terms').glob('edition-*')
    dest=W/('edition103-'+qa.name.removeprefix('edition-'))
    checked(qa,fingerprint)
    clean_start(qa,dest)
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for index,(name,proof) in enumerate(STEPS):
            while allowed(g):
                if not assembly.studies.idle(g) or (index==3 and approved.headroom()[0]<9216):
                    time.sleep(12)
                    continue
                worker=g.SingleWorker(path=ACTIVE)
                worker.acquire()
                try:
                    checked(qa,fingerprint)
                    pins=sources()
                    if (any(p!=ACTIVE for p in W.glob('*worker.json')) or not allowed(g)
                        or any(p!=assembly.queue.session for p in W.glob('*-session.json'))
                        or read(assembly.queue.state)['mode'] not in ('waiting-for-verified-inputs','waiting-for-current-worker')
                        or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                        or g.LEASE.exists() or g.busy_reason()):continue
                    stage=qa/(name+'.start.json')
                    assert not stage.exists() and not (qa/proof).exists()
                    if index==0:clean_start(qa,dest)
                    store(stage,dict(step=index,source=pins[name],runner=sha(Path(__file__)),review=fingerprint,at=time.time()))
                    print(time.ctime(),'Starting',name,flush=True)
                    args=[sys.executable,'-B','-u','-X','utf8',P/name]
                    if index==0:args.append('encode')
                    proc=subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
                    try:worker.update(child=g.identity(proc.pid),step=index)
                    finally:code=proc.wait()
                    worker.update(child=None)
                    if code:raise RuntimeError((name,code))
                    check_result(qa,dest,index)
                    print(time.ctime(),name,sha(qa/proof),flush=True)
                    break
                finally:
                    worker.close()
            else:return
    finally:
        ticket.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print('Checked methods',len(sources()),'teaching previews',len(list((assembly.ROOT/'terms').glob('edition-*/label-diff.json'))))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        run(sys.argv[2])
    else:
        raise SystemExit('Supply --once and the preview check SHA-256')
