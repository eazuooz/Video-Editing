"""Finite catch-up for the two missing candidates and a disjoint local herd survey."""
from pathlib import Path
import sys
import time
import assembly100
import media_recovery113 as media
import survey
from series import D,P,Q,W,guard,read,sha,store

MEDIA_SHA='243b890fa724e5d4741483be41c5cc1c090c32f99bdd36e963e738dfa25ba458'
FLOCK_SHA='25443d3668f9e5bf9edec92594e36847ef30f134a5718cdcea478ad143986f6e'
STUDY=P/'trials/129-flock-study.json'
WAIT=W/'candidate-checks-wait.json'
WORKER=W/'candidate-checks-worker.json'
START=Q/'129/start-herd-survey-v1.json'


def herd():
    media.studies.inputs(129)
    assert sha(STUDY)==FLOCK_SHA
    doc=read(STUDY)
    assert not doc['selected'] and doc['localReviewOnly']
    assert sha(P/'survey.py')==doc['surveySource']
    assert sha(D/'game'/doc['query'])==doc['querySha']
    assert sha(D/'game'/doc['clip']/'evidence.json')==doc['evidence']
    for path in (P/'plans').glob('*.json'):
        for clip in read(path).get('gameShots',{}).values():
            if clip['clip']==doc['clip']:
                assert clip['start']>=184.9 or clip['end']<=166.5
    return doc['clip']


def pending(route):
    if not __debug__ or sha(media.SCRIPT)!=MEDIA_SHA:
        raise ValueError('Check the acquisition program')
    if route=='129':
        clip=herd()
        return not START.exists() and not any(START.parent.glob('survey-'+clip+'-*'))
    if any(f.exists()for f in media.records(route)):
        return False
    media.available(route,MEDIA_SHA)
    return True


def once(route,g):
    if route!='129':
        media.once(route,MEDIA_SHA)
        return
    task=g.SingleWorker(path=WORKER)
    task.acquire()
    try:
        clip=herd()
        if (not assembly100.permitted(g) or not pending(route) or g.busy_reason()
            or any(p!=WORKER for p in W.glob('*worker.json'))):
            return
        store(START,dict(driver=sha(Path(__file__)),study=FLOCK_SHA,at=time.time()))
        survey.game(129,clip,'166.5','184.9','0.3')
        file,=START.parent.glob('survey-'+clip+'-*.json')
        rec=read(file)
        assert len(rec['times'])==62 and sha(file.with_suffix('.jpg'))==rec['sheet']
    finally:
        task.close()


def run(key):
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        for route in ('129','113','115'):
            while assembly100.permitted(g):
                if sha(Path(__file__))!=key:
                    raise RuntimeError('Changed work list')
                if not pending(route):
                    break
                if not any((W/(k+'-wait.json')).exists() for k in
                           ('paired100','assembly103','voice106','retry-pilots','walk','recut100-load')) and assembly100.studies.idle(g):
                    try:
                        print(time.ctime(),route,flush=True)
                        once(route,g)
                    except (RuntimeError,ValueError,AssertionError,OSError) as error:
                        print(time.ctime(),route,type(error).__name__,flush=True)
                        if not pending(route):
                            break
                        if str(error) not in ('not-idle','await-idle-session'):
                            break
                    if not pending(route):
                        break
                time.sleep(17)
            else:
                return
    finally:
        wait.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        print('Pending',[(r,pending(r))for r in ('129','113','115')])
    elif len(sys.argv)==3 and sys.argv[1]=='--once' and sha(Path(__file__))==sys.argv[2]:
        run(sys.argv[2])
    else:
        raise SystemExit('No arguments or --once plus the source digest')
