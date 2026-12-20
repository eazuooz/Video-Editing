"""Episode 153. Laboratory clock, 60 Hz. The review tick only indexes the dialogue."""
import cover153 as model

MODEL=model.report()
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
REAR,SIDE,SECTION=0,1,2
MID=646
BASE=(345,735)
# Interpolated cue endpoints. A repeated time freezes the physical state.
TRIALS=((15,20,0,28),(24,28,0,28),(42,49,18,28),(54,55,18,28))
CLOCK={i:(0,0) for i in VIEWS}
for start,values in (
    (15,(0,18,24,24,24,24,28)),
    (24,(0,17,20,20,25,28,28,28,28,28)),
    (33,(18,)*10+(20,21,21,21,21,21,25,28,28,28,28,28)),
    (54,(18,20,28,28))):
    for i,pair in enumerate(zip(values,values[1:]),start):
        CLOCK[i]=pair


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Unknown cue or review tick')
    a,b=CLOCK[i]
    return dict(id=i,view=VIEWS[i],tick=tick,clock=a+((b-a)*tick+30)//60)


def poses():
    rows=[]
    for i,(a,b) in CLOCK.items():
        ticks={0,30,60}
        for k in range(a+1,b):
            ticks.add(next(t for t in range(61) if pose(i,t)['clock']==k))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows


def setup(row,j):
    if j not in (0,1):
        raise ValueError('Panel out of bounds')
    i=row['id']
    edge=33<=i<=53
    camera=SECTION if 35<=i<=53 else REAR if j==0 and (i<=20 or edge) else SIDE
    active=6<=i<=9 or edge or (j==1 and i>=23)
    return camera,active,(.33,.36)[j] if edge else 0.


def state(row,j):
    camera,active,x=setup(row,j)
    data=model.frame(row['clock'],x=x,collides=active,view='rear' if camera==REAR else 'side')
    # The horizontal section omits the upper half of the sign. A real camera
    # looking down on the complete robot would not see this cut.
    hit=data['paint']
    ready=row['id']>=11
    z=data['ball'][2]
    target={'body':1,'sign':2}[hit['target']] if hit else 0
    return dict(camera=camera,active=active,ready=ready,x=x,z=z,target=target,
                first=hit['firstTick'] if hit else -1,at=hit['timeTicks'] if hit else -1.,
                px=hit['point'][0] if hit else 0.,pz=hit['point'][2] if hit else 0.,
                blocked=ready and camera!=SECTION and data['centerBlockedBy']=='sign',
                justHit=data['justHit'])


def scale(camera):
    return 960 if camera==SECTION else 168


def project(camera,j,x,y,z):
    if camera==SECTION:
        u,v=z+.255,.30-x
    else:
        u,v,_=model.project((x,y,z),'side' if camera==SIDE else 'rear')
        if camera==SIDE:
            u+=.48
        v-=1.08
    return MID+scale(camera)*u,BASE[j]-scale(camera)*v


def centre(row,j):
    p=state(row,j)
    return project(p['camera'],j,p['x'],1.1,p['z'])


def emphasis(i):
    """Presentation only. Never applied to world positions or collision tests."""
    return dict(meter=30<=i<=32,centres=39<=i<=47,radius=41<=i<=47,gap=45<=i<=47)
