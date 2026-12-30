"""Labels for 10412."""
def game(K, shot, t):
    if shot == 'G1':
        if 0.35 < t < 2.95: K.arrow((756, 176), (606, 232), 'red', 10, 28); K.tag(822, 160, '좀비', 'red', 52)
        if 0.75 < t < 3.9: K.tag(492, 846, '벽은 없는데 앞이 막혔다', 'yellow', 44)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot in ('D1', 'D2'):
        x, y = p('zom'); K.text(x, y - 16, '좀비', 'red', 42, 6)
    if shot == 'D1':
        a, b = p('gapA'), p('gapB')
        if v('start'): K.arrow(a, b, 'green', 10, 26); K.arrow(b, a, 'green', 10, 26); K.tag(b[0] + 118, (a[1] + b[1]) / 2, '틈', 'green', 40)
        K.tag(492, 44, '넓은 방: 지나갈 틈이 있다', 'green', 46)
    if shot == 'D2':
        if v('moved'): x, y = p('neck'); K.tag(x + 10, y, '병목', 'red', 40)
        if v('eek'): x, y = p('cat'); K.text(x, y - 30, '으악!', 'red', 72, 9)
        if v('round'): K.tag(492, 44, '멀어도 빙 돌아간다', 'yellow', 46)
        elif v('moved'): K.tag(492, 44, '좁은 길: 틈이 없다', 'red', 46)
        else: K.tag(492, 44, '같은 좀비, 자리만 옮기면?', 'white', 46)
    if shot == 'D3':
        z = v('zombie'); K.bar(330, 780, 324, 34, v('hp'), 'green' if v('hp') > 0.9 else 'red', '체력')
        if v('bonk'): x, y = p('cat'); K.text(x + 40, y - 50, '쿵!', 'yellow', 100, 10)
        if z and v('bitten') and 0 < v('since') < 0.9: x, y = p('zom'); K.text(x, y - 40, '냠!', 'red', 100, 10)
        K.tag(492, 44, ('좀비: 위험하지만 지나갈 수는 있다' if z else '벽: 절대 못 지나간다'), 'mint' if z else 'white', 44)
