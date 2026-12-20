"""Episode 126: a crowd of floor couriers and one pass over their motion state.

The cache below is an address model. Nothing here times Python, a game engine
or a real processor. Coordinates are signed millimetres, velocities mm/tick.
"""
from collections import OrderedDict, defaultdict
from hashlib import sha256
from math import gcd
from struct import Struct

SIDE = 64
COUNT = SIDE * SIDE
PITCH = 2_000
SIGHT = 1_500
PHASES = 4
STATE = Struct('<iiii')  # x, z, dx, dz
LINE = 64
CAPACITY = 64  # lines, not KiB
SPACING = 256


def fleet(side=SIDE):
    """One stable identity for every courier, in floor row order."""
    if type(side) is not int or side < 1:
        raise ValueError('Positive row length required')
    return tuple((500+1_000*x, 500+1_000*z, 2+(z%3), (x%3)-1)
                 for z in range(side) for x in range(side))


def advance(record,ticks=1):
    x,z,dx,dz = record
    return x+ticks*dx,z+ticks*dz,dx,dz


def index_by_cell(rows):
    buckets = defaultdict(list)
    for i,(x,z,_,_) in enumerate(rows):
        buckets[x//PITCH,z//PITCH].append(i)
    return dict(buckets)


def neighbours(rows,i,buckets=None):
    """Compare directed queries on a single snapshot. Exclude self in both."""
    x,z = rows[i][:2]
    if buckets is None:
        ids = range(len(rows))
    else:
        # Every point within SIGHT lies in this cell or a touching cell,
        # because SIGHT <= PITCH. Use floor division even at negative x or z.
        col,row = x//PITCH,z//PITCH
        ids = (j for dz in (-1,0,1) for dx in (-1,0,1)
               for j in buckets.get((col+dx,row+dz),()))
    candidates,found = [],[]
    for other in ids:
        if other==i:
            continue
        candidates.append(other)
        a,b = rows[other][:2]
        if (a-x)**2+(b-z)**2<=SIGHT**2:
            found.append(other)
    return candidates,sorted(found)


def survey(rows):
    buckets = index_by_cell(rows)
    tests,hits,actors = ([0]*PHASES for _ in range(3))
    for i in range(len(rows)):
        candidates,found = neighbours(rows,i,buckets)
        group = i%PHASES
        actors[group]+=1
        tests[group]+=len(candidates)
        hits[group]+=len(found)
    return dict(allDirected=len(rows)*(len(rows)-1),localDirected=sum(tests),
                withinRadius=sum(hits),occupiedCells=len(buckets),
                frozenSnapshotByPhase=dict(queries=actors,candidates=tests,withinRadius=hits),
                positionsUpdatedPerTick=len(rows),maxDecisionAgeTicks=PHASES-1)


def delayed():
    """Agent zero checks at ticks 0 and 4. It can miss a new neighbour."""
    rows = ((0,0,4,0),(1_502,0,0,0))
    samples = []
    for t in range(PHASES+1):
        current = tuple(advance(p,t) for p in rows)
        _,actual = neighbours(current,0)
        if t%PHASES==0:
            remembered = actual
        samples.append(dict(tick=t,distance=current[1][0]-current[0][0],
                            current=len(actual),remembered=len(remembered)))
    return samples


def schedule(n,order):
    if order=='id':
        return list(range(n))
    if order=='phase':
        return [i for phase in range(PHASES) for i in range(phase,n,PHASES)]
    raise ValueError('Unknown traversal')


def addresses(n,layout,offset=0):
    """Relative byte addresses in a hypothetical aligned allocation."""
    if type(n) is not int or n<1 or type(offset) is not int or offset<0:
        raise ValueError('Invalid allocation')
    if layout=='packed':
        return [offset+i*STATE.size for i in range(n)]
    if layout=='wide':
        return [offset+i*LINE for i in range(n)]
    if layout=='scattered':
        # Deterministic permutation of separate, padded slots. No allocator
        # assumption about all objects in real games follows from this case.
        jump = n//2+1
        while gcd(jump,n)!=1:
            jump+=1
        return [offset+SPACING*((i*jump)%n) for i in range(n)]
    raise ValueError('Unknown placement')


def lines(address,width=LINE):
    """Line numbers touched by the half-open interval [address,address+16)."""
    if type(address) is not int or address<0 or type(width) is not int or width<1:
        raise ValueError('Invalid line or address')
    return tuple(range(address//width,(address+STATE.size-1)//width+1))


class Cache:
    """Cold fully associative LRU, write-allocate, write-back. No prefetch."""
    def __init__(self,capacity):
        if type(capacity) is not int or capacity<1:
            raise ValueError('Need positive line capacity')
        self.capacity = capacity
        self.resident = OrderedDict()
        self.requests = self.fills = self.dirty_evictions = 0

    def access(self,line,write):
        self.requests+=1
        hit = line in self.resident
        if hit:
            dirty = self.resident.pop(line)
        else:
            self.fills+=1
            if len(self.resident)==self.capacity:
                self.dirty_evictions+=int(self.resident.popitem(last=False)[1])
            dirty = False
        self.resident[line] = dirty or write
        return hit


def run(rows,layout='packed',order='id',*,capacity=CAPACITY,width=LINE,offset=0,keep=8):
    """Return all updated states in identity order plus the model counters.

    Initial loading, address generation and final inspection stay outside
    the trace. A record is read completely before its new x and z are stored.
    Only the first eight bytes are written, with no write to dx or dz.
    """
    if type(keep) is not int or keep<0:
        raise ValueError('Invalid trace length')
    n = len(rows)
    addr = addresses(n,layout,offset)
    ids = schedule(n,order)
    store = bytearray(max(addr)+STATE.size)
    for p,record in zip(addr,rows,strict=True):
        STATE.pack_into(store,p,*record)
    cache = Cache(capacity)
    seen = set()
    samples = []
    position = Struct('<ii')
    for step,i in enumerate(ids):
        base = addr[i]
        spans = lines(base,width)
        seen.update(spans)
        fetched = [k for k in spans if not cache.access(k,False)]
        before = STATE.unpack_from(store,base)
        after = advance(before)
        writes = range(base//width,(base+position.size-1)//width+1)
        alloc = [k for k in writes if not cache.access(k,True)]
        position.pack_into(store,base,*after[:2])
        if step<keep:
            samples.append(dict(step=step,id=i,address=base,lines=list(spans),
                                fetched=fetched,writeAllocate=alloc,fills=cache.fills,
                                before=list(before),after=list(after)))
    result = tuple(STATE.unpack_from(store,p) for p in addr)
    digest = sha256(b''.join(STATE.pack(*v) for v in result)).hexdigest()
    final_dirty = sum(cache.resident.values())
    info = dict(layout=layout,order=order,offset=offset,lineBytes=width,capacityLines=capacity,
                updates=n,usefulReadBytes=n*STATE.size,usefulWriteBytes=n*position.size,
                uniqueLines=len(seen),lineRequests=cache.requests,fills=cache.fills,
                refills=cache.fills-len(seen),fetchBytes=cache.fills*width,
                dirtyEvictions=cache.dirty_evictions,dirtyAtEnd=final_dirty,
                writebackBytesIfDrained=(cache.dirty_evictions+final_dirty)*width,
                stateSha256=digest,trace=samples)
    return result,info


def report():
    rows = fleet()
    reference = tuple(advance(p) for p in rows)
    cases = dict(scattered=dict(layout='scattered'),wide=dict(layout='wide'),
                 packed={},strided=dict(order='phase'),
                 fits=dict(order='phase',capacity=COUNT*STATE.size//LINE),
                 shifted=dict(offset=STATE.size))
    passes = {}
    for name,opts in cases.items():
        result,info = run(rows,**opts)
        if result!=reference:
            raise ValueError('Motion changed in '+name)
        passes[name] = info
    focus = 32*SIDE+32
    candidates,close = neighbours(rows,focus,index_by_cell(rows))
    return dict(count=len(rows),side=SIDE,cellMm=PITCH,radiusMm=SIGHT,
                motion=dict(fields=['x','z','dx','dz'],recordBytes=STATE.size,
                            coordinateUnit='mm',velocityUnit='mm per tick',
                            scatterStrideBytes=SPACING,phases=PHASES,identicalOutputs=True),
                search=survey(rows),focus=dict(id=focus,position=list(rows[focus][:2]),
                                              candidates=candidates,neighbours=close),
                staleDecision=delayed(),passes=passes,
                assumptions=['One cold pass, fully associative LRU, no prefetch, write-back and write-allocate.',
                             'Only motion record addresses count. Index, rendering and neighbour work excluded.',
                             'Neighbour comparison uses one frozen floor. Staggering can change decisions.',
                             'The cold fills model neither hardware timings nor frame rates.'],
                measuredFrameTime=False,measuredHardwareCounters=False,engineCaptured=False)
