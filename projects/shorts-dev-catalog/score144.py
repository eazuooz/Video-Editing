"""Three aligned records of one 60 cm test car. Time in physical 60 Hz ticks."""
from functools import lru_cache
import blend144 as model

MODEL=model.report()
CASES=tuple(model.CASES)
VIEWS={i:i//3 for i in range(3,57)}
KEYS=tuple((i,60) for i in VIEWS)
BASE=(342,570,798)
MID=625
# Each cue has its own 0..60 preview phase. Shot resets deliberately replay
# the same incoming sample. The readout always refers to the experiment clock.
TIMES=(
    (0,2,4,6),(6,8,11,12),(12,14,16,18),
    (18,18,21,30),(30,30,30,30),(30,30,30,30),
    (27,28,29,30),(29,30,30,36),(36,40,42,54),
    (29,30,48,54),(48,51,59,60),(60,65,72,79),
    (60,64,65,79),(79,84,84,108),(30,31,32,33),
    (33,34,41,42),(42,45,49,54),(108,132,137,150))
PIVOTS={
    8:(11,12),9:(13,),14:(24,28,29),23:(29,30),26:(31,32,34),
    28:(41,),29:(43,48,53),31:(31,33,34,42),34:(54,58),
    37:tuple(range(66,72)),38:tuple(range(73,79)),
    41:tuple(range(66,79)),42:(80,83),44:(85,96,107),
    49:(35,39,40),51:(43,44),54:(114,124,130,131),55:(133,)
}


def camera(view):
    """Track centre X and native pixels / metre. One camera for all three."""
    if not 1<=view<=18:
        raise ValueError('Expected a road view')
    if view<=3:
        return -.08,337
    if view<=7:
        return .99,312
    if view==11:
        return 3.65,224
    if view in (12,13):
        return 4.33,249
    if view==14:
        return 5.44,266
    if view==18:
        return 7.32,261
    return 1.68,242


def trials(view):
    # Top, bottom. Every middle lane is the same independent reference.
    if view==7:
        return [0,0]
    if view==10:
        return [0,1]
    if view in (11,12):
        return [2,1]
    if view in (13,14):
        return [2,3]
    return [1,1]


def clock(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected a demo cue and integer review phase 0..60')
    a,b=TIMES[VIEWS[i]-1][i%3:i%3+2]
    return a+((b-a)*min(54,max(0,tick-3))+27)//54


def pose(i,tick):
    k=clock(i,tick)
    v=VIEWS[i]
    return dict(id=i,view=v,tick=tick,clock=k,trials=trials(v),bothA=10<=v<=14)


@lru_cache(None)
def state(trial,k):
    return model.frame(CASES[trial],k)


def road(row,j):
    """One displayed copy, with separate source for the gate and wall."""
    trial=row['trials'][int(j==2)]
    f=state(trial,row['clock'])
    if j==1:
        return f,None
    return f,f['clients']['A' if j==0 or row['bothA'] else 'B']


def centre(row,j):
    f,c=road(row,j)
    return c['displayX'] if c else f['reference']['x']


def project(row,j,x,y=0.,dz=0.):
    """Oblique, square pixel camera, X right, height and track depth up."""
    cx,scale=camera(row['view'])
    return MID+(x-cx)*scale,BASE[j]-(.6*y+.8*dz)*scale


def measure(row,j):
    """Meter below a lane. All endpoints are centres, except 5 and 6."""
    v,t,i=row['view'],row['clock'],row['id']
    f,c=road(row,j)
    x=centre(row,j)
    trial=row['trials'][int(j==2)]
    if v<=3:
        # The red striker is a timing prop. At t=12 its face touches x=-.30.
        return 7,-.30-.035*abs(t-12),-.30
    if j==1 and 4<=v<=6 and i<20:
        old=state(1,model.SENT)['reference']['x']
        # A stationary sample marker, then uncover the intervening distance.
        end=x
        if v==5:
            fraction=0 if i==15 else 1 if i==17 else min(1,max(0,(row['tick']-3)/54))
            end=old+(x-old)*fraction
        return 1,old,end
    if (v==7 and j==0 and t>=29) or (v==10 and j!=1 and 29<=t<=33):
        return 3,state(trial,29)['clients']['A']['displayX'],x
    if j!=1 and v in (12,13) and t>=65:
        return 4,state(trial,65)['clients']['A']['displayX'],x
    if j!=1 and (i==20 or 8<=v<=14):
        return 2,f['reference']['x'],x
    if 47<=i<=53:
        return 5,float(model.GATE),x+float(model.WIDTH)/2
    if v==18:
        return 6,float(model.WALL),x+float(model.WIDTH)/2
    return 0,0.,0.


def poses():
    rows=[]
    for i in VIEWS:
        ticks={0,30,60}
        for k in PIVOTS.get(i,()):
            ticks.add(next(t for t in range(61) if clock(i,t)==k))
        rows.extend(pose(i,t) for t in sorted(ticks))
    return rows
