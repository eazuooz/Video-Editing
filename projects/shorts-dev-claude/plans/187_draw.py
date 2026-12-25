"""Labels for 187: health, number of pieces and the moment of the swap are read from our own model. Words on the footage are editorial guides, not game data."""
import math
def hpbar(K, x, y, hp):
    w = 250; K.box(x - w / 2 - 6, y - 24, x + w / 2 + 6, y + 24, 'white', 4, 'ink'); c = 'green' if hp > 20 else 'yellow' if hp > 0 else 'red'
    if hp > 0: K.box(x - w / 2, y - 16, x - w / 2 + w * hp / 30, y + 16, c, 0, c)
    K.tag(x, y - 58, f'체력 {hp:.0f}', c, 40)
def game(K, shot, t):
    return
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z); top = m('top'); c = m('c'); live = int(v('live'))
    if shot in ('D1', 'D2', 'D3', 'D4'): bx, by = m('bench'); K.tag(bx, by + 26, '미리 만들어 둔 조각', 'yellow', 34)
    if shot == 'D1':
        hpbar(K, top[0], top[1] - 40, v('hp')); bot('금 하나 없는 통짜 모형 1개', 'white', 44)
    if shot == 'D2':
        if v('crate') > 0.5: hpbar(K, top[0], top[1] - 40, v('hp')); bot('체력이 0이 되는 순간…', 'red' if v('hp') <= 0 else 'white', 46)
        else: K.tag(c[0], c[1] - 150, '상자 삭제!', 'red', 50); bot('상자를 통째로 지운다', 'red', 48)
    if shot == 'D3':
        for i in range(live):
            a, b = m(f's{i}'), m(f'p{i}'); K.line(a, b, 'gold', 3, (10, 8))
        if live == 0: K.tag(c[0], c[1] - 150, '빈자리', 'white', 40)
        bot(f'그 자리에 조각 {live}개를 꺼내 놓는다' if live else '상자가 있던 빈자리에…', 'green' if live == 9 else 'yellow' if live else 'white', 44)
    if shot == 'D4':
        if v('go') < 0:
            for i in range(9):
                p = m(f'p{i}'); d = (p[0] - c[0], p[1] - c[1]); n = math.hypot(*d) or 1; k = 62 / n; K.arrow((p[0] + d[0] * k * 0.3, p[1] + d[1] * k * 0.3), (p[0] + d[0] * k * 1.5, p[1] + d[1] * k * 1.5), 'orange', 7, 20)
            bot('조각마다 바깥으로 미는 힘', 'orange', 46)
        else: bot('와장창! 부서진 것처럼 보인다', 'green', 46)
    if shot == 'D5':
        if v('wait') < 1: bot('조각은 잠깐 남아 있다가…', 'white', 46)
        else: bot(f'남은 조각 {live}개' if live else '조각 0개, 깨끗이 정리', 'yellow' if live else 'green', 48)
