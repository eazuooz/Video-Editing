"""193. A fixed glass-bottom raft over one continuous, repeating wave.

Original teaching fixture in metres at 60 Hz. Orthographic rays look down
and along +Z. The near face of the well is an invisible rectangular mask.
The glass floor is transparent. An opaque rear wall stops rays reaching
distant water through the well. No fluid, buoyancy or game solver inferred.
"""
from math import atan, cos, degrees, floor, hypot, isfinite, tau

HZ,PERIOD=60,120
AMPLITUDE,WAVE=0.2,4
STEPS=16                       # linear mesh segments per metre, extruded along Z
HALF,FRONT,BACK=2.,-.75,.75
BOTTOM,RIM=-.5,1.
MIN_SLOPE,MAX_SLOPE=.25,.5     # metres of camera descent per metre forward
DIST,SPAN=10.,5.4
MODES=('none','screen','depth')
PROBES={'near':-1.5,'seam':FRONT,'well':0.,'far':1.5}


def _tick(tick):
    if type(tick)!=int or tick<0:
        raise ValueError('Expected a nonnegative 60 Hz tick')
    return tick%PERIOD


def _number(v):
    return type(v) in (int,float) and isfinite(v)


def _node(i,t):
    length=WAVE*STEPS
    phase=(i*PERIOD-t*length)%(PERIOD*length)
    if phase in (PERIOD*length//4,3*PERIOD*length//4):
        return 0.
    return AMPLITUDE*cos(tau*phase/(PERIOD*length))


def height(x,tick):
    """Exact height between adjacent mesh vertices. No clipping at the hull."""
    t=_tick(tick)
    if not _number(x):
        raise ValueError('Invalid surface location')
    q=(x%WAVE)*STEPS
    i=floor(q)
    a=q-i
    return (1-a)*_node(i,t)+a*_node(i+1,t)


def profile(tick):
    """Visible slice of the infinite periodic strip. Join each pair across Z."""
    t=_tick(tick)
    return [[i/STEPS,_node(i,t)] for i in range(-3*STEPS,3*STEPS+1)]


def camera(slope=MAX_SLOPE):
    if not _number(slope) or not MIN_SLOPE<=slope<=MAX_SLOPE:
        raise ValueError('Use the calibrated viewing angles')
    c=1/hypot(1,slope)
    s=c*slope
    return dict(slope=slope,downDegrees=degrees(atan(slope)),span=SPAN,
                eye=[0.,DIST*s,-DIST*c],forward=[0.,-s,c],up=[0.,c,s])


def project(point,slope=MAX_SLOPE):
    """Top-left native 1080 coordinates and linear distance along the view ray."""
    if not isinstance(point,(list,tuple)) or len(point)!=3 or not all(map(_number,point)):
        raise ValueError('Expected a finite XYZ location')
    camera(slope)
    x,y,z=point
    c=1/hypot(1,slope)
    return [540+1080*x/SPAN,540-1080*(y+slope*z)*c/SPAN,DIST+(z-slope*y)*c]


def _hit(x,y,z,face,slope):
    # Trace the same orthographic ray to the specified vertical plane.
    h=y+(z-face)*slope
    if abs(x)<=HALF and BOTTOM<=h<=RIM:
        return [x,h,face]
    return None


def sample(x,z,tick,mode='depth',slope=MAX_SLOPE):
    """Test one water point before and after masking, keeping rear occlusion separate."""
    if mode not in MODES or not _number(z) or not -3<=z<=3:
        raise ValueError('Expected a mask mode and Z in the observation strip')
    water=[x,height(x,tick),z]
    u,v,d=project(water,slope)
    plate=_hit(*water,FRONT,slope)
    wall=_hit(*water,BACK,slope)
    blocked=wall is not None and z>=BACK
    # Compute the signed depth difference directly. Subtracting two distances
    # near 10 m would round some nearly coincident points to the same value.
    delta=(z-FRONT)*hypot(1,slope) if plate else None
    order=('miss' if plate is None else 'front' if delta<0 else 'behind' if delta>0 else 'equal')
    masked=not blocked and ((mode=='screen' and plate is not None) or
                            (mode=='depth' and order=='behind'))
    return dict(water=water,pixel=[u,v],depth=d,plate=plate,
                plateDepth=project(plate,slope)[2] if plate else None,
                delta=delta,order=order,blocked=blocked,masked=masked,visible=not (blocked or masked))


def frame(tick,mode='depth',slope=MAX_SLOPE,x=0.):
    """One clock for all panes. Vary slope with tick held fixed to isolate the camera."""
    t=_tick(tick)
    if not _number(x) or abs(x)>SPAN/2:
        raise ValueError('Probe column outside the view')
    return dict(tick=tick,seconds=tick/HZ,phase=t,mode=mode,camera=camera(slope),
                profile=profile(t),column=x,
                probes={name:sample(x,z,t,mode,slope) for name,z in PROBES.items()})


def grid(tick,mode,slope=MAX_SLOPE):
    """Count 20 by 24 fixed world-space centres, not image area or all ocean points."""
    counts=dict(total=0,wall=0,drawn=0,masked=0,insideDrawn=0,frontLost=0,otherLost=0)
    for i in range(20):
        x=(i-9.5)/4
        for j in range(24):
            z=(j-11.5)/4
            r=sample(x,z,tick,mode,slope)
            inside=abs(x)<HALF and FRONT<z<BACK
            counts['total']+=1
            counts['wall']+=r['blocked']
            counts['drawn']+=r['visible']
            counts['masked']+=r['masked']
            counts['insideDrawn']+=inside and r['visible']
            counts['frontLost']+=z<FRONT and r['masked']
            counts['otherLost']+=not inside and z>=FRONT and r['masked']
    return counts


def report():
    t=PERIOD//4
    compare={mode:grid(t,mode) for mode in MODES}
    snapshots=[frame(t,mode) for mode in MODES]
    probes=snapshots[-1]['probes']
    return dict(hz=HZ,period=PERIOD,waveMetres=WAVE,amplitude=AMPLITUDE,
                well=[2*HALF,BACK-FRONT],plate=[FRONT,BOTTOM,RIM],tick=t,slope=MAX_SLOPE,
                order={name:dict(order=p['order'],delta=round(p['delta'],6) if p['plate'] else None,
                                 wall=p['blocked'],masked=p['masked'],drawn=p['visible'])
                       for name,p in probes.items()},
                gridMetres=.25,grid=compare,viewProbe=[0.,-2.25],
                screenLostBySlope=[[m,sample(0.,-2.25,t,'screen',m)['masked']]
                                   for m in (MIN_SLOPE,MAX_SLOPE)],
                changesSurface=any(s['profile']!=snapshots[0]['profile'] for s in snapshots[1:]),
                gameImplementationMeasured=False)
