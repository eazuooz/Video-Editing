"""Labels for 157: pouring balls, the gaps up close, the brightness hills with a set level, and balls against water on the same positions."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0)
    if shot == 'D1':
        if cue and cue['id'] >= 3: K.tag(700, 48, '노란 공을 따라가 보세요', 'yellow', 42)
        elif v('open') < .5: x, y = marks['gate'][:2]; K.tag(x + 190, y - 6, '빨간 문', 'yellow', 42)
        else: K.tag(700, 48, '구슬 300개가 와르르', 'mint', 42)
    if shot == 'D2':
        if 'gap' in marks: x, y = marks['gap'][:2]; K.ring(x, y, 34, 'yellow', 8); K.arrow((x + 190, y - 190), (x + 36, y - 36), 'yellow', 10, 30); K.tag(x + 200, y - 226, '빈틈이 보여요', 'yellow', 44)
    if shot == 'D3':
        if v('part') < .5:
            if v('blur') > .5: K.tag(492, 48, '가운데는 밝고, 끝은 어두워요', 'white', 42)
            else: K.tag(492, 48, '공이 두 개 있어요', 'white', 42)
        elif v('near') > .5: x, y = marks['mid'][:2]; K.tag(492, 48, '겹치면 밝기를 더해요', 'yellow', 44); K.arrow((x, y - 96), (x, y - 8), 'yellow', 10, 28)
        else: K.tag(492, 48, '점점 가까이…', 'white', 44)
    if shot == 'D4':
        if v('part') > .5: K.tag(492, 48, '하나로 이어졌어요!' if v('one') > .5 else '아직은 두 방울', 'mint' if v('one') > .5 else 'white', 46)
        elif v('paint') > .5: K.tag(492, 48, '빨간 선보다 밝은 곳만!', 'mint', 44)
        else: K.tag(492, 48, '빨간 선 = 기준 밝기', 'red', 44)
    if shot == 'D5':
        if v('split') > .5 and 'wipe' in marks:
            x, y = marks['wipe'][:2]
            if x > 190: K.tag(x - 110, y, '구슬', 'yellow', 46)
            if x < 860: K.tag(x + 90, y, '물', 'mint', 46)
        elif v('water') > .5: K.tag(700, 48, '똑같은 구슬 300개!', 'mint', 44)
        else: K.tag(700, 48, '아직은 구슬', 'white', 44)
def game(K, shot, t):
    pass
