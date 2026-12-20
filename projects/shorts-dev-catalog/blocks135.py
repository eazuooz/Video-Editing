"""A miniature underground canal. Independent rules, no engine or game data.

Square cells are 10 units across. X is right, Z towards the viewer (down the
map) and Y up. A cell ID is z*7+x. The face *drawn* on the next row never
adds a second solid. The only lamp and straight boat test are on row 3.
"""
from collections import deque

HZ, W, H = 60, 7, 7
SIZE, HEIGHT, RADIUS = 10, 4, 2
WATER, STONE, SHUT, OPEN = 0, 1, 2, 3
LAYERS = ('bed', 'top', 'rim', 'face', 'inlay', 'beam')
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
DIRECTIONS = ((0,-1,NORTH), (1,0,EAST), (0,1,SOUTH), (-1,0,WEST))
START, GATE, EXIT = 22, 24, 26
FOCUS = 23                 # floor at (2,3), beneath the wall at (2,2)
WALL, BACK = FOCUS-W, FOCUS-2*W
LAYER_TICKS, GAP = 20, 7
SPLIT = LAYER_TICKS*len(LAYERS)
JOIN = 2*SPLIT
RELEASE = JOIN+30          # handle turns, latch changes once at the end
STEP = 30                  # one cell of travel in half a second
END = RELEASE+4*STEP
CASES = ('closed', 'leak', 'stale', 'open')
CLOSED = tuple(map(int, ''.join((
    '1111111',
    '1011001',
    '1011101',
    '1002001',
    '1101011',
    '1001001',
    '1111111',
))))


def replace(grid, i, value):
    return grid[:i]+(value,)+grid[i+1:]


OPENED = replace(CLOSED,GATE,OPEN)
THIN = replace(CLOSED,BACK,WATER)


def solid(value):
    return value in (STONE,SHUT)


def neighbours(i):
    x,z = i%W,i//W
    for dx,dz,bit in DIRECTIONS:
        if 0<=x+dx<W and 0<=z+dz<H:
            yield i+dx+dz*W,bit


def connections(grid,i):
    return sum(bit for j,bit in neighbours(i) if solid(grid[j]))


def motif(x,z):
    """One, two or three brass pins. Same nonnegative world coordinates on both clients."""
    if type(x)!=int or type(z)!=int or min(x,z)<0:
        raise ValueError('Expected nonnegative integer coordinates')
    return 1+((31*x+79*z+13*x*z+41)%101)%3


def front(grid,i,look=2):
    """A single course has a lip, a backed course has a double band.

    Look 1 cannot see the backing. Its explicit fallback is a single lip.
    This is our trim convention, not a general rule about masonry.
    """
    if look not in (1,2):
        raise ValueError('Look one or two rows up')
    if i<W or solid(grid[i]) or not solid(grid[i-W]):
        return 0
    if grid[i-W]==SHUT:
        return 3
    return 2 if look==2 and connections(grid,i-W)&NORTH else 1


def emit(grid,i):
    """Output placements as (layer, destination, tile). Only the face shifts."""
    wall=solid(grid[i])
    yield 'bed',i,1 if wall else 2
    if not wall:
        return
    yield 'top',i,2 if grid[i]==SHUT else 1
    rim=15 ^ connections(grid,i)
    if rim:
        yield 'rim',i,rim
    if i+W<W*H and not solid(grid[i+W]):
        yield 'face',i+W,front(grid,i+W)
    if grid[i]==STONE and rim:
        yield 'inlay',i,motif(i%W,i//W)


def inlays(grid,order):
    """Process a patch in any order. Use world cell IDs even for a partial patch."""
    return {i:tile for i in order for key,_,tile in emit(grid,i) if key=='inlay'}


def section(grid):
    """True vertical front and its 45-degree parallel projection, in board units."""
    x,z=FOCUS%W*SIZE,FOCUS//W*SIZE
    vertices=[[x,0,z],[x+SIZE,0,z],[x+SIZE,HEIGHT,z],[x,HEIGHT,z]]
    return dict(source=WALL,destination=FOCUS,back=BACK,topMask=connections(grid,WALL),
                window=[grid[FOCUS+dz*W+dx] for dz in (-1,0,1) for dx in (-1,0,1)],
                oneRow=front(grid,FOCUS,1),twoRows=front(grid,FOCUS,2),
                vertices=vertices,projected=[[a,c+HEIGHT-b] for a,b,c in vertices],
                floorSolid=solid(grid[FOCUS]))


def route(grid):
    """Shortest four-way path, endpoints included. An empty path means unreachable."""
    if solid(grid[START]) or solid(grid[EXIT]):
        return []
    prev={START:None}
    pending=deque([START])
    while pending:
        i=pending.popleft()
        if i==EXIT:
            out=[]
            while i is not None:
                out.append(i)
                i=prev[i]
            return out[::-1]
        for j,_ in neighbours(i):
            if j not in prev and not solid(grid[j]):
                prev[j]=i
                pending.append(j)
    return []


def center(i):
    return (i%W)*SIZE+SIZE//2


def transect(grid):
    """First closed cell on the lamp's horizontal segment, or the exit centre."""
    visible=[]
    for i in range(START,EXIT+1):
        if solid(grid[i]):
            return dict(blocker=i,endX=i%W*SIZE,lit=visible,shadow=list(range(i+1,EXIT+1)))
        visible.append(i)
    return dict(blocker=None,endX=center(EXIT),lit=visible,shadow=[])


def layers(grid,lit):
    out={key:[0]*(W*H) for key in LAYERS}
    for i in range(W*H):
        for key,j,tile in emit(grid,i):
            assert not out[key][j]
            out[key][j]=tile
    for i in lit:
        out['beam'][i]=1
    return out


def readers(case):
    """Break one consumer on purpose in each counterexample."""
    if case not in CASES:
        raise ValueError('Unknown valve trial')
    state=OPENED if case in ('open','stale') else CLOSED
    boards=dict.fromkeys(('picture','collision','lamp','map','route'),state)
    if case=='leak':
        boards['lamp']=OPENED
    if case=='stale':
        boards['collision']=CLOSED
    return boards


def stack(tick):
    """Lift top first, settle bed first. Offsets add to each layer's native height."""
    if type(tick)!=int or not 0<=tick<=END:
        raise ValueError('Tick outside the demonstration')
    t=max(0,min(tick,JOIN-tick))
    return [GAP*(j+1)*max(0,min(LAYER_TICKS,t-(5-j)*LAYER_TICKS))/LAYER_TICKS
            for j in range(len(LAYERS))]


def frame(case,tick):
    """Absolute 60 Hz tick. The boat tries moving even if the planner has no route."""
    lift=stack(tick)
    boards=readers(case)
    if tick<RELEASE:
        boards=readers('closed')
    collision=boards['collision']
    ray=transect(boards['lamp'])
    path=route(boards['route'])
    body=transect(collision)
    # The hull lies entirely in the middle row. Sweep the leading edge up to
    # the first blocked boundary rather than stepping through a thin obstacle.
    limit=body['endX']-(RADIUS if body['blocker'] is not None else 0)
    desired=center(START)+max(0,tick-RELEASE)*SIZE/STEP
    x=min(desired,limit)
    angle=3*max(0,min(30,tick-JOIN)) if case in ('open','stale') else 0
    mismatch={k:[i for i,v in enumerate(g) if v!=boards['picture'][i]]
              for k,g in boards.items() if g is not boards['picture']}
    return dict(tick=tick,lift=lift,handle=angle,gate=boards['picture'][GATE],
                cells=list(boards['picture']),layers=layers(boards['picture'],ray['lit']),
                solid=[solid(v) for v in collision],mini=list(boards['map']),
                route=path,ray=ray,mismatch=mismatch,leaking=ray['endX']>body['endX'],
                boatX=x,boatZ=(START//W)*SIZE+SIZE//2,
                contact=body['blocker'] if desired>=limit else None,arrived=x==center(EXIT))


def summary(case):
    r=frame(case,END)
    stop=next((t for t in range(RELEASE,END+1) if frame(case,t)['contact'] is not None),None)
    return dict(gate=r['gate'],blocked=r['solid'][GATE],mapGate=r['mini'][GATE],
                route=r['route'],steps=len(r['route'])-1 if r['route'] else None,
                occupied=[sum(t!=0 for t in r['layers'][layer]) for layer in LAYERS],
                lit=r['ray']['lit'],shadow=r['ray']['shadow'],lightEnd=r['ray']['endX'],leaking=r['leaking'],
                mismatch=r['mismatch'],boatX=r['boatX'],firstContact=stop,arrived=r['arrived'])


def report():
    a=inlays(CLOSED,range(W*H))
    b=inlays(CLOSED,reversed(range(W*H)))
    return dict(hz=HZ,width=W,height=H,size=SIZE,wallHeight=HEIGHT,hullRadius=RADIUS,
                start=START,gate=GATE,exit=EXIT,closed=list(CLOSED),
                layers=list(LAYERS),split=SPLIT,join=JOIN,release=RELEASE,end=END,
                thin=section(THIN),backed=section(CLOSED),
                outputs=[list(item) for item in emit(CLOSED,WALL)],
                inlayCount=len(a),inlaysMatch=a==b,
                inlays=[[i,a[i]] for i in (BACK,WALL,WALL+2)],
                cases={case:summary(case) for case in CASES},
                assumptions=[
                    'Cell IDs start at zero, row first. 0 water, 1 stone, 2 latched, 3 open.',
                    'The same wall occupies its own footprint and paints a face on the next row.',
                    'The one-row fallback is a single lip. A second row selects the double band.',
                    'Inlays are local arithmetic on world coordinates, independent of traversal order.',
                    'A horizontal beam and a circular hull test the same straight crossing.',
                    'The latch changes at release. No partial opening or general light transport.',
                    'The boat tests a crossing independently of the four-neighbor route planner.'
                ],measuredTime=False,gameInternals=False)
