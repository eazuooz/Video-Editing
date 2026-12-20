"""One-byte snow-depth experiment. X and Z are world centimetres, heights are mm.

Each texel is named by its centre. Only the 200 by 200 moving window is retained.
The vertical section crosses the first track at z=-12 cm.
"""

CELL = 2
SIDE = 200
HALF = SIDE * CELL // 2
SNOW = 120
DEPTH = 80
STEPS = ((30, 0, -12), (60, 60, 12), (90, 120, -12), (120, 180, 12))
CASES = ('press', 'walk', 'return', 'fill', 'lift')


def inside(x, z, center):
    return center-HALF <= x < center+HALF and -HALF <= z < HALF


def sole(dx, dz):
    """The heel and the forefoot leave two lobes separated at the arch."""
    if abs(dz)>7 or abs(dx)>16:
        return 0
    front = max(abs(dx-7)-4,0)**2 + dz*dz
    heel = max(abs(dx+10)-1,0)**2 + dz*dz
    r2 = min(front,heel)
    if r2>36:
        return 0
    return min(DEPTH, (40-r2)*5)


def size_bytes(width_cm, edge=CELL):
    if type(edge)!=int or edge<=0 or type(width_cm)!=int or width_cm<=0 or width_cm%edge:
        raise ValueError('Whole square grid required')
    return (width_cm//edge)**2


def center_at(case,t):
    if case in ('walk','return'):
        return 2*min(t, 300-t)-60 if case=='return' else 2*t-60
    return 0


def stamps(case):
    if case=='lift':
        return ()
    return STEPS if case in ('walk','return') else STEPS[:1]


def field(case,tick):
    if case not in CASES or type(tick)!=int or not 0<=tick<=270:
        raise ValueError('Case and 60 Hz clock required')
    # Sparse equivalent of copying only overlapping texels after every two-cm shift.
    pixels = {}
    for t,x,z in stamps(case):
        if t>tick:
            continue
        centers=[center_at(case,i) for i in (t,tick)]
        if case=='return' and t<150<tick:
            centers.append(center_at(case,150))
        lo,hi=max(centers)-HALF,min(centers)+HALF
        recovery=max(0,tick-60) if case=='fill' else 0
        for dx in range(-16,17,CELL):
            if not lo <= x+dx < hi:
                continue
            for dz in range(-6,7,CELL):
                d=sole(dx,dz)-recovery
                if d>0:
                    pixels[x+dx,z+dz]=max(d,pixels.get((x+dx,z+dz),0))
    return pixels


def frame(case,tick):
    pixels=field(case,tick)
    c=center_at(case,tick)
    h=pixels.get((6,-12),0)
    return dict(center=c,left=c-HALF,rightExclusive=c+HALF,marked=len(pixels),
                first=sum(x<=16 for x,z in pixels),depth=h,snowHeight=SNOW-h,
                sampleInside=inside(6,-12,c),sampleColumn=(6-c+HALF)//CELL if inside(6,-12,c) else -1,
                ground=0)


def report():
    return dict(rate=60,spacingCm=CELL,windowCm=2*HALF,depthMm=DEPTH,layerMm=SNOW,
                sampleCm=[6,-12],bytesForWindow=size_bytes(400),bytesForKilometre=size_bytes(100000),
                contact=[list(a) for a in STEPS],unit='one 8-bit depth channel only',
                samples={case:{str(t):frame(case,t) for t in ticks}
                        for case,ticks in [('press',(29,30,120)),('lift',(30,120)),
                                           ('walk',(30,60,90,120,133,134,139)),
                                           ('return',(150,270)),('fill',(60,100,140))]})
