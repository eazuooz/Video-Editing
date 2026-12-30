"""Labels for 10703. The number of fish is counted in the scene; the dashed line marks how high the paws come in the ordinary jump, which is the same in both scenes."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '고깔을 쏘옥!' if t < 2.35 else '새 능력이 생겼다!', 'white' if t < 2.35 else 'yellow', 54)
    if shot == 'G2': K.tag(492, 60, '금 간 바닥에…' if t < 0.95 else '우와, 구멍이 뻥!', 'white' if t < 0.95 else 'yellow', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); n = int(v('ate')); got = v('got')
    one = shot == 'D1'; K.tag(492, 46, '하트 상자' if one else '날개 상자', 'white', 50)
    more = one and t >= got; K.text(162, 52, '♥♥♥♥' if more else '♥♥♥', 'red', 64 if not (more and t < got + 0.3) else 74, 10)
    a, b = p('item')
    if 0.3 < t < got - 0.02: K.text(clamp(a, 120), b - 36, '하트다!' if one else '날개다!', 'yellow', 66, 10)
    if got <= t < got + 0.48: K.text(clamp(x, 200), y - 34, '튼튼해졌다!' if one else '파닥파닥!', 'white', 66, 10)
    if shot == 'D1':
        if t > v('j0') + 0.1: (ax, ay), (bx, by) = p('ra'), p('rb'); K.line((ax, ay - 22), (bx, by - 22), 'yellow', 5, (20, 12))
        if t > v('j0') + 0.62: K.text(808, by + 38, '점프는 여기까지', 'yellow', 44, 8)
        for k, s in (('jb', '으잇!'), ('jc', '안 닿아…')):
            if v(k) + 0.08 < t < v(k) + (0.6 if k == 'jb' else 9): K.text(clamp(x + (-175 if k == 'jb' else 200), 150), y + 40, s, 'white', 64, 10)
        if t > v('j0'): K.tag(492, 858, '먹은 생선: 0마리', 'red', 54)
    if shot == 'D2':
        if v('ta') - 0.02 < t < v('la') - 0.05: K.text(clamp(x - 230, 200), y + 30, '한 번 더!', 'yellow', 80, 12)
        for k, i in (('la', 0), ('lb', 1), ('lc', 2)):
            if v(k) + 0.1 < t < v(k) + 0.42: a, b = p('f%d' % i); K.text(clamp(a, 80), b - 70, '냠!', 'yellow', 76, 11)
        if t > v('ta'): K.tag(492, 858, '먹은 생선: %d마리' % n, 'green' if n else 'white', 54)
