"""071: oriented crates about a vertical axis, plus an independent sphere example."""
from dataclasses import dataclass
from itertools import combinations
from math import cos, sin, radians, dist, isfinite

EPS=1e-9


@dataclass(frozen=True)
class Parcel:
    x:float
    z:float
    angle:float=0.
    width:float=1.2
    depth:float=.6
    bottom:float=0.
    height:float=.55

    def __post_init__(self):
        if not all(map(isfinite,vars(self).values())) or min(self.width,self.depth,self.height)<=0:
            raise ValueError('box dimensions')

    def axes(self):
        c,s=cos(radians(self.angle)),sin(radians(self.angle))
        return (c,s),(-s,c)

    def span(self,axis):
        """Interval cut out by projecting the whole crate along a unit axis."""
        x,z=axis
        (a,b),(c,d)=self.axes()
        radius=.5*(self.width*abs(a*x+b*z)+self.depth*abs(c*x+d*z))
        mid=self.x*x+self.z*z
        return mid-radius,mid+radius

    def bounds(self):
        return self.span((1,0)),self.span((0,1)),(self.bottom,self.bottom+self.height)

    def corners(self):
        (a,b),(c,d)=self.axes()
        return [(self.x+(i*a*self.width+j*c*self.depth)/2,
                 self.z+(i*b*self.width+j*d*self.depth)/2)
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]


def gap(a,b):
    return max(b[0]-a[1],a[0]-b[1])


def broad(a,b):
    return all(gap(u,v)<=EPS for u,v in zip(a.bounds(),b.bounds(),strict=True))


def narrow(a,b):
    if gap(a.bounds()[2],b.bounds()[2])>EPS:return False
    return all(gap(a.span(axis),b.span(axis))<=EPS for axis in (*a.axes(),*b.axes()))


def pairs(boxes):
    all_pairs=set(combinations(range(len(boxes)),2))
    candidates={(i,j) for i,j in all_pairs if broad(boxes[i],boxes[j])}
    contacts={(i,j) for i,j in candidates if narrow(boxes[i],boxes[j])}
    return all_pairs,candidates,contacts


def crates():
    # Three rows of packages, with a gap between some rotated neighbours.
    return [Parcel(x,z,turn) for z,turn in ((-1.65,-45),(0.,0.),(1.65,45))
            for x in (-1.74,-.55,.38,1.64)]


def sphere_contact(a,b,r=.30,s=.20):
    """Points on both spheres, normal from A to B and one illustrative midpoint."""
    if len(a)!=3 or len(b)!=3 or min(r,s)<=0 or not all(map(isfinite,(*a,*b,r,s))):
        raise ValueError('3D centres and positive radii')
    length=dist(a,b)
    if length>r+s+EPS:return None
    if length==0:raise ValueError('coincident centres have no unique normal')
    normal=[(y-x)/length for x,y in zip(a,b,strict=True)]
    first=[x+i*r for x,i in zip(a,normal,strict=True)]
    second=[x-i*s for x,i in zip(b,normal,strict=True)]
    mid=[(x+y)/2 for x,y in zip(first,second,strict=True)]
    return dict(normal=normal,onA=first,onB=second,midpoint=mid,depth=max(0.,r+s-length))


def dock(filled):
    if filled:return [Parcel(0,0,width=2.4,depth=2)]
    return [Parcel(x,0,width=.4,depth=2) for x in (-1.,1.)]+[Parcel(0,.8,width=1.6,depth=.4)]
