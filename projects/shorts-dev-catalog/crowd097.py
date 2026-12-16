"""Ground-plane choreography for the camp. All positions and distances use metres."""
import math
from seating097 import Seats, ring, bench, STARTS, FINISH, compare

COATS=(0xffc042,0x42ddff,0xff819d,0x8fed74,0xf0a4ff,0xff8b48,0xffffff)
CIRCLE=ring()
COSTS=compare(STARTS,FINISH,[1,2,0])
EMPTY,HELD,TAKEN,CLOSED=range(4)


def ease(t):
    t=max(0.,min(1.,t))
    return t*t*(3-2*t)


def actor(i,start,end,t=0,look=None):
    """Sample by distance so the gait stops on the reserved spot."""
    dx,dz=end[0]-start[0],end[1]-start[1]
    length=math.hypot(dx,dz)
    u=ease(t)
    heading=math.degrees(math.atan2(dx,dz))
    if look is not None:
        x,z=look
        final=math.degrees(math.atan2(x-end[0],z-end[1]))
        heading+=((final-heading+180)%360-180)*ease((t-.79)/.21)
    return dict(id=i,x=start[0]+dx*u,y=start[1]+dz*u,
                color=COATS[i],angle=heading,phase=length*u/1.38,
                blend=ease(min(t,1-t)*9) if length else 0.)


def slot_table(places):
    rows=[]
    for j,(x,z) in enumerate(places.points):
        holder=next((k for k,v in places.holders.items() if v==j),-1)
        if j in places.blocked:
            status=CLOSED
        elif holder<0:
            status=EMPTY
        else:
            status=TAKEN if holder in places.occupied else HELD
        rows.append(dict(x=x,z=z,status=status,guest=holder))
    return rows


def fire(count,progress,*,wall=False,depart=None):
    """Six approaches, one extra waiting on the right. A vacated spot can be reclaimed."""
    seats=Seats(CIRCLE)
    if wall:
        for j,(_,z) in enumerate(CIRCLE):
            if z>1:
                seats.close(j)
    people=[]
    for i,goal in enumerate(CIRCLE):
        if i>=count or i in seats.blocked:
            continue
        start=tuple(k*1.58 for k in goal)
        assert seats.claim(i,start)==i
        if progress>=1:
            seats.arrive(i)
        if i==0 and depart is not None:
            assert progress>=1 and count==7
            seats.release(i)
            people.append(actor(i,goal,(3.38,1.47),depart*2.25))
        else:
            people.append(actor(i,start,goal,progress,(0.,0.)))
    if count==7:
        waiting=(4.24,-.33)
        if depart is None or depart<.46:
            people.append(actor(6,waiting,waiting,1,(0.,0.)))
        else:
            assert seats.claim(6,waiting)==0
            if depart>=1:
                seats.arrive(6)
            people.append(actor(6,waiting,CIRCLE[0],(depart-.46)/.54,(0.,0.)))
    return people,slot_table(seats)


def table(count,t):
    """The middle place goes first, so the next arrival picks a neighbouring spot."""
    seats=Seats(bench(5,1.32,0))
    people=[]
    for i,x in enumerate((.03, .46, -.81, 2.12,-2.17)[:count]):
        start=(x,-2.2)
        j=seats.claim(i,start)
        goal=seats.points[j]
        u=1 if i<count-1 else t
        if u>=1:
            seats.arrive(i)
        people.append(actor(i,start,goal,u,(goal[0],2.)))
    return people,slot_table(seats)


def formation(t,spacing):
    goals=bench(5,spacing,1.)
    seats=Seats(goals)
    people=[]
    for i,(start,goal) in enumerate(zip(bench(5,1.20,-1.55),goals)):
        seats.holders[i]=i
        if t>=1:
            seats.arrive(i)
        people.append(actor(i,start,goal,t,(goal[0],2.)))
    return people,slot_table(seats)


def routes(method,t,claims=3):
    seats=Seats(FINISH)
    people=[]
    for i in (1,2,0)[:claims]:
        seats.holders[i]=COSTS[method]['seats'][i]
    for i,start in enumerate(STARTS):
        if i in seats.holders:
            goal=FINISH[seats.holders[i]]
            if t>=1:
                seats.arrive(i)
            people.append(actor(i,start,goal,t,(goal[0],5.)))
        else:
            people.append(actor(i,start,start,1,(start[0],5.)))
    return people,slot_table(seats)


def same_mark(t):
    """Stop just before three independent straight routes converge."""
    target=(0.,-1.85)
    people=[actor(i,(x,-4.),target,t*.69) for i,x in enumerate((-2.95,0.,2.95))]
    return people,[dict(x=target[0],z=target[1],status=EMPTY,guest=-1)]
