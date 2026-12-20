"""Verify two finished Unity trials whose initial check stopped before entering the verifier."""
import runpy
import sys
import time

import check_candidates as jobs
from series import P, Q, W, read, sha, guard

PENDING=[
    (117,'pilot117_v3.py','exposure117-v3-f01d932f99eff297',134,
     '22107ca09dd16da44ea5eb6aca47c31160fed7d2edbaa7669bbaf856bbddf960',
     '77fabef22aeaa58d281119111e0355a3cb733b640a05446918a245bd719f9665',
     'dbe3c4251378105ec8d8db51d7c4c44b8d0130030a7707da89d825a746ecf544'),
    (134,'pilot134.py','press134-5b3c023e39e9b4b8',223,
     'ef04de9476a3991bc3b809427e14be04e4bb1a3afd51010866fe240fb765feac',
     '006cd85e24e08b32dc0818f3c4b3a0461c21f03c5d7f898cf5738018a999f631',
     'ad100ad662b529aed66e4280c6e87025a526359178d469f71aa7de2124d982aa')]


def check(item):
    n,file,folder,count,driver,attempt,trace=item
    root,frames=Q/str(n),W/folder
    assert __debug__ and sha(P/file)==driver and sha(root/(folder+'-attempt.json'))==attempt
    assert sha(frames/'trace.jsonl')==trace
    assert (frames/'done.txt').read_text().strip()=='6000.6.0f1 '+str(count)
    assert {p.stem for p in frames.glob('*.png')}=={f'{i:05}'for i in range(count)}
    error=(root/('start-'+folder+'-check.log')).read_text('utf8',errors='replace')
    assert 'RuntimeError: Resource status changed before launch' in error
    return root/(folder+'-check.json')


def run(pin):
    g=guard()
    ticket=g.SingleWorker(path=jobs.WAIT)
    ticket.acquire()
    try:
        for item in PENDING:
            path=check(item)
            while not path.exists() and jobs.assembly100.permitted(g):
                assert sha(P/'verify_candidates117.py')==pin
                if (any(W.glob('*106*-wait.json')) or (W/'assembly110-wait.json').exists()
                        or not jobs.assembly100.studies.idle(g)):
                    time.sleep(16)
                    continue
                assert check(item)==path
                sys.argv=[str(P/item[1]),'verify']
                try:
                    runpy.run_path(sys.argv[0],run_name='__main__')
                except RuntimeError as error:
                    if str(error) not in ('Resource status changed before launch',
                                          'Another finite native worker holds the singleton lock'):
                        raise
                    time.sleep(16)
                    continue
                assert path.is_file() and check(item)==path
                print(path,sha(path),flush=True)
    finally:
        ticket.close()


if __name__=='__main__':
    pin=sha(P/'verify_candidates117.py')
    if not sys.argv[1:]:
        print(pin,[check(item).exists() for item in PENDING])
    elif sys.argv[1:]==['--once',pin]:
        run(pin)
    else:
        raise SystemExit('Use default for checks or --once with the reviewed source digest')
