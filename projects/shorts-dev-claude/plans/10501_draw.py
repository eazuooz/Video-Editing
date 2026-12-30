"""Labels and the sound bars for 10501. Red bars = dings, gold bar = the action, green line = quiet."""
SEEK = [(0, 894, 135), (0.25, 930, 135), (0.5, 1065, 105), (0.75, 1140, 126), (1.0, 1194, 180), (1.25, 1335, 306), (1.5, 1359, 360), (1.75, 1335, 375), (2.0, 1389, 465), (2.25, 1401, 510), (2.5, 1389, 525), (3, 1365, 519)]
def game(K, shot, t):
    if shot == 'G1':
        for (a, xa, ya), (b, xb, yb) in zip(SEEK, SEEK[1:]):
            if a <= t < b: q = (t - a) / (b - a); x = 0.984 * (xa + (xb - xa) * q - 470); y = 6 + 0.984 * (ya + (yb - ya) * q - 60); K.tag(x - 110 if x > 500 else x + 112, max(y, 40), '술래', 'red', 40)
        K.tag(250, 619, '가까우면 빨강', 'red', 44); K.tag(734, 619, '멀어지면 노랑', 'yellow', 44)
    if shot == 'G2':
        if t < 1.3: K.tag(492, 846, '정전! 앞이 안 보인다', 'red', 48)
        elif t < 2.8: K.tag(492, 60, '스위치 올리기', 'gold', 48)
        else: K.tag(560, 846, '다시 환해졌다!', 'green', 52)
def row(K, y, label, t0, first, per, n, act, name, t, after=True, names=False):
    x = lambda s: 262 + 690 * min(max((s - t0) / 3.4, 0), 1)
    K.text(134, y, label, 'white', 40, 6); K.line((262, y), (952, y), 'grey', 6)
    if after and t > act: K.line((x(act), y), (x(t), y), 'green', 16)
    if not after: K.line((262, y), (x(min(t, act)), y), 'green', 16)
    for i in range(int(n)):
        s = first + i * per
        if s <= t: K.box(x(s) - 9, y - 30, x(s) + 9, y + 30, 'red', 2, 'red')
    if act <= t: K.box(x(act) - 10, y - 38, x(act) + 10, y + 38, 'gold', 2, 'gold')
    if names:
        if first <= t: K.text(x(first + 1), y - 64, '띵 띵 띵 띵', 'red', 40, 6)
        if act <= t: K.text(x(act), y + 64, name, 'gold', 40, 6)
        if t > act + 0.7: K.text(x(act + 0.52), y - 50, '조용', 'green', 40, 6)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; act, first, per, n = v('act'), v('first'), v('per'), v('n')
    K.box(-4, 694, 988, 912, 'navy', 0, 'navy'); K.line((0, 694), (984, 694), 'white', 6)
    b = v('beep')
    if b < 0.22:
        x, y = p('lamp'); i = int(round((t - first - b) / per)); dx, dy = [(120, -70), (-30, -150), (150, 20)][i % 3]; K.text(x + dx, y + dy, '띵!', 'red', 66 if i % 2 else 78, 9)
    if shot == 'D1':
        row(K, 800, '첫 번째', first - 0.3, first, per, n, act, '철컥', t, names=True)
        if t < first: K.tag(492, 44, '벨트를 안 맸다', 'white', 46)
        elif t < act: K.tag(492, 44, '싫은 소리가 난다', 'red', 48)
        else: K.tag(492, 44, '매자마자 소리가 사라졌다', 'green', 48)
    first1, act1 = 0.3, 0.3 + 8 * per
    if shot == 'D2':
        row(K, 748, '첫 번째', 0, first1, per, 8, act1, '', 99); row(K, 846, '다음', act - 0.75, -9, per, 0, act, '', t)
        K.tag(492, 44, '소리가 나기도 전에 맨다' if t > act else '다음에 탈 때 (예시)', 'green' if t > act else 'white', 48)
    if shot == 'D3':
        row(K, 748, '벨트', 0, first1, per, 8, act1, '', 99); row(K, 846, '버튼', act - 0.9, first, per, n, act, '', t, after=False)
        if t < act: K.tag(492, 44, '이번엔 빨간 버튼', 'white', 48)
        elif t < v('no'): K.tag(492, 44, '벌: 누르면 싫은 소리가 생긴다', 'red', 48)
        else: K.tag(492, 44, '생기면 안 하고, 사라지면 또 한다', 'yellow', 46)
        if t < act - 0.2: x, y = p('btn'); K.ring(x, y + 12, 66 + 6 * (int(t * 6) % 2), 'gold', 8)
    if act <= t < act + 0.6 and shot != 'D3': x, y = p('clip'); K.ring(x, y, 26 + 90 * (t - act), 'gold', 8); K.text(x - 150, y - 60, '철컥!', 'gold', 76, 10)
