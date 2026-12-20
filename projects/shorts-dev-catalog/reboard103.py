"""Update the local board once after 106 capture evidence became available."""
from pathlib import Path
import sys
import time

import assembly103 as base
import run_remaining as queue
from series import O, P, W, guard, read, sha, disk

PINS={
    'trials/remaining98-programs.json':'8e9eaa602286fa35e74cbb046ef9c2a424b2029be2acf3f06344b16a63ce7a41',
    'trials/106-assembly-source-v1.json':'f33781373359c0684b199fe2e4a8ed7c508ccc1966b371e6e64e37ad6e1114ce',
    'trials/106-assembly-source.json':'f1c10959098f70f6a284c5b36f1fcd88236707efa893c62327eb9dad3f1b78a2',
    'delivery/103.json':'a417daee1fb7301c563a62f337504dd6d75994caab227214a254464a8a26be63',
    'dashboard.py':'7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0',
    'assembly103.py':'1a121c663ed631dcb2f2e1484c9874fbfcf85620b80ff728b002312d5c59d0c9',
    'study_queue.py':'6f9d38386e81d1ca2364170c138b6d207b44c301cfed8e65c9c1f9815fb1747a'
}
JOB=(103,'board.py','',PINS['delivery/103.json'])
WAIT=W/'reboard103-wait.json'
ACTIVE=W/'reboard103-worker.json'


def check():
    if not __debug__ or any(sha(P/k)!=v for k,v in PINS.items()):
        raise ValueError('Review new board inputs')
    prior=read(P/'trials/106-assembly-source-v1.json')
    new=read(P/'trials/106-assembly-source.json')
    assert new['preflight']==PINS['trials/106-assembly-source-v1.json']
    assert new['blindSha']==prior['audit'] and new['timing']['sha256']==prior['timing']
    assert all(new[k]==prior[k] for k in ('n','voice','voiceGate','plan'))
    assert all(sha(queue.Q/'106'/new[k]['path'])==new[k]['sha256'] for k in ('capture','panels','timing'))
    previous=[j for j in read(queue.state)['attempts'] if tuple(j['job'])==JOB]
    assert len(previous)==1 and previous[0]['status']=='inspect'
    assert JOB in queue.candidates(queue.scope_check(read(O/'status.json')))
    assert new['frames']==7875 and new['reviewed']==list(range(1,63))
    assert 106 in read(O/'status.json')['remaining'] and not queue.sibling_exists(106)
    return read(P/'trials/remaining98-programs.json')


def once(key):
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while base.permitted(g) and key==sha(Path(__file__)):
            if base.studies.idle(g):
                ticket=g.SingleWorker(path=ACTIVE)
                ticket.acquire()
                try:
                    pins=check()
                    if not any(p!=ACTIVE for p in W.glob('*worker.json')) and not g.busy_reason() and not g.LEASE.exists():
                        disk()
                        queue.run_stage(JOB,ticket,pins)
                        print('Board updated',sha(O/'review.html'),flush=True)
                        break
                finally:
                    ticket.close()
            time.sleep(14)
        else:
            return
    finally:
        wait.close()


if __name__=='__main__':
    key=sha(Path(__file__))
    if not sys.argv[1:]:
        print(key,len(check()))
    elif sys.argv[1:]==['--once',key]:
        check()
        once(key)
    else:
        raise SystemExit('Expected no arguments or --once with this file hash')
