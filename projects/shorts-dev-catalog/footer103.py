"""Continue the encoded 103 pair after correcting only the visible footer range."""
from pathlib import Path
import subprocess
import sys
import time

import paired103_bt709 as pair
import verify103_terms as verify
from series import P,R,W,guard,read,sha,approved

HERE=Path(__file__)
QA=pair.assembly.ROOT/'terms/edition-c3adb582effac275e731'
DEST=W/'edition103-c3adb582effac275e731'
ORIGINAL='67805e6cdf998e37375dded742b8d2ee311202e053b7536eeae3fb7c68315a6f'
PROOF={
    'edit103_terms.py.start.json':'892716ffcc7f53ef255e1db274d73e5f7fe65320c6390b1e7c5f0c7e16197f54',
    'verify103_terms.py.start.json':'94c3e4039bea8d8dd6a1fa51053fe50c438d18308c0a40bbf3f366b70f93f0cb',
    'verify103_terms.py.bt709.log':'a6a7c4e78e71d7fa8f42abd82bdcc9b87291a655ab753ddf512eb0cbed793ef4',
    'encoded.json':'0a0bc9775439893eacb922302e7894d4e4e971bfaecbdae5546d359d66afc11a',
    'preview-check.json':'5fb0ccd40394aca2ec5d0916e27f254df120f8266289a8b7deca867926e73179',
    pair.START:'eb246f07cd62cffe68303aad0b93b240557d637e5de3ff51e360be6e3992f216'
}
REVIEW=PROOF['preview-check.json']
START=QA/'footer103.start.json'
DONE=QA/'footer103.json'
LOG=QA/'footer103.log'
INK=verify.check_ink


def preflight(key):
    if not __debug__ or key!=sha(HERE):
        raise ValueError('Check footer source')
    pins=pair.sources(ORIGINAL)
    pair.checked(QA,REVIEW)
    assert all(sha(QA/f)==h for f,h in PROOF.items())
    assert 'ValueError: Short annotation' in (QA/'verify103_terms.py.bt709.log').read_text('utf8')
    assert read(QA/pair.START)==pair.policy(ORIGINAL,REVIEW,pins)
    pair.check_result(QA,DEST,0)
    return pins


def input_record(key):
    return dict(adapter=key,test=sha(P/'test_footer103.py'),base=sha(Path(verify.__file__)),
                previous=PROOF,visible=[1720,1920],subtitleSource=[1920,2160],stride=3)


class VisibleFooter:
    """The renderer stacks its 240px caption source below the 1920px portrait.
    The pinned verifier checks this tile separately in its destination at 1480.
    Its open-ended footer slices must end at the same last visible sample, y=1918.
    """
    def __init__(self):
        self.frames=0

    def __call__(self,actual,expected):
        if expected.shape==(147,360,3):
            if actual.shape!=(67,360,3):
                raise ValueError('Incomplete visible footer')
            # Sampling [1720:1920:3] is identical to the first 67 sampled rows.
            expected=expected[:len(range(1720,1920,3))]
            self.frames+=1
        INK(actual,expected)


def fresh():
    assert set(p.name for p in DEST.iterdir())==verify.ENCODED
    assert not DONE.exists() and not any(QA.glob('encoded-*.png'))
    assert not any((QA/k).exists() for k in ('captioned-audit.json','clean-audit.json','mix-readback'))
    for i,(name,proof) in enumerate(pair.STEPS[1:],1):
        assert not (QA/proof).exists()
        if i>1:
            assert not (QA/(name+'.start.json')).exists()


def decode(key):
    preflight(key)
    fresh()
    assert read(START)==input_record(key) and pair.WAIT.exists() and pair.ACTIVE.exists()
    footer=VisibleFooter()
    # This private child runs the original verifier including both tile comparisons.
    assert verify.check_ink is INK
    verify.check_ink=footer
    try:
        verify.run()
    finally:
        verify.check_ink=INK
    assert footer.frames==6327*2
    pair.check_result(QA,DEST,1)
    preflight(key)
    pair.record(DONE,dict(start=sha(START),adapter=key,comparisons=footer.frames,
                         validation=sha(QA/'validation.json'),encoded=sha(QA/'encoded.json')))


def confirm(key):
    assert read(START)==input_record(key)
    assert read(DONE)==dict(start=sha(START),adapter=key,comparisons=12654,
                            validation=sha(QA/'validation.json'),encoded=PROOF['encoded.json'])
    pair.check_result(QA,DEST,1)


def resume(key):
    preflight(key)
    fresh()
    if START.exists() or LOG.exists():
        raise FileExistsError('Inspect previous footer attempt')
    g=guard()
    ticket=g.SingleWorker(path=pair.WAIT)
    ticket.acquire()
    try:
        for i in range(1,len(pair.STEPS)):
            while pair.allowed(g):
                if not pair.assembly.studies.idle(g) or (i==3 and approved.headroom()[0]<9216):
                    time.sleep(12)
                    continue
                worker=g.SingleWorker(path=pair.ACTIVE)
                worker.acquire()
                try:
                    pins=preflight(key)
                    if i>1:
                        confirm(key)
                        for prior in range(2,i):
                            pair.check_result(QA,DEST,prior)
                    if (any(p!=pair.ACTIVE for p in W.glob('*worker.json')) or not pair.allowed(g)
                        or any(p!=pair.assembly.queue.session for p in W.glob('*-session.json'))
                        or read(pair.assembly.queue.state)['mode'] not in ('waiting-for-verified-inputs','waiting-for-current-worker')
                        or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                        or g.LEASE.exists() or g.busy_reason()):continue
                    if i==1:
                        fresh()
                        pair.record(START,input_record(key))
                        with LOG.open('xb',buffering=0) as out:
                            proc=subprocess.Popen([sys.executable,'-B','-u','-X','utf8',HERE,'--child',key],
                                cwd=R,creationflags=subprocess.CREATE_NO_WINDOW,stdout=out,stderr=subprocess.STDOUT)
                            try:worker.update(step=i,child=g.identity(proc.pid))
                            finally:code=proc.wait()
                            worker.update(child=None)
                        if code:raise RuntimeError((code,LOG))
                        confirm(key)
                    else:
                        pair.launch(QA,DEST,i,ORIGINAL,REVIEW,pins,g,worker)
                    break
                finally:
                    worker.close()
            else:return
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Methods',len(preflight(sha(HERE))),sha(HERE))
        if DONE.exists():confirm(sha(HERE))
        elif not START.exists():fresh()
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        resume(sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1]=='--child':
        decode(sys.argv[2])
    else:raise ValueError('Expected no arguments or --once with adapter SHA')
