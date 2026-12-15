"""Orthographic pick and three ways to fly the firefly across a flower bed.
Distance is measured along the ground plan. The cursor selects a point on the
surface, not on a plane through the insect.
"""
from dataclasses import dataclass
from math import sin,cos,radians,isfinite

LENGTH = 8.
CLEARANCE = .75
WIDTH = 3.
# Consecutive corners with identical X describe the vertical face of a step.
TRAILS = {
    'flat': ((0.,0.),(8.,0.)),
    'ramp': ((0.,0.),(2.,0.),(6.,2.),(8.,2.)),
    'descent': ((0.,2.),(2.,2.),(6.,0.),(8.,0.)),
    'constant': ((0.,0.),(8.,2.)),
    'step': ((0.,2.),(4.,2.),(4.,0.),(8.,0.)),
}

def floor(key,x):
    if not isfinite(x) or not 0 <= x <= LENGTH:
        raise ValueError('outside garden')
    path = TRAILS[key]
    for (a,b),(c,d) in zip(path,path[1:]):
        if a<=x<c:
            return b+(d-b)*(x-a)/(c-a)
    return path[-1][1]

def fly(key,method,x,click=8.):
    ground=floor(key,x)
    origin=floor(key,0.)
    if method=='level':
        h=origin
    elif method=='cursor':
        if not (0<click<=LENGTH):
            raise ValueError('the cursor must define a direction')
        h=origin+x*(floor(key,click)-origin)/click
    elif method=='follow':
        h=ground
    else:
        raise ValueError(method)
    return x,h+CLEARANCE,0.

def gap(key,method,x,click=8.):
    return fly(key,method,x,click)[1]-floor(key,x)

def dot(p,q):
    return sum(x*y for x,y in zip(p,q,strict=True))

@dataclass(frozen=True)
class Camera:
    yaw:float=-30.
    down:float=36.
    centre:tuple=(4.,1.25,0.)

    @property
    def axes(self):
        a,b=map(radians,(self.yaw,self.down))
        return ((cos(a),0.,-sin(a)),(sin(a)*sin(b),cos(b),cos(a)*sin(b)),
                (sin(a)*cos(b),-sin(b),cos(a)*cos(b)))

    def plane(self,xyz):
        r,u,_=self.axes
        delta=tuple(x-y for x,y in zip(xyz,self.centre,strict=True))
        return dot(delta,r),dot(delta,u)

    def pick(self,key,uv):
        r,u,d=self.axes
        if not all(map(isfinite,uv)) or len(uv)!=2:
            raise ValueError('nonfinite cursor')
        # Start well in front of the garden. Solve each segment independently
        # and keep the first actual surface on the viewing ray.
        x,y,z=[self.centre[k]+uv[0]*r[k]+uv[1]*u[k]-16*d[k] for k in range(3)]
        path=TRAILS[key]
        hits=[]
        for (a,b),(c,e) in zip(path,path[1:]):
            dx,dy=c-a,e-b
            det=d[0]*dy-d[1]*dx
            if abs(det)<1e-10:
                continue
            t=((a-x)*dy-(b-y)*dx)/det
            s=((a-x)*d[1]-(b-y)*d[0])/det
            depth=z+t*d[2]
            if t>=0 and -1e-8<=s<=1+1e-8 and abs(depth)<=WIDTH/2+1e-8:
                hits.append((t,(x+t*d[0],y+t*d[1],depth)))
        return min(hits)[1] if hits else None

def polyline(key,method,stop=8.,click=8.):
    # Never connect the two ledges with an invented inclined path.
    chunks=[[]]
    for j in range(161):
        x=min(stop,j*.05)
        if key=='step' and method=='follow' and x>=4 and len(chunks)==1:
            chunks[0].append((4.,2.+CLEARANCE,0.))
            chunks.append([])
        chunks[-1].append(fly(key,method,x,click))
        if x>=stop:
            break
    return chunks
