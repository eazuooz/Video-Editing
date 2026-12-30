"""Verify the second basin edit and encode only the two local 113 masters."""
import sys
import time
from pathlib import Path

import assembly113_v2 as preview
from assembly113_v2 import jobs, edit
import run_remaining as queue
from series import D, P, W, O, R, read, sha, guard, disk
from rush113 import require

def canonical(path):
    storage = read(R/'shared/production-storage.json')
    project = Path('shorts-dev-catalog/v1')
    current = Path(storage['mediaRoot'])/project
    require(D == Path(storage['legacyMediaRoot'])/project and
            current == Path('E:/YamyamProduction')/project and D.resolve(strict=True)==current,
            'Unexpected catalog location')
    physical = path.resolve(strict=True)
    relative = path.relative_to(D if path.is_relative_to(D) else current)
    require(physical == current/relative and '..' not in relative.parts, 'Unexpected nested link')
    return physical


# Only the legacy records that compare to literal D: strings retain those aliases.
# Bind the readers with strict physical path checks to the migrated files.
for module, names in [(edit.clock.source, ('FIELD','PROOF')), (edit.rush, ('LOG','SOURCE')),
                      (edit.original, ('CAPTURE','W')), (edit.cut, ('W','A','Q'))]:
    for name in names:
        setattr(module, name, canonical(getattr(module, name)))
ROOT = canonical(edit.ROOT)
QA = ROOT/'edition-090636db876d5c40be9c'
COPY = P/'trials/113-copy-v1.json'
COPY_SHA = '22b7b33115d092aedbbcd4e0003efdeb1ce3d3fedd08b08f4708d0dca88c6d75'
PREFLIGHT = 'b087617bd8307729069d7b0dc631ad70e1ab4ae7a854c673810968c4412b0117'
NOTES = P/'trials/113-display-changes-v1.json'
WAIT = W/'encode113-wait.json'
STUDY = P/'trials/113-assembly-source.json'


def verify_edition():
    disk()
    preview.check(PREFLIGHT)
    require(preview.next_stage(QA) is None and sha(COPY)==COPY_SHA, 'Incomplete edit')
    s = read(O/'status.json')
    require(113 in queue.scope_check(s) and not queue.sibling_exists(113), 'New delivery or sibling')
    require(read(R/'shared/publishing/video-production-control.json')['shortsReferenceGameSwapPolicy']
            ['upgrade']['id']=='shorts-reference-upgrade-v1' and read(P/'project.json')['slug']==P.name,
            'Production scope changed')
    edition = edit.cut.Edition(edit)
    require(edition.qa==QA and edition.timeline['frames']==5906 and len(edition.captions())==54,
            'Wrong assembly')
    edition.preview_check()
    sheets = edition.check_inspection()
    levels = edition.verify_mix()
    old = read(NOTES)
    require(sha(QA/'levels.json')==old['levels']==edit.LEVELS and levels['mix']==old['originalMix']
            and old['listen'][0][0]==0 and old['listen'][-1][-1]==levels['frames']==4724800
            and all(a[1]==b[0] for a,b in zip(old['listen'],old['listen'][1:])) and old['heard'],
            'Mix not covered by prior listening')
    require(len(sheets['samples'])==526 and len(sheets['sheets'])==22 and
            set(i for i,_ in sheets['samples'])==set(range(1,55)), 'Sampling gaps')
    require(read(COPY)['gameSource']==edition.game['source'] and
            read(COPY)['plan']==edition.h and not edition.game['sourceAudio'] and
            len(edition.gameIndex)==569 and len(edition.engine)==641, 'Media mismatch')
    return edition


def details(edition):
    return dict(n=113, qa=QA.name, preflight=PREFLIGHT, copy=COPY_SHA, changes=sha(NOTES),
                plan=edition.h, frames=5906, voice=edit.clock.VOICE, voiceGate=edit.clock.GATE,
                capture=edit.CAPTURE_SHA, panels=edit.GAME_SHA, timing=edition.pins['timing'],
                **{key:sha(QA/(key+'.json')) for key in ('inputs','preview','levels','inspection')},
                localReviewOnly=True, humanApproved=False, encoded=False)


def checked(pin):
    review=edit.clock.source.pinned(QA/'preview-check.json',pin)
    edition=verify_edition()
    require(read(STUDY)==details(edition) and review['assembly']==sha(STUDY)
            and review['holds']==[] and review['sheets']==read(QA/'inspection.json')['sheets']
            and all(review[k]==read(STUDY)[k] for k in ('inputs','preview','levels','inspection','copy',
                                                        'encoded','humanApproved')),
            'Check preview and sound evidence')
    return edition


def launch(pin):
    started, ended=QA/'begin-encode.json', QA/'end-encode.json'
    edition=checked(pin)
    def untouched():
        require(not any(p.exists() for p in (started,ended,QA/'encoded.json')) and
                not any(edition.dest.glob('*.mp4')), 'Inspect existing output before any restart')
    untouched()
    g=guard()
    session=g.SingleWorker(path=queue.session)
    session.acquire()
    try:
        state=read(queue.state)
        require(not state.get('job') and state['mode']=='waiting-for-verified-inputs', 'Other queue active')
        session.update(episode=113,stage='encode113.py')
        ticket=g.SingleWorker(path=WAIT)
        ticket.acquire()
        try:
            while jobs.base.permitted(g):
                if preview.WAIT.exists() or not jobs.clear(g):
                    print(time.ctime(),'Waiting',g.busy_reason() or 'shared worker',flush=True)
                    time.sleep(17)
                    continue
                worker=g.SingleWorker(path=jobs.ACTIVE)
                worker.acquire()
                try:
                    if not jobs.clear(g,True):
                        continue
                    edition=checked(pin)
                    untouched()
                    if not jobs.clear(g,True):
                        continue
                    jobs.base.write_once(started,dict(at=time.time(),preview=pin,assembly=sha(STUDY),
                                                     controller=sha(Path(__file__))))
                    print(time.ctime(),'Encoding 113',QA,flush=True)
                    edition.main('encode')
                    record=read(QA/'encoded.json')
                    require(record['frames']==5906 and record['inputs']==sha(QA/'inputs.json') and
                            all(sha(edition.dest/k)==v for k,v in record['files'].items()),
                            'Recheck the pair')
                    jobs.base.write_once(ended,dict(start=sha(started),encoded=sha(QA/'encoded.json')))
                    print('Inspect both masters',sha(QA/'encoded.json'),flush=True)
                    return
                finally:
                    worker.close()
            raise RuntimeError('Check session')
        finally:
            ticket.close()
    finally:
        session.close()


if __name__=='__main__':
    if not sys.argv[1:]:
        print(details(verify_edition()))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        launch(sys.argv[2])
    else:
        raise SystemExit('Check only or --once and reviewed preview hash')
