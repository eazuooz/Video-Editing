"""Independent side-view exhibits, in metres. The 60 Hz clock indexes poses.

Two mounts have a common axle. Locking it enforces identical pitch. Unlocking
it permits rotation but never separation. Both displays are quasi-static,
with no inertial loads, slosh, grip law, drive model or game-specific data.
Angles suffixed Deg are counterclockwise from world +X, with +Y upward.
"""
from math import asin, atan, cos, degrees, hypot, sin, sqrt

HZ=60
CASES=('rigid','hinged')
BOWL_END,CART_END=180,240
WIDTH,HEIGHT,DEPTH,FILL=.20,.08,.10,.06
RADIUS,RISE,ARM=.30,.18,.90
TOUCH=-sqrt(RISE*(2*RADIUS-RISE))
EPS=1.e-9


def _check(case,tick,end):
    if case not in CASES or type(tick)!=int or not 0<=tick<=end:
        raise ValueError('Unknown mount or invalid display tick')


def bowl(case,tick):
    """Rectangular test vessel, pivot through the centres of the two end rims.

    A balanced cradle hangs below the axle. With the bearing open we take
    the stable level equilibrium. With it locked the vessel follows the base.
    Liquid drains freely over the low lip. Both ends of the bottom stay wet
    throughout this particular tilt range, so mean fluid depth gives volume.
    """
    _check(case,tick,BOWL_END)
    grade=min(tick,BOWL_END-tick)/300
    peak=min(tick,BOWL_END//2)/300
    base=atan(grade)
    slope=grade if case=='rigid' else 0.
    angle=atan(slope)
    half=WIDTH/2
    # Maximum tilt already experienced determines how much water remains.
    mean=min(FILL,HEIGHT-half*peak) if case=='rigid' else FILL
    left,right=mean+half*slope,mean-half*slope
    assert 0<right<=left<=HEIGHT+EPS

    def world(x,y,a=angle):
        return [x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)]
    def rim(x,h):
        return world(x,h-HEIGHT)
    vessel=[rim(-half,HEIGHT),rim(-half,0),rim(half,0),rim(half,HEIGHT)]
    surface=[rim(-half,left),rim(half,right)]
    return dict(case=case,tick=tick,pivot=[0.,0.],grade=grade,baseDeg=degrees(base),
                bowlDeg=degrees(angle),jointDeg=degrees(angle-base),
                support=[world(-.17,-.16,base),world(.17,-.16,base)],
                vessel=vessel,surface=surface,waterDepth=[left,right],
                lipClearance=vessel[0][1]-surface[0][1],
                remainingMl=round(mean*WIDTH*DEPTH*1e6,8),
                spilledMl=round((FILL-mean)*WIDTH*DEPTH*1e6,8))


def height(x):
    """Lowest possible axle above flat floor y=0 and solid step x>=0,y<=RISE."""
    if x<=TOUCH:
        return RADIUS
    if x>=0:
        return RADIUS+RISE
    return RISE+sqrt(RADIUS**2-x*x)


def clearance(x,y):
    """Signed separation from the nearest solid surface, not vertical travel."""
    if x>=0:
        return y-RISE-RADIUS
    return min(y,hypot(x,max(0.,y-RISE)))-RADIUS


def _root(f):
    # Every residual used below is decreasing on this short positive interval.
    lo,hi=0.,asin(RISE/ARM)
    if f(lo)<=0:
        return lo
    if f(hi)>EPS:
        raise ValueError('Step outside supported geometry')
    for _ in range(50):
        mid=(lo+hi)/2
        if f(mid)>0:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2


def cart(case,tick):
    """Two equal carts share the middle axle. A guide advances its X position.

    An external fixture holds the leading wheel on the obstacle profile.
    The rigid beam pivots down about that wheel until either remaining
    wheel reaches the ground. The hinge instead lets each span set its own
    pitch. This prescribes the support convention, not the driving force.
    """
    _check(case,tick,CART_END)
    x=(tick-CART_END//2)/80
    mid=height(x)
    def front_y(a):
        return height(x+ARM*cos(a))
    def back_y(a):
        return height(x-ARM*cos(a))
    if case=='rigid':
        def residual(a):
            dy=ARM*sin(a)
            y=front_y(a)-dy
            return min(y-mid,y-dy-back_y(a))
        rear=front=_root(residual)
        mid=front_y(front)-ARM*sin(front)
    else:
        rear=_root(lambda a:mid-ARM*sin(a)-back_y(a))
        front=_root(lambda a:front_y(a)-ARM*sin(a)-mid)
    wheels=[[x-ARM*cos(rear),mid-ARM*sin(rear)],
            [x,mid],[x+ARM*cos(front),mid+ARM*sin(front)]]
    gaps=[clearance(*p) for p in wheels]
    if min(gaps)<-EPS:
        raise ArithmeticError('Wheel enters the terrain')
    gaps=[0. if g<=EPS else g for g in gaps]
    contacts=[]
    for (u,v),gap in zip(wheels,gaps):
        if gap:
            contacts.append(None)
        elif u<=TOUCH:
            contacts.append([u,0.])
        else:
            contacts.append([max(0.,u),RISE])
    return dict(case=case,tick=tick,pivot=wheels[1].copy(),wheels=wheels,gap=gaps,
                contacts=contacts,touching=gaps.count(0.),rearDeg=degrees(rear),
                frontDeg=degrees(front),jointDeg=degrees(front-rear))


def frame(display,case,tick):
    if display=='bowl':
        return bowl(case,tick)
    if display=='cart':
        return cart(case,tick)
    raise ValueError('Unknown display')


def report():
    def compact(r):
        if 'remainingMl' in r:
            return dict(degrees=round(r['bowlDeg'],5),remainingMl=r['remainingMl'],
                        spilledMl=r['spilledMl'],depthMm=[round(d*1000,4) for d in r['waterDepth']])
        return dict(jointDeg=round(r['jointDeg'],5),touching=r['touching'],
                    gapMm=[round(1000*g,5) for g in r['gap']])
    def samples(fn,times):
        return {str(t):{case:compact(fn(case,t)) for case in CASES} for t in times}
    return dict(hz=HZ,quasiStatic=True,bowlEnd=BOWL_END,cartEnd=CART_END,
                tank=[WIDTH,HEIGHT,DEPTH],initialDepth=FILL,peakGrade=bowl('rigid',90)['grade'],
                firstLossTick=next(t for t in range(BOWL_END+1) if bowl('rigid',t)['spilledMl']>0),
                bowl=samples(bowl,[90,180]),step=RISE,radius=RADIUS,axleDistance=ARM,
                cart=samples(cart,[84,144]),
                minContacts={c:min(cart(c,t)['touching'] for t in range(CART_END+1)) for c in CASES})
