"""Labels for 11007. G1 rings that cannot be used at first, D1 a deck that is too high and a path next to it, D2 spring shoes, D3 the same height with another jump, D4 the way back is rewarded, G2 the hook makes the rings a path.
RA, RB and RG hold the measured ring centres in stage pixels. The rings can only be used after Eagle Boost has been learned (see the plan's sources)."""
import math
IN = {'G1': 18.25, 'G2': 37.10}
RA = [(18.25, 191, 433), (18.45, 221, 446), (18.65, 285, 510), (18.85, 363, 547), (19.05, 445, 528), (19.2, 508, 475), (19.35, 553, 448), (19.5, 593, 448), (19.65, 737, 512), (19.8, 823, 554), (19.95, 824, 552), (20.1, 823, 512), (20.25, 822, 459), (20.4, 822, 444), (20.55, 821, 457), (20.7, 824, 578), (20.85, 823, 686), (21.0, 822, 743), (21.15, 822, 769), (21.3, 823, 785)]
RB = [(19.65, 82, 404), (19.8, 166, 446), (19.95, 169, 444), (20.1, 166, 402), (20.25, 165, 349), (20.4, 165, 334), (20.55, 166, 347), (20.7, 165, 468), (20.85, 166, 576), (21.0, 167, 633), (21.15, 165, 660), (21.3, 166, 677)]
RG = [(37.1, 486, 219), (37.25, 486, 307), (37.4, 486, 398), (37.55, 485, 489), (37.7, 484, 567), (37.85, 486, 649), (38.05, 486, 706), (38.25, 486, 686), (38.4, 486, 627), (38.55, 486, 549), (38.7, 486, 488), (38.85, 486, 525), (39.0, 486, 618), (39.15, 486, 672), (39.3, 486, 694), (39.32, 320, 444), (39.5, 364, 450), (39.65, 390, 450), (39.8, 487, 446), (39.95, 583, 447), (40.1, 690, 448), (40.165, 720, 448), (40.175, 865, 488), (40.45, 923, 488), (40.8, 931, 487), (41.1, 935, 487)]
WG = [(37.1, 207, 536), (37.7, 207, 536), (37.85, 204, 553), (38.05, 209, 595), (38.25, 209, 654), (38.4, 209, 689), (38.55, 209, 694)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(x, y, r, 'ink', 20); K.ring(x, y, r, c, 10)
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 12: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 60,0,1170,1080 fills the stage
        K.tag(492, 60, '허공에 걸린 노란 고리', 'white', 50); x, y = track(RA, q); ring(K, x, y, 46, 'yellow')
        if q < 19.1: K.text(x, y - 92, '?', 'yellow', 112, 16)
        if q > 19.62: a, b = track(RB, q); ring(K, a, b, 46, 'yellow'); (K.text(a + 78, b - 58, '?', 'yellow', 112, 16) if q < 20.1 else None)
        if t > 0.3: K.text(492, 786, '처음엔 못 쓰던 고리!', 'yellow', int(56 + 24 * pop(t, 0.3)), 15)
    else:
        # crop 300,0,1170,1080 fills the stage
        K.tag(492, 60, '갈고리를 배운 다음', 'white', 50); x, y = track(RG, q)
        if q < 41.12: ring(K, x, y, 50, 'mint')
        if 37.22 < q < 38.6:
            c, d = track(WG, q); e = min(1, (q - 37.22) / 0.25); n = math.dist((c, d), (x, y)); f = lambda k: (c + (x - c) * k / n, d + (y - d) * k / n); w = 66 + (n - 66 - 74) * e; K.line(f(66), f(w), 'ink', 21, None); K.line(f(66), f(w), 'white', 9, (24, 16))
        for a, b, px, py in ((38.68, 39.28, 700, 470), (39.72, 40.16, 330, 330)):
            if a <= q < b: K.text(px, py, '슝!', 'yellow', int(70 + 44 * pop(q, a)), 17)
        if q > 39.34: K.text(492, 786, '고리가 길이 됐다!', 'mint', int(58 + 26 * pop(q, 39.34)), 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); a, b = p('dog'); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62): K.text(262, 848, l, 'white', 58, 5); K.text(676, 848, r, c, s, 6)
    if shot == 'D1':
        j0, j1, k2 = v('j0'), v('j1'), v('k2'); go = t > k2 + 0.3; K.tag(740, 46, '바로 옆 숲길' if go else '낮, 나무 위 파티', 'white', 52)
        if 0.12 < t < k2: x, y = p('cat'); K.text(clamp(x + 215, 150), max(158, y + 6), '놀러 와!', 'cyan', int(48 + 22 * pop(t, 0.12)), 13)
        if j1 - 0.3 < t < k2 + 0.05:
            _, y = p('top'); x, h = p('gap'); K.line(p('edge'), (962, h), 'ink', 17, None); K.line(p('edge'), (962, h), 'white', 7, (22, 16)); shaft(K, (x, (y + h) / 2), (x, h + 24), 'red', 11, 34); shaft(K, (x, (y + h) / 2), (x, y + 4), 'red', 11, 34); K.text(clamp(x + 150, 150), (y + h) / 2 + 4, '이만큼', 'red', int(48 + 22 * pop(t, j1 - 0.3)), 13); K.text(clamp(x + 150, 150), (y + h) / 2 + 74, '모자라!', 'red', int(48 + 22 * pop(t, j1 - 0.3)), 13)
        if t > k2 + 0.55: K.text(560, 176, '여긴 갈 수 있네!', 'mint', int(56 + 26 * pop(t, k2 + 0.55)), 15)
        low('숲길' if go else '나무 위', '갈 수 있어요!' if go else '아직 못 가요', 'mint' if go else 'red')
    elif shot == 'D2':
        o0, w1, s2, lv = v('o0'), v('w1'), v('s2'), v('lv'); K.tag(560, 46, '숲속 보물 상자', 'white', 52)
        if o0 + 0.2 < t < s2: K.text(610, 168, '스프링 신발!', 'yellow', int(60 + 26 * pop(t, o0 + 0.2)), 16)
        if t > s2 + 0.1: K.text(640, 236, '아! 아까 거기!', 'mint', int(58 + 26 * pop(t, s2 + 0.1)), 16)
        low('새 능력', '높이 점프!' if t > w1 else '?', 'mint' if t > w1 else 'yellow', 66)
    elif shot == 'D3':
        a0, a1 = v('a0'), v('a1'); K.tag(740, 46, '저녁, 다시 그 나무', 'white', 52); g, h = p('g0'), p('g1'); g = (g[0], min(g[1], 774)); x, y = p('top'); (K.text(x, y + 184, '아까', 'red', 50, 12) if t > a0 + 0.3 else None)
        if t < a1 + 0.1: m = (g[0], (g[1] + h[1]) / 2); shaft(K, m, (h[0], h[1] + 4), 'white', 10, 40); shaft(K, m, (g[0], g[1] - 4), 'white', 10, 40); K.text(m[0] - 172, m[1] + 4, '높이는', 'white', 62, 13); K.text(m[0] - 172, m[1] + 78, '그대로!', 'white', 62, 13)
        if t > a1 + 0.02: x, y = p('now'); K.text(clamp(x, 70), y, '지금', 'mint', 64, 13); K.text(752, 196, '올라왔다!', 'mint', int(60 + 32 * pop(t, a1 + 0.02)), 16)
        low('내 점프', '높아졌어요!' if t > a0 else '낮아요', 'mint' if t > a0 else 'red')
    else:
        r0, r1, c0 = v('r0'), v('r1'), v('c0'); K.tag(740, 46, '밤, 나무 위 파티', 'white', 52)
        if 0.18 < t < r0 - 0.1: K.text(430, 166, '환영해!', 'yellow', int(66 + 34 * pop(t, 0.18)), 17)
        if t > r1:
            la, lb = p('la'), p('lb'); x = la[0] + 74; e = min(1, (t - r1) / 0.45); shaft(K, (x, la[1] - 6), (x, la[1] - 6 + (lb[1] + 20 - la[1] + 6) * e), 'mint'); K.text(clamp(x + 172, 190), (la[1] + lb[1]) / 2 - 40, '지름길!', 'mint', int(60 + 34 * pop(t, r1)), 16)
        low('다시 온 보답', '파티 + 지름길!' if t > r1 else '파티!', 'mint' if t > r1 else 'yellow', 58)
