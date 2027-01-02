"""13.03 labels: the game's own hit counter read out, five hits marked where the counter changes (about 0.44 s apart), and three rows that fill from the beat the Unity run reports."""
IN = dict(G1=122.2, G3=119.45, G4=73.75, G5=266.45)
COUNT = [(0, 12), (122.60, 13), (122.69, 14), (122.85, 15)]      # seconds at which the counter on screen changes
HITS = [119.505, 119.945, 120.385, 120.825, 121.262]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1':
        q = IN['G1'] + t; at, n = [r for r in COUNT if q >= r[0]][-1]; last = n == 15
        big(f'{n}대째!' if last else f'{n}대째', max(0, at - IN['G1']), 'yellow', y=842, k=100 if last else 86)
    elif shot == 'G2': big('분명 똑같은데…', 0.3, 'white')
    elif shot == 'G3':
        q = IN['G3'] + t; y = 800; K.line((172, y), (812, y), 'ink', 22, None); K.line((172, y), (812, y), 'white', 10, None)
        for i, h in enumerate(HITS):
            x = 172 + 160 * i; on = q >= h; r = int(52 + 16 * max(0, 1 - (q - h) / 0.16)) if on else 34
            K.ring(x, y, r + 7, 'ink', r + 7); K.ring(x, y, r, 'yellow' if on else '#3a4668', r)
            if on: K.text(x, y, '딱', 'ink', 54, 0)
    elif shot == 'G4': big('쾅!!', 1.0, 'yellow', k=150, y=790)
    elif shot == 'G5': big('보스 등장!', 1.17, 'red', y=838, k=100)
def face(K, r):
    x0, y0, x1, y1 = r; K.box(x0 - 6, y0 - 6, x1 + 6, y1 + 6, 'ink', 20); K.box(x0 - 2, y0 - 2, x1 + 2, y1 + 2, 'white', 9); K.ring(x1 - 26, y0 + 26, 6, 'red', 12)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    def say(k, s, c, a, z, m=140, dy=0, lo=130, dx=0): x, y = p(k); K.text(clamp(x + dx, m), max(lo, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    if shot != 'D4': face(K, (30, 24, 345, 262)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    if shot == 'D1':
        n = int(v('n')); b = (t / 0.438) % 1; K.text(300, 848, '점프', 'white', 56, 5); K.text(640, 848, f'{n}번째', 'yellow', int(80 + 12 * max(0, 1 - b * 5)), 6)
        if t > 1.75: K.text(188, 312, '눈 감고도 됨…', 'white', int(50 * (0.6 + 0.4 * pop(t, 1.75))), 6)
    elif shot == 'D2':
        r = int(v('r')); K.text(122, 848, '점프', 'white', 52, 5); K.text(300, 848, f'{int(v("n"))}번', 'yellow', 74, 6); K.line((470, 816), (470, 880), 'navy', 6, None); K.text(588, 848, '쉼터', 'white', 52, 5); K.text(776, 848, f'{r}곳', 'cyan', 74, 6)
        if 0 <= t - v('pop') < 0.95: K.text(188, 312, '번쩍!', 'yellow', int(62 * (0.6 + 0.4 * pop(t, v('pop')))), 6)
        for i in range(3):
            a = v(f'c{i}t') + 0.1
            if vals.get(f'c{i}t') is not None and a <= t < a + 0.46: x, y = p('me'); K.text(int(min(890, x + 230)), int(y + 60), '냠!', 'cyan', int(96 * (0.6 + 0.4 * pop(t, a))), 6)
    elif shot == 'D3':
        go = v('go'); n = sum(v(f'key{i}') > 0 for i in range(3))
        if t < go: K.text(300, 848, '열쇠', 'white', 56, 5); K.text(660, 848, f'{n} / 3', 'yellow', 80, 6)
        else: K.text(300, 848, '문', 'white', 56, 5); K.text(640, 848, '열림!', 'green', int(80 * (0.7 + 0.3 * pop(t, go))), 6)
        if t > go + 0.62: K.text(max(620, min(760, p('big')[0])), 132, '우리 아가~!', '#ff8fb8', int(84 * (0.6 + 0.4 * pop(t, go + 0.62))), 6)
    elif shot == 'D4':
        q = max(0, v('q')); face(K, (24, 20, 254, 195)); K.box(20, 664, 964, 898, 'navy', 4, 'ink'); x0, w = 208, 61.4; rows = [(712, '점프', 'yellow', [(i + 0.05, i + 0.88) for i in range(12) if i % 4 < 3], t < 1.45), (782, '쉼터', 'cyan', [(4 * b + 0.05, 4 * b + 3.88) for b in range(3)], 1.5 < t < 2.8), (852, '문', '#ff8fb8', [(0.05, 11.88)], 1.5 < t < 2.8)]
        for y, s, c, blocks, loud in rows:
            K.text(112, y, s, c if loud else 'white', 54 if loud else 48, 5)
            for a, b in blocks:
                f = min(1, max(0, (q - a) / (b - a))); xa, xb = int(x0 + w * a), int(x0 + w * b); K.box(xa, y - 25, xb, y + 25, '#3a4668', 2, '#3a4668')
                if f * (xb - xa) > 8: K.box(xa, y - 25, int(xa + f * (xb - xa)), y + 25, c, 2, c)
                if 0 <= q - b < 0.6: K.box(xa, y - 25, xb, y + 25, 'white', 6)
        if q < 12.1: x = int(x0 + w * min(12, q)); K.line((x, 678), (x, 886), 'white', 8, None)
