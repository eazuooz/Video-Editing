"""Same cloth topology for every 60 Hz arm test. Additional bench controls use screen units."""
from math import hypot
import elbow165 as model

VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)+((5,30),(9,30),(22,30),(25,30),(31,30),(37,30),(40,29),(40,30),
                                   (44,30),(46,30),(49,30),(55,30))
# Indices in elbow165.CASES. The face, knee and module illustrations are separate apparatus.
MODES=((1,),(1,),(2,),(),(),(),(0,),(0,),(3,),(3,),(3,),(4,),(4,),(3,5),(3,5),(),(),(1,))
CLOCK=((0,0,0,60),(60,60,60,60),(0,60,60,60),
       (0,30,60,60),(0,0,30,60),(0,20,40,60),
       (0,60,60,60),(60,60,0,0),(0,0,0,0),
       (0,0,60,60),(0,0,60,60),(0,0,60,60),
       (60,60,60,60),(0,0,0,30),(30,30,60,60),
       (0,0,60,60),(0,0,60,60),(0,0,45,60))


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected demonstration cue and phase 0..60')
    v=VIEWS[i]
    a,b=CLOCK[v-1][i%3:i%3+2]
    clock=a+((b-a)*tick+30)//60
    modes=list(MODES[v-1])
    if i==41 or i==40 and tick>=30:
        modes=[3]
    return dict(id=i,view=v,tick=tick,clock=clock,modes=modes,
                sleeve=v in (8,9,10,11,12,13,14,15,18),
                pair=1 if i==29 or v==10 else 2 if v in (11,12,13) else 0)


def poses():
    out=[]
    for i in VIEWS:
        times={0,30,60}
        if i in (5,9,12,13,16,17,18,19,20,22,25,31,34,37,44,46,49,52,55,56):
            times.update((1,15,45,59))
        if i in (40,52):
            times.update((29,31))
        if i==37:
            times.add(8)  # The loose edge shortens slightly before stretching.
        out.extend(pose(i,t) for t in sorted(times))
    return out


def camera(view,j):
    if view in (1,2,3,18):
        return 195.,420.,8.8
    if view in (7,8):
        return 228.,803.,7.
    if view in (14,15):
        return 72.+530*j,655.,5.
    return 166.,662.,9.


def controls(v,k):
    def ease(t):
        u=max(0.,min(1.,t))
        return u*u*(3-2*u)
    if v in (4,5,6):
        h=240.
        brow=smile=0.
        if v==4:
            h=240-90*ease(k/30)+140*ease((k-30)/30)
        elif v==5:
            brow=30*ease(k/30)
            smile=46*ease((k-30)/30)
        else:
            h=240-90*ease(k/20)
            brow=30*ease((k-20)/20)
            smile=46*ease((k-40)/20)
        return [h,brow,smile]
    if v==16:
        x=504+170*ease(k/60)
        return [x,543.,hypot(x-398,216)]
    if v==17:
        return [56*(1-ease(k/30)),68*(1-ease((k-30)/30))]
    return []


def expected(row):
    if row!=pose(row['id'],row['tick']):
        raise ValueError('Unknown control or assignment')
    v,t=row['view'],row['clock']
    arms=[]
    for j,mode in enumerate(row['modes']):
        f=model.frame(model.CASES[mode],t)
        x,y,s=camera(v,j)
        def flatten(points):
            return [a for p in points for a in p]
        joints=[f[k] for k in ('shoulder','elbow','hand')]
        dots=[f['vertices'][n] for n in (model.SEAM if row['pair']==1 else model.EDGE)] if row['pair'] else []
        arms.append(dict(lift=f['lift'],bend=f['bend'],miss=f['miss'] or 0.,
                         seam=f['seamSpan'],cuff=f['cuffEdge'],joints=flatten(joints),
                         vertices=flatten(f['vertices']),weights=f['lowerWeights'],
                         screen=flatten((x+s*a,y-s*b) for a,b,_ in joints+dots)))
    return dict(arms=arms,controls=controls(v,t))
