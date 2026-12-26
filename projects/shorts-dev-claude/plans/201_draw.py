"""Labels for 201. Crystal counts, busy stretches and the number of robots are read from Ep201.cs, our own model (travel 0.8 s each way, digging 0.8 s).
'One worker at a time' and '2-3 workers per mineral patch' are from Blizzard's StarCraft II guide."""
X0, X1 = 250, 950
def strip(K, vals, y, seg, a, b, name):
    v = lambda k: vals.get(k, 0); K.box(16, y - 26, 968, y + 26, 'grey', 2, 'ink'); K.text(130, y, name, 'cyan', 28)
    K.line((X0, y), (X1, y), 'grey', 3, (8, 8))
    for i in range(int(v(seg))): p = X0 + (X1 - X0) * v(f'{a}{i}'); q = X0 + (X1 - X0) * v(f'{b}{i}'); K.box(p + 1, y - 17, max(p + 4, q - 1), y + 17, 'mint', 0, 'mint')
def game(K, shot, t):
    if shot == 'G1' and t >= 1.2: K.tag(492, 70, '일꾼 두 배 = 수입 두 배?', 'yellow', 42)
    if shot == 'P1':
        if t < 2.2: K.tag(492, 70, '한 덩이에 한 번에 한 명', 'gold', 42)
        else: K.tag(492, 70, '블리자드 안내: 덩이마다 2~3명', 'green', 42)
    if shot == 'G2' and t >= 0.6: K.tag(492, 852, '늘려야 할 것은 캘 자리', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; w = v('w'); n = int(v('joined')); inc = [0] + [int(v(f'inc{i}')) for i in range(1, 7)]
    bot = lambda s, c='white': K.tag(492, 852, s, c, 42)
    two = shot == 'D4'
    strip(K, vals, 50, 'segA', 'a', 'b', '캐는 시간')
    if two and v('split'): strip(K, vals, 112, 'segB', 'c', 'd', '새 기지')
    for i in range(6):
        if v(f'st{i}') == 2: x, y = m(f'bot{i}'); K.tag(x, y, '대기', 'red', 26)
    if not two and n:
        for i in range(1, 7):
            x = 330 + 54 * (i - 1); h = inc[i] * 1.35; y0 = 262
            if i <= n: K.box(x, y0 - h, x + 40, y0, 'grey', 0, 'red' if i > 3 else 'green')
            K.text(x + 20, y0 + 18, str(i), 'white' if i <= n else 'grey', 24)
        K.text(230, 200, f'일꾼 {n}대', 'white', 34); K.text(230, 240, '1분 수입', 'grey', 26); K.text(770, 215, f'{inc[n]}개', 'red' if n > 3 else 'green', 52)
    if shot == 'D1':
        if t < 2.0: bot('한 번에 하나만 캘 수 있다', 'gold')
        else: bot('나르는 동안 광물은 논다')
    if shot == 'D2':
        if n < 2: bot('한 대가 나르는 사이에')
        elif n < 3: bot('빈 시간에 둘째가 캔다', 'gold')
        else: bot('셋이면 쉴 틈이 없다', 'green')
    if shot == 'D3':
        if n <= 3: bot('빈 시간이 이미 없다')
        else: bot('넷째부터는 줄만 선다', 'red')
    if two:
        a, b = inc[6], 2 * inc[3]
        if not v('split'): K.tag(492, 176, f'6대를 한 곳에: 1분에 {a}개', 'red', 38); bot('줄 서던 셋을')
        elif not v('splitDone'): K.tag(492, 176, '새 기지로 이사', 'gold', 38); bot('새 광물로 옮기면', 'gold')
        else: K.tag(492, 176, f'3대씩 두 곳에: 1분에 {b}개', 'green', 38); bot('같은 6대로 두 배', 'green')
