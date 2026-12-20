"""Wait for verified game panels. Build a preview, audio master and inspection sheets, once."""
import sys
import time

import assembly106 as earlier
import edit110 as edit
from series import O,P,Q,W,guard,read,sha,disk
from flight110 import require

ROOT=Q/'110'
WAIT=W/'assembly110-wait.json'
RECEIPT=ROOT/'rush110-f6d2998d73a8-ede012b70153.json'
SOURCE=P/'trials/110-assembly-preflight.json'
STEPS=(('preview','preview.json'),('mix','levels.json'),('inspection','inspection.json'))


def inventory():
    scripts=edit.cut.check_sources(110,edit.SCRIPTS)
    scripts.update({k:sha(P/k) for k in ('assembly110.py','test_assembly110.py','assembly106.py',
                    'assembly103.py','series.py','run_remaining.py','queued_pilots.py','study_queue.py')})
    return dict(n=110,programs=scripts,voiceGate=sha(edit.GATE),timing=read(edit.GATE)['timing'],
                capture=sha(edit.CAPTURE),expectedReceipt=RECEIPT.name,localReviewOnly=True,
                encoded=False,humanApproved=False,publicUseConfirmed=False)


def check(pin):
    require(__debug__ and sha(SOURCE)==pin and read(SOURCE)==inventory(),'Review the preflight inputs')
    require(sha(edit.CAPTURE)==edit.CAPTURE_SHA and not (O/'110').exists(),'Changed capture or output')


def next_stage(qa):
    previous=sha(qa/'inputs.json')
    for i,(mode,item) in enumerate(STEPS):
        file=qa/item
        start=qa/(mode+'-start.json')
        finish=qa/(mode+'-finish.json')
        if not finish.exists():
            require(not file.exists() and not start.exists() and
                    not any((qa/k).exists() for _,k in STEPS[i+1:]),'Inspect unfinished preview operation')
            return mode,file,start,finish,previous
        require(read(start)['previous']==previous and read(start)['preflight']==sha(SOURCE)
                and read(finish)==dict(start=sha(start),result=sha(file)),'Altered preview history')
        previous=sha(file)


def once(pin):
    check(pin)
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        while earlier.base.permitted(g):
            if not RECEIPT.is_file() or any(W.glob('*106*-wait.json')) or not earlier.clear(g):
                time.sleep(13)
                continue
            worker=g.SingleWorker(path=earlier.ACTIVE)
            worker.acquire()
            try:
                if not earlier.clear(g,True):
                    continue
                disk()
                check(pin)
                edition=edit.cut.Edition(edit)
                qa=edition.qa
                require(sha(RECEIPT)==edition.pins['panels'] and not (qa/'encoded.json').exists(),
                        'Verify panels or previous encoding')
                todo=next_stage(qa)
                if not todo:
                    return
                mode,file,start,finish,previous=todo
                if not earlier.clear(g,True) or any(W.glob('*106*-wait.json')):
                    continue
                earlier.base.write_once(start,dict(at=time.time(),preflight=pin,previous=previous))
                print(time.ctime(),mode,qa,flush=True)
                edition.main(mode)
                check(pin)
                earlier.base.write_once(finish,dict(start=sha(start),result=sha(file)))
                if not next_stage(qa):
                    print('Review before encoding',qa,sha(file),flush=True)
                    return
            finally:
                worker.close()
            time.sleep(5)
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        print(sha(SOURCE),RECEIPT.is_file())
        check(sha(SOURCE))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Read-only or --once with a checked preflight digest')
