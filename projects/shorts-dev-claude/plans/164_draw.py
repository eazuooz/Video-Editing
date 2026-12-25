"""Labels for 164: spilled soup, tilt, cart shake and arm angle are read from the models in the scene."""
def game(K, shot, t):
    if shot == 'G1' and 1.15 < t < 2.6:
        for x in (437, 648): K.ring(x, 290, 58, 'yellow', 8)
        K.tag(560, 150, '여기가 냄비!', 'yellow', 46)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        if v('lost') > 1: bot(f"국물이 {v('lost'):.0f}% 쏟아졌다!", 'red', 50)
        elif v('tip') > 1: bot(f"땅이 {v('tip'):.0f}도 기울었다", 'yellow')
        else: bot('비탈에 냄비를 놓으면?')
    if shot == 'D2':
        w = v('wide')
        if w < 0.05 and v('tip') > 23:
            a, b = m('rl'), m('rr'); K.line(a, b, 'cyan', 6, (18, 12)); K.tag(b[0] + 96, b[1] - 34, '냄비는 수평', 'cyan', 36)
            a, b = m('gl'), m('gr'); K.line(a, b, 'yellow', 6, (18, 12)); K.tag(a[0] + 60, a[1] + 96, '받침은 비탈대로', 'yellow', 36)
            x, y = m('ball'); K.ring(x, y, 44, 'white', 6); K.tag(x + 250, y + 44, '관절', 'ink', 40, 'white'); K.line((x + 196, y + 38), (x + 46, y + 8), 'white', 6)
        if w > 0.95:
            for i in range(3): x, y = m(f'p{i}'); K.tag(x, y - 26, f"{v(f's{i}'):.0f}도" if v(f's{i}') > 1 else '평지', 'yellow', 38)
            bot('비탈마다 달라도, 냄비는 모두 수평!', 'green', 44)
        else: bot('쏟아진 국물 0%', 'green') if v('tip') > 23 else bot('같은 비탈, 이번엔 관절이 있다')
    if shot == 'D3':
        x, y = m('ball')
        if v('wag') > 0.5: K.ring(x, y, 60, 'yellow', 7); K.tag(x + 30, y + 190, f"관절이 {v('deg'):.0f}도 꺾인다", 'yellow', 42); bot('붙인 물건이 까딱까딱 움직인다', 'green', 44)
        else: bot('② 반대쪽에 막대를 척!' if v('b') > 0.05 else '① 바닥에 상자를 척!' if v('a') > 0.05 else '냄비를 옆으로 눕히고…')
    if shot == 'D4':
        x, y = m('hard'); K.tag(816, y + 6, '딱 고정', 'red', 42); K.tag(816, y + 64, f"{v('sh'):.0f}cm 출렁", 'red', 42); x, y = m('soft'); K.tag(816, y + 40, '냄비 관절', 'green', 42); K.tag(816, y + 98, f"{v('ss'):.0f}cm만 출렁", 'green', 42); bot('같은 길, 같은 속도로 달리면')
    if shot == 'D5':
        x, y = m('head'); K.tag(x + 250, y - 6, f"팔이 처진 각도 {v('lift'):.0f}도", 'yellow', 36)
        if v('hits') > 0: bot('팔이 저절로 들려 휙!', 'green')
        elif v('lift') < 45: bot('몸통만 돌렸는데, 팔이 올라간다', 'yellow', 44)
        else: bot('가만히 있으면 팔은 축')
