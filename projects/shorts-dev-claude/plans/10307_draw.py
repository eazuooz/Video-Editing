"""Labels for 10307. Positions in the game maps were read off the trailers (stage pixels, source seconds)."""
NAMES = ['모닥불', '싸움', '싸움', '싸움', '보스']
def game(K, shot, t):
    if shot == 'G1':
        a = 13.30 + t
        if a < 14.42: K.tag(492, 846, '모닥불에서 준비', 'yellow', 50)
        elif a < 15.70: K.ring(252, 611, 44, 'red', 8); K.tag(110, 611, '모닥불', 'red', 42); K.tag(520, 200, '보스', 'yellow', 52); K.tag(492, 846, '1~3막은 늘 이 순서', 'white', 46)
        else: K.tag(492, 846, '바로 보스전!', 'yellow', 50)
    if shot == 'G2' and 9.77 + t < 11.64: K.tag(492, 846, '갈 길을 미리 그려 본다', 'cyan', 48)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); hp = int(v('hp')); x, y, ok = marks['cat']; full = v('full')
    if shot != 'D2' or full < 0.4: K.text(x, y, '♥' * hp + '♡' * (4 - hp), 'red', round(46 - 8 * full), 5)
    if shot == 'D1':
        n = int(v('floor')); K.tag(492, 44, '싸우면 하트 하나씩', 'yellow', 50)
        K.tag(492, 864, '보스 앞에서 하트가 끝!' if v('ko') else '1층  모닥불 (아직 하트 가득)' if n == 0 else f'{n + 1}층  {NAMES[n]}', 'red' if v('ko') else 'white', 50)
    if shot != 'D1' and full > 0.85:
        for i in range(5):
            x, y, ok = marks[f'r{i}']
            if i and abs(y - marks['r0'][1]) < 60: continue  # the moving campfire room passes this label
            lit = shot == 'D2' and i in (1, 2, 3) and v(f'f{i}'); K.tag(x, y, NAMES[i], 'red' if lit else 'yellow' if i == 0 else 'white', 46 if lit else 40)
        if shot == 'D2':
            K.tag(492, 864, '페이싱 Pacing: 싸움과 쉼의 흐름', 'cyan', 46)
            if v('f3'):
                a, b = marks['b0'], marks['b1']; K.line((a[0], a[1]), (b[0], b[1]), 'red', 9, None); K.line((a[0] - 22, a[1]), (a[0], a[1]), 'red', 9, None); K.line((b[0] - 22, b[1]), (b[0], b[1]), 'red', 9, None); K.tag(a[0] + 88, (a[1] + b[1]) / 2, '3연속', 'red', 44)
    if shot in ('D3', 'D4'): K.tag(492, 44, f'하트 {hp}개 남기고 승리!' if v('won') else '방은 그대로, 모닥불만 이동', 'mint' if v('won') else 'yellow', 50)
