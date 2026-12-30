"""Labels for 10402."""
def gauge(K, w, start, open_):
    """The free width at the walker, drawn to scale: one tile is 52 px."""
    cx, y = 492, 856; K.box(60, 792, 924, 902, 'ink', 0, 'ink'); h = w * 52 / 2; done = open_ >= 1
    K.box(cx - 312, y, cx + 312, y + 34, 'grey', 3); K.box(cx - h, y, cx + h, y + 34, 'gold', 0, 'gold')
    if not done: K.text(cx, 822, f'앞길 폭 {start}칸', 'white', 42, 0)
    elif start == 12: K.text(cx, 822, '12칸 → 12칸, 그대로', 'white', 42, 0)
    else: K.text(cx, 822, f'{start}칸 → 12칸, 6배로 확!', 'mint', 46, 0)
def game(K, shot, t):
    if shot == 'G2' and t < 4.0: K.tag(492, 846, '스텝 아웃 Step out: 세상으로 한 발 나서는 순간', 'yellow', 38)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0))
    if shot in ('D1', 'D2'):
        K.tag(492, 44, '방만큼 넓은 길로 들어가기' if shot == 'D1' else '똑같은 방, 좁은 길로 들어가기', 'white' if shot == 'D1' else 'yellow', 46); gauge(K, v('wide'), 12 if shot == 'D1' else 2, v('open'))
        if v('mood'):
            x, y, ok = marks['cat']; K.tag(x + (250 if shot == 'D1' else 215), y + (70 if shot == 'D1' else 40), '음... 그냥 방이네' if shot == 'D1' else '우와아!', 'white' if shot == 'D1' else 'yellow', 44 if shot == 'D1' else 62)
    if shot == 'D3':
        K.tag(492, 44, '방 크기는 똑같다!' if v('fit') else '방만 비교해 보면?', 'mint' if v('fit') else 'white', 50)
        if v('fit'):
            for i in (0, 1): x, y, ok = marks[f'r{i}']; K.tag(x, y, '방 12칸', 'white', 38)
        q = v('arrows')
        if q > 0:
            for i, (n, c) in enumerate(((12, 'white'), (2, 'gold'))):
                a, b = marks[f'a{i}'], marks[f'b{i}']; m = (a[0] + b[0]) / 2; l, r = m + (a[0] - m) * q, m + (b[0] - m) * q; K.line((l, a[1]), (r, b[1]), c, 9, None); K.line((l, a[1] - 18), (l, a[1] + 18), c, 9, None); K.line((r, b[1] - 18), (r, b[1] + 18), c, 9, None); K.tag(m, a[1] + 56, f'앞길 {n}칸', c, 42)
        if q >= 1: K.tag(492, 864, '달라진 건 앞길뿐: 6배 차이', 'gold', 48)
