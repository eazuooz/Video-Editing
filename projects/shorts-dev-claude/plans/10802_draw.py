"""Labels for 10802. The frame on the footage follows the one pad that stands out; the demo names what is visible from the doorway."""
IN = {'G1': 7.3, 'G2': 10.5}
PAD = [(7.3, 535, 703, 210, 44), (7.8, 532, 498, 200, 46), (8.3, 544, 431, 212, 42), (8.8, 443, 382, 222, 38), (9.3, 455, 373, 236, 40), (9.8, 449, 400, 296, 54), (10.3, 443, 437, 372, 72), (10.8, 431, 465, 490, 104)]
def pad(q):
    if q <= PAD[0][0]: return PAD[0][1:]
    for a, b in zip(PAD, PAD[1:]):
        if q <= b[0]:
            k = (q - a[0]) / (b[0] - a[0]); return tuple(m + (n - m) * k for m, n in zip(a[1:], b[1:]))
    return PAD[-1][1:]
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 60, '벽도 바닥도 밋밋한데…' if t < 1.1 else '눈에 띄는 건 이것 하나!', 'white' if t < 1.1 else 'yellow', 52)
        if t > 1.1:
            x, y, w, h = pad(IN[shot] + t); K.box(x - w / 2 - 18, y - h / 2 - 18, x + w / 2 + 18, y + h / 2 + 18, 'yellow', 8, None)
    if shot == 'G2': K.tag(492, 60, '파랗게 바꾸고' if t < 1.2 else '밟자마자 점프!', 'white' if t < 1.2 else 'yellow', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); one = shot == 'D1'
    K.tag(492, 46, '전부 보이는 방' if one else '가림벽을 세운 방', 'white', 50)
    if one:
        for at, k, dx, dy, s in ((0.42, 'btn', -150, 12, '버튼?'), (0.62, 'gate', -212, -30, '문?'), (0.82, 'waf', 172, 0, '발판?'), (1.02, 'cake', 196, 0, '케이크!')):
            if at < t < 2.05: a, b = p(k); K.text(clamp(a + dx, 100), b + dy, s, 'yellow' if s == '케이크!' else 'white', 66 if t < at + 0.1 else 58, 10)
        if 1.36 < t < 2.02: K.text(x, y - 40, '뭐부터 해?!', 'white', 76, 12)
        if 2.05 < t < 2.6: K.text(clamp(x + 230, 200), y - 10, '케이크부터!', 'yellow', 66, 11)
        if v('bump') <= t < v('bump') + 0.46: K.text(492, 330, '쿵!', 'red', 130 if t < v('bump') + 0.1 else 112, 15)
        if t > v('bump') + 0.48: K.text(clamp(x, 200), y + 268, '문이 안 열려…', 'white', 64, 11)
        K.tag(492, 862, '첫눈에 보이는 것: 전부', 'red', 52)
    else:
        tb, k2, fin, bank = v('tb'), v('tk2'), v('fin'), v('bank'); a, b = p('btn')
        if 1.28 < t < tb - 0.4: c, d = p('scr'); K.text(c, d, '가림벽 쿵!', 'yellow', 92 if t < 1.4 else 80, 13)
        if 1.78 < t < tb: K.text(clamp(a, 120), b - 92, '버튼이다!', 'white', 62, 10)
        if tb <= t < tb + 0.5: K.text(clamp(a, 120), b - 150, '딸깍!', 'yellow', 84 if t < tb + 0.1 else 74, 12)
        if bank - 0.2 < t < fin - 0.45: c, d = p('waf'); K.text(clamp(c + 316, 210), d - 24, '이번엔 발판!', 'white', 68, 12)
        if t >= fin: K.text(clamp(x + 214, 160), y + 60, '도착!', 'yellow', 100 if t < fin + 0.1 else 88, 13)
        K.tag(492, 862, '첫눈에 보이는 것: 전부' if t < 1.28 else '첫눈에 보이는 것: 버튼과 문' if t < k2 + 1.05 else '모퉁이를 돌면: 발판', 'red' if t < 1.28 else 'cyan', 52)
