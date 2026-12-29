"""Labels for 10301. Positions in the game pictures were read off the trailer (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '통로 폭이 딱 몸 하나', 'yellow', 48)
    if shot == 'G2': K.tag(492, 846, '좁아서 더 아슬아슬', 'mint', 48)
def width(K, marks, n, color):
    (x0, y0), (x1, y1) = marks['wa'][:2], marks['wb'][:2]; x = min(x0, x1) - 74
    K.arrow((x, (y0 + y1) / 2), (x, y0 + 4), color, 7, 20); K.arrow((x, (y0 + y1) / 2), (x, y1 - 4), color, 7, 20)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); n = int(vals.get('n', 0)); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '통로 폭 = 몸 1개', 'cyan', 54)
        if say == 'try': x, y = at('cat'); K.text(x - 70, y - 36, '틈이…?', 'white', 42, 6)
        if say == 'stuck': K.tag(492, 864, '못 지나감!', 'red', 58)
    if shot == 'D2':
        K.tag(492, 44, '통로 폭 = 몸 2개', 'cyan', 54)
        for i in range(3):
            if vals.get('q%d' % i, 0): x, y = at('g%d' % i); K.text(x, y - 26, '어?', 'white', 44, 6)
        if say == 'pass': K.tag(492, 864, '비켜 간 유령 %d' % n, 'mint', 56)
    if shot == 'D3':
        K.tag(492, 44, '통로 폭 = 몸 3개', 'cyan', 54)
        K.tag(492, 864, '나란히 셋이 온다' if say == 'row' else '에워싸임!', 'yellow' if say == 'row' else 'red', 54)
    if shot == 'D4':
        for i, (s, c) in enumerate((('1개 = 막기', 'red'), ('2개 = 비켜 가기', 'mint'), ('3개 = 에워싸기', 'yellow'))):
            if n > i: x, y = at('l%d' % i); K.tag(min(x, 800), y, s, c, 42)
        K.tag(492, 868, '게임플레이 기준 치수 Gameplay Metrics', 'cyan', 40)
