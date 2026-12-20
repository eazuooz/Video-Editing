"""Continue two independent studies after the current finite observations exit."""
import sys
import time
from series import W, Q, P, guard, read, sha
import observe100
import ascent103
import pilot103
import acquire106

parent = W/'observe100-session.json'


def follow():
    g=guard()
    assert sha(P/'observe100.py')=='4bb066be84db73d06282bd63874220d468cd0f999c32810694f1133893af0e2f'
    assert sha(P/'pilot103.py')=='0e2a8f776761fec510347d6dede4b2c2459e5c369e81a7501741523de554342c'
    assert sha(P/'acquire106.py')=='31597e574cf59ff984db618bea1a0b5855f59be3dff3cefc88e7e292a03b9a81'
    expected=sys.argv[1]
    assert len(expected)==64 and sha(parent)==expected
    prior=read(parent)
    assert g.ours(prior) and g.alive(prior)
    assert 'observe100.py' in ' '.join(g.psutil.Process(prior['pid']).cmdline())
    print(time.ctime(),'Awaiting current observation',prior['pid'],flush=True)
    deadline=time.monotonic()+6*3600
    while g.alive(prior):
        if time.monotonic()>=deadline:raise TimeoutError('Previous job still active')
        time.sleep(10)
    if parent.exists():raise RuntimeError('Check previous session before continuing')
    assert not list(W.glob('*worker.json'))
    inputs=P/'trials/100-observation-inputs.json'
    assert sha(inputs)=='eebe607e2197808f44d567bea7aea4bc68954954ebd0f33bc4457169de147659'
    observe100.pins=read(inputs)['inputs']
    observe100.preflight(103)
    survey=pilot103.survey
    if not survey.exists():
        # If 100 ended before the flight study, no part of it is repeated here.
        assert not survey.parent.exists(), 'Check incomplete flight observation'
        observe100.wait(103,'flight observation')
        ascent103.survey()
    assert read(survey)['method']==sha(P/'ascent103.py')
    assert len(read(survey)['pages'])==6
    assert not list(W.glob('sky103-b495f3a78cbf2635*'))
    assert not list((Q/'103').glob('sky103-*-attempt.json'))
    assert pilot103.prepare()[0]=='b495f3a78cbf2635'
    observe100.wait(103,'atmosphere and camera')
    assert pilot103.prepare()[0]=='b495f3a78cbf2635'
    pilot103.capture()
    problem=None
    try:
        pilot103.verify()
    except ValueError as error:
        problem=error
        print('Hold camera comparison for review',flush=True)
    observe100.wait(106,'independent gameplay')
    acquire106.acquire()
    if problem is not None:raise problem
    print(time.ctime(),'Observations ready for review',flush=True)


if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Supply the live observation identity')
    ticket=guard().SingleWorker(path=W/'follow103-session.json')
    ticket.acquire()
    try:
        follow()
    finally:
        ticket.close()
