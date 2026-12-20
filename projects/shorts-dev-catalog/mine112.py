"""CPU model of the five-section teaching mine. No commercial game logic or timings."""
from contextlib import contextmanager
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

TEMP = Path('D:/YamyamProduction/shorts-dev-catalog/v1/temp')
CHUNKS = 'ABCDE'
W, H, Z = 12, 8, 8
AIR, STONE, ORE, GRAVEL = range(4)
PALETTE = ('빈칸', '돌', '구리 광석', '자갈')
ROW = ((1, 3, 5), (2, 3, 5), (3, 3, 5))
VEIN = (8, 3, 5)
SUPPORT, TOP, LAND = (5, 4, 2), (5, 5, 2), (5, 1, 2)
DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
FPS, GRAVITY = 60, 9.81  # One cell edge is one metre in this example.
CUES = ((4, 6), (7, 10), (11, 14), (15, 17), (18, 23), (24, 27),
        (31, 34), (35, 40), (41, 42), (43, 45), (46, 48), (49, 52))


def index(pos):
    x, y, z = pos
    if not all(type(k) is int and 0 <= k < n for k, n in zip(pos, (W, H, Z))):
        raise ValueError('Expected integer coordinates inside one chunk')
    return (y*Z + z)*W + x


def initial(name):
    # A tunnel along +x. Its front wall at z=5 faces the viewer at lower z.
    data = bytearray(W*H*Z)
    for x, y, z in product(range(W), range(H), range(Z)):
        if y == 0 or (z >= 5 and y < 7):
            data[index((x, y, z))] = STONE
    if name == 'B':
        data[index(VEIN)] = ORE
        for z in range(2, 5):  # Ledge from the wall to the gravel support.
            data[index((5, 4, z))] = STONE
        data[index(TOP)] = GRAVEL
    return bytes(data)


@contextmanager
def fixture():
    """Own only this invocation's temporary mine, never the source media or project."""
    with TemporaryDirectory(dir=TEMP, prefix='mine112-') as folder:
        root = Path(folder)
        for name in CHUNKS:
            (root / (name+'.bin')).write_bytes(initial(name))
        yield root


def faces(cells, occupied=None):
    """Unit square = (world cell, outward normal). An absent neighbour is air."""
    if occupied is None:
        occupied = cells
    return {((x,y,z), (dx,dy,dz)) for x,y,z in cells for dx,dy,dz in DIRS
            if (x+dx, y+dy, z+dz) not in occupied}


def signature(mesh):
    return sha256(json.dumps(sorted(mesh), separators=(',', ':')).encode()).hexdigest()


class Mine:
    def __init__(self, root, *, all_five=False, collector=False):
        self.root = root
        self.collector = collector
        self.data, self.edits, self.mesh = {}, {}, {}
        self.events = []
        self.active = None
        self.pickup = False
        self.position = 'B'
        for name in (CHUNKS if all_five else self.nearby('B')):
            self._load(name)
        self._rebuild()

    @staticmethod
    def nearby(name):
        if name not in tuple(CHUNKS):
            raise ValueError('Outside the mine')
        i = CHUNKS.index(name)
        return CHUNKS[max(i-1, 0):i+2]

    @property
    def loaded(self):
        return ''.join(sorted(self.data))

    def _load(self, name):
        raw = bytearray((self.root / (name+'.bin')).read_bytes())
        if len(raw) != W*H*Z or any(n >= len(PALETTE) for n in raw):
            raise ValueError('Invalid source chunk')
        changed = {}
        path = self.root / (name+'.edits.json')
        if path.exists():
            for x, y, z, value in json.loads(path.read_bytes()):
                p = (x, y, z)
                if p in changed or type(value) is not int or not 0 <= value < len(PALETTE):
                    raise ValueError('Invalid edit')
                raw[index(p)] = changed[p] = value
        self.data[name], self.edits[name] = raw, changed
        self.events.append(('read', name, self.loaded))
        if changed:
            self.events.append(('restore', name, self.loaded))

    def _release(self, name):
        if self.edits[name]:
            changes = [[*p, v] for p, v in sorted(self.edits[name].items())]
            (self.root / (name+'.edits.json')).write_text(json.dumps(changes), encoding='ascii')
            self.events.append(('save', name, self.loaded))
        del self.data[name], self.edits[name], self.mesh[name]
        self.events.append(('release', name, self.loaded))

    def move(self, name):
        wanted = self.nearby(name)
        if abs(CHUNKS.index(self.position)-CHUNKS.index(name)) != 1:
            raise ValueError('Cross exactly one boundary')
        # This fixture persists terrain edits only. Never silently discard a body or pickup.
        if 'B' not in wanted and (self.active is not None or self.pickup):
            raise ValueError('Resolve gravel before releasing its chunk')
        for new in wanted:
            if new not in self.data:
                self._load(new)
        for old in self.loaded:
            if old not in wanted:
                self._release(old)
        self.position = name
        self._rebuild()
        return self.loaded

    def _rebuild(self):
        # Re-evaluate both sides of a seam. No hidden copy of an unloaded chunk is retained.
        blocks = {}
        for name, data in self.data.items():
            offset = W*CHUNKS.index(name)
            blocks[name] = {(offset+i % W, i//(W*Z), i//W % Z) for i,v in enumerate(data) if v}
        solid = set().union(*blocks.values())
        self.mesh = {k: faces(cells, solid) for k,cells in blocks.items()}

    def cell(self, name, pos):
        return self.data[name][index(pos)]

    def first_hit(self, name, x, y):
        """One +z sight line from the front of the gallery, not a visibility estimate."""
        for z in range(Z):
            material = self.cell(name, (x, y, z))
            if material != AIR:
                return (x, y, z), material
        return None

    def _set(self, name, pos, value):
        self.data[name][index(pos)] = value
        self.edits[name][pos] = value

    def dig(self, name, pos):
        if self.active is not None or self.cell(name, pos) == AIR:
            raise ValueError('Wait for landing or choose a solid cell')
        if name == 'B' and pos == SUPPORT and self.cell('B', TOP) == GRAVEL:
            # One free vertical shaft; side slipping and stacks are outside this trial.
            if self.cell('B', (5, 0, 2)) != STONE or any(self.cell('B', (5, y, 2)) for y in range(1, 4)):
                raise ValueError('The landing column must be clear with a floor')
            self._set('B', TOP, AIR)
            self.active = 0
        self._set(name, pos, AIR)
        self._rebuild()

    def fall_state(self):
        t = self.active
        height = None if t is None else TOP[1]+0.5 - GRAVITY*(t/FPS)**2/2
        return dict(source=self.cell('B', TOP), target=self.cell('B', LAND),
                    moving=int(t is not None), centerY=height, pickups=int(self.pickup))

    def take_pickup(self):
        if not self.pickup:
            raise ValueError('No loose gravel')
        self.pickup = False
        return GRAVEL

    def tick(self):
        if self.active is None:
            raise ValueError('No falling gravel')
        self.active += 1
        if self.fall_state()['centerY'] <= LAND[1]+0.5:
            self.active = None
            if self.collector:
                self.pickup = True
            else:
                self._set('B', LAND, GRAVEL)
                self._rebuild()
        return self.fall_state()


def drop(mine):
    mine.dig('B', SUPPORT)
    trace = [mine.fall_state()]
    while mine.active is not None:
        trace.append(mine.tick())
    return trace


def demonstrate(root):
    """Runs on a fresh fixture. D10 and D11 share a single set of crossings."""
    rows = {}

    def shot(number, **values):
        first, last = CUES[number-1]
        rows[f'D{number}'] = dict(cues=list(range(first, last+1)), **values)

    whole = Mine(root, all_five=True)
    shot(1, sizes=[W,H,Z], start=whole.position, loaded=whole.loaded, reads=len(whole.events),
         aim=whole.first_hit('B', *VEIN[:2]), surface=signature(whole.mesh['B']))
    del whole
    mine = Mine(root)
    shot(2, start=mine.position, loaded=mine.loaded, reads=len(mine.events),
         aim=mine.first_hit('B', *VEIN[:2]), surface=signature(mine.mesh['B']))
    shot(3, palette=PALETTE, coords=ROW, cells=[mine.cell('B', p) for p in ROW])
    mine.dig('B', ROW[1])
    shot(4, changes=len(mine.edits['B']), cells=[mine.cell('B', p) for p in ROW])

    alternate = Mine(root, collector=True)
    alternate.dig('B', ROW[1])
    if mine.data != alternate.data:
        raise ValueError('Floor comparison must begin with identical blocks')
    for n, run in ((5, mine), (6, alternate)):
        before = run.fall_state()
        path = drop(run)
        shot(n, collector=run.collector, before=before, release=path[0], fps=FPS,
             heights=[r['centerY'] for r in path[:-1]], contactTick=len(path)-1, after=path[-1])
    del alternate, run

    apart = faces({(0,0,0), (2,0,0)})
    together = faces({(0,0,0), (1,0,0)})
    shot(7, apart=len(apart), together=len(together))
    before = mine.mesh['B']
    mine.dig('B', VEIN)
    after = mine.mesh['B']
    shot(8, aim=mine.first_hit('B', *VEIN[:2]), before=len(before), after=len(after), lost=sorted(before-after),
         revealed=sorted(after-before), delta=len(after)-len(before))
    shot(9, counts={n:len(v) for n,v in mine.mesh.items()}, surface=signature(after))
    del before, after

    begin = len(mine.events)
    route = [mine.loaded, mine.move('C'), mine.move('D')]
    shot(10, route='BCD', loaded=route, released=all('B' not in d for d in (mine.mesh, mine.edits, mine.data)))
    shot(11, events=mine.events[begin:], edits=json.loads((root/'B.edits.json').read_bytes()))
    begin = len(mine.events)
    original = (root/'B.bin').read_bytes()[index(VEIN)]  # No changes applied in the control.
    back = [mine.loaded, mine.move('C'), mine.move('B')]
    shot(12, route='DCB', loaded=back, events=mine.events[begin:], original=original,
         restored=mine.cell('B', VEIN), aim=mine.first_hit('B', *VEIN[:2]), surface=signature(mine.mesh['B']))
    return rows


def model():
    with fixture() as root:
        return demonstrate(root)


if __name__ == '__main__':
    print(json.dumps(model(), ensure_ascii=False, indent=2))
