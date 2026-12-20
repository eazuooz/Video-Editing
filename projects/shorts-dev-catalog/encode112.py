"""Guarded pair encode of the measured, previewed mine. Never publishes or registers an output."""
from pathlib import Path
import sys
import time
import assembly112 as preview
import edit112 as edit
from assembly112 import jobs
from series import P,W,disk,guard,read,sha
from flight112 import require

ROOT=edit.ROOT
QA=ROOT/'edition-dbae24a65d18297ce1e9'
STUDY=P/'trials/112-assembly-source.json'
STUDY_SHA='7445513a4a7380d7e853a0aeb338716d6e891f78143cd5773665d7ad04f07be1'
COPY=P/'trials/112-copy-v1.json'
COPY_SHA='7ed05989caca8d3de2e2f58f148c010f5314e647d1fd4a99f107b85da8f642f6'
WAIT=W/'encode112-wait.json'


def checked(pin):
    study=edit.f.checked(STUDY,STUDY_SHA)
    preview.check(study['preflight'])
    review=edit.f.checked(QA/'preview-check.json',pin)
    require(study['qa']==QA.name and study['inputs']==sha(QA/'inputs.json') and sha(COPY)==COPY_SHA
            and all(sha(ROOT/study[k]['path'])==study[k]['sha256'] for k in ('timing','capture','panels'))
            and preview.next_stage(QA) is None,'Verify edition first')
    require(not review['humanApproved'] and review['encoded'] is False and not review['holds']
            and review['assembly']==STUDY_SHA and review['copy']==COPY_SHA and review['rawMixHeard']
            and review['sheets']==read(QA/'inspection.json')['sheets']
            and all(review[k]==sha(QA/(k+'.json')) for k in ('inputs','preview','levels','inspection')),
            'Review music, markers and subtitles before rendering')
    return study


def launch(pin):
    study=checked(pin)
    started=QA/'begin-encode.json'
    ended=QA/'end-encode.json'
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        edition=None
        while jobs.base.permitted(g):
            if preview.WAIT.exists() or not jobs.clear(g):
                time.sleep(9)
                continue
            worker=g.SingleWorker(path=jobs.ACTIVE)
            worker.acquire()
            try:
                if not jobs.clear(g,True):
                    continue
                disk()
                edition=edition or edit.cut.Edition(edit)
                require(edition.qa==QA and not any(path.exists()for path in (started,ended,QA/'encoded.json'))
                        and not any(edition.dest.glob('*.mp4')) and checked(pin)==study,'Inspect previous encode')
                edition.preview_check()
                edition.check_inspection()
                edition.verify_mix()
                if not jobs.clear(g,True):
                    continue
                jobs.base.write_once(started,dict(at=time.time(),preview=pin,assembly=STUDY_SHA,
                                                 controller=sha(Path(__file__))))
                print(time.ctime(),'Encoding 112',QA,flush=True)
                edition.main('encode')
                require(checked(pin)==study and read(QA/'encoded.json')['frames']==6340,'Recheck edited clock')
                jobs.base.write_once(ended,dict(start=sha(started),encoded=sha(QA/'encoded.json')))
                print('Inspect both masters',sha(QA/'encoded.json'),flush=True)
                return
            finally:
                worker.close()
        raise RuntimeError('Check pause')
    finally:
        ticket.close()


if __name__=='__main__':
    pin=sha(QA/'preview-check.json')
    if sys.argv[1:]==['--once',pin]:
        launch(pin)
    elif not sys.argv[1:]:
        print(pin,checked(pin)['frames'])
    else:
        raise SystemExit('Omit arguments or supply --once and the preview review hash')
