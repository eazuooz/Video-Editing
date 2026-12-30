"""Labels for 11103. G1 a lift that has to be caught, G2 machines that sweep with light, D1 one beat for a platform and a searchlight, D2 on when it comes, D3 run when it goes, D4 time to cross against time open, D5 the light turns too fast, G3 wait, then now.
LIFT, EYE and LIFT3 hold measured positions in stage pixels (source second first). The bars of D4 and D5 are read from the scene (o0..o1 the path is clear of light, c0..c1 the dog crosses)."""
import math
IN = {'G1': 162.5, 'G2': 16.2, 'G3': 186.0}
LIFT = [(162.5, 675, 786), (162.7, 666, 815), (162.9, 664, 845), (163.1, 664, 862), (163.3, 661, 868), (163.5, 634, 858), (163.7, 594, 848), (163.9, 554, 822), (164.1, 501, 784), (164.3, 469, 742), (164.5, 467, 682), (164.7, 469, 614), (164.9, 461, 544), (165.1, 459, 490), (165.3, 437, 438), (165.5, 387, 397), (165.7, 322, 374), (165.9, 256, 352)]
EYE = [(16.2, 539, 400), (16.32, 496, 385), (16.45, 462, 370), (16.57, 439, 357), (16.7, 427, 347), (16.82, 416, 338), (16.95, 409, 328), (17.07, 402, 320), (17.22, 396, 311), (17.24, 460, 232), (17.32, 434, 232), (17.45, 399, 232), (17.57, 367, 232), (17.7, 340, 232), (17.82, 304, 232), (17.95, 276, 228), (18.07, 254, 230), (18.2, 242, 231), (18.32, 231, 232), (18.45, 214, 237), (18.57, 199, 248), (18.72, 188, 264)]
LIFT3 = [(186.67, 950, 380), (187.0, 860, 380), (187.17, 817, 380), (187.33, 766, 380), (187.5, 712, 380), (187.67, 656, 380), (187.83, 592, 380), (188.0, 533, 380), (188.17, 481, 380), (188.33, 462, 380), (189.0, 459, 380)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(x, y, int(r), 'ink', 19); K.ring(x, y, int(r), c, 10)
def frame(K, a, b, c, d, col, w=9): K.box(a, b, c, d, 'ink', w + 8); K.box(a, b, c, d, col, w)
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 12: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        x, y = track(LIFT, q - 0.083)   # the positions were read 0.083 s after the second written beside them
        if t < 0.88: frame(K, x - 104, y - 34, x + 104, y + 34, 'yellow'); K.text(700, 660, '기다려…', 'white', int(60 + 20 * pop(t, 0.1)), 16)
        elif t < 1.62: K.text(690, 480, '폴짝!', 'yellow', int(76 + 34 * pop(t, 0.9)), 18)
        elif t < 2.8: frame(K, x - 104, y - 30, x + 104, y + 30, 'mint'); shaft(K, (x, y + 52), (x, min(884, y + 250)), 'red'); K.text(702, 774, '놓치면 뚝!', 'red', int(56 + 22 * pop(t, 1.7)), 17)
        elif t > 3.0: K.text(718, 190, '세이프!', 'mint', int(66 + 30 * pop(t, 3.0)), 17)
    elif shot == 'G2':
        x, y = track(EYE, q - 0.046 if q > 17.29 or q < 17.23 else q); ring(K, x, y, 54, 'yellow')
        if q < 17.23: K.text(716, 236, '감시 불빛!', 'yellow', int(62 + 26 * pop(t, 0.12)), 17)
        else: K.text(668, 560, '이것도 똑같다?', 'white', int(58 + 24 * pop(q, 17.3)), 17)
    else:
        x, y = track(LIFT3, q - 0.067)
        if 0.72 < t < 1.44: shaft(K, (min(930, x + 60), y - 74), (x - 120, y - 74), 'yellow'); K.text(716, 232, '온다, 온다…', 'white', int(54 + 20 * pop(t, 0.72)), 16)
        elif 1.5 <= t < 2.14: K.text(700, 560, '지금!', 'yellow', int(96 + 54 * pop(t, 1.5)), 22)
        elif t >= 2.18: K.text(700, 560, '탔다!', 'mint', int(84 + 40 * pop(t, 2.18)), 20)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62): K.text(262, 848, l, 'white', 56, 5); K.text(664, 848, r, c, s, 6)
    def bars(cross, opened, spare=0.0, bad=False):
        # both lengths in the same scale: 250 stage pixels are one second of the scene
        K.text(162, 826, '건너는 시간', 'yellow', 38, 4); K.text(162, 870, '열린 시간', 'red' if bad else 'mint', 38, 4)
        if cross > 0.02: K.box(290, 812, 290 + 250 * cross, 840, 'yellow', 1, 'yellow')
        if opened > 0.02: K.box(290, 856, 290 + 250 * opened, 884, 'mint', 1, 'red' if bad else 'mint')
        if spare > 0.3: K.text(290 + 250 * (cross + spare / 2), 870, '여유', 'ink', 36, 0)
    if shot == 'D1':
        s = [v('s0'), v('s1'), v('s2'), v('s3')]; is_open = s[0] < t < s[1] or s[2] < t < s[3]; c = 'mint' if is_open else 'red'
        for a, b in ((14, 395), (404, 786)): frame(K, 19, a, 965, b, c, 9)
        K.tag(104, 52, '발판', 'white', 44); K.tag(104, 444, '불빛', 'white', 44)
        K.text(170, 848, '열림!' if is_open else '닫힘!', c, 64, 6); K.box(330, 822, 926, 874, 'red', 2, 'red')
        for a, b in ((s[0], s[1]), (s[2], s[3])):
            x0, x1 = (max(332, min(924, 470 + 230 * (e - t))) for e in (a, b))
            if x1 - x0 > 2: K.box(x0, 824, x1, 872, 'mint', 1, 'mint')
        K.line((470, 806), (470, 890), 'ink', 18, None); K.line((470, 808), (470, 888), 'yellow', 9, None)
        if t > s[2] + 0.2: K.text(492, 396, '박자가 똑같다!', 'yellow', int(56 + 24 * pop(t, s[2] + 0.2)), 18)
    elif shot == 'D2':
        h1, bt = v('h1'), v('bite'); K.tag(492, 46, '움직이는 발판', 'white', 52); low('발판은', '올 때 탄다!', 'mint')
        if 0.3 < t < bt - 0.04: K.text(622, 236, '왔다!', 'yellow', int(80 + 44 * pop(t, 0.3)), 20)
        elif t >= bt: K.text(640, 168, '메롱~', 'white', int(70 + 30 * pop(t, bt)), 18); K.text(856, 606, '딱!', 'red', int(70 + 40 * pop(t, bt)), 18)
    elif shot == 'D3':
        c0, c1 = v('c0'), v('c1'); K.tag(492, 46, '감시 불빛', 'white', 52); low('불빛은', '갈 때 뛴다!', 'mint'); x, y = p('spy')
        if t < c0 - 0.1: K.text(clamp(x + 214, 130), y + 40, '얼음!', 'cyan', int(66 + 30 * pop(t, 0.04)), 18)
        elif c0 <= t < c1: K.text(clamp(x + 30, 130), y - 66, '땡!', 'yellow', int(78 + 40 * pop(t, c0)), 20)
        elif t >= c1 + 0.1: K.text(clamp(x - 230, 130), y + 40, '얼음!', 'cyan', int(66 + 30 * pop(t, c1 + 0.1)), 18)
    elif shot == 'D4':
        o0, o1, c0, c1 = v('o0'), v('o1'), v('c0'), v('c1'); K.tag(492, 46, '건널 여유가 있나?', 'white', 52); x, y = p('spy')
        bars(max(0, min(t, c1) - c0), max(0, min(t, o1) - o0), 0 if t < c1 else min(t, o1) - o0 - (c1 - c0))
        if c0 + 0.05 < t < c1: K.text(clamp(x - 10, 120), y - 78, '땡!', 'yellow', 84, 18)
        elif c1 + 0.42 < t < o1 + 0.3: K.text(262, 470, '야식 성공!', 'yellow', int(60 + 28 * pop(t, c1 + 0.42)), 18)
        elif t > 3.08: a, b = p('lamp'); K.text(clamp(x - 280, 200), y - 10, '수상한데…', 'white', int(54 + 16 * pop(t, 3.08)), 16)
    else:
        o0, o1, dash, tc, td, cr = v('o0'), v('o1'), v('dash'), v('tc'), v('td'), v('cross'); x, y = p('spy')
        if t < tc: K.tag(492, 46, '감시 속도 최대!', 'white', 52); bars(cr, max(0, min(t, o1) - o0) if o0 >= 0 else 0, 0, True)
        elif t < td: K.tag(492, 46, '감시 속도 최대!', 'white', 52); low('실력 말고', '찍기!', 'red', 70)
        else: low('너무 빠르면', '클럽이 된다', 'yellow', 58)
        lit = not (o0 >= 0 and o0 <= t <= o1)
        if 0.45 < t < dash: K.text(clamp(x + 216, 130), y + 30, '얼음!' if lit else '땡!', 'cyan' if lit else 'yellow', 84, 18)
        elif dash <= t < tc: K.text(620, 142, '에라, 모르겠다!', 'yellow', int(54 + 22 * pop(t, dash)), 17)
        elif tc <= t < td: K.text(clamp(x, 250), 744, '저는 풀이에요…', 'white', int(56 + 16 * pop(t, tc + 0.06)), 17)
        elif t >= td + 0.1: K.text(770, 214 - 14 * abs(math.sin((t - td) / 0.27 * math.pi)), '클럽 개장!', 'yellow', int(58 + 20 * pop(t, td + 0.1)), 18)
