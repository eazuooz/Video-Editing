"""Labels for 11008. G1 a ceiling that always stops is broken, D1 three walls stop everybody, D2 only one wall gets a hole, D3 the hidden room, D4 every wall breaks, D5 no clue at all, G2 running along the top of the ceiling.
MA and MB hold the measured position of the player's figure in stage pixels, TOP and LOW the measured band of the ceiling."""
import math
IN = {'G1': 95.9, 'G2': 102.45}
MA = [(95.8, 410, 481), (96.2, 406, 474), (96.6, 402, 341), (97.0, 402, 477), (97.4, 405, 295), (97.8, 392, 477), (98.2, 384, 242), (98.6, 377, 196), (99.0, 357, 636)]
MB = [(102.2, 154, 324), (102.6, 227, 362), (103.0, 370, 189), (103.2, 381, 78), (103.4, 403, 59), (103.8, 460, 70), (107.0, 460, 70)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 12: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def frame(K, a, b, c, d, col, w=9): K.box(a, b, c, d, 'ink', w + 8); K.box(a, b, c, d, col, w)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        # crop 560,0,900,830 fills the stage
        K.tag(492, 40, '늘 막아 서던 천장', 'white', 48)
        if q < 96.58: frame(K, 8, 150, 976, 244, 'red'); K.text(700, 330, '못 지나간다!', 'red', int(52 + 26 * pop(t, 0.05)), 15)
        if 96.6 <= q < 97.3: K.text(560, 330, '퍽!', 'yellow', int(80 + 50 * pop(q, 96.6)), 19)
        if q >= 97.42: K.text(690, 330, '뚫렸다!', 'mint', int(66 + 40 * pop(q, 97.42)), 18)
    else:
        # crop 375,0,1170,1080 fills the stage
        if q < 103.35: K.tag(492, 250, '구멍으로 쏙!', 'white', 50)
        else:
            K.text(620, 262, '천장 위!', 'mint', int(62 + 36 * pop(q, 103.35)), 17); x, y = track(MB, q); e = min(1, (q - 103.45) / 0.5); (shaft(K, (x + 70, y + 4), (x + 70 + 330 * e, y + 4), 'mint') if e > 0.12 else None)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62): K.text(270, 848, l, 'white', 58, 5); K.text(680, 848, r, c, s, 6)
    if shot == 'D1':
        h = [v('h0'), v('h1'), v('h2')]; K.tag(492, 46, '똑같은 벽 세 개', 'white', 52)
        for k in range(3):
            if h[k] < t < h[k] + 1.0: x, y = p('w%d' % k); K.text(clamp(x, 110), y - 40, '쿵!', 'yellow', int(66 + 40 * pop(t, h[k])), 17)
        if t > h[2] + 0.95: K.text(492, 210, '셋 다 막혔다!', 'red', int(64 + 32 * pop(t, h[2] + 0.95)), 17)
        low('벽의 규칙', '못 지나가요' if t > h[2] else '?', 'red' if t > h[2] else 'yellow')
    elif shot == 'D2':
        b0, e0 = v('b0'), v('e0'); x, y = p('hole'); K.tag(492, 46, '가운데 벽만', 'white', 52)
        if b0 + 0.1 < t < e0: K.ring(x, y, 92, 'ink', 20); K.ring(x, y, 92, 'yellow', 10); K.text(clamp(x, 300), y - 170, '수상한 구멍!', 'yellow', int(58 + 26 * pop(t, b0 + 0.1)), 16)
        if t > e0 + 0.06: K.text(clamp(x - 40, 300), y - 210, '누가 있다!', 'mint', int(62 + 30 * pop(t, e0 + 0.06)), 17)
        low('실마리', '구멍과 불빛!' if t > b0 else '없어요', 'mint' if t > b0 else 'red', 60)
    elif shot == 'D3':
        b, f = v('b'), v('fnd'); K.tag(492, 46, '벽 뒤에 방이 있었다', 'white', 52)
        if b < t < f - 0.18: K.text(492, 210, '와장창!', 'yellow', int(74 + 44 * pop(t, b)), 18)
        if t > f + 0.06: x, y = p('cat'); K.text(clamp(x - 285, 190), max(172, y + 10), '들켰다!', 'yellow', int(60 + 36 * pop(t, f + 0.06)), 17)
        e = min(1, max(0, (t - b) / 0.5)); K.text(190, 848, '놀라움', 'white', 58, 5); K.bar(320, 822, 600, 50, e, 'mint', '')
    elif shot == 'D4':
        h = [v('h0'), v('h1'), v('h2')]; bo = v('bo'); K.tag(492, 46, '모든 벽이 뚫리는 성', 'white', 52)
        for k in range(3):
            if h[k] < t < h[k] + 0.6: x, y = p('w%d' % k); K.text(clamp(x, 110), y - 40, '와르르', 'white', 56, 13)
        if t > bo: K.text(492, 200, '또 뚫렸네…', 'red', int(60 + 26 * pop(t, bo)), 16)
        e = 1 - sum(min(1, max(0, (t - a) / 0.25)) for a in h) / 3; K.text(190, 848, '놀라움', 'white', 58, 5); K.bar(320, 822, 600, 50, e, 'mint' if e > 0.6 else 'yellow' if e > 0.3 else 'red', '')
    else:
        g0, g1 = v('g0'), v('g1'); K.tag(492, 46, '실마리가 없는 성', 'white', 52); w = min(1, max(0, (t - g0) / max(0.1, g1 - g0))); x, y = p('dog')
        if g0 < t < g1: n = int(w * 11); K.text(clamp(x + 120, 100), max(170, y - 30 - 26 * (n % 2)), '통!', 'yellow', 78, 15)
        if t > g1 + 0.35: K.text(clamp(x - 40, 250), max(160, y - 40), '어디야…', 'red', int(62 + 24 * pop(t, g1 + 0.35)), 16)
        low('벽 두드리기', ['하루째', '이틀째', '사흘째', '나흘째'][min(3, int(w * 4))], 'red' if w > 0.7 else 'yellow', 66)
