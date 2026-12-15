"""Compare an eye and a lamp in the snack scene. Forward depth uses the same camera twice."""
from functools import lru_cache
from math import atan,cos,sin,pi
from typing import NamedTuple
import numpy as np
from snack078 import CRATE, SNACK, FAR, LOW, HIGH, TARGET, Camera, height

# The lamp and eye share an axial direction. Compare the mark on the box
# with a second point on the floor, so illuminating the mark need not illuminate the floor.
FLOOR=(0.,0.,5.9)
LAMP=3.1
BARRIER=(-1.,1.,4.0,4.16,2.2)

class Pixel(NamedTuple):
    tag:str
    xy:tuple
    cameraZ:float
    nearest:float
    visible:bool

def observe(eye,target=TARGET,screen=961):
    cam=Camera(eye,screen)
    entry=cam.classify(target)
    return Pixel(entry['surface'],entry['pixel'],entry['depth'],entry['first'],entry['visible'])

def fan(h,wall=False,count=17):
    if count<=1 or count%2!=1 or h<=0:raise ValueError((h,count))
    lo,hi,a,b,top=BARRIER if wall else (CRATE.lo[0],CRATE.hi[0],CRATE.lo[2],CRATE.hi[2],CRATE.hi[1])
    for k in range(count):
        angle=(k-(count-1)/2)*(.46*pi/(count-1))
        z=7*cos(angle)
        if h<top and lo<=a*sin(angle)/cos(angle)<=hi:z=min(z,a)
        yield (z*sin(angle)/cos(angle),h,z)

def hovering():
    # At the height of the first eye a horizontal line misses the crate.
    return list(fan(LOW))[8][2]>TARGET[2] and not observe(LOW).visible

def segment(eye,target):
    x,y,z=target
    if not (x==0 and z>CRATE.hi[2]):raise ValueError(target)
    a,b=[height(eye,v,target)for v in (CRATE.lo[2],CRATE.hi[2])]
    if a<=CRATE.hi[1]:
        d=CRATE.lo[2]
    elif b<=CRATE.hi[1]:
        d=(eye-CRATE.hi[1])*z/(eye-y)
    else:d=z
    return (0.,height(eye,d,target),d)

@lru_cache(8)
def scan(eye,size=961):
    """Independent raster reference used for checking GPU readback, row zero at top."""
    Camera(eye,size)
    if eye<=CRATE.hi[1]:raise ValueError('The demonstration is above both boxes')
    q=(2*np.arange(size,dtype=np.float64)+1)/size-1
    depth=np.full((size,size),FAR,dtype=np.float64)
    falling=q>0
    ground=np.full((size,1),FAR,dtype=np.float64)
    ground[falling,0]=eye/q[falling]
    np.minimum(depth,ground,out=depth)
    for box in (CRATE,SNACK):
        a,b=box.lo[2],box.hi[2]
        t=np.full((size,1),FAR,dtype=np.float64)
        t[falling,0]=np.maximum(a,(eye-box.hi[1])/q[falling])
        good=(q[:,None]>0)&(t<=b)&(t<=ground)&(t*q>=box.lo[0])&(t*q<=box.hi[0])
        np.minimum(depth,t,out=depth,where=good)
    depth.flags.writeable=False
    return depth

def probes(eye):
    cam=Camera(eye)
    u,v=cam.project(TARGET)[0]
    cols=(0,164,u-36,u,u+36,796,960)
    rows=(0,405,480,488,522,v-4,v,v+4,642,775,907)
    for y in rows:
        for x in cols:
            z,name=cam.first((x,y))
            yield (x,y,z,name)

def elevations():
    return [i/100 for i in range(160,241)]
