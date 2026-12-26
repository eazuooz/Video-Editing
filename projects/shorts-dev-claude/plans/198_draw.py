"""Labels for 198. The count of boards, the nearest-two rule and the wiped trail are read from Ep198.cs, our own model; only the 2 MB figure and the
'save and reload' item under future work come from the developer's slides."""
def game(K, shot, t):
    if shot == 'G1' and t >= 1.2: K.tag(492, 190, '지나간 자리가 눈에 파인다', 'cyan', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 190, '눈 쌓인 지붕이 끝없이 이어진다', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 190, '다른 지붕에서도 눈이 눌린다', 'green', 42)
def count(K, n, c):
    K.tag(170, 100, f'기록 그림 {n}장', c, 36)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    w = v('w'); cards = int(v('cards')); flying = v('flying') > 0.5; gone = v('gone') > 0.5
    if shot == 'D1':
        x, y = m('cardA'); K.tag(x, y - 30, '자국을 적는 그림', 'gold', 30)
        if w < 0.30: bot('지붕 하나에, 그림 한 장')
        else: bot('밟은 곳만 하얗게 적는다', 'gold')
    if shot == 'D2':
        count(K, cards, 'red' if cards > 3 else 'white')
        if w < 0.26: bot('지붕마다 한 장씩 주면')
        elif w < 0.46: bot(f'지붕 {cards}개 = 그림 {cards}장')
        elif w < 0.80: bot('지붕이 늘수록 그림도 는다', 'red')
        else: bot('그런데 발표에 적힌 메모리는 2MB', 'gold')
    if shot == 'D3':
        count(K, cards, 'red' if cards > 3 else 'green')
        if flying:
            x, y = m('fly'); K.tag(x, y - 30, '걷어서 다음 지붕으로', 'cyan', 28); bot('멀어진 지붕의 그림은 걷어서', 'cyan')
        elif gone: bot('다음 지붕에 다시 쓴다', 'cyan')
        else: bot('가까운 지붕 둘에만 그림을 준다', 'green')
        if gone:
            x, y = m('roofA'); K.tag(x, y - 4, '자국도 사라진다', 'red', 26)
    if shot == 'D4':
        count(K, cards, 'green')
        if w >= 0.58: K.tag(492, 168, "자국을 저장했다 되살리기 = 발표의 '앞으로 할 일'", 'gold', 26)
        if flying:
            x, y = m('fly'); K.tag(x, y - 30, '걷어서 다음 지붕으로', 'cyan', 28)
        if gone:
            x, y = m('roofC'); K.tag(x, y - 4, '자국이 사라진다', 'red', 26)
        if v('fresh') > 0.5:
            x, y = m('roofA'); K.tag(x, y + 120, '아까의 자국은 없다', 'white', 26); bot('돌아온 지붕: 새 눈에 새 자국', 'green')
        elif gone: bot('떠난 지붕의 자국은 사라진다', 'red')
        else: bot('왔던 길을 되돌아가 보면')
