"""A clockwork bird on a conveyor. One second per stride. Angles in degrees, distances in mm."""
from math import cos, sin, tau

# Top strip is the control, bottom strip is the trial. stepRate is a pose sampler, never game FPS.
CASES={'keys':(4,4),'between':(4,12),'ink':(12,12),'twelve':(12,12),'compare':(12,60),
       'fast':(12,24),'floor':(12,12),'jump':(12,12),'turn':(60,60),
       'layer':(12,12),'line':(12,12),'idle':(12,12),'finish':(12,60)}
PRESS=11


def sample(tick,rate):
    if rate not in (4,12,24,60) or type(tick)!=int or not 0<=tick<=60:raise ValueError('Film clock')
    index=tick*rate//60
    return index,(index*60+rate-1)//rate


def foot(fraction):
    # Half the stride bears weight, the other half recovers in an arc.
    if fraction<=.5:return round(320-1280*fraction),0
    a=(fraction-.5)*2
    return round(-320*cos(a*tau*.5)),round(202*sin(a*tau*.5))


def strip(case,tick,side):
    if side not in (0,1) or case not in CASES:raise ValueError('Unknown strip')
    rate=CASES[case][side]
    index,hold=sample(tick,rate)
    phase=index/rate
    world=hold if (case in ('floor','jump') and side==0) else tick
    # Compare deferring input until a new drawing with responding on the next simulation step.
    elapsed=world-PRESS
    lift=round(elapsed*(36-elapsed)*1.32) if case=='jump' and 0<elapsed<36 else 0
    yaw=tick*3 if case=='turn' else 0
    if case=='turn' and side:yaw=yaw//30*30
    near=foot(phase%1)
    far=foot((phase+.5)%1)
    body=round(85*sin(phase*tau*2))
    if case=='idle':
        near,far=(166,0),(-166,0)
        body=round(46*sin(phase*tau)) if side else 0
    return dict(rate=rate,pose=index,hold=hold,belt=round(world*1280/60),lift=lift,yaw=yaw,body=body,
                ax=near[0],ay=near[1],bx=far[0],by=far[1],
                tint=case not in ('keys','between') and (case!='ink' or side==1),
                shadow=case in ('layer','line','finish') and (case!='layer' or side==1),
                stroke=case=='finish' or (case=='line' and side==1))


def frame(case,tick):
    return dict(upper=strip(case,tick,0),lower=strip(case,tick,1))


def report():
    def first_lift(s):return next(t for t in range(61) if strip('jump',t,s)['lift']>0)
    holds={}
    for rate in (4,12,24,60):
        seq=[sample(t,rate)[0] for t in range(60)]
        holds[str(rate)]=[seq.count(i) for i in range(rate)]
    return dict(stepHz=60,intervals=holds,button=PRESS,firstAirborne=[first_lift(i) for i in (0,1)],
                beltSteps=[len({strip('floor',t,s)['belt']for t in range(60)})for s in (0,1)],
                poseTurns=[len({strip('turn',t,s)['yaw']for t in range(60)})for s in (0,1)],
                measuredInGame=False)
