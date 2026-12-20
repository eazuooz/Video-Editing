"""Three modules on a dry bench. Cue progress and the 60 Hz lab clock are independent."""
import math
import raft150 as rig

MODEL=rig.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
MID=646
BASE=(345,735)
SLIDE,TURN,DROP=1,2,3
# Cue ranges over the same half second. Replays start from a fresh stand.
TRIALS=(((10,15),(11,30)),((15,10),(16,20),(17,30)),((25,15),(26,30)),
        ((33,10),(34,30)),((42,10),(43,30)),((52,15),(53,30)))
CLOCK={i:(0,0) for i in VIEWS}
for trial,end in zip(TRIALS,(11,20,29,38,47,56),strict=True):
    last=0
    for cue,k in trial:
        CLOCK[cue]=last,k
        last=k
    for cue in range(trial[-1][0]+1,end+1):
        CLOCK[cue]=last,last


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demonstration cue and integer review tick')
    a,b=CLOCK[i]
    return dict(id=i,view=VIEWS[i],tick=tick,clock=a+((b-a)*tick+30)//60)


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        a,b=CLOCK[i]
        for k in range(a+1,b):
            ticks.add(next(t for t in range(61) if pose(i,t)['clock']==k))
        if i in (5,9):
            ticks.update((15,45))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def motion(i):
    return DROP if i>=30 else TURN if 12<=i<21 else SLIDE


def camera(i):
    """Pixels per metre, target height/depth, projected unit y and z lengths."""
    if motion(i)==DROP:
        return 154,1.365,0,.8660254037844386,.5
    if motion(i)==TURN:
        return 130,2,0,0,1
    return 163,2,.75,0,1


def project(row,j,x,y,z):
    scale,cy,cz,h,d=camera(row['id'])
    return MID+scale*(x-1),BASE[j]-scale*((y-cy)*h+(z-cz)*d)


def configuration(row,j):
    if j not in (0,1):
        raise ValueError('Panel outside the bench')
    i,t=row['id'],row['tick']
    lower=j==1
    # Bits 1,2,4 indicate the joints AB,BC,AC. Tips are visual contact plates only.
    links=3 if (i>=30 or lower and i>=8) else 0
    if (41<=i<=47 and not lower) or i>=51:
        links-=2
    if lower and i>=49:
        links+=4
    held=i>=39 or lower and i>=31
    tips=(t/60 if i==5 else 1. if i<9 else (60-t)/60) if 5<=i<=9 and not links else 0.
    # Emphasis bits: 1 AB, 2 BC, 4 rear, 8 clamp, 16 blue. No propagation delay.
    focus=0
    if lower:
        focus={8:3,31:8,32:8,36:16,37:3,38:8,49:4,50:4,54:16,55:4,56:8}.get(i,0)
    elif i==40:
        focus=2
    return links,held,tips,focus


def state(row,j):
    i,k=row['id'],row['clock']
    mode=motion(i)
    links,held,tips,focus=configuration(row,j)
    edges=tuple(e for p,e in enumerate(rig.TRIANGLE) if links & (1<<p))
    anchor=0 if held else None
    data=rig.pose(k/60,edges,anchor,3 if mode==SLIDE else 0,math.pi if mode==TURN else 0)
    if mode==SLIDE:
        # Translate along z, across the line of centres. The straight rails
        # constrain yaw. The bench carries the weight through both horizontal tests.
        data=[[float(n),2.,round(r[0]-n,6),0.] for n,r in enumerate(data)]
    if mode==TURN:
        for r in data:
            r[1]=2.
    locked=sum(1<<n for n in range(3) if anchor in rig.connected(edges,n))
    fields=dict(zip(('x','y','z','angle'),(list(map(float,col)) for col in zip(*data)),strict=True))
    return dict(mode=mode,links=links,held=held,locked=locked,tips=tips,focus=focus,
                mass=len(rig.connected(edges,0)),
                height=1.85-1.45*min(k/10,1.) if mode==DROP else 1.85,
                distance=math.dist(data[0][:3],data[2][:3]),**fields)


def reading(row,j):
    p=state(row,j)
    if p['mode']==SLIDE:
        return p['z'][0]
    if p['mode']==TURN:
        return round(math.degrees(p['angle'][0]-p['angle'][2]),3)
    return 2-p['y'][2]
