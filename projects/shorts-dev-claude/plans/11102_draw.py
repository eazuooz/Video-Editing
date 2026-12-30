"""Labels for 11102. G1 a star behind bars, D1 nose on the glass, D2 copied windows open on bricks, D3 the treasure falls on the nose, D4 the order (seen, blocked, around), D5 the same order with a pond and a fence, G2 the way the stage is meant to be solved, G3 the player of the recording slips through with a glitch.
STAR, POST, CHOMP, GATE hold measured positions in stage pixels (source second first)."""
import math
IN = {'G1': 109.9, 'G2': 108.95, 'G3': 112.45}
STAR = [(109.9, 539, 126), (110.2, 497, 130), (110.5, 451, 135), (110.8, 416, 158), (111.1, 408, 177), (111.4, 392, 182), (111.7, 365, 201), (112.0, 344, 217), (112.25, 312, 250), (112.5, 284, 252), (112.7, 306, 238), (112.9, 330, 240), (113.1, 313, 255)]
POST = [(108.95, 10, 250), (109.15, 138, 240), (109.35, 184, 234), (109.55, 156, 238), (109.75, 114, 250), (109.95, 62, 262)]
CHOMP = [(109.75, 330, 184, 178), (109.95, 266, 198, 188), (110.15, 186, 250, 198), (110.35, 112, 290, 208), (110.55, 88, 314, 218), (110.75, 44, 370, 230), (110.95, -30, 430, 240)]
GATE = [(111.05, 349, 713, 322), (111.3, 312, 692, 322), (111.55, 279, 704, 337), (111.8, 267, 692, 374), (112.05, 228, 708, 429), (112.3, 203, 689, 505), (112.55, 137, 713, 520), (112.8, 70, 768, 544)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(x, y, int(r), 'ink', 19); K.ring(x, y, int(r), c, 10)
def cross(K, x, y, r, c, w=20):
    for col, k in (('ink', w + 14), (c, w)): K.line((x - r, y - r), (x + r, y + r), col, k, None); K.line((x + r, y - r), (x - r, y + r), col, k, None)
def tick(K, x, y, c, k=1.0):
    a, b, d = (x - 20 * k, y + 1 * k), (x - 5 * k, y + 17 * k), (x + 22 * k, y - 17 * k)
    for col, w in (('ink', 19), (c, 9)): K.line(a, b, col, w, None); K.line(b, d, col, w, None)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 330,56,650,600 fills the stage
        x, y = track(STAR, q); K.tag(492, 852, '철창 뒤에 갇힌 별', 'white', 50)
        if t > 0.3: ring(K, x, y, 58 + 14 * min(1, t / 2.6) + 26 * (1 - pop(t, 0.3)), 'yellow')
        if 0.95 < t < 1.95: K.text(max(170, x - 190), y + 96, '별이다!', 'yellow', int(56 + 26 * pop(t, 0.95)), 16)
        if t > 2.0: K.text(716, 330, '문은 어디?', 'white', int(58 + 24 * pop(t, 2.0)), 16)
    elif shot == 'G2':
        # crop 70,52,973,898 fills the stage
        K.tag(492, 852, '원래 푸는 방법', 'white', 50)
        if 0.12 < t < 1.02: x, y = track(POST, q); ring(K, x, y, 74, 'yellow'); K.text(max(150, x + 20), y + 130, '말뚝!', 'yellow', int(58 + 26 * pop(t, 0.42)) if t > 0.42 else 58, 16)
        elif 1.02 <= t < 1.9: x, y, r = track(CHOMP, q); ring(K, x, y, r + 12, 'yellow'); K.text(500, 470, '멍멍이!', 'yellow', int(62 + 30 * pop(t, 1.12)), 17)
        elif t > 2.3: a, b, d = track(GATE, q); a = max(12, a); K.box(a, 12, b, d, 'ink', 19); K.box(a, 12, b, d, 'mint', 10); K.text(440, 690, '멍멍이가 부순다!', 'mint', int(58 + 26 * pop(t, 2.42)), 17)
    else:
        # crop 420,60,650,600 fills the stage
        K.tag(738, 196, '버그로 통과한 장면', 'white', 46)
        if q < 113.16: K.text(720, 330, '폭탄 들고…', 'white', int(54 + 18 * pop(t, 0.05)), 15)
        elif q < 113.6: K.text(730, 470, '펑!', 'yellow', int(110 + 60 * pop(q, 113.18)), 22)
        elif q < 114.7: K.text(720, 560, '쏙!', 'mint', int(84 + 46 * pop(q, 113.6)), 20)
        elif q > 115.24: K.text(640, 520, '별 획득!', 'yellow', int(70 + 34 * pop(q, 115.24)), 18)
        if 113.42 < q < 114.15: x, y = track([(113.4, 455, 735), (113.85, 465, 750), (114.15, 485, 720)], q); ring(K, x, y, 92, 'mint')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=60): K.text(250, 848, l, 'white', 56, 5); K.text(672, 848, r, c, s, 6)
    def three(st):
        # 0 waiting, 1 fine, 2 missing
        for i, (x, w) in enumerate(((184, '보인다'), (492, '막힌다'), (806, '돌아간다'))):
            c = ('grey', 'mint', 'red')[st[i]]; K.text(x + 30, 848, w, c, 50, 5)
            m = x - (90 if i < 2 else 112)
            if st[i] == 1: tick(K, m, 847, 'mint')
            elif st[i] == 2: cross(K, m, 847, 17, 'red', 9)
            else: K.text(m, 847, str(i + 1), 'grey', 46, 5)
    if shot == 'D1':
        hit, fi, go = v('hit'), v('fi'), v('go'); K.tag(492, 46, '창문 너머 보물', 'white', 52)
        if hit < t < fi: K.text(348, 166, '철퍽!', 'yellow', int(66 + 42 * pop(t, hit)), 18)
        elif fi < t < go: K.text(348, 166, '눈에 불이!', 'yellow', int(64 + 30 * pop(t, fi)), 17)
        elif t > go: K.text(348, 166, '길 어디야?!', 'white', int(58 + 26 * pop(t, go)), 16)
        low('보인다. 하지만', '못 간다!', 'red') if t < fi else low('그래서', '길 찾기 시작!', 'yellow')
    elif shot == 'D2':
        op, bk = v('op'), v('bonk'); K.tag(492, 46, '랜덤 던전 기계' if t < op else '창밖을 열어 보니', 'white', 52)
        for k, a in (('w2', op + 0.1), ('w0', op + 0.34), ('w1', op + 0.5)):
            if t > a: x, y = p(k); K.text(x, y, '벽!', 'yellow', int(60 + 34 * pop(t, a)), 17)
        if t > bk + 0.1: K.text(452, 716, '또 벽이야?', 'red', int(52 + 22 * pop(t, bk + 0.1)), 16)
        three([2 if t > op + 0.1 else 0, 0, 0])
    elif shot == 'D3':
        nb, fl = v('nb'), v('fl'); K.tag(492, 46, '보물 발사!' if t < nb else '보물이 코앞에!', 'white', 52)
        if nb < t < fl + 0.04: K.text(372, 330, '통!', 'yellow', int(88 + 50 * pop(t, nb)), 20)
        if t > fl + 0.3: K.text(498, 520, '벌써 끝?', 'white', int(56 + 22 * pop(t, fl + 0.3)), 16)
        three([1 if t > nb else 0, 2 if t > fl else 0, 2 if t > fl + 0.16 else 0])
    elif shot == 'D4':
        l2, x0, x1, n0, see, hit, r0, r1 = (v(k) for k in ('l2', 'x0', 'x1', 'n0', 'see', 'hit', 'r0', 'r1'))
        if t < n0: K.tag(492, 46, '창문을 베낀다?', 'white', 52)
        elif t < see: K.tag(492, 46, '순서를 베낀다!', 'mint', 56)
        if x0 + 0.16 < t < x1 + 0.06: x, y = p('win'); cross(K, x, y, 40 + int(60 * pop(t, x0 + 0.16)), 'red', 22)
        for i, (k, dx, dy) in enumerate((('s1', 0, -62), ('s2', 6, 74), ('s3', 0, 4))):
            a = n0 + 0.16 * i
            if a < t < see: x, y = p(k); K.tag(x + dx, y + dy, str(i + 1), 'yellow', int(50 + 26 * pop(t, a)))
        if see < t < hit: x, y = p('s1'); K.text(clamp(x + 30, 240), y - 150, '1  보인다!', 'yellow', int(62 + 26 * pop(t, see)), 17)
        elif hit <= t < r0: x, y = p('s1'); K.text(clamp(x + 30, 240), y - 150, '2  막힌다!', 'red', int(62 + 30 * pop(t, hit)), 17)
        elif r0 <= t < r1: K.text(560, 108, '3  돌아간다!', 'mint', int(62 + 26 * pop(t, r0)), 17)
        elif t >= r1: K.text(560, 108, '만났다!', 'mint', int(74 + 34 * pop(t, r1)), 18)
        s = [1 if t > a else 0 for a in (see, hit, r1)]; three(s)
    else:
        b1, b2, r0, r1 = (v(k) for k in ('b1', 'b2', 'r0', 'r1')); K.tag(236, 46, '모양은 랜덤!', 'white', 48); K.text(786, 128, '순서는 그대로!', 'mint', 50, 13)
        if t < b1 - 0.05: K.text(640, 236, '창문', 'white', 62, 15)
        elif b1 < t < b2 - 0.05: K.text(640, 236, '연못!', 'cyan', int(62 + 32 * pop(t, b1)), 17)
        elif b2 < t < r1: K.text(640, 236, '울타리!', 'white', int(60 + 30 * pop(t, b2)), 17)
        if b1 + 0.38 < t < b2 - 0.05: a, b = p('dog'); K.text(clamp(a - 60, 180), b - 30, '차가워!', 'yellow', 56, 15)
        if t > r1: K.text(620, 232, '또 재밌다!', 'yellow', int(62 + 30 * pop(t, r1)), 17)
        three([1, 1, 1])
