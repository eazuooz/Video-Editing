"""Labels for 11104. G1 and G2 mark the tile under every landing, D1 a wall of four tiles against a jump of two, D2 the jump as a ruler, D3 shuffled pieces and how many orders can be crossed, D4 the name of the room on the sign of the slot machine.
LAND1 and LAND2 hold measured positions in stage pixels (source second first): the top of the tile the character lands on, while the camera is still moving. The numbers of D3 are counted by the scene."""
IN = {'G1': 0.22, 'G2': 185.86}
LAND1 = [[(1.24, 460, 600), (1.28, 455, 566), (1.32, 443, 534), (1.36, 426, 522), (1.40, 406, 514)], [(2.0, 460, 576), (2.04, 455, 544), (2.08, 443, 531), (2.12, 418, 522), (2.16, 401, 529)], [(2.70, 494, 563), (2.74, 470, 534), (2.78, 448, 522)], [(3.08, 517, 539), (3.12, 475, 519), (3.16, 448, 514)], [(3.76, 458, 571), (3.80, 462, 546), (3.84, 435, 524), (3.88, 426, 509)]]
LAND2 = [[(186.58, 445, 499), (186.70, 445, 499)], [(187.30, 386, 561), (187.34, 443, 526), (187.38, 475, 512)]]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    p, r = rows[-2:]; k = min(3, (q - r[0]) / (r[0] - p[0])); return tuple(b + k * (b - a) for a, b in zip(p[1:], r[1:]))   # the camera keeps moving for a moment
def landings(K, rows, q, places):
    for r, (x, y) in zip(rows, places):
        a = r[0][0]
        if a <= q < a + 0.16: u, w = track(r, q); K.line((u - 62, w + 8), (u + 62, w + 8), 'ink', 22, None); K.line((u - 58, w + 8), (u + 58, w + 8), 'mint', 12, None)
        if a <= q < a + 0.46: K.text(x, y, '착!', 'mint', int(74 + 42 * pop(q, a)), 20)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        landings(K, LAND1, q, [(724, 640), (236, 664), (742, 700), (236, 700), (720, 700)])
        if 0.06 < t < 0.98: K.text(492, 176, '처음 보는 방인데…', 'white', int(56 + 12 * pop(t, 0.06)), 17)
        elif t > 2.9: K.text(492, 176, '왜 늘 닿지?', 'yellow', int(66 + 26 * pop(t, 2.9)), 18)
    else:
        landings(K, LAND2, q, [(660, 610), (700, 400)])
        if 2.16 <= t < 2.54: K.text(700, 640, '앗!', 'white', int(84 + 40 * pop(t, 2.16)), 20)
        elif 2.56 <= t < 3.12: K.text(640, 330, '펑!', 'yellow', int(110 + 70 * pop(t, 2.56)), 26)
        elif t >= 3.2: K.text(492, 200, '점프는 완벽했다…', 'white', int(56 + 14 * pop(t, 3.2)), 17)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    def span(a, b, c):   # a measuring bar with a stop at both ends
        dx, dy = (0, 20) if abs(a[0] - b[0]) > abs(a[1] - b[1]) else (20, 0)
        for col, w in (('ink', 22), (c, 10)):
            K.line(a, b, col, w, None)
            for e in (a, b): K.line((e[0] - dx, e[1] - dy), (e[0] + dx, e[1] + dy), col, w, None)
    if shot == 'D1':
        tb, ts, tj = v('tb'), v('ts'), v('tj')
        if t < tb: low('점프는', '2칸까지', 'yellow')
        elif t < ts: low('벽은', '4칸!', 'red', 72)
        else: low('운이 나쁘면', '못 가는 방', 'red')
        if t < 1.36: K.text(300, 128, '눈 감고 휙휙~', 'white', int(52 + 16 * pop(t, 0.05)), 17)
        if 1.4 <= t < tb - 0.1 or t > ts + 0.1: span(p('w0'), p('w1'), 'red'); K.text(p('wt')[0], p('wt')[1] - 62, '벽 4칸', 'red', int(58 + 18 * pop(t, 1.4)), 17)
        if tb <= t < ts: K.text(236, 300, '쿵!', 'red', int(110 + 60 * pop(t, tb)), 25)
        elif t >= ts:
            K.text(214, 520, '풍덩!', 'cyan', int(80 + 36 * pop(t, ts)), 20)
            if t > ts + 0.25: K.text(p('apex')[0], p('apex')[1] - 54, '점프 2칸', 'yellow', 58, 16)
    elif shot == 'D2':
        t0, t1, t3, t4 = v('t0'), v('t1'), v('t3'), v('t4'); a0, a1, b, top = p('a0'), p('a1'), p('base'), p('top')
        low('점프 한 번에', '2칸 위, 3칸 앞', 'yellow', 58, 48) if t < t4 else low('사람이 재서', '합격 도장!', 'mint', 62, 50)
        if t > t0: span((a0[0], a0[1] - 26), (a1[0], a1[1] - 26), 'white'); span((b[0], b[1] - 26), (top[0], top[1] - 26), 'white'); K.text(b[0] - 62, (b[1] + top[1]) / 2, '2칸', 'yellow', 54, 15); K.text(b[0] + 8, b[1] + 40, '3칸', 'yellow', 54, 15)
        if t0 + 0.1 < t < t1 - 0.02: K.text(660, 250, '발판이 없네?', 'white', int(54 + 16 * pop(t, t0 + 0.1)), 17)
        elif t1 <= t < t3: K.text(196, 232, '딱!', 'mint', int(96 + 50 * pop(t, t1)), 23)
        elif t > t4 + 0.1: K.text(762, p('print')[1] + 4, '통과!', 'mint', int(70 + 34 * pop(t, t4 + 0.1)), 20)
    elif shot == 'D3':
        go, fin, n, ok = v('go'), v('fin'), round(v('all')), round(v('ok'))
        if t < go: low('랜덤이 하는 일', '순서 섞기', 'yellow', 64, 46)
        elif t < fin: low('섞는 방법', f'{n}가지', 'yellow', 70)
        else: low(f'{n}가지 중', f'막힌 길 {n - ok}개', 'mint')
        for a, b, w in ((0.08, 0.44, '섞고!'), (0.46, 0.81, '또 섞고!'), (0.83, 1.12, '뒤집고!')):
            if a <= t < b: K.text(492, 104, w, 'yellow', int(66 + 30 * pop(t, a)), 19)
        if 1.14 <= t < 1.5: K.text(170, 330, '착!', 'mint', int(80 + 40 * pop(t, 1.14)), 20)
        elif t >= fin: K.text(836, 268, '통과!', 'mint', int(66 + 30 * pop(t, fin)), 19)
    else:
        k, q, h1 = round(v('k')), v('q'), v('h1'); low('방 모양은', '그대로!', 'mint', 68); x, y = p('sign'); K.text(x, y, ('가시 방', '유령 방', '개구리 방')[k], 'yellow', int(50 + 12 * pop(q, 0.05)), 6)
        if q >= h1: a, b = p('dog'); K.text(a + (96 if k == 1 else -96), b - 66, '착!', 'mint', int(60 + 30 * pop(q, h1)), 18)
