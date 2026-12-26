"""Labels for 203. Hits, the round rock and the gap colours are computed in our own model (Ep203.cs); they are not measurements of Halo."""
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '그림은 새것, 규칙은 옛것', 'yellow', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 852, '옛 충돌 모양은 그대로', 'gold', 42)
    if shot == 'G2' and t >= 0.8: K.tag(492, 852, '보이는 모양 = 부딪히는 모양', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; w = v('w'); bot = lambda s, c='white': K.tag(492, 852, s, c, 42)
    if shot in ('D1', 'D5'): K.tag(492, 70, '옛 그림' if v('old') else '새 그림', 'gold' if v('old') else 'cyan', 40)
    if shot == 'D1':
        if v('old'): bot('막는 모양도 이 바위 그대로')
        elif v('hits') < 3: bot('그림만 새로 덧입혔다', 'gold')
        else: bot('막히는 자리는 그대로', 'gold')
    if shot == 'D2':
        x, y = m('hit')
        if v('hits') and w < 0.46: K.tag(x - 40, y - 120, '여긴 아무것도 없는데?', 'red', 36)
        if w >= 0.46: K.tag(x - 40, y - 120, '안 보이는 옛 모서리', 'cyan', 36); bot('규칙은 하늘색 모양만 안다', 'gold')
        else: bot('새 바위는 더 둥글다')
    if shot == 'D3':
        if w < 0.24: bot('두 모양 사이의 틈을 잰다')
        else: bot('빨간 곳일수록 많이 벌어졌다', 'red')
    if shot == 'D4':
        x, y = m('hit')
        if not v('str'): bot('틈이 큰 바위 대신')
        elif not v('hits'): bot('각진 구조물을 세운다', 'gold')
        else: K.tag(x - 40, y - 120, '맞은 곳에 벽이 있다', 'green', 36); bot('모서리까지 꽉 찬 그림', 'green')
    if shot == 'D5':
        if v('old'): bot('옛 그림으로 되돌려도')
        elif w >= 0.66: bot('막히는 자리는 똑같다', 'green')
        else: bot('새 그림에서 막히고', 'gold')
