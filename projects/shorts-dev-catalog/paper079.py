"""Input and position of each paper piece in the 079 classroom experiment."""
from math import sin,tau
from struct import pack,unpack

TURN=1<<18
SLOTS=1024
COUNT=45*55
EXTENT=120

def f32(x):
    return unpack('<f',pack('<f',x))[0]

def layout():
    seed=79
    primary=[]
    order=list(range(COUNT))
    for _ in order:
        seed=(1664525*seed+1013904223)&0xffffffff
        primary.append(seed>>14)
    for i in range(COUNT-1,0,-1):
        seed=(1664525*seed+1013904223)&0xffffffff
        j=seed%(i+1)
        order[i],order[j]=order[j],order[i]
    return tuple(primary),tuple(order)

INITIAL,ORDER=layout()
TABLE=tuple(f32(sin(tau*i/SLOTS))for i in range(SLOTS))

def step(piece,frame):
    if not 0<=piece<COUNT or not 0<=frame<64:raise ValueError('Outside the measured interval')
    return (INITIAL[piece]+3181*frame)%TURN

def slot(at):
    if not 0<=at<TURN:raise ValueError('Expected phase within one turn')
    return at//256

def values(at):
    idx=slot(at)
    x=at/(TURN//2)-1
    return TABLE[idx],f32(sin(tau*at/TURN)),f32(-4*x*(1-abs(x)))

def address(piece,frame,spread):
    idx=slot(step(piece,frame))
    return (ORDER[piece]*SLOTS+idx if spread else idx)*4

def point(piece,frame):
    at=step(piece,frame)
    return dict(paper=piece,frame=frame,phase=at,bin=slot(at),x=[z*EXTENT for z in values(at)],
                expected=sin(tau*at/TURN)*EXTENT,shared=address(piece,frame,False),
                scattered=address(piece,frame,True))

def peak(mark):
    piece=mark['index']
    row=point(piece,mark['frame'])
    k=('table','sin','approx').index(mark['method'])
    assert row['phase']==mark['angleStep']
    assert abs(row['expected']-mark['ideal']*EXTENT)<1e-7
    assert abs(row['x'][k]-mark['actual']*EXTENT)<1e-7
    assert abs(abs(row['x'][k]-row['expected'])-mark['maxPixelsAt120'])<1e-7
    return row
