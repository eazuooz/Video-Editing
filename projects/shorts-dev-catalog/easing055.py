"""Progress is angle / open angle. t is elapsed time / period."""
from math import isfinite

# Endpoints of the four parabolic arcs, then peaks of the last three.
CONTACTS = (4/11,8/11,10/11,1.0)
PEAKS = (6/11,9/11,10.5/11)
HANDLE = 0.66

def unit(t):
    if not isfinite(t) or not 0 <= t <= 1:
        raise ValueError(t)
    return t

def steady(t):
    return unit(t)

def smooth(t):
    return t*t*(3-2*unit(t))

def smoother(t):
    return t**3*(10+t*(6*unit(t)-15))

def cubic(t):
    return 4*t**3 if unit(t)<=.5 else 1-4*(1-t)**3

def bounce(t):
    # Net progress of a ball falling from rest. Each peak is 1/4 of the last.
    unit(t)
    if t<CONTACTS[0]:
        return (11*t/4)**2
    for i,end in enumerate(CONTACTS[1:]):
        if t<=end:
            return 1-.25**(i+1)+(11*(t-PEAKS[i])/4)**2

def bezier(t,handle=HANDLE):
    # Cubic control points (0,0), (h,0), (1-h,1), (1,1).
    # Solve x(u)=t first. Using y(t) directly would return the same curve for every h.
    unit(t)
    unit(handle)
    if t in (0.,.5,1.):
        return t
    a,b=0.,1.
    for _ in range(44):
        u=(a+b)*.5
        x=3*(1-u)*u*((1-u)*handle+u*(1-handle))+u**3
        if x<t:
            a=u
        else:
            b=u
    return smooth((a+b)/2)

def readings():
    return dict(quarter={f.__name__:f(.25) for f in (steady,smooth,smoother,cubic,bezier)},
                contact=list(CONTACTS),rebound=[1-bounce(t) for t in PEAKS],
                centerSpeed=dict(steady=1,cubic=3,bezier=1/(1-HANDLE)))
