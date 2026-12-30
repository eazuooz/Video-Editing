"""Labels for 10810. G1 points at the scientist who is dragged away, D1/D2 compare the same claw with and without someone going first, G2 names the hanging tongue and the creature above it."""
IN = {'G1': 90.13, 'G2': 1207.44}
def track(keys, q):
    if q <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if q <= b[0]: k = (q - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
def frame(K, x0, y0, x1, y1, c): K.box(x0, y0, x1, y1, 'ink', 18, None); K.box(x0, y0, x1, y1, c, 9, None)
MAN = [(91.6, 60, 330, 420, 720), (91.77, 40, 250, 300, 590), (91.95, 40, 300, 330, 700), (92.13, 60, 300, 390, 720), (92.31, 190, 300, 420, 600), (92.48, 290, 290, 440, 520), (92.75, 330, 290, 450, 500)]
TONGUE = [(1207.52, 432), (1207.63, 498), (1207.74, 517), (1207.85, 509), (1207.95, 501), (1208.17, 496), (1208.28, 540), (1208.39, 636), (1208.50, 649), (1208.62, 640)]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        if 90.5 <= q < 91.3: K.text(420, 640, '와장창!', 'yellow', 118, 15)
        if q >= 91.62: frame(K, *track(MAN, q), 'yellow'); K.text(690, 250, '끌려간다!', 'yellow', 92, 13)
        K.tag(492, 60, '잡혀간 건 내가 아니라 옆 사람', 'white', 52)
    else:
        if 1207.5 <= q < 1208.58:
            K.text(205, 680, '늘어진 혀!', 'white', 76, 12); x = track(TONGUE, q)[0] - 22
            if x > 440: K.line((394, 680), (x - 12, 680), 'ink', 24, None); K.arrow((394, 680), (x + 6, 680), 'ink', 24, 46); K.arrow((398, 680), (x, 680), 'white', 11, 30)
        if q >= 1208.72: K.text(492, 826, '천장에 괴물!', 'yellow', 90, 13)
        K.tag(492, 60, '다음부턴 혀만 봐도 안다', 'white', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; tc = v('tc'); hx, hy = p('hero'); cx, cy = p('held')
    if one:
        K.tag(492, 46, '아무도 안 알려 준 함정이라면?', 'white', 48)
        if 0.2 < t < tc - 0.1: K.text(clamp(hx, 170), hy + 14, '룰루랄라~', 'white', 60, 10)
        if tc + 0.13 <= t < tc + 0.75: K.text(620, 458, '덥석!', 'yellow', 108, 15)
        if t > tc + 0.95: K.text(660, 452, '이게 뭐야!', 'white', 78, 12)
        K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(262, 848, '미리 본 힌트  0개', 'white', 50, 3); K.text(706, 847, '잡혀간 횟수 %d번' % (t >= tc + 0.15), 'red' if t >= tc + 0.15 else 'grey', 56, 4); return
    tg, tl, tj, te = v('tg'), v('tl'), v('tj'), v('te'); K.tag(492, 46, '펭귄이 먼저 걸리는 걸 보면?', 'white', 48)
    if tc + 0.13 <= t < tc + 0.7: K.text(600, 458, '덥석!', 'yellow', 108, 15)
    if tc + 0.75 <= t < tg + 0.25: K.text(clamp(hx + 40, 212), hy + 2, '저 발판이구나!', 'white', 56, 10)
    if tl <= t < tj + 0.1:
        bx, by = p('pB'); frame(K, bx - 104, by - 46, bx + 104, by + 34, 'red'); K.text(clamp(bx + 40, 180), by - 226, '똑같은 발판!', 'white', 62, 10); K.arrow((bx + 14, by - 180), (bx + 14, by - 62), 'ink', 22, 42); K.arrow((bx + 14, by - 180), (bx + 14, by - 66), 'white', 11, 28)
    if tj + 0.08 <= t < te + 0.1: K.text(clamp(hx, 110), hy - 4, '폴짝!', 'green', 84, 13)
    if t > te + 0.35: K.text(650, 428, '안 잡혔다!', 'yellow', 84, 13)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(262, 848, '미리 본 힌트  %d개' % (t >= tc + 0.15), 'green' if t >= tc + 0.15 else 'white', 50, 3); K.text(706, 847, '잡혀간 횟수 0번', 'green' if t > te else 'grey', 56, 4)
