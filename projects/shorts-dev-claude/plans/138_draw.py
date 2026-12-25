"""Labels for 138: the number of tangled spots is counted from the lines on screen."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1': bot(['땅마다 깃발 하나', '가까운 깃발의 색으로 칠하기', '경계는 모두 반듯한 선'][int(v('phase'))], ['white', 'mint', 'red'][int(v('phase'))], 46)
    if shot == 'D2':
        n = int(round(v('nx')))
        for i in range(60):
            if f'x{i}' in marks: x, y = m(f'x{i}'); K.ring(x, y, 24, 'red', 6)
        bot(f'엉킨 곳 {n}곳', 'red' if n else 'white', 52)
    if shot == 'D3':
        p = int(v('phase'))
        if p in (1, 2):
            for k in ('pa', 'pb'): x, y = m(k); K.tag(x, y + (-52 if k == 'pa' else 56), '끝 점', 'yellow', 34)
        if p == 2:
            for k in ('fa', 'fb'): x, y = m(k); K.tag(x, y - 30, '깃발', 'mint', 34)
        bot(['경계선 하나를 골라서', '양 끝 점 둘', '깃발 둘까지 이으면 울타리', '모든 선에 울타리 하나씩'][p], 'mint' if p >= 2 else 'white', 46)
    if shot == 'D4':
        n = int(v('n'))
        if 'mid' in marks and n < 1: x, y = m('mid'); K.tag(x, y - 62, '가운데 점', 'yellow', 36)
        bot('울타리 안에서만 옮긴다' if n < 1 else f'나누고 옮기기 {n}번째', 'mint' if n < 1 else 'yellow', 48)
    if shot == 'D5': bot(['울타리 안에서 흔들기: ', '더 세게 흔들어도: ', '울타리 안에서 흔들기: ', '자연스러운 경계, '][int(v('open'))] + f'엉킨 곳 {int(round(v("nx")))}곳', 'mint', 46)
def game(K, shot, t):
    if shot == 'G1' and 1.7 <= t <= 3.6: K.arrow((800, 368), (842, 566), 'yellow'); K.tag(770, 330, '땅과 땅의 경계', 'yellow', 44)
    if shot == 'P1' and 0.4 <= t <= 2.8: K.arrow((720, 292), (668, 412), 'yellow'); K.tag(730, 254, '자로 그은 선이 아니다', 'yellow', 42)
