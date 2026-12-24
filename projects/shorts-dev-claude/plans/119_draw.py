"""Labels for 119: head height, lift and the moment of landing are read from the recorded simulation."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z); bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        if v('fall'): bot('힘이 없으면 그대로 주저앉는다', 'red')
        elif v('open') > .3: bot('열한 조각 · 관절 열 개', 'gold')
    if shot == 'D2':
        x, y = m('p'); K.tag(x - 118, y, f"{v('h'):.2f} m", 'gold', 38)
        bot('밀어 올리는 힘' if v('l') > .05 else '머리가 내려앉는 중', 'mint' if v('l') > .05 else 'red')
    if shot == 'D3':
        for k, s, c in (('a', '발 고정', 'red'), ('b', '발 옮기기', 'mint')): x, y = m(k); K.tag(min(max(x, 130), 850), max(y, 120), s, c, 36)
        if v('down'): bot('발을 못 옮기면 넘어진다', 'red')
        elif v('hit'): bot('둘 다 똑같은 공에 맞았다')
    if shot == 'D4':
        for i, s in enumerate(('머리', '가슴', '다리')):
            f = int(v(f'f{i}')); x, y = m(f'g{i}' if f >= 0 else f'h{i}'); K.tag(min(max(x, 90), 894), min(y, 770), s, 'gold', 40)
        done = all(v(f'f{i}') >= 0 for i in range(3)); bot('세 번 모두 다른 자세' if done else '서 있게 하는 힘은 껐다' if v('hit') else '같은 공, 같은 빠르기', 'mint' if done else 'red' if v('hit') else 'white')
def game(K, shot, t): pass
