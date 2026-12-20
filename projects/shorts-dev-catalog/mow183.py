"""A lawn robot and a pair of stamping boots. Centimetres, Y up, +Z away.

The only persistent field is an 8-bit mask. Row zero is the near edge
(bottom of the map). Each texel is sampled at its center, with nearest
lookup and no mipmaps. Each run starts black and has its own lifetime.
"""
from functools import lru_cache

FPS,END=60,330
W,H,CELL=64,48,4
WIDTH,DEPTH=W*CELL,H*CELL
ROOTS=tuple((x,z) for z in range(10,DEPTH,16) for x in range(10,WIDTH,16))
CASES=('grass','clear','snow')
LONG,SHORT,RADIUS=36,8,18
LEVELS=(0,85,170,255)
PASSES=((30,126,26,58,2),(188,284,218,122,-2))
# Tick, pad index, contact X, Z. The last step brings the pads level.
LAND=((30,0,54,118),(60,1,98,74),(90,0,142,118),
      (120,1,186,74),(150,0,230,118),(180,1,230,74))
PROBES=((90,58),(90,90),(90,122))
SNOW_PROBES=((42,118),(62,118),(62,130),(62,134))


def texel(x,z):
    if not (0<=x<WIDTH and 0<=z<DEPTH):
        raise ValueError('Point outside the map')
    return int(x//CELL),int(z//CELL)


def sample(mask,x,z):
    i,j=texel(x,z)
    return mask[j*W+i]


def grass_cm(mask,x,z):
    return SHORT if sample(mask,x,z)==255 else LONG


def depression_cm(mask,x,z):
    return sample(mask,x,z)*9/255


def footprint(dx,dz):
    """Heel, sole and soft rim. +X points toward the toes."""
    heel=(dx+12)**2+dz**2
    toe=(dx-8)**2+dz**2
    if heel<=36:
        return 255
    if toe<=64 or (abs(dx)<=8 and abs(dz)<=4):
        return 170
    if heel<=64 or toe<=144 or (abs(dx)<=8 and abs(dz)<=8):
        return 85
    return 0


def _mower(t):
    for lo,hi,x,z,dx in PASSES:
        if lo<=t<=hi:
            return [x+dx*(t-lo),0,z],True
    if t<30:
        return [26,0,58],False
    if t<188:
        return [218,0,min(122,58+2*(t-126))],False
    return [26,0,min(170,122+2*(t-284))],False


def _boots(t):
    """Sole pivots. Hold a landed pad in place until its next stride."""
    feet=[[26,16,118],[26,16,74]]
    for end,j,x,z in LAND:
        if t>=end:
            feet[j]=[x,0,z]
        elif t>end-30:
            u=(t-end+30)/30
            a=u*u*(3-2*u)
            start,y,_=feet[j]
            feet[j]=[round(start+(x-start)*a,5),round(y*(1-a)+4*16*u*(1-u),5),z]
            break
        else:
            break
    if t>204:
        for foot in feet:
            foot[1]=min(18,t-204)
    return feet


def stamp(case,tick):
    """One brush center [x,z] or None. A lift or a pause adds nothing."""
    if case not in CASES or type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Unknown tabletop run or tick')
    if case=='snow':
        return next(([x,z] for t,j,x,z in LAND if tick==t),None)
    (x,_,z),on=_mower(tick)
    return [x,z] if on else None


def _paint(mask,x,z,boot):
    # Evaluate at texel centers, including a texel exactly on the boundary.
    r=20 if boot else RADIUS
    for j in range(max(0,(z-r)//CELL),min(H,(z+r)//CELL+1)):
        for i in range(max(0,(x-r)//CELL),min(W,(x+r)//CELL+1)):
            dx,dz=CELL*i+CELL//2-x,CELL*j+CELL//2-z
            q=footprint(dx,dz) if boot else 255*int(dx*dx+dz*dz<=RADIUS**2)
            k=j*W+i
            mask[k]=max(mask[k],q)


@lru_cache(maxsize=len(CASES))
def _run(case):
    mask=bytearray(W*H)
    rows=[]
    for tick in range(END+1):
        if case=='clear':
            mask=bytearray(W*H)
        mark=stamp(case,tick)
        if mark:
            _paint(mask,*mark,case=='snow')
        rows.append(bytes(mask))
    return tuple(rows)


def frame(case,tick):
    """60 Hz snapshot after this tick's stamp. All returned values are copies."""
    mark=stamp(case,tick)
    m=_run(case)[tick]
    snow=case=='snow'
    heights=[] if snow else [grass_cm(m,*p) for p in ROOTS]
    return dict(case=case,tick=tick,stampCm=mark,mask=list(m),lit=W*H-m.count(0),
                histogram=[m.count(k) for k in LEVELS],
                robotCm=None if snow else _mower(tick)[0],
                bootsCm=_boots(tick) if snow else [],
                prints=sum(t<=tick for t,j,x,z in LAND) if snow else 0,
                heightsCm=heights,short=heights.count(SHORT),
                probeCm=([depression_cm(m,*p) for p in SNOW_PROBES] if snow else
                         [grass_cm(m,*p) for p in PROBES]))


def report():
    def summary(case,tick):
        f=frame(case,tick)
        return {k:f[k] for k in ('tick','lit','short','probeCm')}
    m=_run('grass')[126]
    base,tip=(90,74),(90,86)
    last=frame('snow',END)
    return dict(fps=FPS,lastTick=END,texels=[W,H],cellCm=CELL,roots=len(ROOTS),
                longCm=LONG,shortCm=SHORT,radiusCm=RADIUS,levels=list(LEVELS),
                probes=[list(p) for p in PROBES],passes=[list(p) for p in PASSES],
                grass=[summary('grass',t) for t in (0,62,126,187,252,284,END)],
                clear=[summary('clear',t) for t in (62,126,187,284,END)],
                bentBlade=dict(baseCm=list(base),tipXZ=list(tip),baseGray=sample(m,*base),
                               tipGray=sample(m,*tip),tick=126),
                snow=dict(landings=[list(p) for p in LAND],probes=[list(p) for p in SNOW_PROBES],
                          printPixels=[frame('snow',t)['lit'] for t,j,x,z in LAND],
                          histogram=last['histogram'],depthCm=last['probeCm']),
                scope='Toy mask, separate snow run. Clear is a reset-every-tick control. '
                      'No persistence beyond the lifetime of the mask.')
