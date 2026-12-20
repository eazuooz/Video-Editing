"""One finite capture run. No schedule, no production decisions and no delivery."""
import time
import sys
from pathlib import Path
import json
from series import R, P, W, Q, O, D, sha, read, disk, guard, approved
from production_scope import excluded
import vanfocus100
import pilot100
import gallery100
import ascent103

stem='van100-6a4dcae2b1c30bee'
source='3d34d15b3b56585259dff01c5cab38dbfb429c675ea37b2d0831b19aa6047224'
focus=Q/'100/focus-5d8df2ba5c791a28'
report=Q/'100'/(stem+'-review.json')
sibling=D.parents[1]/'shorts-dev-claude/v1/output'


def preflight(n):
    disk()
    controls=read(R/'shared/publishing/video-production-control.json')
    assert controls['endToEndReviewPolicy']['id']=='video-end-to-end-review-v1'
    assert read(P/'project.json')['slug']==P.name
    assert read(P/'queue.json')['catalogSha']==sha(R/'production/batches/shorts-game-dev-catalog-20261212/catalog.json')
    assert n in read(O/'status.json')['remaining'] and n not in excluded()
    assert not (sibling/f'{n:03}').exists()
    assert not (P.parent/f'shorts-dev-claude/records/{n:03}.json').exists()
    assert not (P/f'delivery/{n:03}.json').exists() and not (O/f'{n:03}/captioned.mp4').exists()
    assert not list(W.glob('*worker.json')), 'Confirm that the worker has finished before resuming'
    for name,value in pins.items():
        assert sha(P/name)==value, name


def wait(n,what):
    preflight(n)
    g=guard()
    for trial in range(1800):
        reason=g.busy_reason()
        if not reason and not g.LEASE.exists() and not (R/'unity/VideoEditing/Temp/UnityLockfile').exists():
            preflight(n)
            if not g.busy_reason():
                print(time.ctime(),what,'guard available',approved.headroom(),flush=True)
                return
        if not trial%30:
            print(time.ctime(),what,'waiting',approved.headroom(),flush=True)
        time.sleep(7)
    raise TimeoutError(what)


def run():
    assert sys.argv[1:]==['capture']
    preflight(100)
    rows=pilot100.frames('pilot')
    cfg=pilot100.inputs('pilot',rows,pilot100.file+'.txt')[0]
    assert cfg['source']==source and cfg['count']==239
    assert stem=='van100-'+pilot100.digest(json.dumps(cfg,sort_keys=True).encode())[:16]
    assert not focus.exists() and not report.exists()
    assert not list(W.glob(stem+'*')) and not (pilot100.editor/pilot100.file).exists()
    assert not list((Q/'100').glob('van100-*-attempt.json'))
    wait(100,'game detail')
    vanfocus100.preview(100)
    details=read(focus/'report.json')
    assert details['images']==96 and details['method']==sha(P/'vanfocus100.py')
    assert len(details['sheets'])==8 and all(sha(focus/(k+'.jpg'))==v for k,v in details['sheets'].items())
    wait(100,'Unity samples')
    assert not list(W.glob(stem+'*')) and not report.exists()
    assert not (pilot100.editor/pilot100.file).exists()
    folder,current=pilot100.capture('pilot',rows)
    assert folder==W/stem and current==cfg
    pilot100.review(folder,current,rows)
    if not read(report)['flags']:
        wait(100,'labelled samples')
        gallery100.inspect(stem)
    else:
        print('Review flags before continuing this episode',flush=True)
    wait(103,'flight observation')
    ascent103.survey()


if __name__=='__main__':
    inputs=P/'trials/100-observation-inputs.json'
    assert sha(inputs)=='eebe607e2197808f44d567bea7aea4bc68954954ebd0f33bc4457169de147659'
    pins=read(inputs)['inputs']
    task=guard().SingleWorker(path=W/'observe100-session.json')
    task.acquire()
    try:
        run()
    finally:
        task.close()
