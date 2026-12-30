"""Labels for 11006. G1 a room with two doors, D1 a coin decides, D2 the wall sinks, D3 hiding is practised, D4 a box with unknown content, G2 the narrator speaks first, G3 obey or disobey.
DOOR holds the measured left and right edges of both door openings in stage pixels, ten times a second. Nothing here measures which way people prefer."""
import math
IN = {'G1': 16.30, 'G2': 19.35, 'G3': 17.95}
DOOR = [(17.6, 318, 390, 594, 668), (17.8, 304, 382, 604, 682), (18.0, 288, 372, 614, 698), (18.2, 266, 358, 628, 720), (18.4, 254, 350, 636, 732), (18.6, 248, 348, 638, 738), (19.3, 249, 348, 641, 740), (19.4, 264, 362, 654, 756), (19.5, 290, 386, 678, 782), (19.6, 322, 416, 710, 818), (19.7, 356, 448, 744, 856), (19.8, 384, 476, 776, 892), (19.9, 406, 496, 798, 916), (20.0, 414, 502, 804, 924),
        (20.4, 418, 502, 792, 906), (20.8, 422, 502, 774, 884), (21.2, 426, 502, 756, 858), (21.4, 428, 502, 746, 844), (21.5, 426, 498, 738, 832), (21.6, 416, 486, 718, 808), (21.7, 398, 468, 692, 776), (21.8, 376, 444, 660, 740), (21.9, 348, 418, 626, 700), (22.0, 318, 388, 592, 662), (22.1, 286, 358, 560, 626), (22.2, 254, 330, 530, 592), (22.3, 224, 302, 502, 562), (22.4, 196, 276, 478, 538), (22.5, 172, 256, 460, 518), (22.6, 156, 244, 446, 502), (22.7, 150, 238, 440, 496), (22.8, 156, 242, 440, 494), (23.0, 170, 254, 442, 494), (23.2, 184, 264, 444, 494)]
TALL = [(17.6, 382, 545), (18.0, 366, 566), (18.6, 348, 590), (19.4, 348, 590), (19.8, 350, 596), (20.4, 352, 588), (21.2, 368, 578), (22.0, 384, 566), (22.8, 388, 556), (23.2, 390, 552)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def doors(q):
    a, b, c, d = track(DOOR, q); y0, y1 = track(TALL, q); return (a - 12, y0 - 12, b + 12, y1 + 6), (c - 12, y0 - 12, d + 12, y1 + 6)
def frame(K, r, c, w=9): K.box(*r, 'ink', w + 8, None); K.box(*r, c, w, None)
def path(K, pts, u, c, w=11):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; left = sum(L) * u; out = [pts[0]]
    for i, l in enumerate(L):
        if left <= 0: break
        k = min(1, left / max(l, 1e-3)); out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)); left -= l
    for ww, col in ((w + 11, 'ink'), (w, c)):
        for i in range(len(out) - 1): K.line(out[i], out[i + 1], col, ww, None)
    if len(out) > 1:
        a = next((p for p in reversed(out[:-1]) if math.dist(p, out[-1]) > 6), out[0]); K.arrow(a, out[-1], 'ink', 2, 62); K.arrow(a, out[-1], c, 2, 42)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 375,0,1170,1080 fills the stage
        if q < 17.72: K.tag(492, 60, '텅 빈 사무실', 'white', 50)
        else:
            K.tag(492, 60, '비슷하게 생긴 문 두 개', 'white', 50); L, R = doors(q)
            for r in (L, R):
                frame(K, r, 'yellow'); K.text((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 + 6, '?', 'yellow', int(104 + 40 * (1 - pop(q, 17.72))), 16)
            if q > 18.05: K.text(492, 786, '뭘 보고 고르지?', 'white', int(60 + 24 * pop(q, 18.05)), 15)
    elif shot == 'G2':
        L, R = doors(q); K.box(70, 34, 914, 218, 'navy', 5, 'ink'); K.text(492, 78, '해설자 목소리', 'cyan', 44, 4); K.text(492, 158, '주인공은 왼쪽 문으로 갔대요', 'white', 60, 5)
        x = (L[0] + L[2]) / 2
        if t > 0.35: frame(K, L, 'yellow'); K.arrow((x, 236), (x, L[1] - 26), 'ink', 26, 74); K.arrow((x, 236), (x, L[1] - 32), 'yellow', 13, 50)
        if t > 1.25: K.text(492, 792, '난 아직 여기 있는데?!', 'white', int(56 + 24 * pop(t, 1.25)), 15)
    else:
        L, R = doors(q); K.tag(492, 60, '해설자 말을 들은 뒤', 'white', 50)
        for r, word, c, s in ((L, '따르기', 'mint', 0.12), (R, '어기기', 'red', 0.62)):
            if t > s: frame(K, r, c); K.text(min(984 - 150, max(150, (r[0] + r[2]) / 2 + (-40 if c == 'mint' else 40))), r[1] - 62, word, c, int(60 + 28 * pop(t, s)), 15)
        if t > 1.3: K.text(492, 792, '고를 이유가 생겼다!', 'yellow', int(60 + 26 * pop(t, 1.3)), 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); a, b = p('dog'); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def ask(word, c, s=66): K.text(290, 848, '고를 이유', 'white', 58, 5); K.text(690, 848, word, c, s, 6)
    if shot == 'D1':
        c0, c1, c2 = v('c0'), v('c1'), v('c2'); K.tag(492, 46, '문 고르기 쇼', 'white', 52)
        for k in ('d1', 'd2'):
            if k == 'd1' or t <= c2 + 0.12: x, y = p(k); K.text(x, y + 10, '?', 'white', 150, 18)
        if 0.2 < t < c0 - 0.02: K.text(492, 268, '똑같은 문!', 'yellow', int(62 + 26 * pop(t, 0.2)), 15)
        x, y = p('coin')
        if c0 <= t < c1: K.text(262, 268, '동전에 맡기자!', 'yellow', int(50 + 14 * pop(t, c0)), 13)
        if t > c2 + 0.12: K.text(clamp(x + 128, 160), y - 146, '섰다?!', 'yellow', int(64 + 34 * pop(t, c2 + 0.12)), 16)
        ask('없어요', 'red')
    elif shot == 'D2':
        w0, w1, g1, k2, k3 = v('w0'), v('w1'), v('g1'), v('k2'), v('k3'); K.tag(492, 46, '벽만 내려가요' if t < w1 + 0.1 else '벽 뒤의 두 길', 'white', 52); A = [p('a%d' % i) for i in range(3)]; B = [p('b%d' % i) for i in range(6)]
        if t > k2 - 0.05:
            path(K, A, max(0, min(1, (t - k2 + 0.05) / 0.45)), 'yellow'); K.text(A[1][0] - 128, A[1][1] + 6, '짧다!', 'yellow', int(56 + 26 * pop(t, k2 + 0.05)), 14)
            if t > g1: x, y = p('cross'); K.text(x - 128, y + 92, '위험!', 'red', int(62 + 30 * pop(t, g1)), 15)
        if t > k3 - 0.05:
            path(K, B, max(0, min(1, (t - k3 + 0.05) / 0.7)), 'mint')
            if t > k3 + 0.45: K.text(clamp(B[3][0] + 10, 130), B[3][1] - 88, '멀다!', 'mint', int(56 + 26 * pop(t, k3 + 0.45)), 14)
            if t > k3 + 0.75: x, y = p('sofas'); K.text(x - 96, y + 112, '숨을 곳!', 'white', int(56 + 26 * pop(t, k3 + 0.75)), 15)
        s = t > k2 * 0.55; ask('생겼어요!' if s else '없어요', 'mint' if s else 'red')
    elif shot == 'D3':
        h1, r0, r1, h2, h3, ok = (v(k) for k in ('h1', 'r0', 'r1', 'h2', 'h3', 'ok')); K.tag(492, 46, '맞아도 괜찮은 연습장', 'white', 52); hid = t >= r1
        if h1 <= t < r0: K.text(clamp(a + 40, 180), b - 60, '철퍽!', 'red', int(66 + 40 * pop(t, h1)), 16)
        if h2 + 0.1 < t <= ok: K.text(492, 240, '소파가 막아 줘요!', 'white', int(50 + 20 * pop(t, h2 + 0.1)), 14)
        for h in (h2, h3):
            if h <= t < h + 0.34: x, y = p('sofap'); K.text(x + 120, y - 56, '퍽!', 'white', int(66 + 40 * pop(t, h)), 16)
        if t > ok: K.text(clamp(a + 70, 200), b - 74, '안 맞네!', 'mint', int(64 + 34 * pop(t, ok)), 16)
        K.text(290, 848, '소파 뒤' if hid else '소파 앞', 'white', 60, 5); K.text(690, 848, '안전해요!' if t > h2 else '...' if hid else '맞아요!' if t > h1 else '...', 'mint' if t > h2 else 'red', 66, 6)
    else:
        hc, b0 = v('hitc'), v('b0'); K.tag(492, 46, '두 길이 만나는 곳', 'white', 52); x, y = p('box')
        if hc <= t < hc + 0.6: c, e = p('pal'); K.text(clamp(c - 88, 165), e - 40, '철퍽!', 'red', int(66 + 40 * pop(t, hc)), 16)
        if t < b0: K.text(x, y + 6, '?', 'white', int(90 + 90 * min(1, t / 1.45)), 18)
        elif t < b0 + 1.7: K.text(492, 150, '짜잔!', 'yellow', int(74 + 40 * pop(t, b0 + 0.08)), 17)
        K.text(290, 848, '상자 안', 'white', 60, 5); K.text(690, 848, '비밀!' if t < b0 else '뼈다귀랑 생선!', 'yellow' if t < b0 else 'mint', 66 if t < b0 else 56, 6)
