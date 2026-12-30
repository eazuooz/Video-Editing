"""Labels for 10901. G1/G2 show the couple and the torn magnet, D1/D2 compare the same store with a door that opens by itself and one that has to be held, G3 follows both halves to the other colour."""
IN = {'G1': 102.28, 'G2': 83.98, 'G3': 88.08}
def track(keys, q):
    if q <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if q <= b[0]: k = (q - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
MAY = [(88.07, 480, 900), (88.5, 480, 885), (88.7, 480, 960), (88.9, 450, 930), (89.1, 420, 690), (89.3, 398, 600), (89.5, 335, 545), (89.7, 412, 385), (90.1, 456, 385), (90.4, 490, 360), (90.8, 529, 300), (91.2, 550, 299), (91.8, 555, 299)]
CODY = [(88.07, 1440, 770), (88.9, 1433, 731), (89.3, 1436, 690), (89.5, 1436, 625), (89.7, 1433, 580), (89.9, 1440, 620), (90.1, 1457, 700), (90.3, 1436, 690), (90.5, 1440, 715), (90.63, 1432, 728), (90.72, 1414, 690), (90.8, 1432, 565), (90.9, 1365, 454), (91.0, 1357, 273), (91.2, 1320, 180), (91.4, 1302, 284), (91.6, 1297, 297), (91.8, 1262, 312)]
BLUE, RED = '#6cc4ff', '#ff7b7b'
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        if q >= 102.8: K.text(858, 150, '흥!', 'yellow', 92, 14)
        K.tag(492, 40, '사이가 틀어진 부부', 'white', 50)
    elif shot == 'G2':
        if 85.3 <= q < 85.62: K.text(505, 690, '쩌억!', 'yellow', 140, 17)
        if 85.62 <= q < 86.14: K.text(250, 800, '파란 반쪽', BLUE, 66, 11); K.text(806, 800, '빨간 반쪽', RED, 66, 11)
        K.tag(492, 60, '자석을 반으로 쭉!', 'white', 54)
    else:
        S = lambda p: ((p[0] - 160) * 0.615, 122 + p[1] * 0.615); a, b = S(track(MAY, q)), S(track(CODY, q))
        if q < 89.45: K.ring(a[0], a[1], 62, 'ink', 15); K.ring(a[0], a[1], 62, BLUE, 8)
        else: K.text(a[0] + 128, a[1] + 62, '딱!', 'yellow', 84, 13)
        if q < 90.95: K.ring(b[0], b[1], 62, 'ink', 15); K.ring(b[0], b[1], 62, RED, 8)
        else: K.text(b[0] + 118, b[1] + 78, '딱!', 'yellow', 84, 13)
        K.text(246, 846, '파란 반쪽', BLUE, 60, 8); K.text(738, 846, '빨간 반쪽', RED, 60, 8); K.tag(492, 56, '각자 반대 색에 붙는다', 'white', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; tx, ty, tz, tw, tv = (v(k) for k in ('tx', 'ty', 'tz', 'tw', 'tv')); hx, hy = p('hero'); ax, ay = p('pal'); sx, sy = p('sign'); gx, gy = p('gate'); fx, fy = p('food')
    K.text(sx, sy, '우리는 한 팀!', '#c2352f', 62, 0); K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(250, 848, '이야기  한 팀!', 'yellow', 53, 4)
    if one:
        K.tag(492, 46, '문이 저절로 열린다면?', 'white', 48)
        if tx - 0.05 <= t < tx + 0.6: K.text(gx + 30, gy - 250, '스르륵~', 'white', 62, 10)
        if ty + 0.2 <= t < tz + 0.05: K.text(clamp(hx + 30, 150), hy - 30, '다 내 거!', 'white', 66, 11)
        if t >= tz + 0.12: K.text(clamp(hx + 20, 120), hy - 40, '꺼억!', 'yellow', 88, 13)
        if t >= ty + 0.1: K.text(clamp(ax, 160), ay - 20, '난 뭐 해…?', 'white', 58, 10)
        bad = t >= tz - 0.35; K.text(708, 848, '플레이  혼자!' if bad else '플레이  …', 'red' if bad else 'grey', 53, 4); return
    K.tag(492, 46, '누가 잡아 줘야 열린다면?', 'white', 48)
    if tx <= t < tv: K.text(clamp(hx, 130), hy - 40, '읏차!', 'yellow', 84, 13)
    if tv <= t < ty: K.text(clamp(hx, 180), hy - 40, '먼저 가!', 'white', 66, 11)
    if ty <= t < tw + 0.75: K.text(clamp(ax + 20, 160), ay - 40, '이제 너!', 'white', 66, 11)
    if tw + 1.12 <= t < tw + 1.6: K.text(gx, gy - 40, '쿵!', 'yellow', 92, 14)
    if t >= tz + 0.1: K.text(clamp(fx, 220), fy - 130, '같이 냠냠!', 'yellow', 84, 13)
    ok = t >= tw + 0.45; K.text(708, 848, '플레이  같이!' if ok else '플레이  …', 'green' if ok else 'grey', 53, 4)
