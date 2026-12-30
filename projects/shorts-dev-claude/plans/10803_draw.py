"""Labels for 10803. The gauge shows the time from "seen" to "hit" measured in the simulation of the scene; the frames on the footage follow the opponent."""
IN = {'G1': 144.12, 'G2': 332.62}
FOE = {'G1': [(144.12, 660, 760), (144.45, 560, 760), (144.73, 490, 760), (145.0, 390, 760), (146.05, 390, 760), (146.33, 390, 690), (146.87, 390, 585), (147.2, 390, 550), (149, 390, 550)],
       'G2': [(332.62, 829, 450), (333.7, 829, 450), (333.95, 767, 450), (334.4, 665, 450), (334.85, 577, 450), (339, 577, 450)]}
def at(keys, q):
    for (a, x, y), (b, z, w) in zip(keys, keys[1:]):
        if q <= b: k = max(0, (q - a) / (b - a)); return x + (z - x) * k, y + (w - y) * k
    return keys[-1][1:]
def frame(K, x, y): K.box(x - 70, y - 70, x + 70, y + 70, 'ink', 18, None); K.box(x - 65, y - 65, x + 65, y + 65, 'yellow', 9, None)
def game(K, shot, t):
    q = IN[shot] + t; x, y = at(FOE[shot], q)
    if shot == 'G1':
        K.tag(492, 60, '숲을 지나는데…' if q < 144.95 else '앗, 눈이 마주쳤다!' if q < 146.1 else '한 칸씩 걸어온다…', 'yellow' if 144.95 <= q < 146.1 else 'white', 54)
        if q > 144.95: frame(K, x, y)
    if shot == 'G2':
        K.tag(492, 60, '1  먼저 보이고' if q < 333.8 else '2  다가오고' if q < 334.75 else '3  그다음이 대결!', 'white' if q < 334.75 else 'yellow', 56)
        if q < 334.95: frame(K, x, y)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); a, b = p('crab'); fx, fy = p('face'); one = shot == 'D1'; seen, hit = v('seen'), v('hit')
    K.tag(492, 46, '바위 바로 뒤에 선 게' if one else '저 멀리 앞에 선 게', 'white', 50)
    if one:
        if t < seen - 0.05: K.text(clamp(a + 150, 190), b - 30, '숨어 있는 게', 'yellow', 58, 10)
        if seen <= t < hit: K.text(clamp(x, 80), y - 30, '!', 'yellow', 120, 14)
        if hit <= t < hit + 0.5: K.text(clamp(fx, 120), fy - 130, '퍽!', 'red', 140 if t < hit + 0.1 else 120, 16)
        if t > hit + 0.62: K.text(clamp(x + 60, 235), y - 96, '방금 뭐였지…?', 'white', 66, 11)
    else:
        if v('mvb') + 0.15 < t < v('tin') + 0.2: K.text(clamp(a - 40, 170), b - 34, '슉! 슉!', 'white', 58, 10)
        if 0.95 < t < v('mvb'): K.text(clamp(a, 150), max(130, b - 40), '폴짝~!', 'yellow', 70, 11)
        if seen <= t < seen + 0.75: K.text(clamp(x + 40, 250), y - 40, '어? 게가 온다!', 'yellow', 66 if t > seen + 0.1 else 76, 11)
        if seen + 0.85 < t < hit: K.text(clamp(x + 30, 190), y - 60, '우산 딱!', 'white', 72, 12)
        if hit <= t < hit + 0.5: K.text(clamp(fx + 30, 120), fy - 190, '팡!', 'yellow', 130 if t < hit + 0.1 else 112, 15)
        if t > hit + 0.7: K.text(clamp(x + 300, 170), y - 60, '막았다!', 'green', 104 if t < hit + 0.8 else 92, 13)
    got = seen >= 0 and t >= seen; e = max(0, min(t, hit) - seen) if got else 0; c = 'red' if one else 'green'
    K.box(30, 778 if not one else 796, 954, 898, 'navy', 4, 'ink'); K.text(168, 850, '발견→공격', 'white', 44, 3); K.box(310, 828, 774, 872, 'grey', 3, 'navy')
    if e > 0: K.box(314, 832, 314 + 456 * min(1, e / 2.0), 868, c, 1, c)
    if not one: K.line((375, 822), (375, 878), 'red', 7, None); K.text(375, 802, '아까', 'red', 36, 2)
    K.text(866, 850, '%.1f초' % e if got else '…', c if got else 'grey', 56, 3)
