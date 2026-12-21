"""Verify three finished Unity trials whose initial check stopped before entering the verifier."""
import runpy
import sys
import time

import check_candidates as jobs
import run_remaining as q
import assembly106 as slot
from series import O, P, Q, W, read, sha, guard

PENDING=[
    (175,'pilot175.py','seat175-6344d31f3ec58c6d',230,
     '0a9843d2d184f3fe5a8ef2c7cd501ae5e3f253fb9cd2f3497c2d3cb956f295c4',
     '3f3d385f5b01bb3537f4e1222821010cd19fb0c89cf55ef3b2a44b40492f5df0',
     '550dff30940cd56a42192caf6c6a17b2de5a8f912b28e80709083da392c14953'),
    (176,'pilot176.py','shard176-7a9fc1c9788dec37',438,
     'dc7613233618b1b32ab6a9e2aad5f4138f51a1fd5ae47760ce73fa4926d0e241',
     '2405e70178b7cf6b52e33fed668e9fa25593978d392385e6746d269a1c844562',
     '2e1365f5170fb6b5ca865d207a36231db1953b134c3df21885d0fb993bfe7b5d'),
    (178,'pilot178.py','porter178-35a5d91f3009d851',393,
     'd112a124506e45bb0a0b41daa4fe37effca25cbf5443ee7a9b240b8028208ce4',
     'fd579e2bd32efc69f9b4daab7fc121b479657fdb161eb9213a6cae1c2e84b915',
     'db5c48b7b8554c61d39ed4f267c36bbf7d106a0ca10db161ec6fa6780e2311d3')]


def check(item):
    n,file,folder,count,driver,attempt,trace=item
    root,frames=Q/str(n),W/folder
    assert __debug__ and sha(P/file)==driver and sha(root/(folder+'-attempt.json'))==attempt
    assert n in q.scope_check(read(O/'status.json')) and not q.sibling_exists(n)
    assert sha(P/'native_square.py')==read(root/(folder+'-attempt.json'))['support']['native_square.py']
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
                assert sha(P/'verify_candidates175.py')==pin
                if not slot.clear(g):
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
    pin=sha(P/'verify_candidates175.py')
    if not sys.argv[1:]:
        print(pin,[check(item).exists() for item in PENDING])
    elif sys.argv[1:]==['--once',pin]:
        run(pin)
    else:
        raise SystemExit('Use default for checks or --once with the reviewed source digest')
