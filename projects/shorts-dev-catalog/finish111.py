"""Serial, local inspection only. Keep the final ASR reader in its own reservation."""
from pathlib import Path
import sys
import time

import assembly106 as slot
import readback111 as mix
from series import P, Q, W, O, read, sha, guard, approved, disk
from verify103_terms import require

QA=mix.verify.QA
WAIT=W/'finish111-wait.json'
SOURCE={
    'assembly106.py':'92e79bd8c706b6917f858e55220f5e86e2785c9f9bf592f090d3bba89ac7ef14',
    'test_decode111.py':'786d1f981dd4147a0caf357c837ee3c0017e7a99717c2b9a16f268c14c2c5fd3',
    'readback111.py':'d0f48e5c130b88ec921f8d362aa09f015d8588d481f0f0dacc05ba9589f25f3d',
}
STEPS=[('encoded.json','decoded.json',mix.verify.verify),
       ('decoded.json','mix-readback/audit.json',mix.run)]


def authorized(pin):
    require(__debug__ and sha(Path(__file__))==pin and all(sha(P/k)==v for k,v in SOURCE.items()),
            'Changed inspection program')
    mix.sources()
    require(sha(QA/'preview-check.json')==mix.verify.PREVIEW and
            not (P/'delivery/111.json').exists() and not (O/'111').exists()
            and 111 in slot.base.queue.scope_check(read(O/'status.json'))
            and not slot.base.queue.sibling_exists(111), 'Check scope, preview or delivery')


def prior(qa,index):
    require(read(qa/'begin-encode.json')['preview']==mix.verify.PREVIEW and
            read(qa/'end-encode.json')==dict(start=sha(qa/'begin-encode.json'),
                                           encoded=sha(qa/'encoded.json')), 'Missing encode pair')
    if index==1:
        require(read(qa/'decode-checked.json')==dict(encoded=sha(qa/'encoded.json'),
                                                   decoded=sha(qa/'decoded.json')),
                'Review existing verification first')
    require(not (qa/'listen-24k.wav').exists() and not (qa/'listening-source.json').exists()
            and not (qa/'mix-readback').exists()
            and not (P/'voice-settings'/('111-final-'+qa.name.removeprefix('edition-')+'.json')).exists(),
            'Existing audio evidence')
    if index==0:
        require(not any(qa.glob('decoded*')) and not (qa/'decode-checked.json').exists(),
                'Inspect partial or completed decode')
    return sha(qa/STEPS[index][0])


def run(pin):
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for i,(name,out,execute) in enumerate(STEPS):
            while slot.base.permitted(g):
                if mix.verify.encode.WAIT.exists() or not slot.clear(g):
                    time.sleep(9)
                    continue
                authorized(pin)
                disk()
                key=prior(QA,i)
                if not slot.clear(g) or (i and approved.headroom()[0]<9216):
                    time.sleep(9)
                    continue
                # Both unchanged entry points take the shared singleton and resource lease.
                # A second outer *worker.json would block the independent sound check.
                print(time.ctime(),name,key,flush=True)
                try:
                    execute(key)
                except (ValueError,RuntimeError) as error:
                    if str(error) not in ('Existing editor or catalog job',
                                          'Resource status changed before launch',
                                          'Another finite native worker holds the singleton lock'):
                        raise
                    require(prior(QA,i)==key,'Stop on any new artifact')
                    time.sleep(17)
                    continue
                require(sha(QA/name)==key and (QA/out).is_file(),'Unexpected output')
                if i==0:
                    slot.base.write_once(QA/'decode-checked.json',dict(encoded=key,decoded=sha(QA/out)))
                print(time.ctime(),out,sha(QA/out),flush=True)
                break
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    pin=sha(Path(__file__))
    authorized(pin)
    if not sys.argv[1:]:
        print(pin,(QA/'end-encode.json').exists())
    elif sys.argv[1:]==['--once',pin]:
        run(pin)
    else:
        raise SystemExit('Read-only or --once with reviewed program digest')
