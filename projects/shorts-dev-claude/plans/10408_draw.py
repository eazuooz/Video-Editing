"""Labels for 10408."""
def game(K, shot, t): pass
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot in ('D1', 'D2'):
        for i in range(3):
            if v('cards') > i + 1: K.arrow(p(f'a{i}'), p(f'b{i}'), 'white', 8, 20)
        if v('cards'): K.tag(190, 712, '고양이의 길 설명', 'yellow', 36)
        if v('shown'): x, y = p('q'); K.text(x, y - 6, '?', 'red', 104, 8)
    if shot == 'D1':
        K.tag(492, 44, '모든 집이 똑같은 동네', 'cyan', 46)
        if not v('cards'): x, y = p('cat'); K.tag(x - 40, y - 22, '여기로 와!', 'yellow', 40)
        if v('lost'): x, y = p('dog'); K.text(x, y, '?', 'red', 92, 8)
    if shot == 'D2':
        K.tag(400, 44, '도로와 거리는 그대로!', 'cyan', 46)
        if v('done'): K.tag(600, 122, '도착!', 'mint', 46)
    if shot == 'D3':
        for i, (n, c) in enumerate((('길 Path', 'yellow'), ('경계 Edge', 'cyan'), ('구역 District', 'red'), ('교차점 Node', 'white')), 1):
            if v(f't{i}') > 0.4: x, y = p(f'm{i}'); K.tag(max(x, 130), y, n, c, 38)
        if v('t5') > 0.4: K.tag(650, 60, '랜드마크 Landmark', 'yellow', 38)
        K.tag(492, 864, '케빈 린치의 다섯 단서', 'mint', 46)
