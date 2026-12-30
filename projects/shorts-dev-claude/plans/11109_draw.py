"""11109 - Why the basement door is locked twice: what the door asks for in the footage, one lock against two, two orders that meet at one door, and the big moment behind it."""
import math
IN = dict(G1=21.55, G2=16.88, G3=19.17)
# left end of the plank and top of the card terminal in the footage: (source second, y on the stage)
PLANK = [(17.40, 903), (17.56, 869), (17.72, 828), (17.88, 799), (18.04, 764), (18.20, 728), (18.36, 695), (18.52, 661), (18.70, 626)]
CARD = [(17.72, 784), (17.88, 754), (18.04, 715), (18.20, 684), (18.36, 649), (18.52, 617), (18.70, 584)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return (1 - k) * p[1] + k * r[1]
    return rows[-1][1]
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 30: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def ring(K, x, y, r, c): K.ring(x, y, int(r), 'ink', 19); K.ring(x, y, int(r), c, 10)
def outline(K, pts, c):
    for w, col in ((19, 'ink'), (10, c)):
        for a, b in zip(pts, pts[1:]): K.line(a, b, col, w, None)

def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        if q < 22.46: K.text(492, 56, '쉿… 아무도 없지?', 'white', int(54 + 14 * pop(t, 0.05)), 18)
        elif q < 22.86: K.text(690, 300, '쾅!!', 'yellow', int(110 + 60 * pop(q, 22.46)), 26)
        else: K.text(492, 800, '들켰다!!', 'red', int(90 + 40 * pop(q, 22.86)), 26)
    elif shot == 'G2':
        if q >= 17.5:
            y = track(PLANK, q); outline(K, [(984, y - 122), (232, y), (246, y + 101), (984, y - 22)], 'yellow')
        if q >= 18.02:
            y = track(CARD, q); outline(K, [(16, y - 6), (220, y - 6), (220, min(900, y + 262)), (16, min(900, y + 262)), (16, y - 6)], 'red')
        if 17.5 <= q < 18.02: K.text(292, 150, '판자로 막고', 'yellow', int(56 + 18 * pop(q, 17.5)), 19)
        elif q >= 18.02: K.text(292, 150, '카드키까지?!', 'white', int(56 + 20 * pop(q, 18.02)), 19)
    elif shot == 'G3':
        if q < 20.45: K.text(492, 800, '어느 방부터 갈까?', 'white', int(60 + 16 * pop(t, 0.05)), 19)
        else: K.text(492, 56, '이 문은… 뭐지?', 'yellow', int(56 + 18 * pop(q, 20.45)), 19)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    if shot == 'D1':
        st = v('st')
        low('열쇠 하나뿐', '막히면 끝!', 'red', 70)
        if t < st: K.text(262, 118, '키가 안 닿아!', 'white', int(60 + 16 * pop(t, 0.08)), 18)
        else: K.text(262, 118, '할 일이 없다…', 'red', int(54 + 16 * pop(t, st)), 18)
        if t > st + 0.6: x, y = p('ghost'); K.text(clamp(x, 170), y - 36, '아직이야?', 'mint', int(48 + 14 * pop(t, st + 0.6)), 16)
    elif shot == 'D2':
        go, pk = v('go'), v('pick')
        if t < go:
            low('문이 원하는 건', '열쇠 + 손잡이', 'yellow', 54, 48)
            if t > 0.16: x, y = p('lock'); ring(K, x, y, 56 + 26 * (1 - pop(t, 0.16)), 'yellow')
            if t > 0.42: x, y = p('hole'); ring(K, x, y, 42 + 26 * (1 - pop(t, 0.42)), 'red')
        else: low('하나가 막혀도', '다른 하나부터!', 'mint', 58, 50)
        if t < go: K.text(640, 92, '키가 안 닿으면…', 'white', int(50 + 14 * pop(t, 0.05)), 17)
        elif t < pk: K.text(492, 92, '딴 방부터!', 'mint', int(64 + 24 * pop(t, go)), 20)
        else: K.text(492, 92, '손잡이 찾았다!', 'yellow', int(62 + 22 * pop(t, pk + 0.2)), 20)
        if pk < t < pk + 0.5: x, y = p('nose'); K.text(clamp(x + 10, 150), y - 215, '뽁!', 'red', int(86 + 50 * pop(t, pk)), 23)
    elif shot == 'D3':
        a, b, c, o = v('a'), v('b'), v('c'), v('o')
        if t < o: low('가는 순서', '달라도 OK', 'yellow', 66)
        else: low('만나는 곳은', '똑같은 문!', 'mint', 70)
        for row, first in (('A', 'key'), ('B', 'knob')):
            second = 'knob' if first == 'key' else 'key'
            for item, at, no in ((first, a, '1'), (second, b, '2')):
                x, y = p(item + row); col = 'yellow' if item == 'key' else 'red'
                if t > c - 0.1:
                    dx, dy = p('door' + row); k = pop(t, c - 0.1) ; s = 1 if x < dx else -1; ax, ay = x + s * 62, y + 6; bx, by = dx - s * 118, y + 6; shaft(K, (ax, ay), (ax + (bx - ax) * k, ay + (by - ay) * k), col)
                if t > at: K.text(x, y + 6, no, col, int(74 + 34 * (1 - pop(t, at))), 20)
    elif shot == 'D4':
        cr, bm = v('cr'), v('boom')
        if t < bm: low('둘 다 모으면', '문이 열린다', 'yellow', 62)
        else: low('꼭 보여 줄', '큰 사건 시작!', 'mint', 62)
        if t < cr + 0.5: K.text(240, 94, '끼이익…', 'white', int(60 + 18 * pop(t, 0.05)), 19)
        elif t < bm: K.text(240, 94, '누, 누구세요?', 'white', int(52 + 14 * pop(t, cr + 0.5)), 18)
        else: K.text(258, 100, '깜짝 파티!', 'yellow', int(62 + 28 * pop(t, bm)), 21)
