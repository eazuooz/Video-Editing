"""Labels for 10806. The coloured lines in D1 are editorial guides (what the cat looks at, where the barrel points); the ring in D2 belongs to the aim marker inside the scene."""
IN = {'G1': 359.0, 'G2': 363.74}
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        on = q >= 359.47
        K.tag(492, 60, '잡을 수 있는 것만 번쩍!', 'yellow' if on else 'white', 56)
        if on and q < 360.3: K.text(800, 330, '번쩍!', 'yellow', 118 if q < 359.57 else 100, 14)
    if shot == 'G2':
        K.tag(492, 60, '글자 없이 빛으로 알려 준다', 'white', 52)
        if q < 364.98: K.tag(222, 214, '잡을 수 있는 것', '#ff7fd0', 48); K.arrow((205, 250), (180, 410), 'ink', 18, 44); K.arrow((205, 250), (180, 410), 'white', 9, 34)
        if 363.95 <= q < 364.98: K.tag(790, 640, '지금 겨눈 것', 'yellow', 50); K.arrow((700, 604), (600, 500), 'ink', 18, 44); K.arrow((700, 604), (600, 500), 'white', 9, 34)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; n = int(v('n') + 0.5); cx, cy = p('cat'); hx, hy = p('hat')
    if one:
        k = v('tk2'); late = t >= k
        K.tag(492, 46, '알 거라 믿은 것 = 선행지식(Prior Knowledge)' if late else '버튼을 누르면 공이 나가는 대포', 'yellow' if late else 'white', 40 if late else 46)
        for i, s in enumerate(('어이쿠!', '또?!', '야아~!')):
            a = v('h%d' % i)
            if a <= t < a + 0.55 and not late: K.text(clamp(hx - 10, 160), hy - 175, s, 'red' if i == 2 else 'yellow', (84, 88, 100)[i], 13)
        if v('h0') + 0.2 <= t < v('h1'): K.text(clamp(cx, 110), cy - 8, '어라?', 'white', 68, 11)
        if v('h1') + 0.1 <= t < k: K.text(clamp(cx + 40, 235), cy - 8, '오리 쏜 건데…?', 'white', 62, 11)
        if t >= k + 0.12:
            e, d = p('eye'), p('d1'); f = min(1, (t - k - 0.12) / 0.3); b = (e[0] + (d[0] - 46 - e[0]) * f, e[1] + (d[1] + 6 - e[1]) * f)
            K.line(e, b, 'ink', 14, None); K.line(e, b, 'cyan', 8, (22, 14))
            if f >= 1: K.ring(d[0], d[1] - 14, 58, 'ink', 14); K.ring(d[0], d[1] - 14, 58, 'cyan', 8); K.tag(430, 330, '고양이가 본 곳', 'cyan', 50)
        if t >= k + 0.95:
            m = p('muz'); K.arrow(m, (hx - 52, hy + 4), 'ink', 22, 50); K.arrow(m, (hx - 52, hy + 4), 'red', 12, 40); K.ring(hx, hy, 58, 'ink', 14); K.ring(hx, hy, 58, 'red', 8); K.tag(500, 752, '대포가 겨눈 곳', 'red', 50)
    else:
        K.tag(492, 46, '조준 표시만 켰다! 나머지는 그대로', 'white', 46); ax, ay = p('aim'); done = t >= v('h2')
        if t > 0.08 and not done: r = 46 + 5 * abs((t * 3) % 2 - 1); K.ring(ax, ay, r, 'ink', 16); K.ring(ax, ay, r, 'yellow', 9)
        if 0.14 < t < 0.62: K.text(clamp(cx + 20, 210), cy - 8, '아, 저기였어?!', 'white', 60, 11); K.text(hx, hy + 150, '히익!', 'yellow', 58, 10)
        for i, s in enumerate(('꽥!', '꽥!', '꽥!')):
            a = v('h%d' % i); dx, dy = p('d%d' % i)
            if a <= t < a + 0.42: K.text(clamp(dx - 60, 90), dy - 92, s, 'yellow', 84, 13)
        if t > v('h2') + 0.3: K.text(400, 400, '세 발 다 명중!', 'green', 92 if t < v('h2') + 0.42 else 82, 13)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(350, 848, '공 세 개로 맞힌 오리', 'white', 50, 3); K.text(790, 846, '%d마리' % n, 'red' if one else 'green' if n else 'grey', 78 if n and not one else 72, 4)
