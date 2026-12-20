"""The gallery floor uses decimetres. All portals are vertical and strictly ordered by x."""
from fractions import Fraction
from heapq import heappush, heappop
from math import hypot, atan2, degrees, dist

WIDTH, HEIGHT = 140, 80
START, END = (15, 15), (125, 65)
WALLS = [(30, 0, 50, 50), (80, 30, 100, 80)]
RADIUS = 3
CLEAR = RADIUS + 1


def astar(graph, start, end, metric):
    frontier = [(metric(start, end), 0, start)]
    parent = {start: None}
    cost = {start: 0}
    visited = []
    while frontier:
        _, g, here = heappop(frontier)
        if g != cost[here]:
            continue
        visited.append(here)
        if here == end:
            path = []
            while here is not None:
                path.append(here)
                here = parent[here]
            return path[::-1], visited
        for other in graph[here]:
            d = g + metric(here,other)
            if d < cost.get(other,float("inf")):
                cost[other] = d
                parent[other] = here
                heappush(frontier,(d + metric(other,end),d,other))
    raise ValueError("No connected path")


def grid():
    cells = {(x,y) for x in range(5, WIDTH, 10) for y in range(5, HEIGHT, 10)
             if not any(a <= x <= b and c <= y <= d for a,c,b,d in WALLS)}
    graph = {(x,y):[(x+i,y+j) for i,j in ((10,0),(0,10),(-10,0),(0,-10))
                    if (x+i,y+j) in cells] for x,y in cells}
    path,seen = astar(graph,START,END,lambda a,b:abs(a[0]-b[0]) + abs(a[1]-b[1]))
    return dict(tiles=sorted(cells),via=path,lookedAt=seen)


def corridor(clear):
    if type(clear) is not int or not 0 <= clear < 15:
        raise ValueError("Insufficient positive-width space")
    # Conservative square expansion around each obstacle, including its corners.
    a,b,c,d = 30-clear, 50+clear, 80-clear, 100+clear
    top = HEIGHT-clear
    rects=[(clear,clear,a,top), (a,50+clear,b,top), (b,clear,c,top),
           (c,clear,d,30-clear), (d,clear,WIDTH-clear,top)]
    graph = {i:[] for i in range(len(rects))}
    gates = {}
    for i,left in enumerate(rects):
        for j,right in enumerate(rects):
            lo,hi = max(left[1],right[1]),min(left[3],right[3])
            if left[2] == right[0] and lo < hi:
                graph[i].append(j)
                graph[j].append(i)
                gates[i,j] = (left[2],lo,hi)
    centers = [((l+r)/2,(b+t)/2) for l,b,r,t in rects]
    path,seen = astar(graph,0,4,lambda i,j:dist(centers[i],centers[j]))
    return dict(rects=rects,via=path,lookedAt=seen,gates=[gates[p] for p in zip(path,path[1:])])


def string_path(start, gates, end):
    """Intersect slope intervals until the next gate forces a turn at an earlier endpoint."""
    sequence = [*gates,(end[0],end[1],end[1])]
    last_x = start[0]
    for x,lo,hi in sequence:
        if x <= last_x or lo > hi:
            raise ValueError("Expected ordered vertical gates")
        last_x = x
    path, trace = [start],[]
    first = 0
    while first < len(sequence):
        x0,y0 = path[-1]
        lower,upper = None,None
        for j in range(first,len(sequence)):
            x,y1,y2 = sequence[j]
            low,high = Fraction(y1-y0,x-x0),Fraction(y2-y0,x-x0)
            pivot = None
            if upper and low > upper[0]:
                pivot = upper
            elif lower and high < lower[0]:
                pivot = lower
            if pivot:
                path.append(pivot[2])
                first = pivot[1]+1
                trace.append(dict(fromPoint=(x0,y0),test=j,corner=pivot[2]))
                break
            if not lower or low > lower[0]:
                lower = low,j,(x,y1)
            if not upper or high < upper[0]:
                upper = high,j,(x,y2)
            trace.append(dict(fromPoint=(x0,y0),test=j,lower=lower[2],upper=upper[2]))
        else:
            path.append(end)
            break
    return path,trace


def metrics(path):
    vectors = [(c-a,d-b) for (a,b),(c,d) in zip(path,path[1:])]
    angles = [abs(degrees(atan2(u*y-v*x, u*x+v*y))) for (u,v),(x,y) in zip(vectors,vectors[1:])]
    return dict(metres=sum(hypot(*v) for v in vectors)/10,turns=sum(v>0 for v in angles),
                angle=sum(angles))


def point_to_line(p,a,b):
    u,v = b[0]-a[0], b[1]-a[1]
    if not (u or v):
        return dist(p,a)
    t = max(0,min(1,((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v)))
    return hypot(a[0]+t*u-p[0], a[1]+t*v-p[1])


def clearance(path):
    """Minimum separation for a path along or outside the rectangular walls."""
    best = min(min(x,y,WIDTH-x,HEIGHT-y) for x,y in path)
    for a,b in zip(path,path[1:]):
        for l,f,r,t in WALLS:
            # Clip to both closed slabs. An interior crossing has separation zero.
            low,high = 0,1
            for x,y,lo,hi in [(a[0],b[0],l,r),(a[1],b[1],f,t)]:
                if x == y:
                    if not lo <= x <= hi:
                        high = -1
                else:
                    s,e = sorted([(lo-x)/(y-x),(hi-x)/(y-x)])
                    low,high = max(low,s),min(high,e)
            if low <= high:
                return 0
            best = min(best,*(point_to_line(c,a,b) for c in [(l,f),(r,f),(r,t),(l,t)]))
            for x,y in [a,b]:
                best=min(best,hypot(max(0,l-x,x-r),max(0,f-y,y-t)))
    return best


def report():
    gr = grid()
    gr['metrics'] = metrics(gr['via'])
    versions = {}
    for label,margin in [('point',0),('robot',CLEAR)]:
        mesh = corridor(margin)
        path,trace = string_path(START,mesh['gates'],END)
        versions[label] = dict(mesh,path=path,trace=trace,metrics=metrics(path),
                               minCm=10*clearance(path),paddingCm=10*margin)
    return dict(units='decimetres except named fields',radiusCm=10*RADIUS,
                start=START,end=END,obstacles=WALLS,grid=gr,**versions)
