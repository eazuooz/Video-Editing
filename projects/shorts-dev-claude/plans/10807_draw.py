"""Labels for 10807. The panel says what the neighbours have been told so far; the arrow on the footage points to the ball that stays where it is."""
IN = {'G1': 0.03, 'G2': 3.56}
BALL = [(0.85, 510, 640), (0.95, 513, 645), (1.13, 541, 672), (1.31, 574, 752), (1.40, 596, 800)]
def at(keys, q):
    for (a, x, y), (b, z, w) in zip(keys, keys[1:]):
        if q <= b: k = max(0, (q - a) / (b - a)); return x + (z - x) * k, y + (w - y) * k
    return keys[-1][1:]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        s, c = ('공을 딱!', 'white') if q < 0.98 else ('사람이 날아간다?!', 'yellow') if q < 2.86 else ('이번엔… 집을?!', 'yellow'); K.tag(492, 60, s, c, 56)
        if 0.98 <= q < 1.38: x, y = at(BALL, q); K.arrow((x + 150, y - 60), (x + 26, y - 8), 'ink', 20, 46); K.arrow((x + 150, y - 60), (x + 26, y - 8), 'yellow', 10, 36); K.text(min(x + 225, 800), y - 100, '공은 여기!', 'yellow', 56, 10)
        if 2.22 <= q < 2.86: K.text(492, 760, '나이스 샷!', 'yellow', 84 if q < 2.32 else 74, 12)
    if shot == 'G2':
        K.tag(492, 60, '다들 아는 골프라서 바로 통한다', 'white', 50)
        if 3.68 <= q < 4.93: K.text(250, 330, '집이 슝~?!', 'yellow', 74, 12)
        if 5.42 <= q < 6.04: K.text(250, 330, '의자도 슝~!', 'yellow', 74, 12)
        if 6.46 <= q < 7.24: K.text(492, 650, '달걀도 슝~!', 'yellow', 74, 12)
        if q >= 7.24: K.text(492, 166, '달걀프라이 완성!', 'yellow', 86 if q < 7.34 else 76, 12)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; tc, tg, go, rel, land = (v(k) for k in ('tc', 'tg', 'go', 'rel', 'land')); cx, cy = p('cat'); hx, hy = p('hay')
    K.tag(492, 46, '돈키호테를 아는 사람만 웃는 장면' if one else '모르는 사람에게도 먼저 보여 주면?', 'white', 46)
    if go - 0.3 < t < go + 0.42: K.text(clamp(cx + 60, 150), cy - 20, '이얍~!' if one else '덤벼라!', 'white', 70, 12)
    if tc <= t < tc + 0.5: K.text(clamp(p('mill')[0] - 260, 120), 640, '턱!', 'yellow', 92, 13)
    if rel <= t < rel + 0.5: K.text(clamp(cx - 250, 130), max(170, cy + 40), '으아아~', 'white', 66, 11)
    if one:
        for i, s in enumerate(('?', '왜 저래?', '?')):
            a, b = p('a%d' % i)
            if t > tc + 0.1 + 0.1 * i: K.text(clamp(a + (i - 1) * 14, 40), b - 26 - (92 if i == 1 else 0), s, 'white', 62 if i == 1 else 78, 11)
    else:
        if 0.12 < t < tg:
            a, b = p('eye'); x, y = p('hub'); k = min(1, max(0, (t - 0.45) / (tg - 0.6))); K.tag(430, 150, '이 고양이 눈에는…?', 'white', 50); K.ring(a, b, 66, 'yellow', 8)
            if k > 0.05: K.line((a + 62, b - 24), (a + 62 + (x - a - 62) * k, b - 24 + (y - b + 24) * k), 'ink', 16, (26, 18)); K.line((a + 62, b - 24), (a + 62 + (x - a - 62) * k, b - 24 + (y - b + 24) * k), 'yellow', 8, (26, 18))
        if tg + 0.04 < t < tc:
            a, b = p('face'); K.tag(430, 150, '고양이 눈에 보이는 것', '#d9b3ff', 50)
            if tg + 0.36 < t < tg + 0.95: K.text(a - 270, b + 40, '크아아~!', 'red', 92, 13)
        if t > tc + 0.12:
            for i, (s, c) in enumerate((('하하!', 'green'), ('푸하하하!', 'yellow'), ('깔깔!', 'green'))):
                a, b = p('a%d' % i); j = 6 * abs((t * 6 + i * 0.4) % 2 - 1)
                if t > tc + 0.14 + 0.12 * i: K.text(clamp(a + (i - 1) * 30, 85 if i != 1 else 170), b - 16 - (100 if i == 1 else 0) - j, s, c, 62 if i != 1 else 74, 11)
        if t > land + 0.42: K.text(clamp(hx + 230, 220), hy - 96, '…풍차였어?!', 'white', 62, 11)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(250, 848, '구경꾼이 아는 것', 'white', 48, 3); know = not one and t > tg + 0.04; K.text(712, 847, '거인으로 착각 중!' if know else '그냥 풍차…', 'green' if know else 'red' if one else 'grey', 53, 4)
