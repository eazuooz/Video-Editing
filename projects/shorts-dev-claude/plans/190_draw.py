"""Labels for 190. Counts and positions come from our own two models and the transfer written in Ep190.cs (a real implementation, not an illustration)."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        bot('원본 조각: 삼각형 408,320개', 'yellow', 46)
        if u > 0.55: K.tag(492, 64, '게임에 그대로 넣기엔 너무 무겁다', 'red', 40)
    if shot == 'D2':
        x, y = m('L'); K.tag(x, y, '원본 408,320개', 'white', 34); x, y = m('R'); K.tag(x, y, '게임용 360개', 'yellow', 36)
        bot('삼각형을 줄이면 주름도 사라진다', 'red', 46)
    if shot == 'D3':
        n = int(v('k')); q = v('q')
        if 'pl' in marks: x, y = m('pl'); K.tag(x + 30, y - 44, '노란 선 = 단순한 모델', 'yellow', 32)
        if 'p0' in marks and n == 0: x, y = m('p0'); K.ring(x, y, 12, 'yellow', 4)
        if 'a0' in marks and (n > 0 or q > 0.6): x, y = m('a0'); K.tag(max(170, x - 20), y - 44, '원본이 보는 방향', 'cyan', 32)
        bot('점마다 선을 쏴서 원본의 방향을 읽는다', 'white', 44)
    if shot == 'D4':
        x, y = m('mt'); K.tag(492, y - 38, '읽은 방향을 색으로 적는다', 'cyan', 38); bot(f'법선 맵 {v("q") * 100:.0f}% 기록', 'yellow', 44)
    if shot == 'D5':
        x, y = m('L'); K.tag(x, y, '그림 없음', 'white', 36); x, y = m('R'); K.tag(x, y, '법선 맵을 씌움', 'yellow', 36)
        bot('둘 다 삼각형 360개 그대로' if v('wire') > 0.5 else '빛을 받는 모습만 달라진다', 'green' if v('wire') > 0.5 else 'white', 46)
