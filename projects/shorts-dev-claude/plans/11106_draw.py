"""Labels for 11106. G1 names each event on the road, D1 the order number of every wagon, D2 the two nails, D3 the events that are drawn, D4 which wagon has to come first, G2 the four roads and the sign.
SIGN holds the measured centre of the road sign in stage pixels (source second first). The number of routes is the one shown at the end of the official video."""
import math
IN = {'G1': 20.74, 'G2': 226.18}
SIGN = [(228.96, 36, 615), (229.08, 120, 596), (229.20, 213, 577), (229.32, 283, 560), (229.44, 379, 537), (229.56, 445, 518), (229.68, 529, 498), (229.80, 608, 478), (229.92, 670, 459), (230.04, 734, 440)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        if 0.06 < t and q < 22.86: K.text(492, 842, '에어하키 한판!', 'yellow', int(66 + 22 * pop(t, 0.06)), 19)
        elif q >= 22.9: K.text(492, 842, '차 안에서 보드게임!', 'yellow', int(60 + 20 * pop(q, 22.9)), 19)
    else:
        K.box(30, 796, 954, 898, 'navy', 4, 'ink')
        if t < 2.3: K.text(300, 848, '공식 소개 속 길', 'white', 48, 5); K.text(702, 848, '148,268가지', 'yellow', 66, 6)
        else: K.text(262, 848, '그래도 목표는', 'white', 54, 5); K.text(690, 848, '하나, 국경!', 'mint', int(56 + 16 * pop(t, 2.3)), 6)
        for a, b, w in ((226.24, 227.02, '사막 길도'), (227.2, 228.24, '안개 낀 길도')):
            if a <= q < b: K.text(492, 176, w, 'white', int(62 + 20 * pop(q, a)), 18)
        if q >= 229.12: x, y = track(SIGN, q); K.ring(x, y, 152, 'ink', 20); K.ring(x, y, 152, 'yellow', 11)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    if shot == 'D1':
        k1, k2 = v('k1'), v('k2')
        for i in (1, 2, 3): K.text(*p(f'n{i}'), str(i), 'ink', 50, 0)
        if t < 1.3: low('이야기 칸을', '몽땅 섞으면?', 'yellow')
        else: low('이야기 순서가', '3, 1, 2번?!', 'red')
        if t >= k1: K.text(clamp(p('cage')[0], 180), p('cage')[1] - 34, '구해 줘~', 'cyan', int(58 + 22 * pop(t, k1)), 17)
        if t >= k2: K.text(clamp(p('cat')[0], 170), p('cat')[1] - 34, '고마워!', 'yellow', int(62 + 26 * pop(t, k2)), 18)
        if t >= k2 + 0.42: K.text(p('dog')[0] + 60, 740, '아직 안 구했는데?', 'white', int(46 + 14 * pop(t, k2 + 0.42)), 16)
    elif shot == 'D2':
        h1, h2 = v('h1'), v('h2'); f, l = p('first'), p('last'); K.text(*p('f1'), '1', 'ink', 50, 0); K.text(*p('f4'), '4', 'ink', 50, 0)
        K.text(clamp(f[0], 90), f[1], '처음', 'mint' if t >= h1 else 'white', int(56 + 18 * pop(t, h1)), 17); K.text(clamp(l[0], 70), l[1], '끝', 'mint' if t >= h2 else 'white', int(56 + 18 * pop(t, h2)), 17)
        if t >= h2 + 0.5: K.text(492, p('dog')[1] - 40, '가운데는?', 'yellow', int(56 + 20 * pop(t, h2 + 0.5)), 17)
        for i, h in enumerate((h1, h2)):
            if h <= t < h + 0.42: x, y = p(f'nail{i}'); K.text(clamp(x + (120 if i == 0 else -120), 120), y - 120, '쾅!', 'yellow', int(84 + 46 * pop(t, h)), 22)
        if t < h1: low('안 바뀔 칸은', '처음과 끝', 'yellow')
        else: low('처음과 끝은', '못으로 고정!', 'mint')
    elif shot == 'D3':
        P, both = v('P'), v('both'); top, bot = p('top')[1], p('bot')[1]; xa, xb, xc, xd = (p(k)[0] for k in ('xa', 'xb', 'xc', 'xd'))
        for k, n, d in (('f1', 1, 'db'), ('f4', 4, 'db'), ('u1', 1, 'da'), ('u4', 4, 'da')):   # no number on a disc that the dog is covering
            if abs(p(k)[0] - p(d)[0]) > 44: K.text(*p(k), str(n), 'ink', 38, 0)
        if t < 0.42: K.text(*p('gap1'), '첫 번째 판', 'white', int(58 + 18 * pop(t, 0.02)), 18)
        if 0.8 <= t < P - 0.02: K.text(*p('gap2'), '두 번째 판', 'white', int(58 + 18 * pop(t, 0.8)), 18)
        if t >= both:
            for a, b, c in ((xa, xb, 'mint'), (xc, xd, 'mint'), (xb, xc, 'yellow')):
                for col, w in (('ink', 19), (c, 10)): K.box(int(max(13, a)), int(top), int(min(971, b)), int(bot), col, w)
            K.text((xa + xb) / 2 + 6, top - 42, '그대로', 'mint', int(48 + 14 * pop(t, both)), 16); K.text((xc + xd) / 2 - 4, top - 42, '그대로', 'mint', int(48 + 14 * pop(t, both)), 16); K.text((xb + xc) / 2, top - 42, '새로!', 'yellow', int(56 + 18 * pop(t, both)), 17); low('일은 달라도', '처음과 끝은 같다', 'mint', 54, 48)
        else: low('가운데 칸만', '새로 뽑기!', 'yellow')
    else:
        k1, land, hit, give = v('k1'), v('land'), v('hit'), v('give'); [K.text(*p(k), k[1], 'ink', 50, 0) for k in ('n2', 'n3') if abs(p(k)[0] - p('da')[0]) > 72 or t < hit - 0.1]
        if 0.06 < t < land - 0.12: K.text(492, 610, '둘은 한 세트!', 'yellow', int(62 + 22 * pop(t, 0.06)), 18)
        if k1 <= t < hit - 0.05: K.text(p('bow')[0], p('bow')[1] + 74, '꽁꽁!', 'yellow', int(66 + 30 * pop(t, k1)), 19)
        if hit <= t < hit + 0.45: K.text(196, 250, '쾅!', 'yellow', int(100 + 60 * pop(t, hit)), 25)
        if t >= give: K.text(clamp(p('cat')[0], 170), p('cat')[1] - 20, '고마워!', 'yellow', int(66 + 30 * pop(t, give)), 19)
        if t < give: low('구하는 게', '무조건 먼저!', 'yellow')
        else: low('감사 인사는', '그다음!', 'mint', 70)
