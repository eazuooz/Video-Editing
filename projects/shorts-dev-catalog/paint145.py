"""145. Independent floor-striping robot, exact rectangle measurements at 60 Hz.

X is forward, Y up, Z across the lane. Lengths in metres. Two orthographic
views point down or from -Z. A telescoping work head retracts into a folding
housing. No game assets, character model, simulated observer or renderer.
"""
from fractions import Fraction as F
from math import atan2, degrees

HZ = 60
END = 330
RAISE, EXTEND, STOP, RETRACT, FOLD = 30,60,240,270,300
CASES = ('plain','nozzle','cover','height','bright','shadow','work','work-shadow')
# Elevation sine and cosine. For world (x,y,z) the picture is (x,s*z+c*y).
VIEWS = {'top':(F(1),F(0)), 'angle':(F(4,5),F(3,5))}
COLORS = {'floor':0xBC9B78, 'paint':0x118B85, 'bright':0xFFF3D5,
          'side':0x134C5A, 'shade':0x0C2637}
HALF_X, HALF_Z = F(3,5), F(2,5)
LOW,HIGH = F(1,10), F(9,10)
REACH,HALF_TIP = F(3,10), F(1,10)
TIP_BOTTOM,TIP_TOP = F(1,2), F(13,20)
HALF_STRIPE = F(3,5)
# Static paint test used in cover/height/bright/shadow only.
PATCH = (-F(9,10),-HALF_STRIPE,F(9,10),HALF_STRIPE)
# Finite floor, including the oblique rays and shadows of the tallest pose.
FLOOR = (-F(3),-F(2),F(3),F(2))


def _time(case,tick):
    if type(case)!=str or case not in CASES:
        raise ValueError('Unknown striping trial')
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Expected a recording tick in 0..330')


def _smooth(tick,duration):
    t=F(min(duration,max(0,tick)),duration)
    return t*t*(3-2*t)


def _drive(t,duration):
    """Distance and speed. Half-second ramps, cruise at 1.2 m/s."""
    v=F(6,5)
    distance=v*F(duration-30,HZ)
    if t<=0:
        return F(0),F(0)
    if t>=duration:
        return distance,F(0)
    if t<30:
        u=F(t,HZ)
        return v*u*u,2*v*u
    if t>duration-30:
        u=F(duration-t,HZ)
        return distance-v*u*u,2*v*u
    return v*F(t-15,HZ),v


def _box(part,x0,x1,z0,z1,bottom,top,skin):
    return (part,x0,x1,z0,z1,bottom,top,skin)


def _rig(x,h,reach,body_skin,nozzle_skin):
    # X interiors are disjoint. The part inside the housing is not exposed.
    right=x+HALF_X
    pieces=[_box('housing',x-HALF_X,right,-HALF_Z,HALF_Z,F(0),h,body_skin)]
    if reach:
        if h<TIP_TOP:
            raise ValueError('Lower the housing only after retracting the nozzle')
        pieces.append(_box('nozzle',right,right+reach,-HALF_TIP,HALF_TIP,
                           TIP_BOTTOM,TIP_TOP,nozzle_skin))
    return pieces


def _foot(piece):
    _,x0,x1,z0,z1,*_=piece
    return x0,z0,x1,z1


def _shadow(piece):
    _,x0,x1,z0,z1,y0,y1,_=piece
    return x0,z0-y1,x1,z1-y0


def _area(rect):
    return (rect[2]-rect[0])*(rect[3]-rect[1]) if rect else F(0)


def _cut(a,b):
    if not a or not b:
        return None
    x0,v0,x1,v1=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])
    return (x0,v0,x1,v1) if x1>x0 and v1>v0 else None


def _numbers(seq):
    return [float(v) for v in seq] if seq is not None else None


def _coverage(pieces,patch,x):
    outlines=[_foot(box) for box in pieces]
    flipped=[(2*x-r,z0,2*x-l,z1) for l,z0,r,z1 in outlines]
    common=sum(_area(_cut(a,b)) for a in outlines for b in flipped)
    foot=sum(_area(box) for box in outlines)
    covered=sum(_area(_cut(box,patch)) for box in outlines)
    return dict(paintedM2=float(_area(patch)),footprintM2=float(foot),
                underM2=float(covered),underFraction=float(covered/foot),
                fullyOverPaint=covered==foot,oppositeOverlapM2=float(common),
                oppositeXorM2=float(2*(foot-common)))


def _view(pieces,patch,shadows,s,c):
    """Compare a filled picture to the same painted floor with no robot.

    Only top and near (-Z) sides face these cameras. The two pieces do not
    overlap in X, so all visible areas can be integrated by rectangle clips.
    One visible shadow means new contrast even if the top exactly matches.
    """
    def project_floor(rect):
        return (rect[0],s*rect[1],rect[2],s*rect[3]) if rect else None
    paint=project_floor(patch)
    floor=project_floor(FLOOR)
    body=top_difference=side_difference=blocked=shadow=shadow_paint=F(0)
    for part in pieces:
        _,x0,x1,z0,z1,y0,y1,skin=part
        top=(x0,s*z0+c*y1,x1,s*z1+c*y1)
        side=(x0,s*z0+c*y0,x1,s*z0+c*y1)
        silhouette=(x0,side[1],x1,top[3])
        if _cut(silhouette,floor)!=silhouette:
            raise ValueError('Camera ray outside the experiment floor')
        body+=_area(silhouette)
        blocked+=_area(_cut(silhouette,paint))
        match=_area(_cut(top,paint)) if skin=='paint' else F(0)
        top_difference+=_area(top)-match
        # A dark side differs from both paint and the bare floor.
        side_difference+=_area(side)
        if shadows:
            # Parallel light from +Z at 45 degrees projects z to z-y.
            cast=project_floor(_shadow(part))
            if _cut(cast,floor)!=cast:
                raise ValueError('Shadow outside the experiment floor')
            hidden=_cut(cast,silhouette)
            shadow+=_area(cast)-_area(hidden)
            shadow_paint+=_area(_cut(cast,paint))-_area(_cut(hidden,paint))
    difference=top_difference+side_difference
    total=difference+shadow
    return dict(projectedRobotM2=float(body),matchingM2=float(body-difference),
                topContrastM2=float(top_difference),sideContrastM2=float(side_difference),
                robotContrastM2=float(difference),exposedShadowM2=float(shadow),
                changedM2=float(total),unchanged=total==0,
                projectedPaintM2=float(_area(paint)),blockedPaintM2=float(blocked),
                unblockedPaintM2=float(_area(paint)-blocked),
                shadedPaintM2=float(shadow_paint),litPaintM2=float(_area(paint)-blocked-shadow_paint))


def _work(tick):
    distance,speed=_drive(tick-EXTEND,STOP-EXTEND)
    x=distance-F(3,2)
    height=LOW+(HIGH-LOW)*_smooth(min(tick,FOLD-tick),RAISE)
    reach=REACH*_smooth(min(tick-RAISE,RETRACT-tick),EXTEND-RAISE)
    start=-F(3,2)+HALF_X+REACH
    # Continuous sweep of a transverse line directly below the extended tip.
    # The deposited strip is retained while the head retracts and folds.
    patch=(start,-HALF_STRIPE,start+distance,HALF_STRIPE) if distance else None
    phase=('raising' if tick<RAISE else 'extending' if tick<EXTEND else
           'painting' if tick<STOP else 'retracting' if tick<RETRACT else
           'folding' if tick<FOLD else 'parked')
    return x,speed,height,reach,patch,phase


def frame(case,tick):
    """Absolute frame. All geometry uses metres, with [x0,z0,x1,z1] rectangles.

    The footprint is a top projection, not a tyre-contact or collision test.
    Spray is enabled over [tick,tick+1). Patch is the area already deposited.
    views.top and views.angle measure projected differences in square metres
    at unit scale. No perceived visibility or pixel counts are inferred.
    """
    _time(case,tick)
    x=speed=reach=F(0)
    height=HIGH
    patch=None
    phase=case
    work=case in ('work','work-shadow')
    if work:
        x,speed,height,reach,patch,phase=_work(tick)
    elif case=='nozzle':
        reach=REACH*_smooth(tick,30)
    elif case=='cover':
        distance,speed=_drive(tick,120)
        x=distance-F(9,5)
        patch,reach=PATCH,REACH
    elif case in ('height','bright','shadow'):
        height=LOW+(HIGH-LOW)*_smooth(tick,60)
        patch=PATCH
    parts=_rig(x,height,reach,'bright' if case=='bright' else 'paint',
               'bright' if work else 'paint')
    boxes=[dict(part=name,minXYZ=_numbers((x0,y0,z0)),maxXYZ=_numbers((x1,y1,z1)),
                top=skin,side='side') for name,x0,x1,z0,z1,y0,y1,skin in parts]
    shadows=case in ('shadow','work-shadow')
    spray=work and EXTEND<=tick<STOP
    line=x+HALF_X+reach
    return dict(case=case,tick=tick,phase=phase,x=float(x),vx=float(speed),
                height=float(height),extension=float(reach),boxes=boxes,
                nozzleXYZ=_numbers((line,TIP_BOTTOM,F(0))) if reach else None,
                spray=spray,patch=_numbers(patch),
                applicatorXZ=_numbers((line,-HALF_STRIPE,line,HALF_STRIPE)) if spray else None,
                shadowRects=[_numbers(_shadow(p)) for p in parts] if shadows else [],
                shadows=shadows,coverage=_coverage(parts,patch,x),
                views={k:_view(parts,patch,shadows,s,c) for k,(s,c) in VIEWS.items()})


def report():
    """Boundaries and comparison poses for a silent, independent 3D prototype."""
    samples={'plain':(0,), 'nozzle':(0,15,30), 'cover':(0,60,89,90,120),
             'height':(0,30,60), 'bright':(0,60), 'shadow':(0,60),
             'work':(0,30,60,150,240,270,300), 'work-shadow':(270,300)}
    def pose(case,t):
        f=frame(case,t)
        return {k:f[k] for k in ('tick','phase','x','height','extension','spray','patch','coverage','views')}
    return dict(hz=HZ,end=END,floor=_numbers(FLOOR),colors=dict(COLORS),
                bodyWidth=float(2*HALF_X),bodyDepth=float(2*HALF_Z),nozzleWidth=float(2*HALF_TIP),
                stripeWidth=float(2*HALF_STRIPE),workTicks=[RAISE,EXTEND,STOP,RETRACT,FOLD],
                cameras={name:dict(sine=float(s),cosine=float(c),elevation=degrees(atan2(s,c)))
                         for name,(s,c) in VIEWS.items()},
                cases={case:[pose(case,t) for t in ticks] for case,ticks in samples.items()},
                assumptions=[
                    'Original telescoping floor marker. The tip points along +X. Opposite means a half turn.',
                    'One continuous stripe under a transverse applicator. No paint droplets, brush texture or drying.',
                    'World-space footprint coverage is separate from projected picture differences.',
                    'Unit orthographic projection from above or from -Z. No surface outlines or perspective.',
                    'The matching top has exactly the paint colour. Near sides use a different dark tone.',
                    'Optional hard shadows project onto the floor at 45 degrees toward -Z.',
                    'No claim of invisibility under other lights, shading, viewing directions or motion.'
                ],gameInternals=False,rendered=False,observerTested=False)
