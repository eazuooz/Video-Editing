"""Labels for 10410."""
def game(K, shot, t): pass
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D5':
        K.line((0, 454), (984, 454), 'white', 8); K.tag(250, 40, '옆에서: 높이가 보인다', 'cyan', 42); K.tag(236, 498, '위에서: 길이 보인다', 'mint', 42)
        return
    top = v('s') > 0.5; K.tag(150, 44, '위에서 본 방' if top else '옆에서 본 방', 'mint' if top else 'cyan', 44)
    if v('swing'): K.tag(492, 864, '바뀌는 것은 카메라 방향뿐!', 'yellow', 46); return
    if v('yum'): x, y = p('nose'); K.text(x, y, '냠!', 'yellow', 84, 9)
    if v('huh'): x, y = p('head'); K.text(x, y, '?', 'red', 110, 10); K.tag(492, 864, '분명 닿았는데…', 'red', 46)
    if shot == 'D2':
        if v('gap'):
            a, b = p('a0'), p('a1'); g = v('gap'); m = (a[0], a[1] + (b[1] - a[1]) * g); K.arrow(a, m, '#e0362c', 12, 34)
            K.tag(p('rowF')[0] + 10, p('rowF')[1], '앞줄', 'white', 44); K.tag(p('rowB')[0] + 10, p('rowB')[1], '뒷줄', 'yellow', 44)
        K.tag(492, 864, '잡았다!' if v('eat') else '옆에서는 앞뒤가 겹쳐 보인다', 'green' if v('eat') else 'yellow', 46)
    if shot == 'D4':
        if v('gap'):
            a, b = p('a0'), p('a1'); g = v('gap'); m = (a[0], a[1] + (b[1] - a[1]) * g); K.arrow(a, m, '#e0362c', 12, 34); K.tag(a[0] - 4, (a[1] + b[1]) / 2, '높이', 'red', 44)
        K.tag(492, 864, '잡았다!' if v('eat') else '위에서는 높이가 겹쳐 보인다', 'green' if v('eat') else 'yellow', 46)
