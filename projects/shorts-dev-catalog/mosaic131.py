"""Episode 131. Grow a greenhouse aisle map by matching shared tile edges.

Cell i = x + width*y, starting at the upper left. A set bit is an aisle
opening at the midpoint of that edge. All openings on one tile meet.
Zero denotes a planting bed, not an empty candidate set.
"""
from collections import deque
from random import Random

N, E, S, W = 1, 2, 4, 8
SIDES = (N, E, S, W)
OPPOSITE = {N:S, E:W, S:N, W:E}
TILES = tuple(t for t in range(16) if t not in SIDES)  # no single-ended aisle
BED, ROW = 0, E | W


def neighbours(width, height, cell):
    """In clockwise order, without wraparound or diagonal constraints."""
    x, y = cell % width, cell // width
    if y:
        yield N, cell-width
    if x+1 < width:
        yield E, cell+1
    if y+1 < height:
        yield S, cell+width
    if x:
        yield W, cell-1


def matches(tile, side, other):
    return bool(tile & side) == bool(other & OPPOSITE[side])


class Board:
    """Equal weights, minimum candidate count, then row-major tie break.

    Pins and boundary data are external inputs. Propagation removes only
    unsupported options. Failure stops at the first empty domain. There is
    no silent restart or global connectivity test in the generator.
    """
    def __init__(self, width, height):
        if any(type(n) is not int or n < 1 for n in (width, height)):
            raise ValueError('Positive integer dimensions required')
        self.width, self.height = width, height
        self.options = [TILES]*(width*height)
        self.events = []
        self.pending = deque()
        self.failure = None

    def _check(self, cell):
        if type(cell) is not int or not 0 <= cell < len(self.options):
            raise ValueError('Cell outside board')
        if self.failure is not None:
            raise ValueError('Cannot continue after a contradiction')

    def _keep(self, cell, keep, cause, source=None, side=None):
        before = self.options[cell]
        after = tuple(t for t in before if keep(t))
        if before == after:
            return
        self.options[cell] = after
        # 'side' is on the receiving cell. Both sets are ready for animation.
        self.events.append(dict(cell=cell, cause=cause, source=source, side=side,
                                before=list(before), after=list(after)))
        if after:
            self.pending.append(cell)
        else:
            self.failure = cell

    def pin(self, cell, tile):
        self._check(cell)
        if type(tile) is not int or tile not in TILES:
            raise ValueError('Unknown greenhouse tile')
        self._keep(cell, lambda t:t == tile, 'pin')

    def boundary(self, cell, side, opened):
        self._check(cell)
        if (type(side) is not int or side not in SIDES or type(opened) is not bool
                or any(d == side for d, _ in neighbours(self.width, self.height, cell))):
            raise ValueError('Expected a physical outer edge and boolean state')
        self._keep(cell, lambda t:bool(t & side) == opened, 'boundary', side=side)

    def propagate(self):
        while self.pending and self.failure is None:
            cell = self.pending.popleft()
            for side, other in neighbours(self.width, self.height, cell):
                support = {bool(t & side) for t in self.options[cell]}
                if len(support) == 2:
                    continue
                incoming = OPPOSITE[side]
                self._keep(other, lambda t:bool(t & incoming) in support,
                           'propagate', source=cell, side=incoming)
                if self.failure is not None:
                    return

    def collapse(self, seed):
        """Local WFC-style choices with a private, explicitly seeded RNG."""
        if type(seed) is not int:
            raise ValueError('Integer seed required')
        rng = Random(seed)
        self.propagate()
        while self.failure is None:
            undecided = ((len(o), i) for i, o in enumerate(self.options) if len(o) > 1)
            _, cell = min(undecided, default=(0, None))
            if cell is None:
                return
            tile = rng.choice(self.options[cell])
            self._keep(cell, lambda t:t == tile, 'choose')
            self.propagate()

    def tiles(self):
        if self.pending or any(len(o) != 1 for o in self.options):
            raise ValueError('A complete, consistent board is required')
        return [o[0] for o in self.options]


def inspect(width, height, tiles, start, goal):
    """Inspect every interior seam once. Traverse only mutual openings."""
    if (any(type(n) is not int or n < 1 for n in (width, height))
            or len(tiles) != width*height
            or any(type(t) is not int or t not in TILES for t in tiles)
            or any(type(i) is not int or not 0 <= i < len(tiles) for i in (start, goal))):
        raise ValueError('Invalid board or endpoints')
    seams = 0
    breaks = []
    for i,tile in enumerate(tiles):
        for side,j in neighbours(width, height, i):
            if i < j:
                seams += 1
                if not matches(tile, side, tiles[j]):
                    breaks.append([i,j])
    reached = {start:None} if tiles[start] else {}
    queue = deque(reached)
    while queue:
        i = queue.popleft()
        for side,j in neighbours(width, height, i):
            if j not in reached and tiles[i] & side and tiles[j] & OPPOSITE[side]:
                reached[j] = i
                queue.append(j)
    path = []
    i = goal if goal in reached else None
    while i is not None:
        path.append(i)
        i = reached[i]
    return dict(width=width, height=height, tiles=list(tiles), seams=seams,
                mismatches=breaks, start=start, goal=goal, reachable=sorted(reached),
                route=path[::-1], walkable=sum(t != BED for t in tiles))


def focus():
    """A visitor sees the west aisle first, then beds above and below."""
    b = Board(3, 3)
    choices = [list(b.options[4])]
    for i,tile in ((3,ROW), (1,BED), (7,BED)):
        b.pin(i, tile)
        b.propagate()
        choices.append(list(b.options[4]))
    return dict(width=3, height=3, cell=4, choices=choices,
                counts=[len(o) for o in choices], events=b.events)


def strip(width):
    """Two rows of planting beds. Both outer ends remain unspecified."""
    b = Board(width, 3)
    for y in (0,2):
        for x in range(width):
            b.pin(y*width+x, BED)
    b.propagate()
    return b


def halves():
    """Fix different ends independently. Retaining both choices is impossible."""
    full = strip(8)
    before = [list(o) for o in full.options]
    full.pin(8, ROW)
    first = len(full.events)
    full.propagate()
    trace = full.events[first:]

    left, right = strip(4), strip(4)
    left.pin(4, ROW)
    right.pin(7, BED)
    left.propagate()
    right.propagate()

    def join(a,b):
        return [t for y in range(3) for block in (a,b) for t in block[4*y:4*y+4]]

    a, b = left.tiles(), right.tiles()
    independent = inspect(8, 3, join(a,b), 8, 15)
    # Copy only the three facing edge values, never an entire precomputed map.
    border = [bool(a[y*4+3] & E) for y in range(3)]
    redo = strip(4)
    offset = len(redo.events)
    for y,opened in enumerate(border):
        redo.boundary(4*y, W, opened)
    redo.propagate()
    repaired = inspect(8, 3, join(a,redo.tiles()), 8, 15)
    # Same border, but retain the far bed as a hard pin this time.
    locked = strip(4)
    locked.pin(7, BED)
    locked.propagate()
    locked.boundary(4, W, border[1])
    return dict(initial=before, firstCell=8, propagation=trace,
                whole=inspect(8, 3, full.tiles(), 8, 15),
                independent=independent, border=border, repaired=repaired,
                redoEvents=redo.events[offset:], conflict=locked.events[-1],
                changed=[i for i,(old,new) in enumerate(zip(independent['tiles'],repaired['tiles']))
                         if old != new])


def garden(seed=131):
    """Two external gates are supplied. Other outer edges are walls."""
    width, height = 6, 4
    start, goal = 6, 11
    b = Board(width, height)
    for i in range(width*height):
        inner = dict(neighbours(width, height, i))
        for side in SIDES:
            if side not in inner:
                b.boundary(i, side, (i,side) in ((start,W), (goal,E)))
    b.collapse(seed)
    return dict(inspect(width, height, b.tiles(), start, goal), seed=seed, events=b.events)


def gate_pair():
    """Constructed witnesses, not random samples. Join two independent loops."""
    upper = [W|E|S, ROW, W|S, E|S, ROW, W|E|S]
    lower = [N|E, ROW, N|W]*2
    layout = [BED]*6 + upper + lower + [BED]*6
    split = inspect(6, 4, layout, 6, 11)
    layout[8] |= E
    layout[9] |= W
    joined = inspect(6, 4, layout, 6, 11)
    return dict(split=split, joined=joined, changed=[8,9])


def samples(x0, x1, seed=131):
    """Absolute-coordinate random choices on the strip, with no edge checks.

    This is a white-noise control. It is not a claim about every noise map.
    """
    if any(type(t) is not int for t in (x0, x1, seed)) or not 0 <= x0 <= x1 <= 8:
        raise ValueError('Invalid strip coordinates')
    return [Random(seed+x).choice((BED, ROW)) for x in range(x0, x1)]


def coordinate_control():
    entire = samples(0, 8)
    separate = samples(0, 4) + samples(4, 8)
    return dict(inspect(8, 3, [BED]*8 + entire + [BED]*8, 8, 15),
                separate=separate, same=entire == separate, seed=131)


def report():
    return dict(tiles=list(TILES), edges=dict(north=N, east=E, south=S, west=W),
                focus=focus(), strip=halves(), generated=garden(), gates=gate_pair(),
                coordinate=coordinate_control(),
                assumptions=['Row-major indexing from the top left. Zero is a bed.',
                             'No dead ends in the tile set. All same-tile paths intersect.',
                             'Equal tile weights. Outer borders and fixed cells are inputs.',
                             'Matching edges alone does not require a route between gates.'],
                measuredTime=False, gameInternals=False)
