"""Create the phone previews, mix and detailed contact sheets for the reviewed wave basin."""
import sys
import time
import assembly106 as jobs
import edit113_v2 as edit
from series import P,W,guard,read,sha,disk
from rush113 import require

WAIT=W/'assembly113v2-wait.json'
SOURCE=P/'trials/113-assembly-preflight-v2.json'
STEPS=(('preview','preview.json'),('mix','levels.json'),('inspection','inspection.json'))


def inventory():
    scripts=edit.cut.check_sources(113,edit.SCRIPTS)
    scripts.update({k:sha(P/k) for k in ('assembly113.py','assembly113_v2.py','assembly106.py','assembly103.py','series.py',
                    'run_remaining.py','queued_pilots.py','study_queue.py')})
    return dict(n=113,programs=scripts,voiceGate=sha(edit.GATE),timing=read(edit.STUDY)['timing'],
                capture=sha(edit.CAPTURE),game=edit.GAME_SHA,localReviewOnly=True,encoded=False,humanApproved=False)


def check(pin):
    require(__debug__ and sha(SOURCE)==pin and read(SOURCE)==inventory(),'Review preflight')
    require(sha(edit.CAPTURE)==edit.CAPTURE_SHA,'Changed tank')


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
        edition=None
        while jobs.base.permitted(g):
            if not jobs.clear(g):
                time.sleep(11)
                continue
            worker=g.SingleWorker(path=jobs.ACTIVE)
            worker.acquire()
            try:
                if not jobs.clear(g,True):
                    continue
                disk()
                check(pin)
                edition=edition or edit.cut.Edition(edit)
                qa=edition.qa
                require(not (qa/'encoded.json').exists(),'Check prior output')
                todo=next_stage(qa)
                if not todo:
                    return
                mode,file,start,finish,previous=todo
                if not jobs.clear(g,True):
                    continue
                jobs.base.write_once(start,dict(at=time.time(),preflight=pin,previous=previous))
                print(time.ctime(),mode,qa,flush=True)
                if mode=='mix':
                    edit.carry_mix(edition)
                else:
                    edition.main(mode)
                check(pin)
                jobs.base.write_once(finish,dict(start=sha(start),result=sha(file)))
                if not next_stage(qa):
                    print('Review before encoding',qa,sha(file),flush=True)
                    return
            finally:
                worker.close()
            time.sleep(3)
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        check(sha(SOURCE))
        print(sha(SOURCE))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Read only or --once with the reviewed hash')
