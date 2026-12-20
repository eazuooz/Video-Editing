"""Finish the reviewed ARC cut locally, stopping at the decoded audio audit."""
from pathlib import Path
import subprocess
import sys
import time

import assembly106 as assembly
import readback106 as final_audio
from series import P, R, W, O, approved, read, sha, guard
from verify103_terms import require

WAIT = W/'paired106-wait.json'
PLAN = 'bd969289f6839c4220f4be3b400891da91ce75b3f47fb52647c2e36f10e78e2b'
STAGES = (('focus106.py','encode','encoded.json'),
          ('verify106.py','--verify','decoded.json'),
          ('readback106.py','--mix','mix-readback/audit.json'))


def review(doc,job,digests):
    require(doc['n']==106 and job['plan']==doc['plan']==PLAN and doc['frames']==job['frames']
            and all(doc[k]==v for k,v in digests.items()), 'Wrong edition or receipt')
    require(doc['reviewed']==list(range(1,63)) and doc['holds']==[]
            and doc['humanApproved'] is doc['encoded'] is False
            and doc['localReviewOnly'] is True and doc['notes'] and doc['mixListening'] is True,
            'Finish the 62-cue visual and audible preview first')


def checked(signature):
    require(__debug__, 'Use source checks')
    final_audio.sources()
    key=sha(assembly.SOURCE)
    job=assembly.checked(key)
    edit=final_audio.verify.edit
    qa,=(p for p in assembly.ROOT.glob('edition-*') if p!=edit.FIRST)
    require(sha(qa/'preview-check.json')==signature, 'Check question revision first')
    current=assembly.cut.Edition(edit)
    require(current.qa==qa and current.timeline==job and sha(edit.FIRST/'inspection.json')==edit.INSPECTION
            and current.check_inspection()['previousInspection']==edit.INSPECTION
            and current.verify_mix()==read(edit.FIRST/'levels.json'), 'Changed edition or original mix')
    current.preview_check()
    files={k:sha(qa/(k+'.json')) for k in ('inputs','preview','levels','inspection')}
    files.update(assembly=key,voiceGate=sha(assembly.edit.GATE),driver=sha(Path(__file__)),
                 readback=sha(P/'readback106.py'),test=sha(P/'test_paired106.py'))
    receipt=qa/'preview-check.json'
    require(sha(receipt)==signature and not (P/'delivery/106.json').exists()
            and not (O/'106').exists() and 106 in assembly.base.queue.scope_check(read(O/'status.json'))
            and not assembly.base.queue.sibling_exists(106),'Review changed or another cut exists')
    review(read(receipt),job,files)
    return qa,job


def arguments(index,prior):
    script,mode,_=STAGES[index]
    args=[sys.executable,'-B','-u','-X','utf8',P/script,mode]
    if index:
        args.append(sha(prior))
    return args


def clean(qa,index):
    key=qa.name.removeprefix('edition-')
    if index==0:
        require(not any((W/('edition106-'+key)).glob('*.mp4')), 'Inspect partial encode')
    if index==2:
        require(not any((qa/k).exists() for k in ('listen-24k.wav','listening-source.json','mix-readback'))
                and not (P/'voice-settings'/('106-final-'+key+'.json')).exists(), 'Inspect partial readback')
    require(not any((qa/c[2]).exists() for c in STAGES[index:]), 'Inspect existing outputs')


def run_stage(qa,index,signature,worker,g):
    prior=qa/(STAGES[index-1][2] if index else 'preview-check.json')
    path=qa/STAGES[index][2]
    marker=qa/f'pair-{index}-started.json'
    done=qa/f'pair-{index}-finished.json'
    record=dict(preview=signature,input=sha(prior),program=sha(P/STAGES[index][0]))
    if done.exists():
        require(read(marker)['inputs']==record and read(done)==dict(start=sha(marker),output=sha(path)),
                'Changed completed step')
        return True
    require(not marker.exists(),'Inspect interrupted step')
    clean(qa,index)
    args=arguments(index,prior)
    if not assembly.clear(g,True) or (index==2 and approved.headroom()[0]<9216):
        return False
    assembly.base.write_once(marker,dict(inputs=record,at=time.time()))
    child=subprocess.Popen(args,cwd=R,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        worker.update(child=g.identity(child.pid),step=index)
    finally:
        code=child.wait()
    worker.update(child=None)
    require(code==0 and sha(prior)==record['input'] and sha(P/STAGES[index][0])==record['program']
            and sha(qa/'preview-check.json')==signature, 'Check child output')
    assembly.base.write_once(done,dict(start=sha(marker),output=sha(path)))
    print(time.ctime(),path,sha(path),flush=True)
    return True


def once(signature):
    qa,job=checked(signature)
    g=guard()
    ticket=g.SingleWorker(path=WAIT)
    ticket.acquire()
    try:
        for index in range(len(STAGES)):
            while assembly.base.permitted(g):
                if not assembly.WAIT.exists() and assembly.clear(g):
                    # Reuse the assembly slot, including its post-claim checks.
                    worker=g.SingleWorker(path=assembly.ACTIVE)
                    worker.acquire()
                    try:
                        if assembly.clear(g,True):
                            require(checked(signature)==(qa,job),'Cut changed')
                            if run_stage(qa,index,signature,worker,g):
                                break
                    finally:
                        worker.close()
                time.sleep(12)
            else:
                return
    finally:
        ticket.close()


if __name__=='__main__':
    if len(sys.argv)==1:
        final_audio.sources()
        print('106 final review receipts',len(list(assembly.ROOT.glob('edition-*/preview-check.json'))))
    elif len(sys.argv)==3 and sys.argv[1]=='--once':
        once(sys.argv[2])
    else:
        raise SystemExit('Use --once with the reviewed preview-check.json SHA-256')
