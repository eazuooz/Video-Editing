"""Labels for 10809. In the game shots a frame marks the small window with the hand; in D1 the long hint opens like a game message and an underline shows how far the cat has read."""
IN = {'G1': 32.55, 'G2': 37.15}
TEXT = ['날아오는 파이를 피하려면 아래 방향키를 누른 채', '몸을 최대한 낮추고, 파이가 머리 위로 완전히', '지나갈 때까지 기다렸다가 천천히 손을 떼세요.']
def frame(K, k=1.0):
    x0, y0, x1, y1 = 545, 538, 981, 866; K.box(x0, y0, x1, y1, 'ink', 18, None); K.box(x0, y0, x1, y1, 'yellow', 9, None)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        K.tag(492, 60, '글자가 하나도 없는 설명서?!', 'white', 54)
        if 32.8 <= q < 35.4: frame(K)
        if 33.0 <= q < 34.9: K.text(748, 478, '쓱 내렸다가 놓기!', 'yellow', 50, 9)
        if q >= 34.95: K.text(690, 420, '바로 따라 했다!', 'green', 72, 12)
    else:
        K.tag(492, 60, '날개를 펴자마자, 다음 손동작!', 'white', 56)
        if 37.6 <= q < 39.44: frame(K); K.text(756, 478, '기울이면 둥실!', 'yellow', 56, 10)
        if q >= 39.6: K.text(640, 700, '글 없이도 통했다!', 'green', 78, 12)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; l = [v('l0'), v('l1'), v('l2')]; hit, near = v('hitT'), v('nearT'); hx, hy = p('hero'); fx, fy = p('pal')
    if one:
        K.tag(492, 46, '파이가 날아오는데 긴 글이 뜨면?', 'white', 48); h = l[0] + hit; r = min(1.0, max(0, (t - 0.3) / 7.4)) if t < h else (h - 0.3) / 7.4
        if t > 0.12:
            K.box(44, 98, 940, 322, 'navy', 5, 'ink')
            for i, s in enumerate(TEXT):
                y = 142 + 68 * i; K.text(492, y, s, 'white', 38, 2); k = min(1, max(0, r * 3 - i))
                if k > 0.01: K.line((82, y + 29), (82 + 820 * k, y + 29), 'yellow', 7, None)
        if 0.35 < t < l[0] + 0.25: K.text(clamp(hx + 30, 150), hy - 10, '음… 그러니까…', 'white', 50, 9)
        if h <= t < h + 0.75: K.text(clamp(hx + 215, 190), hy + 14, '철퍽!', 'yellow', 104 if t < h + 0.1 else 94, 14)
        if t > h + 1.0: K.text(clamp(hx + 40, 160), hy - 20, '…맛있네?', 'white', 58, 10)
        K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(255, 848, '읽은 글  %d줄' % int(r * 3 + 0.001) if r * 3 >= 1 else '아직 첫 줄…', 'white', 52, 3); K.text(690, 847, '맞은 파이 %d개' % (t >= h), 'red' if t >= h else 'grey', 58, 4); return
    n = sum(t >= a + hit + 0.05 for a in l); K.tag(492, 46, '긴 글 대신 친구가 먼저 해 보이면?', 'white', 48)
    for i, a in enumerate(l):
        if a + 0.1 <= t < a + near + 0.42: K.text(clamp(fx + 10, 90), fy - 14, '쏙!', 'yellow', 78, 12)
        s = a + (0.44, 0.28, 0.1)[i]
        if s <= t < a + hit + 0.3: K.text(clamp(hx, 90), hy - 14, '쏙!', 'white', 78, 12)
    if t < l[0] - 0.1 and t > 0.35: K.text(clamp(fx, 200), fy - 40, '나만 따라 해!', 'white', 56, 10)
    if t > l[2] + hit + 0.32: K.text(400, 210, '글 없이 다 피했다!', 'yellow', 80, 13)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(255, 848, '읽은 글  0줄', 'white', 52, 3); K.text(690, 847, '피한 파이 %d개' % n, 'green' if n else 'grey', 58, 4)
