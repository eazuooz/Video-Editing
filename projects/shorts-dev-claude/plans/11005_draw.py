"""Labels for 11005. G1 a stone path ends at a tower, G2 stones in a row by the pond, D1 one stone is turned, D2 the same stone lies and stands, D3 the view from the side path, G3 the tower itself.
The lines explain the composition; they are not measured eye movements."""
import math
IN = {'G1': 2.45, 'G2': 34.50, 'G3': 5.40}
WAY = [(2.45, [(60, 770), (230, 620), (430, 430), (470, 330), (395, 60)]), (2.8, [(110, 800), (330, 600), (490, 470), (510, 330), (400, 70)]), (3.2, [(260, 770), (420, 610), (510, 470), (520, 390), (420, 110)]), (3.6, [(370, 740), (460, 640), (510, 540), (500, 460), (425, 170)]),
       (4.0, [(420, 830), (480, 720), (505, 620), (500, 540), (425, 230)]), (4.4, [(520, 850), (530, 760), (540, 690), (535, 610), (442, 290)]), (4.8, [(535, 850), (540, 780), (550, 720), (560, 680), (452, 350)]), (5.2, [(530, 890), (535, 850), (540, 810), (540, 770), (470, 400)]), (5.6, [(530, 960), (535, 920), (540, 880), (540, 840), (478, 460)])]
DISC = [(3.6, [(425, 0)]), (4.0, [(425, 30)]), (4.4, [(430, 90)]), (4.8, [(455, 150)]), (5.2, [(462, 220)]), (5.5, [(465, 262)]), (6.2, [(480, 392)]), (7.0, [(470, 540)]), (7.9, [(470, 690)])]
KEYH = [(6.55, [(508, -10)]), (6.8, [(515, 30)]), (7.0, [(520, 72)]), (7.9, [(530, 222)]), (8.1, [(531, 252)])]
ROW = [(34.4, 434, 526), (34.58, 480, 494), (34.76, 549, 480), (34.94, 594, 457), (35.12, 663, 448), (35.3, 731, 430), (35.48, 800, 388), (35.66, 880, 384), (35.84, 930, 378), (36.02, 1000, 382), (36.2, 1040, 388), (36.38, 1097, 411), (36.56, 1170, 448), (36.74, 1205, 520), (36.92, 1234, 580), (37.1, 1275, 631), (37.28, 1303, 677)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def key(rows, q):
    if q <= rows[0][0]: return rows[0][1]
    for (a, p), (b, r) in zip(rows, rows[1:]):
        if q <= b:
            k = (q - a) / (b - a); return [((1 - k) * x0 + k * x1, (1 - k) * y0 + k * y1) for (x0, y0), (x1, y1) in zip(p, r)]
    return rows[-1][1]
def path(K, pts, u, c, w=11):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; left = sum(L) * u; out = [pts[0]]
    for i, l in enumerate(L):
        if left <= 0: break
        k = min(1, left / max(l, 1e-3)); out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)); left -= l
    for ww, col in ((w + 11, 'ink'), (w, c)):
        for i in range(len(out) - 1): K.line(out[i], out[i + 1], col, ww, None)
    if len(out) > 1:
        a = next((p for p in reversed(out[:-1]) if math.dist(p, out[-1]) > 6), out[0]); K.arrow(a, out[-1], 'ink', 2, 62); K.arrow(a, out[-1], c, 2, 42)
def ray(K, a, b, c, head=46):
    n = math.dist(a, b)
    if n < 12: return
    d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n); e = (b[0] - d[0] * 24, b[1] - d[1] * 24)
    K.line(a, e, 'ink', 18, (26, 16)); K.line(a, e, c, 9, (26, 16)); K.arrow(e, (b[0] + d[0] * 9, b[1] + d[1] * 9), 'ink', 2, head + 20); K.arrow(e, b, c, 2, head)
def ring(K, x, y, r, c, t, a):
    if t < a: return
    r = int(r * (1.5 - 0.5 * pop(t, a))); K.ring(x, y, r, 'ink', 17); K.ring(x, y, r, c, 9)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 130,0,1170,1080 fills the stage
        if t < 1.6: K.tag(776, 60, '벼랑 위 돌길', 'white', 50)
        path(K, key(WAY, q), max(0, min(1, (t - 0.3) / 1.35)), 'white')
        if t > 1.72: x, y = key(DISC, q)[0]; ring(K, x, y, 104, 'yellow', t, 1.72); K.text(x + 245, y + 40, '탑!', 'yellow', int(80 + 30 * pop(t, 1.72)), 16)
    elif shot == 'G2':
        # crop 170,0,1180,835: 0.834, bands of 106 above and below
        K.tag(492, 53, '연못가에 돌 놓기', 'white', 50); pts = [((x - 170) * 0.834, y * 0.834 + 106 - 44) for s, x, y in ROW if s <= q]
        if len(pts) > 1: path(K, pts, 1, 'yellow', 9)
        K.text(492, 856, '돌이 줄을 서면...', 'white', 64, 10)
    else:
        K.tag(196, 60, '돌길 너머의 탑', 'white', 46)
        if q < 6.75: x, y = key(DISC, q)[0]; ring(K, x, y, 104, 'yellow', t, 0.1)
        else: x, y = key(KEYH, q)[0]; ring(K, x, y, 74, 'yellow', q, 6.75)
        if t > 0.5: K.text(492, 836, '볼 곳 먼저!', 'mint', int(76 + 30 * pop(t, 0.5)), 16)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); a, b = p('dog'); c, e = p('cat')
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    if shot == 'D1':
        op, cl, r0, r1, hit, go = (v(k) for k in ('op', 'cl', 'r0', 'r1', 'hit', 'go')); K.tag(492, 46, '정원 입구', 'white', 52); x, y = p('sign'); K.text(x, y, '화장실', 'navy', 36, 0)
        if t > v('a0') + 0.05: ray(K, p('tip'), p('aim'), 'mint' if t >= hit else 'white')
        K.text(270, 848, '돌이 가리키는 곳', 'white', 50, 5)
        if t >= hit: K.text(700, 848, '탑!', 'mint', int(66 + 20 * (1 - pop(t, hit + 0.1))), 6)
        elif t >= r0: K.text(700, 848, '...', 'white', 66, 6)
        elif t > 0.35: K.text(700, 848, '화장실', 'white', 62, 6)
        if op + 0.08 < t < cl: x, y = p('guest'); K.text(clamp(x + 210, 180), y - 40, '사용 중!', 'red', int(54 + 34 * pop(t, op + 0.08)), 15)
        if r0 < t < r1: K.text(clamp(c + 60, 130), e - 34, '영차!', 'white', 72, 14)
        if t > hit:
            x, y = p('gold'); ring(K, x, y, 58, 'yellow', t, hit)
            if t < go + 0.55: K.text(clamp(a + 60, 190), b - 44, '탑이다!', 'yellow', int(60 + 34 * pop(t, hit)), 15)
        if t < op or t > cl: K.tag(842, 766, '점선은 설명용', 'white', 30)
    elif shot == 'D2':
        li, up, lk, bk, dn = (v(k) for k in ('li', 'up', 'lk', 'bk', 'dn')); K.tag(492, 46, '정원 옆 풀밭', 'white', 52)
        if t < li:
            q = min(1, max(0, (t - 0.15) / 0.3)); x0, y0 = p('l0'); x1, y1 = p('l1')
            if q > 0: ray(K, (x0, y0), (x0 + (x1 - x0) * q, y0), 'cyan')
            if t > 0.32: K.text((x0 + x1) / 2, y0 - 92, '옆으로!', 'cyan', int(56 + 34 * pop(t, 0.32)), 15)
        elif t < up: K.text(clamp(c - 10, 130), e - 40, '영차!', 'white', 76, 14)
        else:
            q = min(1, max(0, (t - up - 0.08) / 0.28)); x0, y0 = p('v0'); x1, y1 = p('v1')
            if q > 0: ray(K, (x0, y0), (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), 'mint')
            if t > up + 0.2 and t < dn: K.text(x0 + 190, y0 - 60, '위로!', 'mint', int(60 + 36 * pop(t, up + 0.2)), 15)
            if lk + 0.35 < t < bk + 0.05: K.text(clamp(a - 10, 190), b - 74, '뼈다귀?!', 'yellow', int(56 + 28 * pop(t, lk + 0.35)), 14)
            if t > dn: K.text(clamp(a - 20, 190), b - 70, '꽈당!', 'red', int(70 + 36 * pop(t, dn)), 16)
        s = t >= up; K.text(290, 848, '세운 돌' if s else '누운 돌', 'white', 60, 5); K.text(680, 848, '위로' if s else '옆으로', 'mint' if s else 'cyan', 70, 6)
    else:
        w0, w1, c1, q0, s0, cl = (v(k) for k in ('w0', 'w1', 'c1', 'q0', 's0', 'cl')); block = v('blk') > 0.5; K.tag(476, 46, '앞길' if t < w0 else '옆길로 걷기' if t < w1 else '옆길' if t < s0 else '나무 다듬기' if t < cl else '다시 보기', 'white', 52)
        for w, col in ((15, 'ink'), (6, 'white')): K.box(640, 96, 954, 286, col, w, None)
        K.tag(797, 312, '강아지 눈에 보이는 것', 'white', 30); ray(K, p('eye'), p('end'), 'red' if block else 'mint')
        if block and t > w1 - 0.2: x, y = p('end'); K.text(x - 4, y - 6, '×', 'red', 92, 14)
        K.text(290, 848, '앞길에서 본 탑' if t < w0 + 0.3 else '옆길에서 본 탑', 'white', 54, 5); K.text(716, 848, '안 보여요' if block else '보여요!' if t > cl or t < w0 + 0.3 else '...', 'red' if block else 'mint', 68, 6)
        if 0.12 < t < w0 + 0.1: K.text(clamp(a + 10, 130), b - 40, '보인다!', 'yellow', 70, 14)
        if w1 + 0.1 < t < c1 - 0.05: K.text(clamp(a - 40, 230), 750, '어? 탑이 없네?', 'white', int(44 + 18 * pop(t, w1 + 0.1)), 13)
        if c1 + 0.05 < t < q0 + 0.05: K.text(clamp(c, 180), 750, '어디 보자~', 'white', 62, 13)
        if s0 <= t < s0 + 0.75: x, y = p('crown'); n = int((t - s0) / 0.3); K.text(clamp(x - 160 + 60 * n, 150), max(250, y + 40), '싹둑!', 'yellow', int(60 + 34 * pop(t, s0 + 0.3 * n)), 15)
        if t > cl: K.text(clamp(a + 60, 184), 408, '보인다!', 'yellow', int(60 + 34 * pop(t, cl)), 15)
