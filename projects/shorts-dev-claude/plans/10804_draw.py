"""Labels for 10804. The panel shows how many of the three cats have lit their rocket in the scene; the arrow on the footage points to the next stone island."""
IN = {'G1': 25.13, 'G2': 22.92}
CH = [(25.12, 385, 465), (25.58, 431, 436), (26.05, 450, 349), (26.51, 463, 349), (26.60, 466, 342), (26.71, 475, 323), (26.82, 479, 289), (26.93, 477, 422), (27.04, 491, 410), (27.15, 493, 360), (27.5, 493, 360)]
NEXT = [(25.12, 366, 1100), (26.05, 366, 801), (26.51, 376, 626), (26.60, 383, 598), (26.71, 389, 551), (26.82, 392, 528), (27.5, 405, 504)]
def at(keys, q):
    for (a, x, y), (b, z, w) in zip(keys, keys[1:]):
        if q <= b: k = max(0, (q - a) / (b - a)); return x + (z - x) * k, y + (w - y) * k
    return keys[-1][1:]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        K.tag(492, 60, '저 섬까지 길이 없다?!' if q < 26.88 else '돌진! 슝~', 'white' if q < 26.88 else 'yellow', 56)
        if 25.95 < q < 26.86: (x, y), (a, b) = at(CH, q), at(NEXT, q); K.arrow((x - 14, y + 78), (a, min(b, 800)), 'ink', 22, 50); K.arrow((x - 14, y + 78), (a, min(b, 800)), 'yellow', 12, 40)
    if shot == 'G2': K.tag(492, 60, '건너면 새로운 곳이 열린다', 'yellow', 52)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; n = int(v('n') + 0.5); x, y = p('c0')
    K.tag(492, 46, '버튼을 누르면 다리가 내려온다' if one else '다리만 치웠다! 나머지는 그대로', 'white', 46)
    if one:
        if t < 0.5: a, b = p('sign'); K.text(clamp(a, 210), b - 20, '설명 다 읽었다!', 'white', 60, 10)
        if 0.5 <= t < 1.0: a, b = p('sign'); K.text(clamp(a, 150), b - 20, '딸깍!', 'yellow', 80, 12)
        if t > v('tEnd') + 0.4: K.text(clamp(x - 60, 270), y - 60, '근데 이건 언제 써?', 'white', 58, 10)
    else:
        g, w = p('gap'); tj, tw = v('tj'), v('tw')
        if tw - 0.2 < t < tw + 0.5: K.text(clamp(g + 250, 170), w - 110, '안 닿네~!', 'white', 76, 12)
        for i, s in enumerate(('슝~!', '슝~!', '슝~!')):
            a = v('g%d' % i); cx, cy = p('c%d' % i)
            if a <= t < a + 0.42: K.text(clamp(cx, 110), cy - 44, s, 'yellow', 84, 13)
        if t > v('fin') + 0.15: a, b = p('c1'); K.text(clamp(a, 310), 262, '셋 다 써 봤다!', 'green', 88 if t < v('fin') + 0.25 else 78, 12)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(350, 848, '로켓을 써 본 고양이', 'white', 50, 3); K.text(790, 846, '%d마리' % n, 'red' if one else 'green' if n else 'grey', 78 if n and not one else 72, 4)
