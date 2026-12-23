"""Labels for 144: whose computer each road belongs to, the late start, the gap between the two crates, and the referee everyone follows."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0)
    def name(k, s, c): x, y = marks[k][:2]; K.tag(x + 105, y - 14, s, c, 36)
    if shot == 'D1':
        name('s0', '내 화면', 'red'); name('s1', '친구 화면', 'white')
        if v('late') > .5:
            for k in ('late0', 'late1'): x, y = marks[k][:2]; K.ring(x, y, 92, 'yellow', 9); K.tag(x, y - 122, '아직 몰라요', 'yellow', 38)
        if v('gap') > .5:
            a, b = marks['c0'], marks['c1']; y = (a[1] + b[1]) / 2; K.line((a[0], a[1]), (a[0], y + 34), 'red', 8); K.line((b[0], b[1]), (b[0], y - 34), 'red', 8); K.arrow((a[0], y), (b[0], y), 'red', 9, 26); K.arrow((b[0], y), (a[0], y), 'red', 9, 26); K.tag(max(a[0], b[0]) + 165, y, '자리가 달라요', 'red', 42)
    if shot == 'D2':
        name('s0', '내 화면', 'red'); name('s1', '친구 화면', 'white')
        if v('in') > .97: name('sm', '심판', 'yellow')
        if v('same') > .5: K.tag(700, 40, '셋 다 같은 자리!', 'mint', 44)
        elif v('send') > .5: K.tag(690, 40, '출발! 소식을 보내요', 'white', 42)
        elif v('back') > .5: K.tag(690, 40, '심판이 자리를 알려 줘요', 'yellow', 42)
    if shot == 'D3':
        name('s0', '심판', 'yellow'); name('s1', '내 화면', 'red')
        K.tag(690, 40, '사이를 채우면' if v('smooth') > .5 else '온 소식 그대로', 'mint' if v('smooth') > .5 else 'red', 44)
    if shot == 'D4':
        K.tag(marks['s0'][0] + 160, marks['s0'][1] - 14, '답을 기다리는 차', 'white', 36)
        K.tag(marks['s1'][0] + 140, marks['s1'][1] - 14, '먼저 가는 차', 'mint', 36)
        if v('wait') > .5: K.tag(700, 40, '위쪽은 아직 기다려요…', 'red', 42)
        elif v('done') > .5: K.tag(700, 40, '둘이 같은 자리!', 'mint', 44)
        elif v('fix') > .5: K.tag(700, 40, '어? 상자가 있었대요', 'yellow', 42)
def game(K, shot, t):
    pass
