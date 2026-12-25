"""Labels for 177."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        if v('k') > 0.9:
            for k, s, c in (('desk', '바탕화면', 'white'), ('app', '그림 프로그램', 'white'), ('box', '거위의 창', 'mint')): x, y = m(k); K.tag(x, y - 28, s, c, 36)
        bot('앞에서 보면 그림 위' if v('k') < 0.1 else '옆에서 보면 따로 떠 있다', 'white' if v('k') < 0.1 else 'mint')
    if shot == 'D2': bot(('평범한 창', '1. 테두리를 뗀다', '2. 배경을 투명하게')[int(v('step'))], ('white', 'gold', 'mint')[int(v('step'))])
    if shot == 'D3':
        if v('k') > 0.5 and v('in') > 0.9: x, y = m('song'); K.tag(x, y - 24, '새 창', 'gold', 36)
        if v('k') > 0.5: x, y = m('box'); K.tag(x, y - 28, '거위의 창', 'mint', 36)
        bot('새 창을 열어도' if v('k') > 0.1 else '거위가 맨 위', 'white' if v('k') > 0.1 else 'mint')
    if shot == 'D4': h = int(v('hit')); bot('어디를 누를까?' if h < 0 else '거위를 누르면 거위가 받는다' if h == 2 else '투명한 곳은 그대로 통과', 'white' if h < 0 else 'gold' if h == 2 else 'mint')
    if shot == 'D5': bot('쪽지 창 자리 = 부리 자리' if v('pull') > 0.5 else '놓으면 그 자리에 남는다', 'mint' if v('pull') > 0.5 else 'gold')
def game(K, shot, t): pass
