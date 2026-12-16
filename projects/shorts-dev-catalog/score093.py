"""A single performance clock for the two views on the stage."""
from math import radians,sin,cos
from pulse093 import BEAT,SPEED,KeyPress,sparks,x_mm,hits

SCENES=[[2,2],[3,3],[4,5],[6,6],[7,7],[8,9],[11,12],[13,13],[14,15],[16,17],[18,19],[20,21],[22,22],[23,24],[25,25],[27,28],[29,29],[30,30],[31,32],[34,34],[35,35],[36,36],[37,38],[39,40],[41,41],[42,42],[43,43],[45,45],[46,47],[48,48],[49,49],[50,50],[51,51],[52,52],[53,53],[54,55],[56,57],[58,59],[60,61],[62,62],[63,64],[66,66],[67,67]]
VIEWS={i:j for j,(a,b) in enumerate(SCENES,1) for i in range(a,b+1)}
TICKS={i:(48 if v in (1,2,3,4,5,6,7,8,10,11,13,14,15,19,20,23,24,26,27,32,38,41,42,43) else 32) for i,v in VIEWS.items()}

def project(cam,pos,panel):
    pitch,yaw,span,*focus=cam
    a,b=radians(pitch),radians(yaw)
    x,y,z=(v-f for v,f in zip(pos,focus,strict=True))
    h=cos(b)*x-sin(b)*z
    v=cos(a)*y+sin(a)*(sin(b)*x+cos(b)*z)
    return 540+h*1080/span,270+540*panel-v*1080/span

# Presentation scrub within a phrase. At each endpoint reach the exact inspected time.
RANGES={
  1:(0,85),2:(85,162),3:(162,250),4:(0,250),5:(250,250),6:(163,250),
  7:(0,150),8:(150,250),9:(120,250),10:(180,250),11:(180,250),
  12:(0,0),13:(0,100),14:(0,100),15:(0,200),
  16:(100,100),17:(100,100),18:(200,200),19:(100,200),
  20:(100,200),21:(100,100),22:(200,200),23:(100,150),24:(100,200),
  25:(150,150),26:(100,150),27:(150,200),42:(0,110),43:(110,250)
}

def pose(i,tick):
    v=VIEWS[i]
    if not 0<=tick<=TICKS[i]:
        raise ValueError('out of phase')
    a,b=SCENES[v-1]
    t=(i-a+tick/TICKS[i])/(b-a+1)
    lo,hi=RANGES.get(v,(180,180))
    ms=round(lo+(hi-lo)*t)
    if v in (24,26):
        ms=round(lo+(hi-lo)*min(1,t/.72))
    if v in (16,19):
        ms=100 if t<.5 else 200
    length=40 if v in (4,5,10) else 200
    if v==11:
        length=round(40+160*t)
    trail=sparks(ms,length)
    actual=x_mm(ms)
    second=-3000+2*SPEED*ms if v==14 else actual
    # The local estimate and the common clock use the same input.
    # The simulation assumes independent, unsynchronised starts.
    limit=20 if 28<=v<=31 else 40
    if v==32:
        limit=round(20+t*20)
    preview=KeyPress(180,0,limit)
    shift=round(t*30) if v==38 else 30 if 39<=v<=41 else 0
    official=KeyPress(180,shift,limit)
    commit=(v==41 and t>=.5)
    pressMode=28<=v<=41
    checks=[0,100,150,200] if 25<=v<=27 else [0,100,200]
    if 16<=v<=19:
        count=0
    elif 20<=v<=24:
        count=sum(checks[k]<=ms for k in hits(checks))
    elif pressMode:
        count=int(official.accepted if commit else preview.accepted)
    else:
        count=int(BEAT<=ms)
    pulse=max(0,1-abs(ms-BEAT)/30) if count else 0
    if pressMode:
        pulse=float(count)
    if v in (24,26):
        pulse=max(0,1-(hi-ms)/18)
    moving=1 if v<16 or v>=42 else 0
    cam=[29+moving*5*sin(t*3.14159),-11+moving*5*t,9.2,0,.15,0]
    board=[90,0,8.6,0,0,0]
    return dict(view=v,id=i,tick=tick,t=round(t,6),above=cam,below=board,step=ms,
                x=actual/1000,alt=second/1000,history=length,trail=[u/1000 for u in trail],
                count=count,press=180,limit=limit,common=official.common,offset=official.offset,
                provisional=int(preview.accepted),confirmed=int(official.accepted),
                commit=int(commit),pulse=round(pulse,6))

def markers(s,k):
    if not k:
        return [(s['x'],.76,0),(0,.17-.12*s['pulse'],0),(0,1.34,.9)]
    if s['view']<16 or s['view']>=42:
        return [(s['x'],0,.44),(s['trail'][0],0,.44),(0,0,-.6)]
    x=(s['common']-150)/35 if s['view']>=28 else s['x']
    return [(x,0,-.58),(-1 if s['view']<28 else -s['limit']/35,0,.58),
            (1 if s['view']<28 else s['limit']/35,0,.58)]

def testposes():
    for i,last in TICKS.items():
        for tick in (0,last//4,last//2,last*3//4,last):
            yield pose(i,tick)
