"""Labels and the time bar for 10413. One unit of time is 56 px; the numbers are the constants of Ep10413.cs."""
def game(K, shot, t):
    if shot == 'G2':
        if t < 1.33: K.tag(300, 846, '아직 시계가 없다', 'yellow', 46)
        elif t < 3.6: K.box(186, 4, 372, 66, 'gold', 8); K.tag(280, 116, '시계 시작', 'gold', 46)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    X0, X1, PX, T, B = 270, 830, 56, 690, 772
    talk, solved, el = v('talk'), v('solved'), v('elapsed')
    K.box(X0, T, X1, B, 'white', 6)
    def seg(a, b, color, s):
        if b - a > 2: K.box(a, T, b, B, color, 4, color)
        if s and b - a > (118 if len(s) < 4 else 186): K.text((a + b) / 2, (T + B) / 2, s, 'white', 44, 6)
    if shot == 'D1': seg(X0, X0 + talk * PX, 'gold', '설명'); seg(X0 + 4.5 * PX, X0 + 4.5 * PX + solved * PX, 'green', '문제 풀기')
    else:
        seg(X0 - talk * PX, X0, 'gold', '설명'); seg(X0, X0 + solved * PX, 'green', '문제 풀기')
        if shot == 'D3' and v('snap') > 0.1: K.box(846, T, 972, B, 'cyan', 4, 'cyan'); K.text(909, (T + B) / 2, '사진', 'white', 44, 6)
    K.line((X0, T - 46), (X0, B + 14), 'white', 8); K.tag(X0, T - 62, '시계 시작', 'white', 36)
    K.text((X0 + X1) / 2, B + 44, '제한 시간', 'white', 38, 6)
    if shot != 'D1': K.text(140, B + 44, '문 앞', 'gold', 38, 6)
    x, y = p('exitS'); K.text(x, y, '출구', 'white', 40, 5)
    if v('talking'): x, y = p('bub'); K.tag(min(max(x, 250), 734), y, '규칙은 이거고, 열쇠는…', 'gold', 40)
    if shot == 'D1': K.tag(492, 44, '설명도 제한 시간을 쓴다', 'red' if v('over') else 'white', 46)
    if shot == 'D2': K.tag(492, 44, '제한 시간은 문제에만 쓴다', 'green' if v('won') else 'white', 46)
    if v('ready'): x, y = p('clk'); K.tag(x, y - 6, '시계는 그대로', 'yellow', 40)
    if v('over'): x, y = p('clk'); K.text(x, y + 100, '땡!', 'red', 120, 12); K.text(918, (T + B) / 2, '부족', 'red', 44, 6)
    if v('won'): K.text(806, 196, '탈출!', 'green', 88, 10); K.text(746, (T + B) / 2, '남음', 'white', 42, 6)
    if shot == 'D3':
        K.text(909, B + 44, '나온 뒤', 'cyan', 38, 6)
        if 0 < v('snap') < 0.75: K.text(300, 210, '찰칵!', 'yellow', 100, 11)
        if v('allg'): K.box(10, T - 18, 980, B + 76, 'yellow', 7); K.tag(492, 44, '경험 블리드: 방 밖도 게임이다', 'yellow', 48)
        else: K.tag(492, 44, '나온 뒤에도 남는 것', 'white', 46)
