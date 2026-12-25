"""Labels for 160: bead positions, spacing, contacts and the wound angle are read from the rope simulation in the scene."""
import math
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        pop = v('pop')
        if pop < 0.02: bot('그냥 밧줄 한 줄')
        elif pop < 1: bot('구슬을 실에 꿴 것처럼', 'yellow')
        else:
            for i in range(3, 8):
                a, b = m(f'b{i}'), m(f'b{i + 1}'); n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; nx, ny = (b[1] - a[1]) / n, -(b[0] - a[0]) / n
                if ny > 0: nx, ny = -nx, -ny
                p, q = (a[0] + nx * 48, a[1] + ny * 48), (b[0] + nx * 48, b[1] + ny * 48); K.line(p, q, 'cyan', 6)
                for e in (p, q): K.line((e[0] - nx * 13, e[1] - ny * 13), (e[0] + nx * 13, e[1] + ny * 13), 'cyan', 6)
            x, y = m('b5'); K.tag(492, min(y, m('b6')[1]) - 130, '모두 같은 간격', 'cyan', 42); bot('흔들려도 간격은 그대로', 'cyan')
    if shot == 'D2':
        if v('past') < -0.05: x, y = m('rail'); K.tag(x, y + 6, '통나무', 'ink', 38, 'white'); bot('위에서 내려놓으면?')
        elif v('past') < 0.24: bot('닿은 구슬은 밖으로 밀어낸다', 'green', 44)
        else: bot('턱! 걸렸다', 'green')
    if shot == 'D3':
        x, y = m('rail')
        if v('past') < -0.02: K.tag(x + 190, y + 60, '가는 난간', 'red', 40); K.line((x + 96, y + 40), (x + 18, y + 8), 'red', 6); bot('구슬만 검사하면?', 'yellow')
        elif v('past') < 0.24: K.ring(x, y, 62, 'red', 7); K.tag(x, 190, '닿은 구슬이 없다!', 'red', 44); bot('구슬 사이로 빠져나간다', 'red')
        else: bot('난간을 그대로 통과!', 'red')
    if shot == 'D4':
        x, y = m('rail')
        if v('past') < -0.02: K.tag(x + 190, y + 60, '같은 난간', 'red', 40); K.line((x + 96, y + 40), (x + 18, y + 8), 'red', 6); bot('이번엔 실까지 검사하면?', 'yellow')
        elif v('on') > 0.5 and v('slow') > 0.3: x, y = m('near'); K.tag(x, y + 196, '실이 닿은 곳', 'yellow', 42); K.line((x, y + 166), (x, y + 18), 'yellow', 6); bot('양쪽 구슬을 같이 밀어낸다', 'green', 44)
        else: bot('같은 난간에 턱! 걸렸다', 'green') if v('since') > 0.1 else bot('이번엔 실까지 검사하면?', 'yellow')
    if shot == 'D5':
        x, y = m('tree'); deg = v('deg')
        if v('pull') > 0.02: bot('감긴 줄이 버텨서 차가 올라온다', 'green', 44)
        elif v('hooked') > 0.5: bot('고리를 줄에 걸면 끝!', 'yellow')
        else: bot(f"검사는 1초에 {int(round(v('checks') / 1000)) * 1000:,}번(우리 모형)", 'white', 42)
        if deg > 25: K.tag(x + 14, y - 40, f'감긴 각도 {deg:.0f}도', 'green', 42)
