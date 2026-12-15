"""Measure just one contact query, including the spatial table build, never rendering."""
import gc, platform, statistics, sys, time
from balls070 import room, candidates, reference, nearby
from series import P, Q, read, sha, store, reserve


def measure(discs):
    truth=reference(discs)
    queries={'all':lambda:reference(discs),'cells':lambda:nearby(discs,.5)}
    for _ in range(3):
        for f in queries.values():
            assert f()==truth
    runs=[]
    for k in range(32):
        # Alternate the first call on each repetition. Keep the raw timings.
        order=('cells','all') if k%2 else ('all','cells')
        trial={}
        for name in order:
            f=queries[name]
            start=time.perf_counter_ns()
            got=f()
            elapsed=time.perf_counter_ns()-start
            assert got==truth
            trial[name]=elapsed
            del got
        runs.append(trial)
    counts=dict(all=len(discs)*(len(discs)-1)//2,
                cells=sum(1 for _ in candidates(discs,.5)))
    median={k:statistics.median(r[k] for r in runs)/1e6 for k in queries}
    return dict(n=len(discs),coordinates=[[d.x,d.z,d.r] for d in discs],candidates=counts,
                exact=len(truth),measurementsNs=runs,matched=True,medianMs=median)


if __name__=='__main__':
    inputs=dict(source=sha(P/'balls070.py'),test=sha(P/'test_balls070.py'),
                study=sha(P/'trials/070-reference-listening.json'),driver=sha(P/'bench070.py'))
    path=Q/'070'/('benchmark-'+inputs['driver'][:16]+'.json')
    assert not path.exists()
    with reserve('measure-candidate-pairs-070'):
        assert not path.exists()
        print(platform.python_version())
        gc.collect()
        report=dict(inputs=inputs,sparse=measure(room()),crowded=measure(room(256,.18)),
            python=platform.python_version(),processor=platform.processor(),
            timer=time.get_clock_info('perf_counter').implementation,
            count=32,warmup=3,first='alternating',stat='median',cellWidth=.5,
            limits='Python on this PC, fixed 256 circles, rebuilding the dictionary, pairing and returning the contact set. Excludes visualization, scene updates, physics response and game code.')
        for record in (report['sparse'],report['crowded']):
            print(record['candidates'],record['exact'],record['medianMs'])
        store(path,report)
        print(path,sha(path))
