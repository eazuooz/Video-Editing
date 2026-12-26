"""Labels for 199. The strip shows the recorded buttons that Ep199.cs feeds into its fight; the push distance, hits and falls are read from that model, our own.
The two notes on the game footage are what Nintendo's support page tells players; it gives no reason, and the screen says so."""
WALKS = [[(30, 67), (112, 144), (187, 221)], [(163, 173), (201, 239), (263, 304)]]
PUNCH = [[67, 144, 221], [173, 239, 304]]
END = 360; X0, X1 = 168, 952; ROW = (170, 232)
def game(K, shot, t):
    if shot == 'G1' and t >= 2.6: K.tag(492, 70, '업데이트하면 못 틀 수도 있다', 'red', 42)
    if shot == 'P1':
        if t >= 0.6: K.tag(492, 70, '업데이트 전에 영상으로 바꿔 두기', 'yellow', 42)
        if t >= 3.4: K.tag(492, 130, '이유는 안내에 적혀 있지 않다', 'white', 30)
    if shot == 'G2' and t >= 0.8: K.tag(492, 70, '리플레이 = 버튼을 적은 악보', 'green', 42)
def strip(K, tick, recording):
    px = lambda k: X0 + (X1 - X0) * k / END; K.box(16, ROW[0] - 38, 968, ROW[1] + 38, 'grey', 2, 'ink')
    for i, (name, c) in enumerate((('나', 'mint'), ('상대', 'red'))):
        y = ROW[i]; K.text(92, y, name, c, 32, 0); K.line((X0, y), (X1, y), 'grey', 2)
        for a, b in WALKS[i]:
            e = min(b, tick) if recording else b
            if e - a < 3: continue
            live = a <= tick < b; K.box(px(a), y - 20, px(e), y + 20, 'white' if live else c, 4 if live else 2, 'navy')
            if e - a > 12: s = (px(a) + 10, y); q = (px(e) - 10, y); K.arrow(*((s, q) if i == 0 else (q, s)), c, 5, 13)
        for a in PUNCH[i]:
            if recording and tick < a: continue
            live = a <= tick < a + 22; K.box(px(a) + 1, y - 22, px(a + 22), y + 22, 'white' if live else 'gold', 4 if live else 2, 'gold'); K.text(px(a + 11), y, '주먹', 'ink', 21, 0)
    x = px(tick); K.line((x, ROW[0] - 36), (x, ROW[1] + 36), 'yellow', 4)
def rule(K, cm, c, head='규칙'):
    K.tag(492, 76, f'{head}: 맞으면 {cm:.0f}cm 밀린다', c, 38)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    w, tick, fell, push = v('w'), v('tick'), int(round(v('fell'))), v('push'); won = fell == 1; lost = fell == 0
    strip(K, tick, shot == 'D1')
    def names():
        for i, (s, c) in enumerate((('나', 'mint'), ('상대', 'red'))):
            if fell != i: x, y = m(f'body{i}'); K.tag(x, y, s, c, 26)
    names()
    if shot == 'D1':
        K.tag(492, 76, '저장하는 것: 누른 버튼과 시각', 'gold', 38)
        if won: bot('내가 이긴 판', 'green')
        else: bot('화면은 저장하지 않는다')
    if shot == 'D2':
        rule(K, 90, 'white')
        if won: bot('결과도 똑같다: 내가 이긴다', 'green')
        else:
            bot('적어 둔 버튼을 그대로 넣는다', 'gold')
            x, y = m('spot0'); K.tag(x, y + 34, '기록할 때의 자리', 'cyan', 24)
    if shot == 'D3':
        rule(K, push, 'white' if w < 0.12 else 'red', '규칙' if w < 0.12 else '업데이트')
        if tick >= 84:
            a, b, c = m('from'), m('to90'), m('to110'); K.arrow((a[0], a[1] + 8), (b[0], a[1] + 8), 'cyan', 6); K.tag(a[0] - 92, a[1] + 8, '원래 90cm', 'cyan', 28)
            K.arrow((a[0], a[1] + 56), (c[0], a[1] + 56), 'red', 6); K.tag(a[0] - 100, a[1] + 56, '이번 110cm', 'red', 28)
        if w < 0.12: bot('숫자 하나만 바꿔 보자')
        elif w < 0.36: bot('90cm → 110cm', 'red')
        else: bot('버튼 기록은 그대로', 'gold')
    if shot == 'D4':
        rule(K, 110, 'red', '업데이트')
        if v('miss') >= 1 and v('sinceMiss') < 10:
            a, b = m('gapA'), m('gapB'); K.tag((a[0] + b[0]) / 2, m('spot0')[1] + 40, '안 닿는다!', 'yellow', 36)
        if lost: bot('이긴 판이 진 판이 됐다', 'red')
        elif v('lands') >= 2: bot('같은 버튼인데, 내가 밀린다', 'red')
        elif v('miss') >= 1: bot('두 번째 주먹이 빗나간다', 'yellow')
        else: bot('버튼 기록은 그대로', 'gold')
    if shot == 'D5':
        rule(K, push, 'green' if w >= 0.14 else 'red', '옛 버전' if w >= 0.05 else '업데이트')
        if won: bot('결과도 돌아왔다', 'green')
        elif w < 0.18: bot('그때의 규칙을 불러온다', 'green')
        else: bot('같은 버튼 + 같은 규칙', 'gold')
