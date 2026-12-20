"""60 Hz side-view tracing lab. The source is a synthetic jointed toy.

Centimetres, +Y up, travel along +X. The observer looks along +Z. The
registration slips and low-contrast contour are deliberately constructed
examples, not measurements of a game, actor, scanner or hand-drawn artwork.
"""
from bisect import bisect_right
from functools import lru_cache
from math import ceil, cos, floor, hypot, radians, sin, sqrt

HZ, END = 60, 60
PUSH, APEX, LAND = 15, 30, 45
KEYS = (0, 5, PUSH, APEX, LAND, 55, END)
MISSED = (0, 5, 12, 24, 42, 55, END)
TIMES = {'source':tuple(range(END + 1)), 'missed':MISSED, 'keys':KEYS}
CASES = (*TIMES, 'shifted', 'aligned', 'faded', 'restored')
# Integer pixel coordinates address cells. Row 0 is the top. The floor is
# between rows 87 and 88. Margin below the floor preserves shifted sheets.
WIDTH, HEIGHT, FLOOR, LEFT, CM = 128, 96, 88, -76, 2
PIN = (10, 8)
SLIPS = ((0, 0), (3, 2), (-3, -2), (3, -4), (-2, 3), (3, -1), (0, 0))
# A weak patch with no connection to the toy tests the contour rule.
SPECK = frozenset({(5, 15), (6, 15), (6, 16)})
NEIGHBORS = ((1,0), (-1,0), (0,1), (0,-1))
# Each tuple is a solid capsule from joint a to b with radius r. A zero
# length capsule is a sphere. These identical primitives define both the
# orthographic silhouette and the eventual 3D toy.
RODS = (
    ('hip','chest',10), ('chest','head',5), ('head','head',11),
    ('nearHip','farHip',6), ('nearShoulder','farShoulder',6),
) + tuple((side + a, side + b, r) for side in ('near','far') for a,b,r in (
    ('Hip','Knee',5), ('Knee','Ankle',4), ('Ankle','Heel',4),
    ('Heel','Toe',4), ('Shoulder','Elbow',4), ('Elbow','Hand',4),
    ('Hand','Hand',5), ('Knee','Knee',6)))


def _require(case, tick):
    if case not in CASES or type(tick) is not int or not 0 <= tick <= END:
        raise ValueError('Use a known trial and an integer toy tick in 0..60')


def _smooth(t):
    return t*t*(3-2*t)


def _motion(t):
    """Hip, soles, torso lean and arm angles. Feet fixed during both stances.

    The hip follows a parabola in flight. At push and landing its velocity
    matches the two adjacent quadratics (+3, +/-4 cm per tick).
    """
    if t <= 5:
        u = _smooth(t/5)
        x, y, lean, swing = -9-6*u, 60-14*u, 5+21*u, 3-68*u
    elif t <= PUSH:
        u = ((t-5)/10)**2
        x, y, lean, swing = -15+15*u, 46+20*u, 26-17*u, -65+136*u
    elif t <= LAND:
        dt = t-PUSH
        u = dt/30
        x, y = 3*dt, 66 + 4*dt - 2*dt*dt/15
        lean, swing = 9 + 8*u, 71-53*u
    elif t <= 55:
        u = 1-((55-t)/10)**2
        x, y, lean, swing = 90+15*u, 66-20*u, 17+12*u, 18+33*u
    else:
        u = _smooth((t-55)/5)
        x, y, lean, swing = 105-6*u, 46+14*u, 29-24*u, 51-48*u
    a = min(1,max(0,(t-PUSH)/30))
    tuck = 4*a*(1-a)
    feet = 90*_smooth(a)
    lift = max(0,y-66)
    return (x,y,feet+9+18*tuck,lift+10*tuck,feet-9-18*tuck,lift+20*tuck,
            lean,swing-8*tuck,swing-98*tuck)


def _mix(samples, values, t):
    j = bisect_right(samples,t)-1
    if t == samples[j]:
        return values[j]
    w = (t-samples[j])/(samples[j+1]-samples[j])
    return tuple(a+(b-a)*w for a,b in zip(values[j],values[j+1]))


SAMPLES = {k:tuple(_motion(t) for t in ts) for k,ts in TIMES.items()}


def _kind(case):
    return case if case in TIMES else 'source'


def _pose(case,t):
    k = _kind(case)
    return _mix(TIMES[k],SAMPLES[k],t)


def _rig(control):
    # Interpolate controls and solve joints again. Do not lengthen rods
    # or blend raster images between samples.
    x,y,nx,ny,fx,fy,tilt,near,far = control
    def up(length):
        return (x+length*sin(radians(tilt)), y+length*cos(radians(tilt)), 0)
    joints = {'hip':(x,y,0),'chest':up(32),'head':up(46)}
    a,b,_ = joints['chest']
    for side,z,px,py,swing in (('near',-8,nx,ny,near),('far',8,fx,fy,far)):
        dx,dy = px-x,py+7-y
        span = hypot(dx,dy)
        if not 0 < span <= 66:
            raise ArithmeticError('Two 33 cm links cannot reach the ankle')
        bend = sqrt(33**2-(span/2)**2)/span
        joints[side+'Hip'] = (x,y,z)
        joints[side+'Knee'] = (x+dx/2-dy*bend,y+dy/2+dx*bend,z)
        joints[side+'Ankle'] = (px,py+7,z)
        joints[side+'Heel'] = (px-4,py+4,z)
        joints[side+'Toe'] = (px+9,py+4,z)
        joints[side+'Shoulder'] = (a,b,z*1.5)
        ex,ey = a+21*sin(radians(swing)),b-21*cos(radians(swing))
        joints[side+'Elbow'] = (ex,ey,z*1.5)
        joints[side+'Hand'] = (ex+19*sin(radians(swing+32)),ey-19*cos(radians(swing+32)),z*1.5)
    return joints


def project(point):
    """Continuous pixel coordinates. Cell (i,j) is sampled at i+.5, j+.5."""
    x,y,_ = point
    return [(x-LEFT)/CM,FLOOR-y/CM]


@lru_cache(maxsize=3*(END+1))
def _silhouette(kind,t):
    rig = _rig(_pose(kind,t))
    coords = {k:project(point) for k,point in rig.items()}
    cells = set()
    for a,b,radius in RODS:
        x,y = coords[a]
        xx,yy = coords[b]
        dx,dy = xx-x,yy-y
        rr = radius/CM
        norm = dx*dx+dy*dy
        for j in range(floor(min(y,yy)-rr),ceil(max(y,yy)+rr)):
            for i in range(floor(min(x,xx)-rr),ceil(max(x,xx)+rr)):
                u,v = i+.5-x,j+.5-y
                f = min(1,max(0,(u*dx+v*dy)/norm)) if norm else 0.
                if (u-dx*f)**2+(v-dy*f)**2 <= rr*rr:
                    cells.add((i,j))
    return frozenset(cells)


def _translate(cells,delta):
    dx,dy = delta
    points = frozenset((x+dx,y+dy) for x,y in cells)
    if any(not (0<=x<WIDTH and 0<=y<HEIGHT) for x,y in points):
        raise ArithmeticError('The demonstration would clip this pose')
    return points


def align(cells,observed):
    """One fixed background pin corrects translation only."""
    return _translate(cells,(PIN[0]-observed[0],PIN[1]-observed[1]))


def faint_sheet(mask):
    """Generate a synthetic scan. Strong 230, weak 110, blank 0."""
    if mask & SPECK:
        raise ValueError('Calibration patch overlaps the model')
    tones = dict.fromkeys(SPECK,110)
    for x,y in mask:
        inside = all((x+dx,y+dy) in mask for dx,dy in NEIGHBORS)
        tones[x,y] = 230 if inside else 110
    return tones


def recover(tones):
    """Keep weak cells connected to a strong interior, using only the scan.

    Disconnected faint detail can disappear. Spurious attached marks may
    survive. This is one illustrative cleanup, not a historical algorithm.
    """
    white = {q for q,value in tones.items() if value>=128}
    stack = list(white)
    while stack:
        x,y = stack.pop()
        for dx,dy in NEIGHBORS:
            q = x+dx,y+dy
            if q not in white and tones.get(q,0)>=90:
                stack.append(q)
                white.add(q)
    return frozenset(white)


def _spans(cells):
    rows = []
    for x,y in sorted(cells,key=lambda q:(q[1],q[0])):
        if rows and rows[-1][0]==y and rows[-1][2]==x:
            rows[-1][2] += 1
        else:
            rows.append([y,x,x+1])
    return rows


@lru_cache(maxsize=3)
def _events(kind):
    rows = [_pose(kind,t) for t in range(END+1)]
    air = [t for t,row in enumerate(rows) if min(row[3],row[5])>0]
    peak = max(range(len(rows)),key=lambda t:rows[t][1])
    return air[0]-1,peak,air[-1]+1


def _sheet(case,t):
    mask = _silhouette(_kind(case),t)
    if case in TIMES:
        return mask,PIN,()
    dx,dy = (round(x) for x in _mix(KEYS,SLIPS,t))
    pin = (PIN[0]+dx,PIN[1]+dy)
    shifted = _translate(mask,(dx,dy))
    if case=='shifted':
        return shifted,pin,()
    registered = align(shifted,pin)
    if case=='aligned':
        return registered,pin,()
    tones = faint_sheet(registered)
    strong = frozenset(q for q,v in tones.items() if v>=128)
    return (strong if case=='faded' else recover(tones)),pin,tones.keys()-strong


def frame(case,tick):
    """One JSON pose. Spans are [row,start column,end exclusive].

    Joints always describe the 3D rig. Registration affects only the copy
    on the tracing sheet. Physical contact and white floor cells are distinct.
    """
    _require(case,tick)
    k = _kind(case)
    ctrl = _pose(k,tick)
    rig = _rig(ctrl)
    mask,pin,weak = _sheet(case,tick)
    base = _silhouette('source',tick)
    last,peak,land = _events(k)
    phase = ('dip' if tick<5 else 'push' if tick<=last else 'rise' if tick<peak else
             'apex' if tick==peak else 'fall' if tick<land else 'absorb' if tick<=55 else 'settle')
    offset = [pin[i]-PIN[i] if case=='shifted' else 0 for i in range(2)]
    return dict(case=case,tick=tick,sampled=tick in TIMES[k],phase=phase,
                event={last:'lastContact',peak:'apex',land:'landing'}.get(tick),
                joints={name:list(point) for name,point in rig.items()},
                hipHeight=ctrl[1],soleHeights=[ctrl[3],ctrl[5]],
                contact=[ctrl[3]==0,ctrl[5]==0],
                measuredPin=list(pin),sheetOffset=offset,
                spans=_spans(mask),weakSpans=_spans(weak),white=len(mask),
                floorPixels=sum(y==FLOOR-1 for x,y in mask),
                missing=len(base-mask),extra=len(mask-base))


def report():
    runs = {}
    for k,ts in TIMES.items():
        last,peak,land = _events(k)
        err = [abs(_pose(k,t)[1]-_pose('source',t)[1]) for t in range(END+1)]
        moments = []
        for t in (PUSH,APEX,LAND):
            c = _pose(k,t)
            moments.append(dict(tick=t,hipHeight=round(c[1],3),soles=[round(c[j],3) for j in (3,5)],
                                changedCells=len(_silhouette(k,t)^_silhouette('source',t))))
        runs[k] = dict(samples=list(ts),lastContact=last,firstAir=last+1,apex=peak,
                       peakHeight=round(_pose(k,peak)[1],3),land=land,
                       maxHipError=round(max(err),3),moments=moments)
    def toe(mask):
        # Rightmost white cell in the lowest occupied row, measured from
        # the copy rather than inferred from the requested sheet movement.
        bottom = max(y for _,y in mask)
        return max(x for x,y in mask if y==bottom)
    slide,fixed = [],[]
    summary = []
    for t in range(END+1):
        source = _silhouette('source',t)
        shifted,pin,_ = _sheet('shifted',t)
        registered = align(shifted,pin)
        if t<=PUSH:
            slide.append(toe(shifted))
            fixed.append(toe(registered))
        tones = faint_sheet(registered)
        faded = {p for p,value in tones.items() if value>=128}
        recovered = recover(tones)
        summary.append(dict(tick=t,pin=list(pin),white=len(source),shiftError=len(shifted^source),
                            alignedError=len(registered^source),strong=len(faded),recovered=len(recovered),
                            restoredError=len(recovered^source),extra=len(recovered-source),
                            missing=len(source-recovered)))
    travel = _motion(LAND)[0]-_motion(PUSH)[0]
    gravity = round((2*_motion(APEX)[1]-_motion(APEX-1)[1]-_motion(APEX+1)[1])*HZ**2)
    return dict(hz=HZ,end=END,units='cm',flightTravel=travel,gravity=gravity,
                sheet=dict(width=WIDTH,height=HEIGHT,cmPerCell=CM,floor=FLOOR,left=LEFT,pin=list(PIN)),
                motion=runs,registration=dict(units='px',stanceDrift=max(slide)-min(slide),
                    alignedDrift=max(fixed)-min(fixed),toeRange=[min(slide),max(slide)],alignedToe=fixed[0],
                    maxAlignedCellError=max(r['alignedError'] for r in summary)),
                contour=dict(noiseCells=len(SPECK),maxExtra=max(r['extra'] for r in summary),
                             maxMissing=max(r['missing'] for r in summary)),
                sheets=[summary[t] for t in KEYS],source='synthetic articulated toy',
                filmed=False,manualTracing=False,gameInternals=False,
                assumptions=[
                    'Fixed orthographic view. Only the hip is ballistic. Arms and feet are posed.',
                    'Seven control poses are joined linearly, then leg joints are solved again.',
                    'Traces use the same 3D rig. Registration and contour tests use all 61 source frames.',
                    'The pin corrects integer translation only. No rotation, rescaling or camera motion.',
                    'Weak edge ink is simulated. Connected marks can be kept and isolated details lost.'
                ])
