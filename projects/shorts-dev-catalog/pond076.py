"""Between decisions in the pond. Positions use the unit grid from flock076."""
from math import atan2,cos,degrees,dist,pi,sin
import flock076 as sim

FLOW=sim.field()
WAY=sim.follow(sim.START,FLOW)
STRAIGHT=sim.follow(sim.START,sim.field(water=sim.CELLS),sim.CELLS)
RUN=sim.handoff()
APPROACH=RUN['group']
DOCK=RUN['move'][1]
WAIT=RUN['station']
COUNT=18
LANES=(-1,0,1)

def clamp(u):
    return max(0.,min(u,1.))

def ease(u):
    t=clamp(u)
    return t*t*(3.-2.*t)

def heading(v):
    return degrees(atan2(*v))

def add(p,d,t=1.):
    return p[0]+t*d[0],p[1]+t*d[1]

def walk(path,steps):
    """Move one grid square per step. Face the next cell at the corner."""
    if len(path)<2 or not 0<=steps<=len(path)-1:
        raise ValueError((len(path),steps))
    i=min(int(steps),len(path)-2)
    d=sim.difference(path[i+1],path[i])
    return add(path[i],d,steps-i),heading(d)

def lane_sample(lane,t):
    pos=sim.curve(lane,t)
    d=sim.difference(sim.curve(lane,min(1.,t+.0001)),sim.curve(lane,max(0.,t-.0001)))
    return pos,heading(d)

def entries(first,lag=.19):
    """Show successive arrivals. Do not stack unseen ducks at either endpoint."""
    if lag<=0:raise ValueError('departure interval')
    for row in range(COUNT//3):
        u=first-row*lag
        if 0<=u<=1:
            for lane in LANES:
                yield row,lane,*lane_sample(lane,u)

def circling(turns):
    """Stay in the cell where the assignment failed, then meet the route again."""
    phi=2*pi*(turns%1.)
    x,z=WAIT
    return (x+.235*sin(phi),z+.235*(1-cos(phi))),degrees(phi)

def candidates():
    """Costs of the immediate neighbours of the waiting cell, for the A* close-up."""
    target=DOCK[-1]
    for p in sim.neighbours(WAIT,sim.POND):
        h=sim.heuristic(p,target)
        yield p,1,h,1+h

def arrows():
    for p in sorted(sim.POND):
        if p!=sim.GOAL:
            yield p,sim.follow(p,FLOW)[1]

def group_sample(t):
    """Follow the arrows while making a small space for the duck to our right."""
    p,angle=walk(APPROACH,t)
    # Demonstrate the same one-step steering offset as in the earlier close-up.
    # It fades out before the corner and never changes the selected cell.
    if 1.<t<3.:
        lateral=sim.drift(0,sim.FOCUS,sim.HEADINGS)[0]
        p=add(p,(lateral,0.),sin(pi*(t-1.)/2)**2)
    return p,angle
