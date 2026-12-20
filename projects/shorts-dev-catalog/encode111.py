"""Guarded pair encode of the measured, previewed concertina. Never publishes or registers an output."""
from pathlib import Path
import sys
import time
import assembly111 as preview
import edit111 as edit
from assembly111 import jobs
from series import P,W,disk,guard,read,sha
from flight111 import require

ROOT=edit.ROOT
QA=ROOT/'edition-c43c6b59b77797b14f8b'
STUDY=P/'trials/111-assembly-source.json'
STUDY_SHA='389dd7948f1d8bdf4222a373beadea9c43e2859d884886318981509b682f0f43'
COPY=P/'trials/111-copy-v1.json'
COPY_SHA='47ed784914dcd3702287cbb9a7ecd690b5bf6915ab2478650eedeeefbb0c7b2a'
WAIT=W/'encode111-wait.json'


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
                print(time.ctime(),'Encoding 111',QA,flush=True)
                edition.main('encode')
                require(checked(pin)==study and read(QA/'encoded.json')['frames']==5420,'Recheck edited clock')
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
