"""Encode and check only the approved recut of 100. No review release or platform calls."""
from pathlib import Path
import sys
import subprocess
import time
import assembly100 as assembly
import recut100_v3 as recut100
from series import W, P, Q, R, sha, read, store, guard, approved

ACTIVE=W/'paired100-worker.json'
WAIT=W/'paired100-wait.json'
STUDY='0ee99f2ad49493c4d22f9d9a8725993680e94c7c9909cbc01901032f9eb29bf2'
STEPS=(
    ('edit100_v3.py','encoded.json'),
    ('verify100.py','validation.json'),
    ('listen100.py','listening-source.json'),
    ('mix100.py','mix-readback/audit.json'),
    ('continuity100.py','continuity.json'),
    ('contrast100.py','compare.json'),
)


def sources():
    assembly.check_scope()
    assert sha(recut100.SOURCES)==STUDY
    pins=read(recut100.SOURCES)['programs']
    assert all(sha(P/key)==value for key,value in pins.items())
    assert all(name in pins for name,_ in STEPS)
    return pins


def checked(qa,fingerprint):
    if len(fingerprint)!=64 or qa.parent!=assembly.ROOT or qa.name=='edition-19ffeee10fab0f8c7d9c':
        raise ValueError('Use the new edition')
    file=qa/'preview-check.json'
    assert sha(file)==fingerprint
    review=read(file)
    assert review['holds']==[] and review['assembly']==sha(recut100.EVIDENCE)
    assert review['humanApproved'] is False
    assert review['inspectedForce']==read(recut100.SOURCES)['changedCues']
    assert review['annotation']==sha(P/'assist100.py')
    assert all(review[k]==sha(qa/(f+'.json')) for k,f in (
        ('inputs','inputs'),('preview','preview'),('grid','inspection'),
        ('patch','patch'),('levels','levels')))
    assert review['patch']==read(recut100.EVIDENCE)['patch']
    assert review['grid']==read(recut100.EVIDENCE)['grid']['sha256']
    assert set(read(recut100.SOURCES)['watch']['G3'])<=set(review['inspectedG3'])
    assert set(read(recut100.SOURCES)['watch']['G2'])<=set(review['inspectedG2'])


def check_result(qa,dest,i):
    doc=read(qa/STEPS[i][1])
    if i==0:
        assert doc['frames']==9640 and doc['patch']==sha(qa/'patch.json')
        assert not doc['approved'] and set(doc['files'])=={'clean.mp4','captioned.mp4','ko.srt','en.srt'}
        assert all(sha(dest/name)==value for name,value in doc['files'].items())
    if i==1:
        assert doc['encodedSha']==sha(qa/'encoded.json') and not doc['userApproved']
        assert all(sha(dest/name)==value for name,value in doc['files'].items())
    if i==2:
        assert doc['pcm']==sha(qa/'listen-24k.wav') and doc['file']==sha(dest/'captioned.mp4')
    if i==3:
        assert doc['copy']==sha(qa/'listen-24k.wav') and len(doc['records'])==70
    if i==4:
        assert len(doc['joins'])==69 and len(doc['readings'])==70 and not doc['humanListening']
    if i==5:
        assert doc['sheet']==sha(qa/'compare.jpg') and doc['result']==sha(dest/'captioned.mp4')


def clean_start(qa,dest):
    for name,proof in STEPS:
        if (qa/proof).exists() or (qa/(name+'.start.json')).exists():
            raise FileExistsError('Inspect existing step '+name)
    assert set(f.name for f in dest.iterdir())=={'ko.srt','en.srt'}
    assert not any((qa/path).exists() for path in ('mix-readback','listen-24k.wav','captioned-audit.json','clean-audit.json'))
    assert not (P/'voice-settings'/('100-final-'+qa.name.removeprefix('edition-')+'.json')).exists()


def allowed(g):
    return (assembly.permitted(g) and not recut100.WAIT.exists() and not recut100.ACTIVE.exists()
            and not assembly.WAIT.exists() and not assembly.ACTIVE.exists())


def run(fingerprint):
    if not __debug__:raise ValueError('Assertions required')
    sources()
    info=read(recut100.EVIDENCE)
    qa=(assembly.ROOT/info['grid']['path']).resolve().parent
    dest=W/('edition100-'+qa.name.removeprefix('edition-'))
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
        print('Checked methods',len(sources()),'new grid',recut100.EVIDENCE.exists())
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        run(sys.argv[2])
    else:
        raise SystemExit('Supply --once and the preview check SHA-256')
