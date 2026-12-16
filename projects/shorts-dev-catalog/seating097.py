"""Assign parking places for independent 3D camp visitors, in metres on the XZ plane."""
from math import cos, sin, tau, dist, inf, isfinite


def ring(n=6, radius=2.4):
    if n < 1 or not isfinite(radius) or radius <= 0:
        raise ValueError("Invalid circle")
    return [(radius*cos(tau*i/n), radius*sin(tau*i/n)) for i in range(n)]


def bench(count, gap=1.35, z=1.):
    if count < 1 or not isfinite(gap) or gap <= 0:
        raise ValueError("Invalid row")
    return [(gap*(i-.5*(count-1)),z) for i in range(count)]


class Seats:
    """Only a visitor holding the reservation can sit or return it."""
    def __init__(self, points):
        self.points=tuple(points)
        self.blocked=set()
        self.holders={}
        self.occupied=set()

    def claim(self, guest, origin):
        if guest in self.holders:
            return self.holders[guest]
        vacant=set(range(len(self.points)))-self.blocked-set(self.holders.values())
        if not vacant:
            return None
        j=min(vacant,key=lambda i:(dist(origin,self.points[i]),i))
        self.holders[guest]=j
        return j

    def arrive(self, guest):
        if guest not in self.holders:
            raise ValueError("No reservation")
        self.occupied.add(guest)

    def release(self, guest):
        self.occupied.discard(guest)
        return self.holders.pop(guest,None)

    def close(self, j):
        if not 0 <= j < len(self.points):
            raise IndexError(j)
        self.blocked.add(j)
        for guest,place in list(self.holders.items()):
            if place==j:
                self.release(guest)
                return guest


def assign(cost):
    """Shortest augmenting path form of the Hungarian algorithm, rows <= columns."""
    if not cost:
        return []
    n,m=len(cost),len(cost[0])
    if n>m or any(len(row)!=m or not all(map(isfinite,row)) for row in cost):
        raise ValueError("Need a finite cost for every pair and enough places")
    # Column 0 starts a new path. All real columns and rows are one-based.
    u=[0.]*(n+1)
    v=[0.]*(m+1)
    owner=[0]*(m+1)
    previous=[0]*(m+1)
    for added in range(1,n+1):
        owner[0]=added
        j=0
        slack=[inf]*(m+1)
        visited=set()
        while owner[j]:
            visited.add(j)
            i=owner[j]
            delta=inf
            for k in range(1,m+1):
                if k in visited:
                    continue
                reduced=cost[i-1][k-1]-u[i]-v[k]
                if reduced<slack[k]:
                    slack[k],previous[k]=reduced,j
                if slack[k]<delta:
                    delta,nxt=slack[k],k
            for k in range(m+1):
                if k in visited:
                    u[owner[k]]+=delta
                    v[k]-=delta
                else:
                    slack[k]-=delta
            j=nxt
        while j:
            owner[j]=owner[previous[j]]
            j=previous[j]
    allocation=[None]*n
    for j,i in enumerate(owner[1:]):
        if i:
            allocation[i-1]=j
    return allocation


STARTS=[(2,1),(3,-4),(4,1)]
FINISH=bench(3,3.,3.)


def compare(starts, targets, order):
    if sorted(order)!=list(range(len(starts))) or len(starts)!=len(targets):
        raise ValueError("The demonstration needs one turn and one seat per visitor")
    seats=Seats(targets)
    for i in order:
        seats.claim(i,starts[i])
    costs=[[dist(p,q) for q in targets] for p in starts]
    greedy=[seats.holders[i] for i in range(len(starts))]
    left_to_right=sorted(range(len(starts)),key=lambda i:starts[i][0])
    by_x=dict(zip(left_to_right,sorted(range(len(targets)),key=lambda j:targets[j][0])))
    sorted_ids=[by_x[i] for i in range(len(starts))]
    result={}
    for method,ids in [('first',greedy),('order',sorted_ids),('minimum',assign(costs))]:
        legs=[costs[i][j]for i,j in enumerate(ids)]
        result[method]=dict(seats=ids,legs=legs,total=sum(legs))
    return result
