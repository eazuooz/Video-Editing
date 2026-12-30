"""Labels for 11107. G1 and G2 follow the golden knight, D1 an empty shortcut, D2 one enemy and the long way round, D3 an open way nobody wants to take, D4 the same map with the enemy in three places.
KNIGHT1 and KNIGHT2 hold measured positions of the knight in stage pixels (source second first)."""
IN = {'G1': 7.92, 'G2': 22.72}
KNIGHT1 = [(7.92, 561, 369, 74), (8.42, 566, 369, 78), (8.67, 578, 374, 82), (8.92, 598, 381, 86), (9.17, 610, 381, 90), (9.42, 556, 384, 94), (9.67, 554, 376, 100), (9.92, 573, 371, 106), (10.17, 590, 364, 114), (10.42, 615, 347, 128), (10.67, 590, 335, 146), (10.92, 578, 316, 168)]
KNIGHT2 = [(22.62, 460, 372, 74), (22.82, 443, 369, 76), (23.02, 455, 381, 80), (23.22, 485, 369, 84), (23.42, 475, 376, 88), (23.62, 475, 367, 92), (23.82, 485, 359, 98), (24.02, 492, 335, 108), (24.22, 517, 310, 124)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(x, y, int(r), 'ink', 19); K.ring(x, y, int(r), c, 10)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        x, y, r = track(KNIGHT1, q)
        if t < 1.0: K.text(492, 640, '문도 벽도 없음!', 'white', int(60 + 16 * pop(t, 0.05)), 18)
        if t > 0.95: ring(K, x, y, r + 34 * (1 - pop(t, 0.95)), 'red')
        if t > 1.1: K.text(492, 640, '근데 쟤가 있음…', 'yellow', int(66 + 18 * pop(t, 1.1)), 18)
    else:
        if t < 1.5: x, y, r = track(KNIGHT2, q); ring(K, x, y, r, 'red'); K.text(492, 150, '온다…', 'white', int(66 + 20 * pop(t, 0.05)), 18)
        elif t > 1.68: K.text(286, 210, '쾅!', 'yellow', int(120 + 60 * pop(t, 1.68)), 26)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    if shot == 'D1':
        b = v('arrive')
        low('아무도 없으면', '지름길!', 'mint', 70)
        if 0.1 < t < b - 0.1: K.text(492, 640, '텅 비었네?', 'white', int(60 + 16 * pop(t, 0.1)), 17)
        if t > b: K.text(700, 640, '벌써 도착!', 'mint', int(74 + 30 * pop(t, b)), 20)
    elif shot == 'D2':
        land, stop, go, end = v('land'), v('stop'), v('go'), v('end')
        if t < stop: low('바뀐 건', '적 하나!', 'red', 70)
        elif t < go: low('지도는', '그대로', 'yellow', 70)
        else: low('적 하나로', '먼 길!', 'red', 74)
        if land < t < stop + 0.1: K.text(p('boss')[0] + 214, 124, '쿵!', 'yellow', int(100 + 60 * pop(t, land)), 24)
        elif stop + 0.1 <= t < go: K.text(clamp(p('dog')[0], 130), p('dog')[1] - 60, '헉!', 'white', int(80 + 40 * pop(t, stop + 0.1)), 20)
        elif go + 0.2 < t < end: K.text(492, 470, '빙~ 돌아가자…', 'white', int(58 + 16 * pop(t, go + 0.2)), 17)
        elif t >= end: K.text(660, 640, '휴, 살았다!', 'mint', int(70 + 26 * pop(t, end)), 19)
    elif shot == 'D3':
        c2, fl = v('c2'), v('flee')
        if t < c2: low('막은 사람', '아무도 없음', 'mint', 62)
        else: low('거리는 짧은데', '너무 무섭다!', 'red', 62, 48)
        if 0.1 < t < c2 - 0.05: K.text(clamp(p('boss')[0] - 30, 230), p('boss')[1] - 34, '그냥 지나가~', 'white', int(56 + 18 * pop(t, 0.1)), 17)
        if 0.45 < t < c2: K.text(p('tip')[0], p('tip')[1] + 66, '뚫려 있음!', 'mint', 54, 16)
        if c2 + 0.05 < t < fl: K.text(clamp(p('boss')[0] - 30, 230), p('boss')[1] - 34, '씨익', 'red', int(80 + 40 * pop(t, c2 + 0.05)), 20)
        if t > fl: K.text(250, 420, '안 가!!', 'yellow', int(90 + 40 * pop(t, fl)), 22)
    elif shot == 'D4':
        T, k, q, best = v('T'), round(v('k')), v('q'), round(v('best'))
        low('적이 ' + ('가운데면', '위쪽이면', '아래면')[k], ('위로!', '가운데로!', '아래로!')[best], 'mint', 72, 52) if q > 0.3 else low('적만', '옮기면?', 'yellow', 70)
