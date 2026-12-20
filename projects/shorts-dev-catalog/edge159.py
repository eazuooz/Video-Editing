"""A surveyor in a foggy grove. CPU model of one horizontal scan, not a renderer.

Orthographic, metres, +X right, +Y up, +Z away. A section stores pairs of
screen X (native pixels) and Z (metres). Pixel i samples x=i+.5. An edge
at integer x separates pixels x-1 and x. All spans are half-open.
"""
from math import cos, hypot, pi, sin
from typing import NamedTuple

SIZE, SCALE, FPS, ROW = 1080, 100, 60, 560
DEPTH_LIMIT, COS_LIMIT = .5, .5  # strictly more than 50 cm or 60 degrees
WIDTH = 12
CASES = ('plain','depth','normal','both','grow','hull','blocked')


def _time(tick):
    if type(tick) is not int or not 0 <= tick <= 120:
        raise ValueError('Expected a tick from 0 to 120')
    return 2*pi*tick/120


def scene(tick,blocked=False):
    """Closed upright prisms. The moving coat has a ridge projecting toward camera."""
    phase=_time(tick)
    cx=540+round(40*sin(phase))
    bob=round(6*sin(2*phase)**2)
    swing=round(20*cos(phase))
    solids=[]
    def add(name,selected,top,bottom,left,right,z,back,ridge=False):
        if selected:
            left+=cx
            right+=cx
            top-=bob
            bottom-=bob
        section=[[left,z]]
        if ridge:
            section.extend([[cx-80,z],[cx,z-.8],[cx+80,z]])
        section.extend([[right,z],[right,back],[left,back]])
        solids.append(dict(name=name,selected=selected,top=top,bottom=bottom,xz=section))
    add('fog',False,0,SIZE,0,SIZE,8,9)
    add('trunk',False,325,857,150,230,6,6.8)
    add('pine',False,222,462,78,302,5.6,7)
    add('tip',False,175,309,127,253,5.5,6.8)
    add('coat',True,458,685,-160,160,4,4.8,True)
    add('head',True,306,470,-82,82,3.9,4.75)
    add('helmet',True,227,328,-100,100,3.8,4.86)
    add('brim',True,302,340,-132,132,3.72,4.97)
    add('visor',True,365,401,-66,66,3.81,3.95)
    for side,s in (('left',-1),('right',1)):
        x=s*76
        add(side+'Boot',True,665,817+s*swing,x-41,x+41,4.12,4.74)
        x=s*153
        add(side+'Sleeve',True,425+s*swing,503+s*swing,x-50,x+50,4.16,4.7)
    add('scope',True,381+swing,453+swing,160,218,3.95,4.5)
    if blocked:
        add('post',False,379,873,650,780,2,2.6)
    return solids


def vertices(solid):
    """Top ring followed by bottom ring, in metres. Same winding for both rings."""
    return [[(x-SIZE/2)/SCALE,(SIZE/2-y)/SCALE,z]
            for y in (solid['top'],solid['bottom']) for x,z in solid['xz']]


def normal(a,b):
    dx,dz=(b[0]-a[0])/SCALE,b[1]-a[1]
    length=hypot(dx,dz)
    return (dz/length,0.,-dx/length)


def expand(solid,width):
    """Miter adjacent offset planes so the closed shell has no corner gaps.

    Each face moves outward width/SCALE metres along its normal. The shared
    vertex moves along the bisector by more than that distance at a corner.
    The two caps move outward too. Only valid for these prisms and offsets.
    """
    if not 0 <= width <= WIDTH:
        raise ValueError('Outside the tested expansion range')
    sec=solid['xz']
    result=[]
    for i,(x,z) in enumerate(sec):
        a=normal(sec[i-1],sec[i])
        b=normal(sec[i],sec[(i+1)%len(sec)])
        k=width/(1+a[0]*b[0]+a[2]*b[2])
        result.append([x+k*(a[0]+b[0]),z+k*(a[2]+b[2])/SCALE])
    return dict(solid,xz=result,top=solid['top']-width,bottom=solid['bottom']+width)


class Hit(NamedTuple):
    name: str
    z: float
    n: tuple


def scan(solids,back=False,row=ROW):
    """Nearest surviving face per pixel. With front culling, only +Z normals remain."""
    hits=[None]*SIZE
    for solid in solids:
        if not solid['top']<=row+.5<solid['bottom']:
            continue
        sec=solid['xz']
        for a,b in zip(sec,sec[1:]+sec[:1]):
            n=normal(a,b)
            if n[2]==0 or (n[2]>0)!=back:
                continue
            lo,hi=sorted((a[0],b[0]))
            for x in range(max(0,int(lo)),min(SIZE,int(hi)+1)):
                if lo<=x+.5<hi:
                    z=a[1]+(b[1]-a[1])*(x+.5-a[0])/(b[0]-a[0])
                    if hits[x] is None or z<hits[x].z:
                        hits[x]=Hit(solid['name'],z,n)
    return hits


def compare(a,b):
    """Normals are unit length. Neither colour nor object IDs enter this test."""
    delta=abs(a.z-b.z)
    dot=round(sum(u*v for u,v in zip(a.n,b.n)),12)
    return dict(depth=delta>DEPTH_LIMIT,normal=dot<COS_LIMIT,
                delta=round(delta,6),dot=dot)


def spans(indices):
    runs=[]
    for i in indices:
        if runs and runs[-1][1]==i:
            runs[-1][1]+=1
        else:
            runs.append([i,i+1])
    return runs


def frame(case,tick):
    """Raw one-pixel screen boundaries vs actual visible back-face strip widths."""
    if case not in CASES:
        raise ValueError('Unknown outline case')
    solids=scene(tick,case=='blocked')
    coat=next(s for s in solids if s['name']=='coat')
    left,centre,right=[coat['xz'][i][0] for i in (0,2,4)]
    width=round(WIDTH*tick/120) if case=='grow' else WIDTH if case in ('hull','blocked') else 0
    front=scan(solids)
    shell=scan([expand(s,width) for s in solids if s['selected']],back=True)
    rim=[x for x,b in enumerate(shell) if b and b.z<front[x].z]
    depth,normal_edges=[],[]
    for x in range(1,SIZE):
        edge=compare(front[x-1],front[x])
        if edge['depth']:
            depth.append(x)
        if edge['normal']:
            normal_edges.append(x)
    edges=dict(depth=depth,normal=normal_edges,both=sorted(set(depth+normal_edges)))
    def probe(x):
        a,b=front[x-1],front[x]
        return dict(x=x,objects=[a.name,b.name],z=[round(a.z,6),round(b.z,6)],
                    normals=[[round(v,6) for v in h.n] for h in (a,b)],
                    **compare(a,b))
    probes={key:probe(x) for key,x in [('tree',150),('left',left),('shoulder',centre-80),
                                        ('fold',centre),('right',right)]}
    return dict(case=case,tick=tick,centre=centre,probes=probes,edges=edges,
                screen=edges.get(case,[]),width=width,rim=spans(rim),rimPixels=len(rim),
                outerSample=dict(x=right,front=front[right].z,
                                 back=shell[right].z if shell[right] else None,
                                 visible=right in rim))


def report():
    example=frame('both',120)
    return dict(fps=FPS,size=SIZE,pixelsPerMetre=SCALE,sampleRow=ROW,
                depthLimitMetres=DEPTH_LIMIT,cosineLimit=COS_LIMIT,
                probes=example['probes'],boundaries=example['edges'],
                centreTicks=list(range(0,121,30)),
                centres=[frame('both',t)['centre'] for t in range(0,121,30)],
                growthTicks=[0,60,120],growth=[frame('grow',t)['rimPixels'] for t in (0,60,120)],
                shells={k:{field:v[field] for field in ('width','rim','rimPixels','outerSample')}
                        for k,v in ((case,frame(case,120)) for case in ('hull','blocked'))},
                scope='One orthographic scanline. Raw boundaries, no stroke widening or antialiasing.')
