"""Labels for 117: picture numbers, shutter time and movement arrows are read from the scene."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        k = int(v('k')); x, y = m('car'); K.tag(x, y - 46, f'{k}번째 그림', 'mint', 38)
        if k > 1:
            a, b = m('a'), m('b'); K.arrow((a[0], a[1] + 40), (b[0], b[1] + 40), 'red', 9, 26); K.tag((a[0] + b[0]) / 2, a[1] + 88, '사이가 비었다', 'red', 34)
        K.tag(492, 52, '초록은 지난 그림의 자리', 'mint', 36); bot('천천히 넘겨 보면')
    if shot == 'D2':
        st = int(v('st')); K.tag(492, 40, ('셔터 닫힘', '셔터 열림!', '셔터 닫힘')[st], ('white', 'red', 'white')[st], 38)
        K.tag(250, 876, '아주 잠깐 열면' + (': 또렷' if st else ''), 'white', 34); K.tag(734, 876, '오래 열면' + (': 번짐' if st else ''), 'gold', 34)
        if st:
            K.bar(560, 482, 348, 26, v('open'), 'gold')
    if shot == 'D3':
        st = int(v('st')); g = v('grow')
        K.tag(492, 50, '지난 화면' if st == 0 else '지금 화면', 'red' if st == 0 else 'mint', 42)
        for i in range(6):
            p, q = marks[f'p{i}'], marks[f'q{i}']
            if not p[2] or not q[2]: continue
            if st == 0 or g < 1: K.ring(p[0], p[1], 20, 'red', 8)
            if st and g > 0.02:
                e = (p[0] + (q[0] - p[0]) * g, p[1] + (q[1] - p[1]) * g); K.arrow(p[:2], e, 'gold', 11, 32)
        if st: x, y = m('qc'); K.tag(x, y - 150, '차는 거의 제자리', 'white', 34)
        bot(('바닥의 점 위치를 기억', '바닥은 이만큼 움직였다', '화살표 길이만큼 번지게')[st], ('red', 'gold', 'mint')[st])
    if shot == 'D4':
        x = v('x') * 984
        if x > 200: K.tag(min(x / 2, 492), 56, '그대로', 'white', 42)
        if x < 800: K.tag((x + 984) / 2, 56, '움직인 만큼 번지게', 'mint', 36)
        bot('둘 다 같은 속도, 같은 1초에 30장')
    if shot == 'D5':
        x = v('x') * 984
        if x > 200: K.tag(min(x / 2, 492), 56, '전부 번지게', 'red', 42)
        if x < 800: K.tag((x + 984) / 2, 56, '차는 따로 계산', 'mint', 38)
        bot('내 차까지 뭉개졌다' if x > 900 else '차는 또렷, 길만 번지게', 'red' if x > 900 else 'mint')
def game(K, shot, t): pass
