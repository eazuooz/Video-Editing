"""World-space controls for the paper leaves, wheat and fixed direction map."""
from math import radians, cos, sin, pi, floor, hypot
from wind090 import FAN, NEAR, SHADE, CLEAR, OUTSIDE, bend, delay, fan_at, path, at

SCENES=[[2,3],[4,5],[6,7],[8,8],[9,9],[10,10],[11,12],[13,13],[15,16],[17,18],[19,20],[21,22],[23,24],[26,27],[28,28],[29,30],[31,31],[32,32],[33,34],[35,35],[36,37],[38,39],[41,41],[42,43],[44,44],[45,46],[47,48],[49,50],[51,52],[54,54],[55,55],[56,56],[57,58],[59,59],[60,60],[61,62],[63,64],[65,66],[67,67],[68,68],[69,70],[71,71],[73,73],[74,75],[76,76],[77,78],[79,79],[80,80],[81,82]]
VIEWS={i:v for v,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(60 if v in (16,17,18,19,21,22,40,41,42,43,46,49) else
          44 if v in (1,2,5,7,9,10,11,15,27,29,37,48) else 32) for i,v in VIEWS.items()}
# A single fixed permutation isolates the effect of staggering the starts.
SHUFFLED=(.75,.25,1.,0.,.5)
ROOTS=range(-3,2)
FLOW_ORIGINS=[(-3.,z)for z in (.55,-.55,0.,1.55,-1.55,2.3,-2.3)]
PATHS=[path(start,240) for start in FLOW_ORIGINS]


def ramp(t,start=0.,stop=1.):
    x=max(0.,min(1.,(t-start)/(stop-start)))
    return x*x*(3.-2.*x)


def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    if span<0:
        # Camera at the fan, looking along +x. At unit depth the width is 2.4.
        if x<=0: raise ValueError('Clipped point')
        span=-span*x
    return 540+h*1080/span,270+540*panel-v*1080/span


def wave(index,view,time):
    x=ROOTS[index]
    if view in (17,18):
        time-=SHUFFLED[index]
    return bend(x,time,view in (19,21,22))


def influence(v,t):
    if v in (1,2):return .76*sin(2*pi*t-.44)
    if v==9:return .65*sin(2*pi*t)
    if v==10:return .6
    if v==11:return .16+.73*ramp(t,.14,.85)
    if v==14:return .12*ramp(t)
    if v==15:return .8*ramp(t,.08,.87)
    return 0.


def field_tick(v,t):
    if v in (39,44,45):return 0
    if v==40:return round(116*t)
    if v==41:return 116+round(124*t)
    if v==46:return 44+round(62*t)
    if v==47:return 240
    return round(240*t)


def selection(v,t):
    # Look up a moving leaf on the fixed grid. The four arrows are its neighbours.
    x,z=PATHS[0][field_tick(v,t)]
    i,j=floor(x*4),floor(z*4)
    corners=[((i+u)/4.,(j+w)/4.)for w in (0,1)for u in (0,1)]
    points=[]
    for a,b in corners:
        points.extend([a,b,*at((a,b)),(1-abs(x-a)*4)*(1-abs(z-b)*4)])
    return points


def pose(i,tick):
    v=VIEWS[i]
    if type(tick)is not int or not 0<=tick<=TICKS[i]:
        raise ValueError('Tick out of range')
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    u=ramp(t,.08,.92)
    flux=influence(v,t)
    angle=pi*.76*(u-.5) if v==10 else .0
    seconds=(1.1 if v==16 else 2.)*t
    bends=[wave(k,v,seconds)for k in range(5)] if 16<=v<=22 and v!=20 else [flux]*5
    front,back=-1.45,1.0
    bpush=ypush=0.
    wall=0.
    kind='meadow'
    top=[19,11-16*t,10,0,1.2,0]
    low=[63,0,10,0,.6,0]
    if v in (1,2):
        if v==2:wall=ramp(t,0,.38)
    elif v<=8 or 12<=v<=13:
        kind='paper'
        wall=1.
        top=[28,-37+12*t,10,0,.75,0]
        low=[90,0,9,0,0,0]
        if v in (6,7,8):top=[14,-53+8*t,8,1,.55,0]
        if v==12:front=-2.35+1.45*u
        if v in (5,6,7,8,13):bpush=ypush=.84*u
    elif v<23:
        kind='wheat'
        top=[16,10-20*t,8.3,-1,1.,0]
        low=[63,0,8,-1,.75,0]
        if v in (9,10,11,15):top=[13,-24+19*t,6.4,-1,1.,0]
    elif v<39:
        kind='fan'
        top=[35,-25+10*t,14,-1,.6,.7]
        low=[90,0,15,-1,0,0]
        if v in (23,24,25):low=[90,0,23,-3,0,0]
        if v==28:wall=u
        elif v>=29:wall=1.
        if v in (27,29,37):
            bpush=.72*u*fan_at(SHADE,v==37)[0]
            ypush=.72*u*fan_at(CLEAR,v==37)[0]
        if v in (30,31):top=[0,90,-2.4,-3,.65,0]
    else:
        kind='map'
        wall=1.
        top=[32,-22+14*t,14,0,.65,0]
        low=[90,0,14,0,0,0]
        if v in (44,46):
            x,z=PATHS[0][field_tick(v,t)]
            low=[90,0,2.6,x,0,z]
        if v in (48,49):top=[63,0,13,-.7,.25,0]
    if v==49:ypush=.72*u
    step=field_tick(v,t) if kind=='map' else round(t*120)
    x,z=PATHS[0][step]
    trail=[val for curve in PATHS for val in curve[step]]
    return dict(id=i,view=v,kind=kind,tick=tick,step=step,t=t,above=top,below=low,
                wall=wall,wallZ=1.9*u if v==47 else 0.,flow=trail,trail=[val for a,b in zip(PATHS[0][:-1:8],PATHS[0][8::8],strict=True) for val in (*a,*b)] if v==47 else [],corners=selection(v,t) if v in (44,46) else [],
                vector=list(at((x,z))),angle=angle,bends=bends,seconds=seconds,flux=flux,
                front=front,back=back,bpush=bpush,ypush=ypush)

def testposes():
    for i,last in TICKS.items():
        for t in sorted({0,last//4,last//2,3*last//4,last}):
            yield pose(i,t)


def markers(s,k):
    v=s['view']
    y=.45
    if s['kind']=='meadow':
        return ((-1.45,.02,0.),(1.,.02,0.),(1.+s['flux'],1.59,0.))
    if s['kind']=='paper':
        return ((s['front']+s['ypush'],y,.9),(s['back']+s['bpush'],y,0),(s['back'],.04,0.))
    if s['kind']=='wheat':
        if v in (9,10,11,15):
            return ((-1.,.03,0),(-1.+s['flux']*cos(s['angle']),1.59,s['flux']*sin(s['angle'])),(-1.+s['flux']*.25*cos(s['angle']),.795,s['flux']*.25*sin(s['angle'])))
        return tuple((ROOTS[j]+.78*s['bends'][j],1.59,0)for j in (0,2,4))
    if s['kind']=='fan' or v in (48,49) and k==0:
        left=(0.,.64,1.) if not k and v in (30,31) else (-3.,.65,0.)
        return (left,(1.+s['bpush'],y,0),(.2+s['ypush'],y,2.4))
    if k==1 and v in (44,46):
        x,z=s['flow'][:2]
        a,b=s['corners'][:2]
        return ((x,y,z),(a,.02,b),(a+.25,.02,b+.25))
    return tuple((s['flow'][i],y,s['flow'][i+1])for i in (0,2,4))
