"""Labels for 131: candidate counts on an 8x6 grid of road tiles; every number is read from our own solver."""
TILES = [0, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15]
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 54)
    for i in range(48):
        n = int(v(f'n{i}'))
        if n > 0: x, y = at(f'c{i}'); K.text(x, y, str(n), 'white' if n == 12 else 'mint' if n == 1 else 'yellow', 38 if n == 12 else 48, 3)
    f2 = int(v('vF2')); kc = int(v('kc'))
    if v('vPanel'):
        K.line(at('mFn'), at('mBoard'), 'yellow', 4, (12, 8)); x, y = at('mCap'); K.tag(x, y - 24, '노란 칸의', 'yellow', 34); K.tag(x, y + 24, f'후보 {f2}개', 'yellow', 38)
    if shot == 'D1': top('빈칸마다 후보가 12개!')
    if shot == 'D2':
        top('규칙: 길 끝끼리 이어져야 해요')
        if v('vPin'): x, y = at('mEdge'); K.ring(x, y, 30, 'yellow', 6)
        if v('vChk'):
            for j in range(12):
                x, y = at(f'p{j}')
                if TILES[j] & 8: K.ring(x, y, 40, 'mint', 6)
                else: K.line((x - 20, y - 20), (x + 20, y + 20), 'red', 8); K.line((x - 20, y + 20), (x + 20, y - 20), 'red', 8)
    if shot == 'D3': top(f'안 맞는 후보 지우기: 12 → {f2}' if kc >= 1 else '한 칸을 정하면…', 'mint' if kc >= 1 else 'yellow')
    if shot == 'D4': top(f'주변이 정해질수록: 7 → {f2}' if f2 < 7 else '주변이 더 정해지면…', 'mint' if f2 < 7 else 'yellow')
    if shot == 'D5': top('하나 남으면 저절로 결정!' if v('vAuto') else '후보가 하나만 남았어요', 'mint' if v('vAuto') else 'yellow')
    if shot == 'D6': d = int(v('vDone')); top('규칙만으로 지도 완성!' if d >= 48 else f'적은 칸부터 반복!  {d}/48', 'mint' if d >= 48 else 'yellow')
    if shot == 'D7': b = int(v('vBad')); top(f'길이 끊긴 곳 {b}군데!' if b else '규칙 없이 아무거나 놓으면…', 'red' if b else 'yellow')
def game(K, shot, t):
    if shot == 'G1' and t > 1.5: K.tag(492, 96, '지붕이 뾰족탑으로!', 'yellow', 56)
    if shot == 'P1' and t > 1.1: K.tag(492, 96, '지붕끼리 이어졌다!', 'mint', 54)
    if shot == 'G2' and t > 0.5: K.tag(492, 96, 'Wave Function Collapse', 'yellow', 50)
