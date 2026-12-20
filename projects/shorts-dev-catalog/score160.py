"""Side-on camping line. Cue progress, motion ticks and solver stages have different units."""
from math import hypot
import line160 as model

MODEL=model.report()
BASE=(345,735)
VIEWS={i:i//3 for i in range(3,57)}
TRIALS=(
    'length alternate','gravity length','gravity length','gravity length',
    'wide narrow','length alternate','length contact',
    *(['corner corner']*4),'one alternate','one alternate',
    *(['knots alternate']*3),'one alternate','one alternate')
# Each triple contains the four clock readings bracketing its three cues.
CLOCK={1:(0,0,20,24),4:(0,16,24,24),6:(0,17,24,24),7:(0,12,22,24),
       12:(0,16,28,36),13:(36,60,60,60),14:(0,18,24,24),
       15:(24,)*4,16:(24,)*4,17:(0,24,60,90),18:(90,120,150,180)}
KEYS=tuple((i,60) for i in VIEWS)


def pose(i,tick):
    if type(i)!=int or i not in VIEWS or type(tick)!=int or not 0<=tick<=60:
        raise ValueError('Expected one experiment cue and integer progress 0..60')
    v=VIEWS[i]
    a,b=CLOCK.get(v,(0,)*4)[i%3:i%3+2]
    clock=a+((b-a)*tick+30)//60
    def ramp(cue):
        return tick if i==cue else (60 if i>cue else 0)
    phase=[0,0]
    if v==5:
        phase=[ramp(16),ramp(17)]
    elif v in (9,10,11):
        phase=[(v-9)*60,ramp(28)+ramp(30)+ramp(33)+ramp(34)]
    lit=13
    if v==2:
        lit=ramp(8)*13//60
    if v==3:
        lit=ramp(9)*12//60
    return dict(id=i,view=v,tick=tick,clock=clock,phase=phase,lit=lit,trials=TRIALS[v-1].split())


def camera(view):
    # Same XY aperture on both panels. Z is depth, and does not affect measurements.
    if view==5:
        return 0.,0.,1200.
    if 8<=view<=11:
        return 1.26,3.34,1040.
    if view in (15,16):
        return 1.33,3.27,1240.
    if view in (12,13,17,18):
        return 1.5,2.65,147.
    return 1.5,3.10,184.


def project(row,j,x,y):
    cx,cy,s=camera(row['view'])
    return 646+(x-cx)*s,BASE[j]-(y-cy)*s


def interpolate(before,after,u):
    return [[a+(b-a)*u/60 for a,b in zip(p,q)] for p,q in zip(before,after)]


def state(row,j):
    name=row['trials'][j]
    phase=row['phase'][j]
    v=row['view']
    if v==5:
        d=(.20,.05)[j]
        pair=[[-d,0.],[d,0.]]
        p=interpolate(pair,model.spacing(*pair),phase)
    elif name=='corner':
        stage,u=divmod(phase,60)
        p=model.corner(stage)['points']
        if u:
            p=interpolate(p,model.corner(stage+1)['points'],u)
    else:
        p=model.frame(name,row['clock'])['points']
        if v in (15,16):
            p=p[6:8]
    r=model.metrics(p)
    error=[abs(hypot(x-a,y-b)-model.STEP) for (x,y),(a,b) in zip(p,p[1:])]
    focus=-1
    if v==13 and row['clock']==60:
        focus=error.index(max(error))
    elif v==14 and row['clock']==24:
        focus=6
    elif v==4 and row['id']>=13:
        focus=0
    # The free two-point example has no rail. The inset on D15/D16 is
    # measured on the original 7th and 8th points, with no new simulation.
    return dict(name=name,x=[a for a,b in p],y=[b for a,b in p],focus=focus,
                length=r['length'],maxError=r['maxError'],penetration=r['penetration'],
                knotPenetration=r['knotPenetration'],
                nearX=r['nearest'][0] if v in (15,16) else 0.,
                nearY=r['nearest'][1] if v in (15,16) else 0.)


def poses():
    # Include every distinct physical clock in each motion, each counting
    # step, all cue starts and ends and intermediate correction positions.
    rows=[]
    for i in VIEWS:
        prev=None
        for t in range(61):
            row=pose(i,t)
            key=(row['clock'],row['lit'])
            if t in (0,30,60) or key!=prev or (i in (16,17,28,30,33,34) and t%10==0):
                rows.append(row)
            prev=key
    return rows
