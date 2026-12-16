"""A small, unitless flame model. Grid axes in memory are z, y, x.
The scalar fields are illustrative, not a solver for combustion chemistry.
Velocities are in cells per step. Simulation time advances at 60 Hz.
"""
from dataclasses import dataclass
import numpy as np
from scipy.ndimage import map_coordinates

WIDTH,HEIGHT,DEPTH=36,40,18
SHAPE=(DEPTH,HEIGHT,WIDTH)
grid=np.indices(SHAPE,dtype=np.float32)
z,y,x=grid[0]-8.5,grid[1]+.5,grid[2]-17.5
patch=np.clip(1.4-(x/6.6)**2-(z/3.4)**2,0,1)*(y<3)
empty=np.zeros(SHAPE,dtype=bool)


@dataclass(frozen=True)
class Prop:
    name: str='none'
    cx: float=0.
    cy: float=20.
    drift: float=0.

    def cells(self):
        dx,dy=x-self.cx,y-self.cy
        if self.name=='pot':
            # The rim is wider than the base.
            return (abs(dy)<=3.5)&(dx*dx+z*z<(7.8+.22*dy)**2)
        if self.name=='steak':
            return ((dx+.37*dy)/7.6)**2+((dy-.23*dx)/3.0)**2+(z/3.8)**2<1
        if self.name=='ball':
            return dx*dx+dy*dy+z*z<=4.5**2
        if self.name=='none':
            return empty
        raise ValueError(self.name)


def scalar():
    return np.zeros(SHAPE,dtype=np.float32)


def translate(data,axis,direction):
    # The outside pressure is ambient. No wraparound between opposite sides.
    dst=np.roll(data,direction,axis=axis)
    where=[slice(None)]*3
    where[axis]=0 if direction>0 else -1
    dst[tuple(where)]=0
    return dst


def divergence(velocity):
    return sum(velocity[k]-translate(velocity[k],k,1) for k in range(3))


def project(velocity,blocked,drift=0.,iterations=18):
    """Positive face velocities with solid boundary values fixed in the solve."""
    solid=[]
    for k in range(3):
        face=blocked | translate(blocked,k,-1)
        velocity[k][face]=drift if k==2 else 0.
        solid.append(face)
    rhs=divergence(velocity)
    rhs[blocked]=0
    before=float(np.sqrt(np.sum(rhs*rhs,dtype=np.float64)))
    count=6-sum(s.astype(np.int8)+translate(s,k,1) for k,s in enumerate(solid))
    # Negative outer faces are closed. Positive outer faces have zero ambient pressure.
    for k in range(3):
        count[grid[k]==0]-=1
    count[blocked]=1
    if np.any(count<=0):raise ValueError("Isolated cavity")
    pressure=scalar()
    for _ in range(iterations):
        adjacent=sum(translate(pressure,k,1)+translate(pressure,k,-1) for k in range(3))
        pressure=(adjacent-rhs)/count
        pressure[blocked]=0
    for k in range(3):
        gradient=translate(pressure,k,-1)-pressure
        gradient[solid[k]]=0
        velocity[k]-=gradient
    after=divergence(velocity)
    after[blocked]=0
    return before,float(np.sqrt(np.sum(after*after,dtype=np.float64)))


def advect(field,origin):
    return map_coordinates(field,origin,order=1,mode='grid-constant',cval=0.,prefilter=False)


class Plume:
    def __init__(self):
        self.v=np.zeros_like(grid)
        self.heat=scalar()
        self.fuel=scalar()
        self.smoke=scalar()
        self.t=0

    def centre_velocity(self):
        return np.array([.5*(a+translate(a,k,1))for k,a in enumerate(self.v)])

    def step(self,prop=Prop(),rise=True,curl=True,wind=0.):
        blocked=prop.cells()
        origin=grid-self.centre_velocity()
        self.v=np.stack([advect(a,origin)for a in self.v])*.988
        # Gravity is omitted. Buoyancy lifts the hot regions. Opposing eddies
        # add detail without changing the background input in the control.
        if rise:
            self.v[1]+=.168*self.heat
        if curl:
            phase=self.t*.103
            impulse=.079*np.minimum(self.heat*2,1)
            self.v[2]+=impulse*np.sin(y*.48+x*.18-phase+z*.25)
            self.v[1]-=impulse*.375*np.sin(y*.48+x*.18-phase+z*.25)
            self.v[0]+=impulse*.7*np.cos(x*.34+y*.15-phase)
        self.v[2]+=float(wind)*np.minimum(self.heat*2,1)
        self.div=project(self.v,blocked,prop.drift)
        origin=grid-self.centre_velocity()
        for a in (self.heat,self.fuel,self.smoke):a[blocked]=0
        fuel=advect(self.fuel,origin)
        heat=advect(self.heat,origin)
        smoke=advect(self.smoke,origin)
        feed=patch*(.93+.07*np.cos(self.t*.21+x*.7))
        fuel=np.maximum(fuel,feed)
        heat=np.maximum(heat,feed)
        change=np.minimum(fuel,.048*heat)
        self.fuel=fuel-change
        self.heat=np.minimum(1.,heat*.963+change*.96)
        self.smoke=np.minimum(1.,smoke*.982+change*.52)
        for a in (self.heat,self.fuel,self.smoke):a[blocked]=0
        self.t+=1

    def emission(self):
        # Fade at the exit instead of a hard cut against the box.
        exit_weight=np.clip((HEIGHT-.5-y)/10,0,1)
        return np.clip((self.heat-.30)/.7,0,1)**2*exit_weight

    def lamp(self):
        light=self.emission()
        total=float(light.sum())
        if total==0:return (0.,0.,0.,0.)
        return tuple(float((a*light).sum())/total for a in (x,y,z))+(total,)
