"""Reproduce the three examples using local geometry. No assumptions about a game's code."""
from math import hypot,cos,sin,radians,acos,degrees,isclose,pi

def unit(v):
    length=hypot(*v)
    if length<1e-8:return None
    return tuple(x/length for x in v)

def similarity(u,v):
    a,b=unit(u),unit(v)
    if not a or not b:return None
    return max(-1,min(1,sum(x*y for x,y in zip(a,b,strict=True))))

def fov(point,blocked=False):
    # Horizontal section with 120 degrees total and inclusive boundaries.
    c=similarity((1,0),point)
    if c is None:return 'same point'
    if c<.5-1e-8:return 'angle'
    if hypot(*point)>6+1e-8:return 'range'
    return 'wall' if blocked else 'visible'

def door(start,end):
    # Previous side owns the boundary until the next strictly positive or negative sample.
    x0,z0=start;x1,z1=end
    if x0*x1>=0:return None
    z=z0+(z1-z0)*(-x0)/(x1-x0)
    if abs(z)>1:return None
    c=similarity((1,0),(x1-x0,z1-z0))
    return 'garden' if c>0 else 'hall'

def passage(trace):
    # Retain the most recent contact if the player crosses in several steps.
    last=None;touch=None;events=[]
    for p in trace:
        if p[0]==0:
            touch=p
            continue
        if last is not None and p[0]*last[0]<0:
            if touch is None:
                result=door(last,p)
            elif abs(touch[1])<=1:
                result='garden' if p[0]>0 else 'hall'
            else:
                result=None
            if result:events.append(result)
        last=p;touch=None
    return events

def ray(angle,r=1):
    return (r*cos(radians(angle)),r*sin(radians(angle)))

def light(angle):
    return max(0.,similarity((1,0),ray(angle)))

def test():
    assert fov((0,0))=='same point'
    for a in range(-1800,1801):
        p=ray(a/10,4.)
        c=similarity((1,0),p)
        assert abs(degrees(acos(c))-abs(a/10))<1.e-5
        assert (fov(p)=='visible')==(abs(a)<=600)
        assert isclose(light(a/10),max(0,cos(radians(a/10))),abs_tol=1e-8)
    assert fov((6,0))=='visible' and fov((6.01,0))=='range' and fov((3,0),True)=='wall'
    assert isclose(similarity((1,0),ray(60,2)),similarity((1,0),ray(60,5)))
    close=ray(0,1);far=ray(70,5)
    assert far[0]>close[0] and fov(far)=='angle' and fov(close)=='visible'
    cases=[
        ([(-1,0),(1,0)],['garden']),([(1,0),(-1,0)],['hall']),
        ([(-1,0),(-1,0)],[]),([(-1,0),(0,0),(-1,0)],[]),
        ([(-1,0),(0,0),(0,0),(1,0)],['garden']),
        ([(-1,2),(1,2)],[]),([(-1,0),(0,1),(1,2)],['garden']),
        ([(-1,0),(0,2),(1,0)],[]),([(-1,0),(0,0),(1,0),(0,0),(-1,0)],['garden','hall'])]
    for trace,expected in cases:assert passage(trace)==expected
    return dict(angles=3601,distanceLimit=6,halfAngle=60,unscaledNear=close[0],unscaledFar=round(far[0],4),
                doorTests=len(cases),main=[dict(deg=a,dot=round(similarity((1,0),ray(a)),5),
                direct=round(light(a),5),cone=fov(ray(a,4))) for a in [0,59.9,60,60.1,70,90,120,180]])
if __name__=='__main__':print(test())
