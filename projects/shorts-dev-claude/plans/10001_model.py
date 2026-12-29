"""Tag on the office plan of episode 10001: from which pairs of starting places can one chaser always catch one runner?
Both see each other, move one step in turn and are equally fast; the walkable lines of the plan are cut into steps of 0.2 (same plan as Ep10001.cs).
Plain backward search over all (runner, chaser, whose turn) states. usage: python 10001_model.py"""
from collections import deque
STEP = 0.2
def plan(open_doors):
    lines = [((-5.2, 0), (5.2, 0))] + [((x, 0), (x, z)) for x in (-2.7, 2.7) for z in (3.3, -3.3)]
    if open_doors: lines += [((-2.7, z), (2.7, z)) for z in (3.3, -3.3)]
    nodes, edges = {}, {}
    def node(p): return nodes.setdefault((round(p[0], 2), round(p[1], 2)), len(nodes))
    for a, b in lines:
        cuts = sorted({0.0, 1.0} | {abs(x - a[0]) / abs(b[0] - a[0]) for x in (-2.7, 2.7) if a[1] == b[1] == 0 and abs(b[0] - a[0]) > 0})   # the doors are places of their own
        for t0, t1 in zip(cuts, cuts[1:]):
            p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); (x0, y0), (x1, y1) = p(t0), p(t1); n = max(1, round((abs(x1 - x0) + abs(y1 - y0)) / STEP))
            ids = [node((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
            for i, j in zip(ids, ids[1:]): edges.setdefault(i, set()).add(j); edges.setdefault(j, set()).add(i)
    return len(nodes), edges
def solve(open_doors):
    n, e = plan(open_doors); moves = [sorted(e[i] | {i}) for i in range(n)]
    # state (r, c, turn): turn 0 = chaser moves, 1 = runner moves; won[...] = chaser can force a catch
    won = {}; left = {}; q = deque()
    for i in range(n):
        for t in (0, 1): won[i, i, t] = 0; q.append((i, i, t))
    while q:
        r, c, t = q.popleft(); d = won[r, c, t]
        if t == 1:   # the chaser has just moved here: every chaser place one step away wins with the chaser to move
            for c0 in moves[c]:
                if (r, c0, 0) not in won: won[r, c0, 0] = d + 1; q.append((r, c0, 0))
        else:        # the runner has just moved here: the runner loses only when all its moves are lost
            for r0 in moves[r]:
                if (r0, c, 1) in won: continue
                k = left.setdefault((r0, c), len(moves[r0])) - 1; left[r0, c] = k
                if k == 0: won[r0, c, 1] = d + 1; q.append((r0, c, 1))
    pairs = [(r, c) for r in range(n) for c in range(n) if r != c]; caught = sum((r, c, 0) in won for r, c in pairs)
    return n, len(pairs), caught, caught / len(pairs), max(won[r, c, 0] for r, c in pairs if (r, c, 0) in won)
if __name__ == '__main__':
    for d in (False, True):
        n, p, k, s, m = solve(d); print('two more doors' if d else 'one door each ', 'places', n, 'pairs', p, 'always caught', k, round(100 * s, 1), '%  longest', m, 'moves')
