"""Three-dimensional greenhouse experiment in cell units, not a fluid solver."""
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import product
from math import exp, floor, isfinite


@dataclass(frozen=True)
class Room:
    layout: str = 'partition'
    opened: bool = False
    end: int = 12

    def clear(self, cell):
        x,y,z=cell
        if not (-self.end<=x<=self.end and 0<=y<5 and -6<=z<=6):
            return False
        if self.layout=='partition':
            return x!=0 or self.opened and 2<=z<=3 and y<3
        if self.layout=='aisle':
            return -1<=z<=1
        if self.layout=='hall':
            return True
        raise ValueError('Unknown layout')

    def neighbours(self, cell):
        x,y,z=cell
        # The animation gives vertical changes a cost of three rather than two.
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0)):
            node=x+dx,y+dy,z+dz
            if self.clear(node):
                yield node,3 if dy else 2


def spreading(room, start=(-2,1,-2)):
    """Dijkstra order. Ties use cell coordinates to make the order reproducible."""
    if not room.clear(start):
        raise ValueError('Source outside air')
    queue=[(0,start)]
    best={start:0}
    order=[]
    while queue:
        distance,cell=heappop(queue)
        if distance!=best[cell]:
            continue
        order.append((cell,distance))
        for adjacent,step in room.neighbours(cell):
            cost=distance+step
            if adjacent in best and best[adjacent]<=cost:
                continue
            best[adjacent]=cost
            heappush(queue,(cost,adjacent))
    return order


def mask(cells,center,radius,slot=False):
    """Clear cells in a sphere or within the radius of a line of ceiling vents."""
    if not isfinite(radius) or radius<=0:
        raise ValueError('Invalid vent size')
    u,v,w=center
    return {c for c in cells for x,y,z in [c]
            if (0 if slot else (x-u)**2)+(y-v)**2+(z-w)**2<=radius**2}


def density(field, point):
    """Cell centres have integral coordinates. The surrounding eight samples sum to unit weight."""
    result=0.
    base=[floor(p) for p in point]
    weights=[(1-(p-b),p-b) for p,b in zip(point,base)]
    for i,j,k in product(range(2),repeat=3):
        cell=base[0]+i,base[1]+j,base[2]+k
        result+=field.get(cell,0.)*weights[0][i]*weights[1][j]*weights[2][k]
    return result


def transmittance(densities, step, extinction=.5):
    if not 0<step<100 or not 0<=extinction<100:
        raise ValueError('Invalid distance or extinction')
    throughput=1.
    for d in densities:
        if not isfinite(d) or d<0:
            raise ValueError('Invalid density')
        throughput*=exp(-d*extinction*step)
    return throughput
