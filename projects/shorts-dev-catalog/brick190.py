"""Two samples on a painted tile. Linear intensities, local normal faces the viewer."""
from math import sqrt,cos,sin,radians
MODES=('albedo','plain','arrows','map','decoded','lit','reversed','turn','carved','badge','sticker')


def encoded(n):
    # Signed x,y, with positive z out of the wall. Mid-grey (128) means zero.
    return [128+round(127*m) for m in n]


def unit(v):
    size=sqrt(sum(c*c for c in v))
    if size==0:raise ValueError('No surface direction')
    return [c/size for c in v]


def normal(u,v):
    if not (0<=u<=1 and 0<=v<=1):raise ValueError('Outside stone')
    edge,index=min((x,k)for k,x in enumerate((u,1-u,v,1-v)))
    if edge>=.16:return [0,0,1]
    return [[-.6,0,.8],[.6,0,.8],[0,-.6,.8],[0,.6,.8]][index]


def sample(u,v,tick,mode):
    if type(tick)!=int or not 0<=tick<=60 or mode not in MODES:raise ValueError('Lesson clock')
    tile=mode not in ('plain','albedo','sticker')
    n=normal(u,v) if tile else [0,0,1]
    if mode=='reversed':n=[-n[0],n[1],n[2]]
    rgb=encoded(n)
    d=unit([k-128 for k in rgb])
    # Unit vector sweeps from (-.8,0,.6) to (+.8,0,.6).
    light=unit([4*(tick-30),0,90])
    value=max(0,sum(a*b for a,b in zip(d,light)))
    return dict(rgb=rgb,percent=round(100*value),gain=round(20+80*value))


def frame(mode,tick):
    left=sample(.08,.5,tick,mode)
    right=sample(.92,.5,tick,mode)
    angle=tick*1.4 if mode in ('turn','carved')else 0
    # Width along the camera's horizontal axis, orthographic, 1.2 m face plus optional 0.18 m depth.
    depth=180 if mode=='carved' else 0
    span=round(1200*cos(radians(angle))+depth*sin(radians(angle)))
    return dict(left=left,right=right,mid=sample(.5,.5,tick,mode),depth=depth,width=span,
                yaw10=round(angle*10),light=round((tick-30)*40/3))


def report():
    return dict(flat=frame('plain',0),normalLayer=frame('lit',0),frontal=frame('lit',30),
                edgeMm=[frame(m,60)['width'] for m in ('turn','carved')],
                reversedLeft=frame('reversed',0)['left'],inGameMeasurement=False)
