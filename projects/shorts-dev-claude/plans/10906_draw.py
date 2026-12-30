"""Labels for 10906. G1/G5 the promised cake, G2/G3 the gap in the wall with the red writing, G4 the exit, D1/D2 one sign in two places, D3 the harmless extra."""
IN = {'G2': 479.05, 'G3': 472.62}
HELP2 = [(479.05, 248, 350), (479.15, 285, 360), (479.30, 274, 408), (479.50, 369, 458), (479.63, 492, 510), (479.86, 529, 580), (480.09, 496, 677), (480.31, 494, 785), (480.40, 470, 850)]
GAP = [(472.62, 118, 112, 350, 470), (472.70, 122, 112, 356, 465), (472.90, 112, 112, 490, 440), (473.10, 312, 112, 724, 446), (473.30, 286, 112, 720, 440), (473.50, 165, 112, 470, 430), (473.70, 110, 112, 450, 440), (473.90, 250, 112, 410, 420)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(keys, q):
    if q <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if q <= b[0]: k = (q - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
def oval(K, x, y, rx, ry, c, w):
    import math
    P = [(x + rx * math.cos(i * math.pi / 18), y + ry * math.sin(i * math.pi / 18)) for i in range(37)]
    for a, b in zip(P, P[1:]): K.line(a, b, c, w)
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 60, '시험을 다 통과하면...', 'white', 54)
        if t > 0.75: k = int(84 + 10 * (1 - pop(t, 0.75))); K.box(452, 152, 962, 300, 'white', 6, 'navy'); K.text(707, 226, '케이크 드려요!', 'yellow', min(k - 14, 72), 6)
    elif shot == 'G2':
        q = IN[shot] + t; K.tag(492, 60, '벽 틈 앞 바닥에...', 'white', 54)
        if q < 480.36: x, y = track(HELP2, q); oval(K, x, y, 150, 62, 'ink', 17); oval(K, x, y, 150, 62, 'yellow', 9)
        if t > 0.8: K.text(492, 250, '"살려 줘"', 'red', int(118 + 12 * (1 - pop(t, 0.8))), 17)
    elif shot == 'G3':
        q = IN[shot] + t; K.tag(492, 60, '벽 뒤에 숨은 방', 'white', 54)
        if q < 473.86: a, b, c, d = track(GAP, q); K.box(a, b, c, d, 'ink', 17); K.box(a, b, c, d, 'yellow', 9)
        if t > 0.7: K.text(492, 700, '이런 방 벽의 낙서', 'white', 60, 12); K.text(492, 806, '"케이크는 거짓말"', 'red', int(108 + 10 * (1 - pop(t, 0.7))), 17)
    elif shot == 'G4':
        K.tag(492, 60, '숨은 방을 지나쳐도...', 'white', 54)
        if t > 1.0: K.text(492, 800, '통과!', 'mint', int(120 + 14 * (1 - pop(t, 1.0))), 17)
    else:
        K.tag(492, 60, '숨은 방을 보고 나면...', 'white', 54)
        if t > 1.15: K.text(706, 232, '진짜 줄까...?', 'red', int(88 + 10 * (1 - pop(t, 1.15))), 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    if shot == 'D1':
        p1, p2, s1, s2 = v('p1'), v('p2'), v('s1'), v('s2'); x, y = p('dog'); K.tag(492, 46, '단서는 샛길 동굴 속' if t < p1 - 0.75 else '어느 줄을 당길까?', 'white', 50)
        cx, cy = p('clue')
        if 0.25 < t < p1 - 0.7 and cx > 60: K.ring(cx, cy, 104, 'ink', 17); K.ring(cx, cy, 104, 'yellow', 9); K.text(clamp(cx, 190), cy - 172, '별 줄을 당겨!', 'yellow', 66, 12)
        if 1.0 < t < 1.55: K.text(clamp(x + 96, 140), y - 6, '랄랄라~', 'white', 58, 11)
        if p1 - 0.62 < t < p1 - 0.1: K.text(clamp(x, 60), y - 24, '?', 'yellow', 110, 15)
        if s1 < t < s1 + 0.6: K.text(clamp(x + 40, 130), 158, '촤악!', 'cyan', 88, 14)
        if s2 < t < s2 + 0.55: K.text(clamp(x + 40, 130), 158, '또 촤악!', 'cyan', 88, 14)
        if t > s2 + 0.6: K.text(clamp(x - 250, 150), y + 20, '흠뻑...', 'cyan', 74, 13)
        K.text(236, 848, '단서는 샛길에', 'white', 52, 4); K.text(706, 848, '...' if t < s1 else '물벼락 1번' if t < s2 else '물벼락 2번', 'grey' if t < s1 else 'red', 58, 4)
    elif shot == 'D2':
        hop, land, go, dn = v('hop'), v('land'), v('go'), v('dn'); x, y = p('dog'); a, b = p('clue')
        K.tag(492, 46, '표지판을 길 한가운데로' if t < go else '줄도 다리도 아까 그대로', 'white', 50)
        if hop + 0.08 < t < land + 0.12: K.text(clamp(a, 110), b - 150, '폴짝!', 'white', 74, 13)
        if land + 0.16 < t < go + 0.1: K.text(clamp(x, 120), y - 40, '아하!', 'yellow', 84, 14)
        if t > dn: K.text(620, 180, '쿵!' if t < dn + 0.4 else '한 번에 통과!', 'yellow' if t < dn + 0.4 else 'mint', 92, 15)
        K.text(236, 848, '단서는 길 위에', 'white', 52, 4); K.text(706, 848, '...' if t < dn else '물벼락 0번!', 'grey' if t < dn else 'mint', 58, 4)
    else:
        la, shy, ar = v('la'), v('shy'), v('ar'); a, b = p('photo'); x, y = p('kit'); K.tag(492, 46, '샛길 동굴엔 이런 것만', 'white', 50)
        if t > 0.35: K.text(clamp(a, 230), 152, '보스 아기 사진', 'white', 68, 12); K.line((a, 206), (a, b - 176), 'ink', 24); K.line((a, 206), (a, b - 176), 'yellow', 11); K.arrow((a, b - 172), (a, b - 128), 'ink', 2, 60); K.arrow((a, b - 172), (a, b - 134), 'yellow', 2, 42)
        if t > la + 0.1: K.text(clamp(x + 50, 160), y - 96, '푸하하!', 'yellow', 80, 14)
        if t > shy + 0.05: c, d = p('boss'); K.text(clamp(c - 20, 180), d - 24, '보지 마!!', 'red', 84, 14)
        K.text(236, 848, '샛길에는', 'white', 52, 4); K.text(676, 848, '몰라도 되는 얘기!', 'yellow', 56, 4)
