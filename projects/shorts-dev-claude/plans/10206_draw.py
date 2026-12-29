"""Labels for 10206. Positions in the game pictures were read off the recordings (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '가시 사이의 열쇠' if t < 0.9 else '열쇠가 졸졸 따라온다', 'red' if t < 0.9 else 'yellow', 48)
    if shot == 'G2': K.tag(492, 846, '열쇠가 자물쇠 속으로' if t < 2.45 else '문이 열렸다!', 'yellow' if t < 2.45 else 'mint', 48)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); n = int(vals.get('n', 0)); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, {'have': '열쇠가 여기 있는데', 'in': '문 뒤로 들어갔다', 'stuck': '열쇠가 안에 있다'}.get(say, '아무도 못 지나간다'), 'white' if say == 'have' else 'yellow' if say == 'in' else 'red', 50)
        if say == 'all':
            for k in ('p0', 'p1', 'p2'): x, y = at(k); K.text(x, y - 20, '?', 'yellow', 84, 7)
    if shot == 'D2':
        K.tag(492, 44, {'up': '위에서 보면', 'wall': '벽을 지우면', 'dot': '방 = 점'}.get(say, '길과 문 = 선'), 'white' if say in ('up', 'wall') else 'cyan', 52)
        if say == 'line': K.tag(492, 864, '의존 관계 그래프 Dependency Graph', 'cyan', 46)
    if shot == 'D3':
        x, y = at('s'); K.tag(x, y + 92, '시작', 'white', 42); x, y = at('t'); K.tag(x, y - 104, '보물', 'white', 42)
        lk = at('lock')
        if say == 'stuck': K.tag(lk[0] + 176, lk[1], '막힘!', 'red', 56)
        if say == 'move': x, y = at('a'); K.tag(x, y + 98, '열쇠만 이쪽으로', 'yellow', 42)
        if say == 'open': K.tag(lk[0] + 176, lk[1], '열림!', 'mint', 56)
        if say == 'move': K.tag(492, 864, '방도 길도 문도 그대로', 'white', 48)
        else: K.tag(492, 864, '갈 수 있는 방 %d / 7' % n, 'red' if say == 'stuck' else 'mint' if n == 7 else 'yellow', 54)
        K.tag(492, 44, {'walk': '시작부터 따라가기', 'stuck': '열쇠가 문 뒤에 있다', 'move': '열쇠 자리만 바꾼다'}.get(say, '열쇠가 문 앞에 있다'), {'stuck': 'red', 'move': 'yellow'}.get(say, 'white' if say == 'walk' else 'mint'), 50)
    if shot == 'D4':
        for k, s, w in () if t < 0.6 else (('a', '1 열쇠', 'key'), ('g', '2 문', 'door'), ('t', '3 보물', 'gold')):
            order = ('key', 'door', 'gold', 'end'); here = order.index(say) if say in order else 0; i = order.index(w); x, y = at(k)
            K.tag(x + (136 if k == 'g' else 0), y + (0 if k == 'g' else 116 if k == 'a' else -112), s, 'mint' if here > i else 'yellow' if here == i else 'white', 46)
        K.tag(492, 44, '벽이 생겨도 순서는 그대로', 'white' if say != 'end' else 'mint', 50)
