"""One scene, one fixed snack, two eye heights. A positive-Z toy camera."""
from dataclasses import dataclass
from math import isfinite
from typing import NamedTuple


class Box(NamedTuple):
    name:str
    lo:tuple
    hi:tuple

CRATE=Box('crate',(-1.,0.,3.),(1.,1.2,3.25))
SNACK=Box('cheese',(-.28,0.,6.),(.28,.56,6.5))
LOW=1.6
HIGH=2.4
TARGET=(0.,.4,6.)
SCENE=(CRATE,SNACK)
FAR=12.


@dataclass(frozen=True)
class Camera:
    eye:float
    size:int=961

    def __post_init__(self):
        if self.size<3 or self.size%2==0 or not 0<self.eye<=4:
            raise ValueError('Expected an odd square view and a positive height')

    def project(self,point):
        x,y,z=point
        if not 0.<z<FAR or not all(map(isfinite,point)):raise ValueError(point)
        u,v=x/z,(self.eye-y)/z
        if not (-1<u<1 and -1<v<1):raise ValueError('Outside field')
        return (int((u+1)*self.size*.5),int((v+1)*self.size*.5)),z

    def direction(self,pixel):
        x,y=pixel
        if not (0<=x<self.size and 0<=y<self.size):raise ValueError(pixel)
        return ((2*x+1)/self.size-1,1-(2*y+1)/self.size,1.)

    def first(self,pixel,scene=SCENE):
        dx,dy,dz=self.direction(pixel)
        best=FAR
        name='sky'
        if dy<0 and -self.eye/dy<best:
            best=-self.eye/dy
            name='ground'
        for box in scene:
            hit=intersection((0.,self.eye,0.),(dx,dy,dz),box)
            if hit is not None and hit<best:
                best,name=hit,box.name
        return best,name

    def classify(self,point=TARGET,scene=SCENE):
        pixel,depth=self.project(point)
        front,name=self.first(pixel,scene)
        return dict(pixel=pixel,depth=depth,first=front,surface=name,visible=depth<=front+1.e-6)


def intersection(origin,direction,box):
    # Parameter t is the camera's forward depth because direction.z == 1.
    if direction[2]!=1.:raise ValueError('Expected positive unit z')
    near,far=0.,FAR
    for eye,delta,a,b in zip(origin,direction,box.lo,box.hi,strict=True):
        if abs(delta)<1.e-12:
            if not a<=eye<=b:return None
            continue
        p,q=(a-eye)/delta,(b-eye)/delta
        near=max(near,min(p,q))
        far=min(far,max(p,q))
        if near>far:return None
    return near


def height(eye,z,point=TARGET):
    return eye+(point[1]-eye)*z/point[2]


def seen_from_above(x,z):
    # Ceiling-free orthographic view, camera directly above the scene.
    tops=[(b.hi[1],b.name) for b in SCENE if b.lo[0]<=x<=b.hi[0] and b.lo[2]<=z<=b.hi[2]]
    return max(tops,default=(0.,'ground'))
