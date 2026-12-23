"""Labels for 180: the bars show the roughness and metal values that the ball's own lighting formula is really using."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 54)
    hx, hy = at('mHi')
    def knob(name, frac, color): K.tag(176, 858, name, 'white', 38); K.bar(272, 845, 440, 26, max(0.02, min(1, frac)), color, '', 'ink')
    if shot == 'D1': top('색만 칠한 공')
    if shot == 'D2':
        on = v('vShade') > 0.5; top('① 빛 받는 쪽을 밝게' if on else '색만 칠한 공', 'mint' if on else 'yellow')
    if shot == 'D3':
        on = v('vSpec') > 0.5; top('② 하이라이트 → 매끈한 플라스틱' if on else '① 빛 받는 쪽을 밝게', 'mint' if on else 'yellow')
        if on: K.tag(hx - 170, hy - 96, '하이라이트', 'white', 40); K.line((hx - 130, hy - 70), (hx - 22, hy - 16), 'white', 4)
    if shot == 'D4': top('거칠수록 넓고 흐리게'); knob('거칠기', v('vRough'), 'yellow')
    if shot == 'D5':
        m = v('vMetal'); top('금속: 속 색은 없고, 반사에만 색' if m > 0.6 else '금속으로 바꾸면…', 'yellow'); knob('금속', m, 'gold')
    if shot == 'D6':
        e = v('vEnv'); top('③ 주변을 비추면 진짜 금속!' if e > 0.6 else '여기에 주변 풍경을 비추면…', 'mint' if e > 0.6 else 'yellow')
    if shot == 'D7':
        top('색은 그대로, 값 두 개만 다르다')
        names = [('매끈', '플라스틱'), ('거친', '플라스틱'), ('매끈', '금속'), ('거친', '금속')]
        for i, (a, b) in enumerate(names):
            if v(f'vS{i}') > 0.9 and (i != 2 or v('vPull') > 0.95):
                x, y = at(f'mB{i}'); K.tag(x, y + 48, a, 'white', 38); K.tag(x, y + 102, b, 'gold' if i > 1 else 'mint', 38)
def game(K, shot, t):
    if shot == 'G1' and t > 1.0: K.tag(492, 96, '반들반들한 로켓, 묵직한 철판', 'yellow', 50)
    if shot == 'P1' and t > 0.8: K.tag(492, 96, '금화는 진짜 금처럼!', 'mint', 54)
    if shot == 'G2' and t > 0.6: K.tag(492, 96, '빛을 돌려보내는 방식 = 재질', 'yellow', 50)
