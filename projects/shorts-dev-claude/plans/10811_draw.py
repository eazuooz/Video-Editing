"""Labels for 10811. G1 asks about going straight up, D1/D2 compare the same launch on a small and a large screen, G2 marks how far the rocket has tipped over (angle read off the recording's picture, an editorial guide)."""
import math
IN = {'G1': 154.3, 'G2': 236.5}
NOSE = [(236.20, 507, 241), (236.62, 509, 241), (237.04, 517, 241), (237.45, 521, 241), (237.87, 524, 241), (238.29, 531, 243), (238.71, 536, 246), (239.13, 541, 246), (239.55, 546, 248), (239.96, 551, 249), (240.38, 556, 251), (240.80, 561, 253)]
TAIL = [(236.20, 477, 512), (236.62, 475, 512), (237.04, 467, 512), (237.45, 462, 512), (237.87, 457, 512), (238.29, 453, 511), (238.71, 445, 509), (239.13, 443, 509), (239.55, 435, 507), (239.96, 433, 504), (240.38, 428, 502), (240.80, 423, 500)]
def track(keys, q):
    if q <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if q <= b[0]: k = (q - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        k = min(1, max(0, (t - 0.35) / 0.5))
        if k > 0: y = 640 - 330 * k; K.line((760, 646), (760, y + 44), 'ink', 38, None); K.arrow((760, y + 60), (760, y - 16), 'ink', 2, 92); K.line((760, 638), (760, y + 40), 'yellow', 20, None); K.arrow((760, y + 50), (760, y), 'yellow', 2, 64)
        if t > 0.85: K.text(760, 706, '위로만?', 'yellow', 84, 13)
        K.tag(492, 60, '하늘로 똑바로 발사!', 'white', 54)
    else:
        nx, ny = track(NOSE, q); tx, ty = track(TAIL, q); cx, cy = (nx + tx) / 2, (ny + ty) / 2; a = math.atan2(nx - tx, ty - ny); r = 244
        K.line((cx, cy - r - 14), (cx, cy + 176), 'white', 6, (18, 14)); K.line((cx + 150 * math.sin(a), cy - 150 * math.cos(a)), (cx + (r + 14) * math.sin(a), cy - (r + 14) * math.cos(a)), 'yellow', 9, None)
        P = [(cx + r * math.sin(a * i / 10), cy - r * math.cos(a * i / 10)) for i in range(11)]
        for m, n in zip(P, P[1:]): K.line(m, n, 'yellow', 10, None)
        if a > 0.17: K.arrow(P[-3], P[-1], 'yellow', 10, 36)
        if q > 237.3: K.text(766, 440, '옆으로 눕는다!', 'yellow', 62, 11)
        K.tag(492, 60, '눕혀야 궤도에 오른다', 'white', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; tp, tw, tb = v('tp'), v('tw'), v('tb'); vx, vy = p('tv'); bx, by = p('bub'); won = t >= tw
    K.tag(492, 46, '작은 화면으로 로켓을 쏘면?' if one else '날아가는 길이 다 보이면?', 'white', 48)
    if tp <= t < tp + 0.6: K.text(*(clamp(p('hero')[0] + 60, 120), p('hero')[1] - 6), '발사!', 'yellow', 68, 12)
    if one:
        if v('seen') < 0.5 and t < tw: K.text(640, 572, '화면 밖은 안 보여!', 'white', 56, 10)
        if won: K.text(vx, vy, '성공!', 'yellow', 104, 15)
        if t > tb + 0.12: K.text(clamp(bx, 182), by + 26, '위로만 쏘면 되네!', 'red', 46, 9)
    else:
        if 0.12 <= t < 0.78: K.text(640, 590, '화면 쭈욱!', 'yellow', 92, 14)
        if v('tl') + 0.62 <= t < v('tl') + 1.65: K.text(640, 610, '옆으로 눕는다!', 'white', 66, 11)
        if won: K.text(vx + 6, vy - 6, '성공!', 'yellow', 104, 15)
        if t > tb + 0.12: K.text(clamp(bx, 182), by + 26, '옆으로 돌아야지!', 'green', 46, 9)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(232, 848, '게임  %s' % ('성공!' if won else '...'), 'yellow' if won else 'grey', 56, 4); lr = t > tb + 0.12
    K.text(668, 848, '배운 것  %s' % (('거꾸로!' if one else '정확!') if lr else '...'), ('red' if one else 'green') if lr else 'grey', 56, 4)
