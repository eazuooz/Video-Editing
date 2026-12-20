"""Inspect the second, distinct water candidate after a documented partial transfer.
Only the reviewed public metadata and silent source may enter the survey.
The first download, including the incomplete media, is read-only.
"""
from pathlib import Path
import sys
import time
import assembly106 as slot
import media_recovery113 as media
from series import O,P,Q,R,W,disk,guard,read,reserve,sha
from media_recovery113 import require

ALT='113-alt'
DRIVER='243b890fa724e5d4741483be41c5cc1c090c32f99bdd36e963e738dfa25ba458'
PRIMARY=media.GAME/'GqMVf_Q5nNE'
PART=PRIMARY/'game-avc-299.mp4.part'
CANDIDATE=media.GAME/'RXNSOx_heI4'
WAIT=W/'second113-wait.json'
START,RESULT=media.records('113')
PINS={
    START:'55fe3748779818bf7291d0e1c6cfd3cfe282a89898c56cbcbce17ac0d88d5778',
    RESULT:'4eec5546b5cab9a425660debc59851993be7e3251122fdb93785615b02b93ac8',
    P/'drafts/113-story-v1.json':'f79e40e159a7083f16e2b26fdf19032f596c8ae393a25f7943413dadc2491535',
    Q/'leads/113/RXNSOx_heI4.json':'3b311c66e6cf6cc920ae4a5270b6152cad85db9abe0b48c9c11b7f579a2a0ae4',
    media.SCRIPT:DRIVER,
    P/'assembly106.py':'92e79bd8c706b6917f858e55220f5e86e2785c9f9bf592f090d3bba89ac7ef14',
}


def original():
    require(all(sha(k)==v for k,v in PINS.items()),'different-history')
    require(read(START)['driver']==DRIVER and read(RESULT)==dict(start=sha(START),status='hold',
            phase='transfer',reason='http-403'),'different-attempt')
    require(PRIMARY.resolve()==PRIMARY and PART.resolve()==PART and list(PRIMARY.iterdir())==[PART]
            and PART.stat().st_size==30764747
            and sha(PART)=='9e7aa32eddedb07b3d979fcbdd405ca6dc385649d53d647332ad6e1b9df7c29d',
            'review-primary-inventory')


def preflight():
    original()
    n=113
    require(n in media.queue.scope_check(read(O/'status.json')) and not media.queue.sibling_exists(n),
            'check-scope')
    require(not any(p.exists() for p in (*media.records(ALT),Q/'113/second-source.json',O/'113',P/'plans/113.json',
            P/'delivery/113.json',CANDIDATE)) and CANDIDATE.resolve()==CANDIDATE
            and not list((Q/'113').glob('survey-RXNSOx_heI4-*')), 'inspect-second-source')
    lead=media.local(ALT)
    require(lead['id']==CANDIDATE.name and lead['id']!=read(START)['id']
            and read(P/'drafts/113-story-v1.json')['gameHold']['candidates']==[PRIMARY.name,CANDIDATE.name],
            'lead-changed')
    return lead


def once(pin):
    lead=preflight()
    media.studies.inputs(113)
    g=guard()
    waiter=g.SingleWorker(path=WAIT)
    waiter.acquire()
    try:
        while slot.base.permitted(g):
            if (not slot.clear(g) or not media.assembly100.studies.idle(g)
                    or any((W/(k+'-wait.json')).exists() for k in
                           ('recut100-load','paired100','assembly103','voice106'))
                    or (W/'finish111-wait.json').exists()):
                time.sleep(14)
                continue
            worker=g.SingleWorker(path=media.WORKER)
            worker.acquire()
            try:
                if (any(p!=media.WORKER for p in W.glob('*worker.json'))
                        or any(p!=media.queue.session for p in W.glob('*-session.json'))
                        or (R/'unity/VideoEditing/Temp/UnityLockfile').exists()
                        or read(media.queue.session)['child'] is not None or g.LEASE.exists()
                        or g.busy_reason()):
                    time.sleep(1)
                    continue
                disk()
                with reserve('media-avc-'+ALT):
                    require(slot.base.permitted(g) and sha(Path(__file__))==pin and preflight()==lead,
                            'check-inputs')
                    media.create(Q/'113/second-source.json',dict(controller=pin,driver=DRIVER,
                        prior=sha(RESULT),alternate=CANDIDATE.name,lead=PINS[Q/'leads/113/RXNSOx_heI4.json'],
                        localReviewOnly=True,selected=False,publicUseConfirmed=False))
                    media.acquisition(ALT,DRIVER,lead,g)
                    original()
                    return
            finally:
                worker.close()
    finally:
        waiter.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        print(key,preflight()['id'])
    elif sys.argv[1:]==['--once',key]:
        once(key)
    else:
        raise SystemExit('Inspect first, or --once with the driver digest')
