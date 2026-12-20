"""Two cargo trials per shot. Dialogue progress does not advance a real-time solver."""
from math import hypot
import rope156 as rig

MODEL=rig.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
MID=646
BASE=(345,735)
SCALE=70
# Continuous stretches. Entries are the initial clock and each cue's endpoint.
RUNS=(
    (3, 'manual','otherHook',(0,12,24,36)),
    (6, 'manual','otherHook',(0,0,24,55)),
    (9, 'early','manual',(0,6,18,32,36,48,62,66,76,107)),
    (18,'manual','late',(66,86,107,120)),
    (21,'manual','short',(0,0,0,0,10,45,55)),
    (27,'manual','reel',(0,6,18,32,42,58,66)),
    (33,'manual','auto',(0,0,0,0,0,0,6,44,96,122)),
    (42,'reel','rail',(0,6,24,36,42,55,66)),
    (48,'early','winding',(0,28,36,53)),
    (51,'early','manual',(0,8,16,28,32,36,76)))
CLOCK={}
TRIALS={}
# Hold outcomes in the latter part of the cue so a first contact, direction
# reversal or measured crossing is not a single picture before the next cut.
MOVE={12:36,15:38,17:38,20:36,32:42,41:26,47:38,49:32}
for first,top,bottom,points in RUNS:
    for i,pair in enumerate(zip(points,points[1:]),first):
        CLOCK[i]=pair
        TRIALS[i]=(top,bottom)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and review tick')
    a,b=CLOCK[i]
    span=MOVE.get(i,60)
    clock=a+((b-a)*min(tick,span)+span//2)//span
    return dict(id=i,view=VIEWS[i],tick=tick,clock=clock,trials=list(TRIALS[i]))


def camera(i):
    return -2.4 if i<=8 else 1.3


def project(row,j,x,y,z=0.):
    return (MID+(x-camera(row['id']))*SCALE,
            BASE[j]-SCALE*((y-2.10)*.99+z*.14106736))


def state(row,j):
    if j not in (0,1):
        raise ValueError('Panel out of range')
    name=row['trials'][j]
    r=rig.frame(name,row['clock'])
    drop=MODEL['cases'][name]['drop']
    speed=hypot(r['vx'],r['vy'])
    arrow=speed>.35 and row['clock']<=drop+3
    # dx,dy are a direction only. Do not use arrow length as a speed scale.
    return dict(name=name,drop=drop,dx=r['vx']/speed if arrow else 0.,
                dy=r['vy']/speed if arrow else 0.,arrow=arrow,
                crossed=r['phase']=='crossing',goal=33<=row['id']<=41,
                **{k:r[k] for k in ('x','y','vx','vy','pinX','pinV','length','lengthRate',
                                    'attached','justReleased','justCrossed','tension')})


def poses():
    rows=[]
    for i,(a,b) in CLOCK.items():
        ticks={0,30,60,MOVE.get(i,60)}
        key={6,36,45,46,55,56,66,109,110,111,120}
        for name in TRIALS[i]:
            key.update((MODEL['cases'][name]['drop'],rig.crossing(name)['firstTick']))
        if b>a:
            for k in range(a+1,b):
                if k%6==0 or any(abs(k-p)<=1 for p in key):
                    ticks.add(next(t for t in range(61) if pose(i,t)['clock']==k))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows
