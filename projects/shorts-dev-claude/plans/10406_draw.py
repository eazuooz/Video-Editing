"""Labels for 10406."""
def game(K, shot, t): pass
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    for i, n in zip((1, 2, 3, 4), '1238'):
        if v(f'v{i}'): x, y = p(f's{i}'); K.text(x, y + 3, n, 'ink', 50 if n == '8' else 38, 0)
    if True:
        x, y = p('big'); K.text(x, y, '?', 'white', 58, 6)
    if shot == 'D1':
        K.tag(492, 44, '우리 예시: 문의 숫자 = 필요한 별', 'cyan', 44)
        if v('hitdoor'): x, y = p('cat'); K.tag(x + 118, y + 40, '쿵!', 'red', 60)
        K.tag(492, 864, '별 0개 → 갈 수 있는 방 1개', 'yellow', 48)
    if shot == 'D2':
        K.tag(492, 44, f"별 {int(v('stars'))}개 → 갈 수 있는 방 {int(v('rooms'))}개", 'yellow', 48)
        if v('same'): K.tag(492, 864, '바뀐 벽: 0개', 'mint', 52)
    if shot == 'D3':
        K.tag(492, 44, '허브 Hub: 자꾸 돌아오는 중심', 'cyan', 48)
        if v('wonder'):
            x, y = p('cat')
            for dx, dy, sz in ((-78, 14, 60), (70, -4, 74), (112, 62, 52)): K.text(x + dx, y + dy, '?', 'yellow', sz, 7)
        if v('pass'): K.tag(492, 864, f"큰 문 앞을 지난 횟수: {int(v('pass'))}번", 'yellow', 48)
