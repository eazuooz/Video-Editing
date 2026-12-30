"""11202 (level design 12.02) labels: the busy hub in the trailer, counted meetings in two layouts of the same town, the bored ghost, the jam in the tight lane."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    if shot == 'G1' and t >= 0.3: K.text(492, 806, '고기 파티?', 'gold', int(60 + 34 * pop(t, 0.3)), 7)
    if shot == 'G2' and t >= 0.1: K.text(492, 806, '바글바글', 'white', int(60 + 36 * pop(t, 0.1)), 7)
    if shot == 'G3':
        for i, (s, x, a) in enumerate((('대장간', 250, 0.08), ('바로 옆에…', 700, 0.95))):
            if t >= a and i == 0: K.text(492, 806, s, 'cyan', int(60 + 34 * pop(t, a)), 7)
    if shot == 'G4' and t >= 0.05: K.text(492, 806, '통 볼링!', 'yellow', int(60 + 34 * pop(t, 0.05)), 7)
    if shot == 'G5' and t >= 0.05: K.text(492, 806, '팔씨름!', 'gold', int(60 + 40 * pop(t, 0.05)), 7)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=54): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    if shot in ('D1', 'D2'):
        n = int(v('cnt')); low('같은 가게 4곳', f'마주침 {n}번', 'yellow' if n else 'red', 64, 50)
        if shot == 'D1':
            if t >= 2.15: x, y = p('ghost'); K.text(clamp(x, 160), y - 26, '심심해…', 'white', int(40 + 30 * pop(t, 2.15)), 6)
        else:
            if 0 < t - v('last') < 0.6 and n: x, y = p('meet'); K.text(clamp(x, 110), max(130, y - 40), '안녕!', 'white', int(44 + 26 * pop(t, v('last'))), 6)
            if t >= v('gx') + 0.1: x, y = p('ghost'); K.text(clamp(x - 20, 190), y - 22, '이사 가야지…', 'cyan', int(34 + 22 * pop(t, v('gx') + 0.1)), 6)
    else:
        op = v('op')
        if t < op: low('너무 좁으면', '꽉 막혀요!', 'red', 64)
        else: low('지나갈 자리', '남겨 두기!', 'green', 64)
        x, y = p('top')
        if 0.25 <= t < op: K.text(x, 118, '꽉!!', 'gold', int(70 + 46 * pop(t, 0.25)), 8)
        if t >= op + 0.6: K.text(x, 150, '휴~ 살았다', 'white', int(46 + 30 * pop(t, op + 0.6)), 7)
