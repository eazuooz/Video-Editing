"""Labels for 10202. Positions in the game pictures were read off the recordings (stage pixels)."""
def follow(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]: k = (t - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
CARDS = ((198, '문 3개'), (502, '문 1개'), (803, '문 2개'))
SLIDE = [(2.92, 0), (3.0, -28), (3.1, -105), (3.2, -215), (3.3, -335)]
def game(K, shot, t):
    if shot == 'G1' and 2.46 <= t < 3.2:
        d, = follow(SLIDE, t)
        for x, s in CARDS: K.tag(x, 516 + d, s, 'mint' if s == '문 1개' else 'white', 48)
        K.box(354, 146 + d, 654, 454 + d, 'mint', 10); K.ring(500, 432 + d, 40, 'yellow', 8)
    if shot == 'G2':
        K.tag(492, 846, '벽부터 긋고' if t < 2.0 else '벽을 끊으면 문', 'white' if t < 2.0 else 'mint', 46)
        if t > 2.56: K.ring(195, 440, 46, 'mint', 8); K.ring(545, 440, 46, 'mint', 8)
    if shot == 'G3': K.tag(492, 846, '탁자와 싱크대는 나중', 'white', 46)
    if shot == 'G4':
        K.tag(492, 846, '완성된 지도' if t < 2.35 else '굵은 선 = 못 지나간다', 'white' if t < 2.35 else 'red', 46)
        if 2.35 < t < 3.36: k = min(1, (t - 2.35) / 0.55) * 3; P = ((300, 414), (578, 414), (578, 596), (284, 596)); [K.line(P[i], tuple(a + (b - a) * min(1, k - i) for a, b in zip(P[i], P[i + 1])), 'red', 16) for i in range(3) if k > i]
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; D = t / u if u else 9
    def sizes(c):
        for k, s in (('m1', '3.6'), ('m2', '2.4'), ('m3', '3.0'), ('m4', '4.2'), ('m5', '3.7'), ('m6', '9.0')): x, y = at(k); K.tag(x, y, s, c, 30)
    if shot == 'D1':
        if t > 0.75: sizes('white')
        if say == 'find':
            K.tag(492, 44, '나가는 문은 어디?', 'yellow', 46)
            for i, (a, b) in enumerate(((2.7, 3.5), (3.55, 4.28), (4.31, 9))):
                if a <= t < b: K.text(560, 520, str(3 - i), 'yellow', 330, 16)
        else:
            K.tag(492, 44, '선 굵기가 전부 똑같다', 'red', 46); x, y = at('iwall')
            if t > 5.55: K.ring(x, y, 46, 'yellow', 8); K.tag(x - 96, y, '벽', 'yellow', 44)
            if t > 5.9: x, y = at('table'); K.ring(x, y, 46, 'cyan', 8); K.tag(x + 116, y - 4, '탁자', 'cyan', 44)
        x, y = at('head'); K.text(x + 62, y - 6, '?', 'yellow', 76, 5)
    if shot == 'D2':
        sizes('white'); K.tag(492, 44, '벽만 굵게' if say == 'grow' else '문이 바로 보인다!', 'white' if say == 'grow' else 'mint', 46)
        if say == 'there': x, y = at('exit'); K.ring(x, y, 66, 'mint', 10); a, b = at('free'); K.arrow((a, b), (x, y - 76), 'mint', 13, 38); K.tag(a, b - 8, '나가는 문', 'mint', 44)
    if shot == 'D3':
        K.box(0, 442, 984, 466, 'ink', 1, 'ink'); K.tag(170, 44, '도면', 'white', 42); K.tag(170, 510, '지은 방', 'white', 42)
        K.tag(760, 44, '선: 굵게' if vals.get('g', 0) > 0.5 else '선: 가늘게', 'yellow', 44); K.tag(740, 864, '벽 두께는 그대로', 'mint', 44)
    if shot == 'D4':
        sizes('white' if say != 'size' else 'grey'); K.box(60, 802, 924, 900, 'white', 3, 'ink')
        for i, (k, s, w, c) in enumerate((('wall', '벽', 24, 'white'), ('item', '가구', 5, 'white'), ('size', '치수선', 3, 'grey'))):
            on = ('wall', 'item', 'size').index(say) >= i; x = 90 + i * 285; K.line((x, 851), (x + 90, 851), c if on else 'grey', w if on else 5); K.text(x + 166, 851, s, 'yellow' if say == k else 'white' if on else 'grey', 40, 0)
        K.tag(492, 44, {'wall': '벽은 제일 굵게', 'item': '가구는 가늘게', 'size': '길이 표시는 흐리게'}[say], 'yellow', 46)
    if shot == 'D5': K.tag(492, 44, {'trace': '끊긴 곳만 따라가면', 'walk': '걸어갈 길', 'out': '탈출 성공!'}[say], 'mint' if say != 'trace' else 'white', 46)
