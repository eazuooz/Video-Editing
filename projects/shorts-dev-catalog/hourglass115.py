"""CPU-only teaching hourglass for episode 115. One pass is not a video frame."""
from hashlib import sha256
import json
from pathlib import Path

PLAN = Path(__file__).with_name('drafts') / '115-pilot.json'
LEAD = Path(__file__).with_name('trials') / '115-lead.json'
CUES = ((3, 5), (6, 8), (9, 11), (12, 15), (16, 18), (19, 21),
        (24, 26), (27, 29), (30, 32), (33, 37), (38, 41))
WIDTH, HEIGHT = 9, 11
START, GATE, SIDE_GAP = (4, 4), (4, 5), (5, 5)
SAND, WATER = 'sand', 'water'
DOWN = ((0, 1), (-1, 1), (1, 1))
RULES = {SAND: DOWN, WATER: DOWN + ((-1, 0), (1, 0))}
BOARD = frozenset((x, y) for x in range(WIDTH) for y in range(HEIGHT))
WALLS = frozenset((x, y) for x, y in BOARD
                  if x in (0, WIDTH - 1) or y in (GATE[1], HEIGHT - 1))


def inside(p):
    return (isinstance(p, tuple) and len(p) == 2 and
            all(type(v) is int for v in p) and p in BOARD)


def region(p):
    """A changed cell and the eight adjacent cells, clipped at the board."""
    if not inside(p):
        raise ValueError('Expected a cell on the board')
    x, y = p
    return {(x+i, y+j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & BOARD


class Hourglass:
    """Keep the entire grid resident. Only the set of visits varies between passes."""

    def __init__(self, particles=((SAND, START),), *, side_gap=False):
        self.solid = set(WALLS)
        if side_gap:
            self.solid.remove(SIDE_GAP)
        self.occupied = {}
        self.material = {}
        for uid, (kind, pos) in enumerate(particles, 1):
            if kind not in RULES or not self.empty(pos):
                raise ValueError('Invalid particle or occupied starting cell')
            self.occupied[pos] = uid
            self.material[uid] = kind
        self.pending = set()
        self.last_turn = {}
        self.turn = 0

    def empty(self, pos):
        return inside(pos) and pos not in self.solid and pos not in self.occupied

    def snapshot(self):
        return dict(gateOpen=GATE not in self.solid, sideGap=SIDE_GAP not in self.solid,
                    particles=sorted((uid, self.material[uid], p)
                                     for p, uid in self.occupied.items()))

    def open_gate(self, *, notify=True):
        # Deliberately omit the event in D1 and D8, but really remove the gate.
        if GATE in self.solid:
            self.solid.remove(GATE)
            if notify:
                self.pending.update(region(GATE))

    def schedule(self, pos):
        if not inside(pos):
            raise ValueError('Invalid cell for manual inspection')
        self.pending.add(pos)

    def step(self, *, full=False, top_down=False, stamp=True):
        """Freeze visits at entry. Writes affect later visits in this same pass."""
        self.turn += 1
        todo = BOARD if full else self.pending
        order = sorted(todo, key=lambda p: (p[1] if top_down else -p[1], p[0]))
        self.pending = set()
        before = self.snapshot()
        moves, processed, skipped = [], [], []
        for pos in order:
            uid = self.occupied.get(pos)
            if uid is None:
                continue
            if stamp and self.last_turn.get(uid) == self.turn:
                skipped.append((uid, pos))
                continue
            if stamp:
                self.last_turn[uid] = self.turn
            processed.append((uid, pos))
            x, y = pos
            for dx, dy in RULES[self.material[uid]]:
                dest = (x+dx, y+dy)
                if self.empty(dest):
                    self.occupied[dest] = self.occupied.pop(pos)
                    moves.append((uid, pos, dest))
                    self.pending.update(region(pos) | region(dest))
                    break
        return dict(turn=self.turn, full=full, topDown=top_down, stamp=stamp,
                    before=before, after=self.snapshot(), checked=len(order), order=order,
                    processed=processed, skipped=skipped, moves=moves, following=sorted(self.pending))


def inspect_one(kind, *, open_gate=False, side_gap=False):
    """D2 and D3 test the local rule in isolation, with one scheduled visit."""
    h = Hourglass(((kind, START),), side_gap=side_gap)
    if open_gate:
        h.open_gate(notify=False)
    h.schedule(START)
    return h.step()


def settled():
    h = Hourglass()
    h.step(full=True)
    return h


def scan(top_down, stamp):
    h = Hourglass()
    h.open_gate()
    return h, h.step(full=True, top_down=top_down, stamp=stamp)


def stack_limit():
    """Place a second grain just before opening. No prepass or separate input event."""
    result = {}
    for mode in ('full', 'near'):
        h = Hourglass(((SAND, START), (SAND, (4, 3))))
        h.open_gate()
        result[mode] = [h.step(full=mode == 'full') for _ in range(2)]
    return result


def model():
    """Detailed, JSON-serializable traces. D8 follows D7, D11 continues D10."""
    hook = settled()
    hook.open_gate(notify=False)
    _, down = scan(True, False)
    _, up = scan(False, False)
    marked, once = scan(True, True)
    missed = Hourglass()
    closed = missed.step(full=True)
    missed.open_gate(notify=False)
    idle = [missed.step() for _ in range(2)]
    missed.schedule(START)

    full, near = settled(), settled()
    full.open_gate()
    near.open_gate()
    groups = {
        'D1': dict(suspended=hook.step()),
        'D2': dict(straight=inspect_one(SAND, open_gate=True),
                   diagonal=inspect_one(SAND, side_gap=True)),
        'D3': dict(sand=inspect_one(SAND), water=inspect_one(WATER)),
        'D4': dict(down=down),
        'D5': dict(up=up),
        'D6': dict(marked=once, later=marked.step(full=True, top_down=True)),
        'D7': dict(closed=closed),
        'D8': dict(first=idle[0], second=idle[1]),
        'D9': dict(manual=missed.step()),
        'D10': dict(full=full.step(full=True), near=near.step()),
        'D11': {f'pass{i}': near.step() for i in range(2, 8)},
    }
    return {shot: dict(cues=list(range(a, b+1)), passes=rows)
            for (shot, rows), (a, b) in zip(groups.items(), CUES, strict=True)}


def summary():
    plan, study = PLAN.read_bytes(), LEAD.read_bytes()
    pilot, lead = json.loads(plan), json.loads(study)
    if (pilot['n'] != 115 or lead['n'] != 115 or lead['code'] != 'B66'
            or pilot['candidateFile'] != 'trials/115-lead.json'
            or pilot['study'] != sha256(study).hexdigest()):
        raise ValueError('Recheck the study linked to draft 115')
    data = model()
    if [e['shot'] for e in pilot['experiments']] != list(data):
        raise ValueError('Demo list changed')

    def brief(row):
        return dict(checked=row['checked'], processed=len(row['processed']),
                    moves=len(row['moves']), skipped=len(row['skipped']),
                    after=row['after'], nextCount=len(row['following']))

    for exp in pilot['experiments']:
        shot = exp['shot']
        cues = [line['id'] for line in pilot['lines'] if line['shot'] == shot]
        if cues != exp['cues'] or cues != data[shot]['cues']:
            raise ValueError('Dialogue changed for '+shot)
        data[shot]['passes'] = {k: brief(v) for k, v in data[shot]['passes'].items()}
    return dict(cpuOnly=True, plan=sha256(plan).hexdigest(), lead=pilot['study'],
                units='Distinct cells visited per simulation pass', shots=data,
                stackedWithoutPrepass={k: [brief(v) for v in rows]
                                       for k, rows in stack_limit().items()})


if __name__ == '__main__':
    print(json.dumps(summary(), ensure_ascii=False, indent=2, allow_nan=False))
