"""Drawings for 120: small block icons, the refill switch, the wait counters and the piece list read from the real footage."""
SHAPE = {0: [(-1.5, 0), (-.5, 0), (.5, 0), (1.5, 0)], 1: [(-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)], 2: [(-1, .5), (0, .5), (1, .5), (0, -.5)], 3: [(-1, .5), (0, .5), (0, -.5), (1, -.5)], 4: [(-1, -.5), (0, -.5), (0, .5), (1, .5)], 5: [(-1, -.5), (-1, .5), (0, .5), (1, .5)], 6: [(1, -.5), (-1, .5), (0, .5), (1, .5)]}
TINT = ['#ffc93d', '#ff7a6b', '#b08cff', '#62d98b', '#ff8fc8', '#5aa2ff', '#5fe0ea']
I, O, T, S, Z, J, L = 0, 1, 2, 3, 4, 5, 6
# Order read from the footage (source seconds when each block became the falling one). The hold key does not change this order.
BAG1 = [(T, 15.27), (Z, 16.55), (O, 17.23), (L, 18.40), (S, 19.33), (J, 20.38), (I, 22.42)]
BAG2 = [O, T, I, L, J, Z, S]; SRC = {'G2': 17.1, 'G3': 32.2}; AGAIN = 33.6
def icon(K, k, x, y, s=20, dim=False):
    for cx, cy in SHAPE[k]: K.d.rounded_rectangle((x + (cx - .5) * s + 1, y + (cy - .5) * s + 1, x + (cx + .5) * s - 1, y + (cy + .5) * s - 1), 4, fill='#2b3c5c' if dim else TINT[k], outline='#0b2033', width=1)
def switch(K, on, hot):
    x, y = 492, 62; K.d.rounded_rectangle((x - 232, y - 34, x + 232, y + 34), 16, fill='#0b2033', outline='#ffdf59' if hot else '#5b6b85', width=5 if hot else 2)
    K.text(x - 62, y, '뽑은 자리 바로 채우기', 'white', 32, 0); a = x + 128; K.d.rounded_rectangle((a, y - 19, a + 82, y + 19), 19, fill='#2ea36b' if on else '#8b3a3a'); c = a + (62 if on else 20); K.d.ellipse((c - 15, y - 15, c + 15, y + 15), fill='#ffffff')
def draw(K, shot, u, t, marks, vals, cue):
    if shot in ('D2', 'D5'):
        n = vals['shown']; K.tag(200, 52, f'{n:.0f}번 뽑음', 'white', 36); icon(K, I, 706, 52, 24); K.text(858, 52, '= 긴 막대', 'yellow', 32)
        h = vals['lit']; m = marks['run']
        if h: K.tag(m[0], m[1] - 40, f'{h:.0f}번째', 'red' if shot == 'D2' else 'mint', 40)
        if shot == 'D2' and h >= vals['len']: K.tag(492, 846, f"긴 막대 없이 {vals['len']:.0f}번", 'red', 52)
        if shot == 'D5' and vals.get('compare'):
            for i, (name, v, c) in enumerate((('바로 채우기', vals['before'], '#ff6b5a'), ('안 채우기', vals['len'], '#79e3ce'))):
                y = 812 + i * 56; K.text(128, y, name, 'white', 32); K.d.rounded_rectangle((236, y - 18, 236 + v * 17, y + 18), 8, fill=c); K.text(236 + v * 17 + 58, y, f'{v:.0f}번', 'white', 36)
        return
    switch(K, vals.get('sw', 1) > 0.5, vals.get('flip', 0) > 0.5); s0 = marks['s0']
    if vals.get('pair'): p = marks['pair']; K.tag(p[0], p[1], '같은 블록이 또!', 'white', 36)
    if vals.get('wait', -1) >= 2: K.tag(s0[0], s0[1] - 6, f"{vals['wait']:.0f}번째, 아직 안 나옴", 'red', 36)
    if vals.get('last'): K.tag(s0[0], s0[1] - 6, '남은 하나', 'yellow', 40); K.arrow((s0[0], s0[1] + 20), (s0[0], s0[1] + 62), 'yellow', 8, 20)
    if vals.get('rows'):
        for k, name in (('rowA', '첫 번째 통'), ('rowB', '다음 통')): K.tag(marks[k][0] + 26, marks[k][1] - 34, name, 'cyan', 32)
        c = int(vals.get('count', 0))
        for i in range(1, min(c, 13) + 1):
            m = (marks[f'm{i}'][0], marks[f'm{i}'][1] + 16); last = i == 13
            if last: K.tag(m[0] - 20, m[1] - 26, '13번째', 'yellow', 44)
            else: K.d.ellipse((m[0] - 23, m[1] - 23, m[0] + 23, m[1] + 23), fill='#0b2033', outline='#ffffff', width=3); K.text(m[0], m[1], str(i), 'white', 30, 0)
def column(K, x, title, items, y=196, step=66):
    K.text(x, y - 56, title, 'cyan', 30)
    for i, (k, state) in enumerate(items):
        cy = y + i * step; icon(K, k, x, cy, 21, state == 0)
        if state == 2: K.d.rounded_rectangle((x - 54, cy - 30, x + 54, cy + 30), 10, outline='#ffdf59', width=5)
def game(K, shot, t):
    if shot == 'G2':
        now = SRC['G2'] + t; seen = [b <= now for _, b in BAG1]; last = sum(seen) - 1
        column(K, 72, '나온 순서', [(k, 2 if i == last else 1) for i, (k, b) in enumerate(BAG1) if b <= now])
    if shot == 'G3':
        now = SRC['G3'] + t; column(K, 72, '앞 통', [(k, 2 if i == 6 else 1) for i, k in enumerate(BAG2)])
        if now >= AGAIN: column(K, 906, '다음 통', [(S, 2)])
