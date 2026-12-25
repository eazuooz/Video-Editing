"""Labels for 146: line thickness is counted in cells on the printed picture."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        p = int(v('phase')); moved = v('moved') > 0
        if v('moved') > 0.6: x, y = m('arr'); K.arrow((x + 34, y + 34), (x - 34, y - 34), 'yellow', 8, 24); K.tag(x - 40, y + 78, '한 칸', 'yellow', 40)
        bot('왼쪽 위로 딱 한 칸(1픽셀)' if moved else ('원래 그림' if p == 0 else '새까맣게 칠하고'), 'yellow' if moved else 'white')
    if shot == 'D2':
        if v('moved') > 0.6: x, y = m('arr'); K.arrow((x - 34, y - 34), (x + 34, y + 34), 'yellow', 8, 24); K.tag(x + 40, y - 74, '한 칸', 'yellow', 40)
        bot('오른쪽 아래로 딱 한 칸(1픽셀)' if v('phase') > 0.5 else '까만 그림을 또 한 장', 'yellow' if v('phase') > 0.5 else 'white')
    if shot == 'D3':
        if v('open') > 0.85:
            x, y = m('ta'); K.tag(x, y - 36, '까망', 'white', 36); x, y = m('tb'); K.tag(x, y - 36, '까망', 'white', 36)
            if v('k') > 0.97: x, y = m('tc'); K.tag(x, y - 36, '진짜 색', 'yellow', 36)
        bot(['뒤에는 까만 그림 두 장', '맨 앞에 진짜 색 그림', '삐져나온 까만색 = 테두리(외곽선)'][int(v('phase'))], ['white', 'white', 'yellow'][int(v('phase'))])
    if shot == 'D4':
        x, y = m('ln'); K.tag(x, y, f"가까운 사람: {v('tn'):.0f}칸", 'yellow', 36); x, y = m('ld'); K.tag(x, y, f"달리는 사람: {v('td'):.0f}칸", 'yellow', 36)
        bot('가까워도, 멀어도 선은 한 칸', 'mint')
    if shot == 'D5':
        n = int(v('done')); x, y = m('mt'); K.tag(x, y - 10, '자리 계산 1번', 'mint', 40)
        if n: x, y = m('pt'); K.tag(x, y, f'찍기 {n}번', 'yellow', 48)
        bot('점마다 찍힐 자리를 계산' if v('calc') < 1 else ('계산 1번 + 찍기 3번' if n == 3 else '같은 도장으로 찍기만 되풀이'), 'mint' if v('calc') < 1 or n == 3 else 'white')
def game(K, shot, t):
    if shot == 'G1' and 0.5 <= t <= 2.7: K.tag(790, 838, '검은 선', 'yellow', 46); K.arrow((706, 838), (606, 838), 'red', 9, 26)
    if shot == 'P1' and 0.4 <= t <= 2.6: K.tag(112, 520, '검은 선', 'yellow', 42); K.arrow((150, 556), (228, 622), 'red', 8, 24)
