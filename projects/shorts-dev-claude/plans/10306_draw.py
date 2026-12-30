"""Labels for 10306. In G1 the trailer itself wipes from the old game to the new one; the times are source seconds read off the footage."""
def game(K, shot, t):
    if shot == 'G1':
        a = 9.30 + t
        if a < 9.75 or 11.11 <= a < 11.55: K.tag(492, 846, '원작', 'white', 56)
        elif 10.2 < a < 11.11 or a > 11.92: K.tag(492, 846, '리메이크', 'yellow', 56)
    if shot == 'G2':
        a = 60.93 + t
        if a < 66.4: K.tag(492, 846, '1편은 버튼을 떼면 더 빨리 떨어진다', 'cyan', 44)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0))
    if shot == 'D1': K.tag(492, 44, '종이 지도', 'yellow', 52)
    if shot in ('D2', 'D3'):
        q = 1.0
        if shot == 'D3': q = 1 - min(1, max(0, (u - 0.181) / 0.083)); q = q * q * (3 - 2 * q)
        x0, x1, y = 390, 720, 112; K.tag(492, 44, '발판도 뛰는 높이도 그대로', 'yellow', 46)
        K.box(100, y - 34, 884, y + 34, 'white', 3, 'ink'); K.text(228, y, '떨어지는 속도', 'white', 38, 0); K.text(x0 - 42, y, '', 'white', 30, 0)
        K.line((x0, y), (x1, y), 'grey', 10, None); x = x0 + (x1 - x0) * q; K.line((x0, y), (x, y), 'red' if q > 0.5 else 'mint', 10, None); K.ring(x, y, 17, 'red' if q > 0.5 else 'mint', 14); K.text(804, y, '빠름' if q > 0.5 else '느림', 'red' if q > 0.5 else 'mint', 40, 0)
    if shot == 'D2':
        if v('splash'): K.tag(492, 864, '같은 틈인데 못 닿았다', 'red', 50)
    if shot == 'D3':
        if v('landed'):
            K.tag(492, 864, '프로토타입 Prototype: 뛰어 보는 시험판', 'cyan', 44)
            if v('air') > 2.2: a, b = marks['pl'], marks['pr']; K.line((a[0], a[1]), (b[0], b[1]), 'yellow', 6, (18, 12)); K.tag((a[0] + b[0]) / 2 - 24, a[1] + 60, '같은 높이', 'yellow', 42)
        else: K.tag(marks['redEnd'][0] - 10, marks['redEnd'][1] - 20, '아까', 'red', 38)
