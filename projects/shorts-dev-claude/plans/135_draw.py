"""Labels for 135: the numbers in the cells, which neighbour a wall looks at, and the same choice in the real game."""
W, H = 11, 9
def at(marks):
    (x0, y0), (x1, y1) = marks['c00'][:2], marks['c11'][:2]; sx, sy = x1 - x0, y1 - y0
    return (lambda cx, cy: (x0 + cx * sx, y0 + cy * sy)), sx
def digits(K, marks, vals, n=99):
    P, s = at(marks); a = vals['digits']; g = vals['grid']
    for cy in range(H):
        for cx in range(W):
            if cy * W + cx >= n: continue
            v = g[cy * W + cx]; x, y = P(cx, cy)
            if a > .9: K.text(x, y, v, '#b4452f' if v == '1' else '#38628f', int(s * .56), 0)
            else: K.text(x, y, v, '#ffd9c8' if v == '1' else '#dce8ff', int(s * .34), 2)
def cell(K, P, s, cx, cy, c, w=7): x, y = P(cx, cy); K.box(x - s / 2, y - s / 2, x + s / 2, y + s / 2, c, w)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0; P, s = at(marks)
    if vals['digits'] > .02: digits(K, marks, vals, 22 + int(t * 55) if shot == 'D1' else 99)
    if shot == 'D1':
        if say == 2: K.tag(330, 48, '0 = 바닥', 'cyan', 42); K.tag(654, 48, '1 = 벽', 'red', 42)
        elif vals['head'] >= 1: K.tag(492, 48, '색만 칠한 지도', 'red', 42)
    if shot == 'D2' and vals['head'] > .75:
        cx, cy = (2, 1) if say == 4 else (0, 4); cell(K, P, s, cx, cy, 'yellow'); cell(K, P, s, cx, cy + 1, 'cyan' if say == 4 else 'yellow'); a, b = P(cx, cy), P(cx, cy + 1); K.arrow((a[0], a[1] + 6), (b[0], b[1] - 2), 'yellow', 9, 26)
        x = b[0] + s * (.7 if say == 4 else .7); K.tag(x + 150, b[1], '아래가 바닥 → 앞면' if say == 4 else '아래도 벽 → 윗면', 'mint', 40) if say == 4 else K.tag(x + 165, b[1], '아래도 벽 → 윗면', 'mint', 40)
    if shot == 'D3':
        if vals['tilt'] < .05 and say == 6: K.tag(492, 48, '벽이 솟아 보여요', 'mint', 42)
        if vals['tilt'] > .9: K.tag(492, 90, '두께가 없어요', 'red', 46)
    if shot == 'D4':
        x, y = marks['cell'][:2]; two = vals['which'] > 1.5; done = vals['since'] > .1
        K.box(x - s / 2, y - s / 2, x + s / 2, y + s / 2, 'yellow', 7)
        if done: K.tag(492, 48, '0 → 1  벽이 한 칸 늘었어요' if two else '1 → 0  벽에 길이 났어요', 'mint', 42)
        if done and not two: p = P(5, 2); K.box(p[0] - s / 2, p[1] - s / 2, p[0] + s / 2, p[1] + s / 2, 'mint', 7); K.tag(p[0] + 150, p[1] - 6, '앞면이 생김', 'mint', 38)
    if shot == 'D5':
        K.tag(492, 48, '빛도 벽에서 막혀요' if vals['bump'] < .5 else '벽이라 못 지나가요', 'yellow' if vals['bump'] < .5 else 'red', 42)
def along(t, keys):
    for (a, ya), (b, yb) in zip(keys, keys[1:]):
        if a <= t <= b: return ya + (yb - ya) * (t - a) / (b - a)
def game(K, shot, t):
    if shot == 'G2' and t > 1.5:
        K.box(486, 444, 786, 506, 'mint', 7); K.tag(636, 556, '아래쪽: 벽돌 앞면', 'mint', 40); K.box(486, 112, 786, 142, 'yellow', 7); K.tag(636, 66, '위쪽: 테두리만', 'yellow', 40)
