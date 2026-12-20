"""Clock-tower bench. Separate the fixed world from a view-space glass effect.

Metres, +Y up. Display coordinates are top-left origin in a 720 x 360 target.
(x,y) is a destination location. Read coordinates refer to the already drawn
target, never to new geometry. The centre warp and blur are artistic controls,
not a physical glass law, a depth test or a simulation of any game's renderer.
"""
from math import hypot,isfinite

W,H,HZ,END=720,360,60,180
FOCAL=360.
CENTER=(360.,144.)
RADIUS,POWER=144.,.32
FOCUS=(54.,126.,12.)
# Normalised signed distance uses (a*dx+b*dy)/length - intercept.
# The final pair is the positive side's source displacement, along that cut.
CUTS=((3,4,5,0,24,-18),(4,-3,5,46,12,16),(5,12,13,42,12,-5))
CASES=('clean','mono','lens','lower','split','ink','shards','focus','all','sequence')
VIEWS=('front','side')
MARKS={'clock':(0.,5.,0.),'door':(0.,1.,0.),'east':(1.5,5.,0.),'apex':(0.,8.,1.2)}
COLOUR=(.8,.4,.2)


def geometry():
    """One closed tower hull. The clock and door markers lie on the front."""
    vertices=[[x,y,z] for z in (0.,2.4) for x,y in
              ((-1.75,0.),(1.75,0.),(1.75,6.5),(-1.75,6.5))]
    vertices.append(list(MARKS['apex']))
    triangles=[[0,3,2],[0,2,1],[4,5,6],[4,6,7],[0,4,7],[0,7,3],
               [1,2,6],[1,6,5],[0,1,5],[0,5,4],[3,8,2],[7,6,8],[3,7,8],[2,8,6]]
    return dict(vertices=vertices,triangles=triangles,marks={k:list(v) for k,v in MARKS.items()})


def camera(view):
    if view not in VIEWS:
        raise ValueError('Expected front or side view')
    s,c=(0.,1.) if view=='front' else (.6,.8)
    return dict(eye=[-10*s,4.,-10*c],right=[c,0.,-s],up=[0.,1.,0.],
                forward=[s,0.,c],focal=FOCAL)


def project(point,view='front'):
    """Pre-effect x, y and forward depth. Both cameras aim at (0,4,0)."""
    cam=camera(view)
    x,y,z=(u-v for u,v in zip(point,cam['eye'],strict=True))
    s,_,c=cam['forward']
    d=s*x+c*z
    if not (d>0 and all(isfinite(v) for v in (x,y,z))):
        raise ValueError('Projection requires a point in front')
    return [W/2+FOCAL*(c*x-s*z)/d,H/2-FOCAL*y/d,d]


def wall(x,y,view='front'):
    """Intersection of the unwarped view ray with the front wall, if any."""
    cam=camera(view)
    s,_,c=cam['forward']
    dx,dy=(x-W/2)/FOCAL,(H/2-y)/FOCAL
    if c-s*dx<=0:
        return None
    d=10*c/(c-s*dx)
    a,b=-10*s+(s+c*dx)*d,4+dy*d
    return [a,b,0.] if -1.75<=a<=1.75 and 0<=b<=6.5 else None


def _smooth(t):
    u=min(1.,max(0.,t))
    return u*u*(3-2*u)


def controls(case,tick):
    """Standalone stages rise over 24 ticks. Sequence reveals the stack,
    holds at 132..156 and switches it off smoothly by 180.
    """
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a bench case and a display tick 0..180')
    if case=='sequence':
        def step(start,duration):
            return _smooth((tick-start)/duration)*(1-_smooth((tick-156)/24))
        values=(step(0,24),step(24,24),step(48,12),step(60,12),
                step(72,12),step(84,24),step(108,24))
    else:
        u=_smooth(tick/24)
        sets=(('mono',),('lens',),('lower','split','ink','shards'),
              ('split','ink','shards'),('ink','shards'),('shards',),('focus',))
        values=[u if case in group or case=='all' else 0. for group in sets]
    return dict(zip(('mono','lens','lower','upper','ink','more','focus'),values))


def frame(case,tick,view='front'):
    """Camera and landmarks before any colour or lookup manipulation."""
    return dict(case=case,tick=tick,view=view,camera=camera(view),fx=controls(case,tick),
                projected={k:project(v,view) for k,v in MARKS.items()})


def _limit(x,y):
    return [max(.5,min(W-.5,x)),max(.5,min(H-.5,y))]


def probe(case,tick,x,y):
    """Classify in output space. Exact ties belong to the positive half.
    The warp is radial, then tangent offsets add. Apply the seam after blur.
    """
    fx=controls(case,tick)
    if not (.5<=x<=W-.5 and .5<=y<=H-.5):
        raise ValueError('Probe outside the pixel centres')
    dx,dy=x-CENTER[0],y-CENTER[1]
    radius=hypot(dx,dy)
    lens=POWER*fx['lens']*max(0.,1-(radius/RADIUS)**2)**2
    u,v=x-lens*dx,y-lens*dy
    part=0
    ink=0.
    distances=[]
    for i,(a,b,n,offset,sx,sy) in enumerate(CUTS):
        d=(a*dx+b*dy)/n-offset
        distances.append(d)
        positive=d>=0
        if i==0:
            amount=fx['lower' if positive else 'upper']
            edge=fx['ink']
            active=max(fx['lower'],fx['upper'])
        else:
            amount=edge=active=fx['more']
        if positive and active:
            part|=1<<i
        u+=sx*(amount if positive else -amount)
        v+=sy*(amount if positive else -amount)
        # Opaque inner 4 px with a 1 px feather on each side.
        ink=max(ink,edge*(1-_smooth(abs(d)-2)))
    inner,outer,maximum=FOCUS
    blur=maximum*fx['focus']*_smooth((radius-inner)/(outer-inner))
    read=_limit(u,v)
    return dict(part=part,distances=distances,raw=[u,v],read=read,
                clamped=read!=[u,v],ink=ink,blur=blur,mono=fx['mono'])


def taps(p):
    """Read clamped texture coordinates (pixels) and weights, before the seam."""
    u,v=p['raw']
    r=p['blur']
    if not r:
        return [[*_limit(u,v),1.]]
    return [[*_limit(u+i*r,v+j*r),a*b/16]
            for i,a in ((-1,1),(0,2),(1,1)) for j,b in ((-1,1),(0,2),(1,1))]


def shade(p,sample):
    """One scalar probe of a caller-supplied linear RGB field. No texture IO."""
    rgb=[0.,0.,0.]
    for u,v,w in taps(p):
        values=sample(u,v)
        if len(values)!=3 or not all(isfinite(c) and 0<=c<=1 for c in values):
            raise ValueError('Expected linear RGB in [0,1]')
        rgb=[s+w*c for s,c in zip(rgb,values)]
    grey=sum(a*b for a,b in zip(rgb,(.2126,.7152,.0722)))
    return [((1-p['mono'])*c+p['mono']*grey)*(1-p['ink']) for c in rgb]


def report():
    def read(case,x,y):
        return probe(case,24,x,y)['read']
    # A coarse, explicitly finite set of witnesses to different regions.
    parts={p['part'] for x in range(10,W,20) for y in range(10,H,20)
           for p in [probe('shards',24,x,y)] if not p['clamped'] and not p['ink']}
    above,below=read('split',360,134),read('split',360,154)
    mono=shade(probe('mono',24,*CENTER),lambda x,y:COLOUR)
    return dict(hz=HZ,end=END,target=[W,H],vertices=len(geometry()['vertices']),
                triangles=len(geometry()['triangles']),clockXY=list(CENTER),
                east={v:[round(q,4) for q in project(MARKS['east'],v)] for v in VIEWS},
                mono=round(mono[0],6),lensAt432=read('lens',432,144),
                splitAbove=above,splitBelow=below,
                offsetJump=hypot(below[0]-above[0],below[1]-above[1]-20),
                visibleRegions=sorted(parts),
                focusRadii=list(FOCUS[:2]),blurAtDistances=[probe('focus',24,360+r,144)['blur']
                                                           for r in (0,90,126)],
                restored=controls('sequence',END)==controls('clean',0))
