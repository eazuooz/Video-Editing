"""Update the local board once using 103's recorded film inputs, then test both routes to 100."""
from pathlib import Path
import sys
import time

import localview
import run_remaining as queue
from series import O, P, W, guard, read, sha, disk

PINS={
    'trials/remaining98-programs.json':'8e9eaa602286fa35e74cbb046ef9c2a424b2029be2acf3f06344b16a63ce7a41',
    'trials/103-assembly-source-v1.json':'569b8ec8aefbedceb4882bba7198b1cea2a579ea22131bfbf18b261f5cce32a2',
    'trials/103-assembly-source.json':'dcb6e0cf217f23b25568b30edc000fd8a5af31634c6493ea0f24e8e9e51f20a8',
    'delivery/100.json':'cdad941830419e3e2589e2b33e695171558b9b4769e5ef273f3e14b2be650dcf',
    'dashboard.py':'7911bdbdd90507d46fc3ee28207ad85288bf9ea510ceb6d542daf94bfe2e7ab0',
    'localview.py':'469409f6ef674cf7add1fb578ed83fffda086cc43a15f040d281945f61d4f091'
}
JOB=(100,'board.py','',PINS['delivery/100.json'])
WAIT=W/'reboard100-wait.json'
ACTIVE=W/'reboard100-worker.json'


def check():
    if not __debug__ or any(sha(P/k)!=v for k,v in PINS.items()):
        raise ValueError('Review new board inputs')
    prior=read(P/'trials/103-assembly-source-v1.json')
    new=read(P/'trials/103-assembly-source.json')
    assert new['preflight']==PINS['trials/103-assembly-source-v1.json']
    assert new['blindSha']==prior['audit'] and new['timing']['sha256']==prior['timing']
    assert all(new[k]==prior[k] for k in ('n','voice','voiceGate','plan'))
    assert all(sha(queue.Q/'103'/new[k]['path'])==new[k]['sha256'] for k in ('capture','panels','timing'))
    previous=[j for j in read(queue.state)['attempts'] if tuple(j['job'])==JOB]
    assert len(previous)==1 and previous[0]['status']=='inspect'
    assert JOB in queue.candidates(queue.scope_check(read(O/'status.json')))
    assert not localview.WAIT.exists() and not (W/'staged100-wait.json').exists()
    return read(P/'trials/remaining98-programs.json')


def once(key):
    g=guard()
    wait=g.SingleWorker(path=WAIT)
    wait.acquire()
    try:
        while localview.stage.assembly.permitted(g) and key==sha(Path(__file__)):
            if localview.stage.assembly.studies.idle(g):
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
        assert localview.ready()
        localview.once(PINS['localview.py'])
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
