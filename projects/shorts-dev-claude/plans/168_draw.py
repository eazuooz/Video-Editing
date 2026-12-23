"""Labels for 168: a magnifier that shows the real colours of 7 x 4 screen points, where the wire runs through them and which places each point checks."""
P = 16; CELL = 72; X0, Y0 = 34, 566; N, R = 7, 4
def magnifier(K, vals, thin):
    d = K.d; c0, r0, yl, yr, th = int(vals['c0']), int(vals['r0']), vals['yl'], vals['yr'], vals['th']; cells = vals['cells']; pts = [tuple(float(v) for v in p.split(',')) for p in vals['pts'].split(';')]
    bx0, by1 = c0 * P, 908 - r0 * P; by0 = by1 - R * P; bx1 = bx0 + N * P; w, h = N * CELL, R * CELL
    for a, b in (((bx0, by1), (X0, Y0)), ((bx1, by1), (X0 + w, Y0))): d.line((*a, *b), fill='#ffd84a', width=4)
    d.rectangle((bx0 - 3, by0 - 3, bx1 + 3, by1 + 3), outline='#ffd84a', width=5); d.rounded_rectangle((X0 - 12, Y0 - 12, X0 + w + 12, Y0 + h + 12), 14, fill='#0b1a2b', outline='#ffd84a', width=6)
    for r in range(R):
        for c in range(N):
            k = (r * N + c) * 6; x, y = X0 + c * CELL, Y0 + r * CELL; d.rectangle((x, y, x + CELL - 2, y + CELL - 2), fill='#' + cells[k:k + 6])
    Y = lambda v: Y0 + h - v * CELL
    for o in (th / 2, -th / 2): d.line((X0, Y(yl + o), X0 + w, Y(yr + o)), fill='#ff4f5e', width=4)
    few = pts if len(pts) <= 4 else pts[-1:]; rad = 9 if len(few) == 1 else 7
    for r in range(R):
        for c in range(N):
            for (ox, oy) in few:
                u, v = c + .5 + ox, r + .5 + oy; hit = abs(v - (yl + (yr - yl) * u / N)) <= th / 2; x, y = X0 + u * CELL, Y(v); q = rad + (4 if hit else 0); d.ellipse((x - q, y - q, x + q, y + q), fill='#ff4f5e' if hit else '#ffffff', outline='#10202e', width=3)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0; d = K.d
    if shot == 'D1':
        w = vals['wipe'] * 992
        if 4 < w < 984: d.line((w, 0, w, 908), fill='#ffd84a', width=6)
        if say == 3: magnifier(K, vals, False); K.tag(492, 62, '점마다 가운데 한 곳', 'yellow', 46)
        elif vals['wipe'] > .5: K.tag(492, 62, '가로 62개, 세로 57개의 점', 'cyan', 44)
    elif shot == 'D2': magnifier(K, vals, False); K.tag(492, 62, '빈자리가 옮겨 다녀요', 'red', 46)
    elif shot == 'D3':
        w = vals['mix'] * 992
        if 4 < w < 984: d.line((w, 0, w, 908), fill='#79e3ce', width=6)
        magnifier(K, vals, False); K.tag(492, 62, '점마다 네 곳', 'mint', 46)
    elif shot == 'D4':
        magnifier(K, vals, True); n = int(vals['n']); K.tag(760, 610, '네 곳으로도 끊김' if n == 0 else f'{n}장 섞음', 'red' if n == 0 else 'mint', 44)
    elif shot == 'D5':
        d.rectangle((492, 0, 499, 908), fill='#0b1a2b'); K.tag(246, 62, '그냥 섞기', 'red', 46); K.tag(742, 62, '자리 맞춰 섞기', 'mint', 46)
def along(t, keys):
    for (a, xa, ya), (b, xb, yb) in zip(keys, keys[1:]):
        if a <= t <= b: u = (t - a) / (b - a); return xa + (xb - xa) * u, ya + (yb - ya) * u
def game(K, shot, t):
    for keys in {'G1': [((.15, 192, 232), (.75, 162, 232), (1.25, 211, 225), (1.65, 252, 214))], 'G2': [((.8, 80, 232), (1.56, 176, 218), (2.19, 232, 211), (2.81, 250, 190), (3.4, 372, 183)), ((4.4, 560, 150), (4.7, 640, 140), (5.3, 830, 126), (5.9, 990, 118))]}.get(shot, []):
        p = along(t, keys)
        if p: K.ring(p[0], p[1], 92, 'mint', 7); K.tag(min(860, max(120, p[0] + 10)), p[1] + 132, '가는 전선', 'mint', 40)
