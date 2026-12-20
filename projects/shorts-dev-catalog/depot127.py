"""Directed proximity queries and decision schedules for the depot. No timing estimates."""
from collections import defaultdict
from math import floor

RADIUS=4
PERIOD=6


def formation():
    return [(2*x+1,2*z+1) for z in range(25) for x in range(40)]


def cell(p):
    return floor(p[0]/RADIUS),floor(p[1]/RADIUS)


def measure(points,local):
    cells=defaultdict(list)
    for i,pos in enumerate(points):
        cells[cell(pos)].append(i)
    tested=[]
    found=[]
    for i,(x,z) in enumerate(points):
        u,v=cell((x,z))
        indices=(j for a in range(u-1,u+2) for b in range(v-1,v+2) for j in cells.get((a,b),())) if local else range(len(points))
        checks=0
        accepted=[]
        for j in indices:
            if i==j:continue
            checks+=1
            xx,zz=points[j]
            if (x-xx)**2+(z-zz)**2<=RADIUS**2:accepted.append(j)
        tested.append(checks)
        found.append(sorted(accepted))
    return tested,found


def schedule(tests,split):
    rows=[]
    for frame in range(PERIOD):
        group=[i for i in range(len(tests)) if frame==(i%PERIOD if split else 0)]
        rows.append(dict(decisions=len(group),distances=sum(tests[i] for i in group)))
    return rows


def report():
    points=formation()
    all_tests,a=measure(points,False)
    near,b=measure(points,True)
    assert a==b
    center=12*40+20
    return dict(count=len(points),radius=RADIUS,grid=[40,25],spacing=2,center=center,
                candidates=near[center],hits=b[center],allTests=sum(all_tests),
                localTests=sum(near),accepted=sum(map(len,b)),
                oneCell=len(points)*(len(points)-1),fps=60,period=PERIOD,
                simultaneous=schedule(near,False),staggered=schedule(near,True),
                emergency=dict(lastQuery=0,event=1,nextQuery=6,lateByFrames=5),
                includesGridBuild=False,measuredMilliseconds=False,gameInternals=False)


if __name__=='__main__':
    print(report())
