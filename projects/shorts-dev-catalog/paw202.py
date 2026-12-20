"""Cross section of a projected ink print and an actual recess. Millimetres."""
from functools import lru_cache

GRID=10
THICK=200
SLICE=-80
CASES=('light','move','clip','stamp','cut','probe','open','compare','turn','draw')
# Four toe pads and the palm. Ellipse radii are local dimensions.
PADS=((-202,106,55,83),(-73,190,56,85),(73,190,56,85),(202,106,55,83),(0,-80,165,122))


def mask(x,z,kind='paw'):
    if kind=='dot':
        return x*x+z*z<=115*115
    if kind=='stripe':
        return abs(x)<=170 and abs(z-x//2)<=42
    if kind!='paw':
        raise ValueError(kind)
    return any((x-a)**2*h*h+(z-b)**2*w*w<=w*w*h*h for a,b,w,h in PADS)


def config(case,t):
    if case not in CASES or type(t)!=int or not 0<=t<=180:
        raise ValueError('Unknown case or time')
    width=300 if case!='clip' else 60+min(t,120)*2
    offset=-300+5*min(120,t) if case=='move' else 0
    extent=20 if case!='light' else min(80,t)-40
    kind='paw'
    if case=='draw':
        kind='dot' if t<60 else 'stripe' if t<120 else 'paw'
    depth=0 if case in ('light','move','clip','stamp','draw') else 60
    if case=='cut':depth=min(60,t//2)
    if case=='open':depth=60+min(140,t)
    angle=90-min(75,max(0,t-30)*75//120) if case=='turn' else 90
    return dict(width=width,offset=offset,reach=extent,kind=kind,rightCut=depth,angle=angle)


@lru_cache(maxsize=512)
def cells(width,offset,reach,kind):
    # Front surface lies at zero. Reach is signed relative to the front face.
    if reach<0:
        return frozenset()
    return frozenset((x,z) for z in range(-300,301,GRID) for x in range(offset-width+(width-offset)%GRID,offset+width+1,GRID)
                     if -600<=x<=600 and mask(x-offset,z,kind))


def frame(case,t):
    cfg=config(case,t)
    paint=cells(cfg['width'],cfg['offset'],cfg['reach'],cfg['kind'])
    sample=(0,SLICE) in paint
    cut=cfg['rightCut'] if sample else 0
    return dict(cfg,marked=len(paint),section=sum(z==SLICE for x,z in paint),hit=sample,
                solidLeft=THICK,solidRight=THICK-cut,through=cut==THICK)


def report():
    samples={'light':[39,40],'move':[0,60,120],'clip':[0,60,120],
             'draw':[59,60,120],'cut':[0,60,120],'open':[0,139,140],'turn':[30,90,150]}
    return dict(unit='mm',sampleSpacing=GRID,wall=[1210,810,THICK],sectionZ=SLICE,rate=60,
                marks=[list(p) for p in PADS],collisionTested=False,
                frames={c:{str(t):frame(c,t) for t in ticks} for c,ticks in samples.items()})
