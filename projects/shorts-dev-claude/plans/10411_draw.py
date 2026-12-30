"""Labels for 10411."""
def game(K, shot, t):
    if shot == 'G2':
        if 0.45 < t < 1.25: K.ring(88, 392, 84, 'yellow', 9); K.tag(236, 262, '먼저 나타나고', 'yellow', 46)
        if 1.25 <= t < 2.75: K.tag(330, 262, '한 박자 뒤에 쏜다', 'mint', 46)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    a, b = p('f0'), p('f1'); e, c, m, n, n2 = p('edge'), p('catB'), p('muz'), p('need'), p('needTop')
    ok = shot != 'D1' and (v('wide') > 0.95 or shot == 'D3')
    K.line(m, e, 'grey', 7, (12, 10)); K.line(e, c, 'green' if ok else 'red', 10)
    K.box(a[0], max(a[1], 462), b[0], min(b[1], 902), 'yellow', 7)
    if v('fly') and p('ballB')[0] > 0: x, y = p('ballB'); K.ring(x, y, 24, 'gold', 8)
    K.line(n, n2, 'white', 6, (14, 10)); K.tag(n2[0] + 6, n2[1] - 6, '늦어도 여기선 알아야 피한다', 'white', 36)
    K.tag(a[0] + 62, max(a[1], 462) + 30, '내 화면', 'yellow', 34)
    K.line((0, 454), (984, 454), 'white', 8); K.tag(98, 38, '내 화면', 'yellow', 42)
    if shot == 'D3' and v('warn') and not v('pass'):
        if v('blink'):
            K.box(930, 60, 984, 390, 'red', 10, 'red'); K.text(890, 225, '!', 'red', 190, 12); x, y = p('lamp'); K.text(x, y, '삐!', 'red', 56, 7)
        seen = v('fly') and p('ballB')[0] <= e[0]; K.tag(560, 408, '이미 엎드렸다!' if seen else '아직 안 보이지만, 온다!', 'green' if seen else 'red', 44)
    if v('struck'): x, y = p('catA'); K.text(x + 90, y + 10, '퍽!', 'red', 110, 10); K.tag(640, 408, '보였을 땐 이미 늦었다', 'red', 44)
    elif v('seen') and not v('pass') and shot != 'D3': K.tag(640, 408, '보인다!', 'red' if v('late') else 'green', 46)
    if v('pass') and not v('late'): K.tag(640, 408, '피했다!', 'green', 50)
