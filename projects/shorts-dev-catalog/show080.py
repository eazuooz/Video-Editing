"""080: sample a designed light-and-water cue. Heights in metres, time in seconds."""
from bisect import bisect_right
from math import isfinite

RATE=60
SECONDS=4
# Each handle is (time, height, tangent). Adjacent segments share a tangent.
HANDLES=((0,0,0),(1,1,2),(2,3,0),(3,1,-2),(4,0,0))


def clock(t):
    if not isfinite(t) or not 0<=t<=SECONDS:
        raise ValueError("Outside the programmed show")


def height(t):
    """Cubic Hermite segments with the explicit handle slopes used by AnimationCurve."""
    clock(t)
    j=min(int(t),len(HANDLES)-2)
    a,h,s=HANDLES[j]
    b,k,r=HANDLES[j+1]
    u=(t-a)/(b-a)
    return (h+(k-h)*u*u*(3-2*u)
            +(b-a)*u*(1-u)*((1-u)*s-u*r))


def bake(intervals):
    if type(intervals) is not int or intervals<=0 or SECONDS*RATE%intervals:
        raise ValueError("Use evenly spaced whole frames")
    return tuple((i*SECONDS/intervals,height(i*SECONDS/intervals)) for i in range(intervals+1))


def lookup(table,t):
    clock(t)
    times=[row[0] for row in table]
    if len(times)<2 or times[0]!=0 or times[-1]!=SECONDS or any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError("Invalid schedule")
    i=min(bisect_right(times,t)-1,len(table)-2)
    a,h=table[i]
    b,k=table[i+1]
    u=(t-a)/(b-a)
    return i,u,h if t<b else k,h+(k-h)*u


def errors(table):
    moments=[j/RATE for j in range(SECONDS*RATE+1)]
    rows=[]
    for t in moments:
        slot,u,held,line=lookup(table,t)
        rows.append((abs(held-height(t)),abs(line-height(t))))
    return [max(enumerate(series),key=lambda p:p[1]) for series in zip(*rows)]


COARSE=bake(4)
FINE=bake(16)
