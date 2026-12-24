"""Labels for 125: metres, body tilt and joint error come from the replayed training records of our own robots (Hexa.cs). One point per metre is the rule the developer described for an early test."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot == 'D1':
        top('정해진 동작을 그대로 재생'); hit = False
        for i in range(4):
            if v(f'hit{i}'): x, y = m(f'mC{i}'); K.ring(x, y, 92, 'red', 8); hit = True
        if hit: K.tag(492, 852, '상자를 뚫고 지나간다', 'red', 44)
        elif u < .3: K.tag(492, 852, '애니메이터가 만든 걸음', 'white', 38)
    if shot == 'D2':
        if v('wide') < .5: top('첫 번째 연습')
        else: top('한꺼번에 64대'); K.tag(492, 852, '아직 아무도 걷는 법을 모른다', 'red', 42)
    if shot == 'D3':
        top('앞으로 1미터 = 1점'); sel = u > .6
        for i in range(5):
            x, y = m(f'm{i}'); s = v(f's{i}'); good = i in (1, 3); K.tag(x, y - 44, f'{s:.1f}점', ('gold' if good else 'grey') if sel else ('mint' if s > .5 else 'white'), 40 if sel and good else 34)
        if sel: K.tag(492, 852, '점수가 높은 쪽을 조금 따라 한다', 'mint', 42)
        else: K.tag(492, 852, '세 번째 연습에서 다섯 대', 'white', 34)
    if shot == 'D4':
        names = ('첫 번째 연습', '5번 고친 뒤', '10번 고친 뒤', '80번 고친 뒤'); top('같은 시간 동안 간 거리')
        for i in range(4):
            x, y = m(f'm{i}'); K.tag(min(890, x), y - 50, f"{v(f's{i}'):.1f}m", 'gold' if i == 3 else 'white', 42 if i == 3 else 34); nx, ny = m(f'n{i}'); K.tag(max(124, nx), ny, names[i], 'gold' if i == 3 else 'white', 30)
    if shot == 'D5':
        top('거리 점수만 받은 로봇'); x, y = m('mB'); K.tag(x, y - 70, f"기울기 {v('tilt'):.0f}도", 'red', 40)
        K.tag(492, 852, '빠르지만 몸이 계속 들썩인다', 'red', 42)
    if shot == 'D6':
        x0, y0 = m('m0'); x1, y1 = m('m1'); K.tag(max(720, x0), 44, '애니메이터의 본보기', 'cyan', 38); K.tag(min(250, max(236, x1)), 44, '닮으면 점수를 받은 로봇', 'gold', 38)
        K.tag(492, 852, f"관절 각도 차이 평균 {v('err'):.0f}도", 'mint', 42)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 852, '이 걸음, 누가 가르쳤을까?', 'gold', 38)
    if shot == 'P1': K.tag(492, 852, '왜 연습을 시켰을까?', 'gold', 38)
    if shot == 'G2': K.tag(492, 852, '점수로 배운 걸음', 'mint', 40)
