"""Labels of 11401 (level design 14.01). Panel: where the wardrobe stands decides what is seen and how the room feels. Every label follows the moments the scene reports."""
import math
IN = dict(G1=3.95, G2=43.55, G3=73.1, G4=14.2)
CUT = 75.55
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 30: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8)
    K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
FEET = dict(G1=[(3.95, 544, 492), (4.19, 567, 514), (4.43, 583, 522), (4.67, 611, 561), (4.91, 649, 598), (5.19, 690, 650)],
            G2=[(43.55, 477, 462), (43.91, 489, 514), (44.27, 513, 563), (44.63, 544, 650), (44.99, 571, 777)],
            G3=[(73.1, 678, 555), (73.4, 593, 578), (73.7, 485, 596), (74.0, 444, 643), (74.3, 462, 784)])
EDGE = [(14.25, 631), (14.6, 659), (14.95, 674), (15.3, 693), (15.65, 732), (16.0, 784), (16.35, 833), (16.7, 920)]
LINE = [(14.25, 440, 511), (14.6, 470, 525), (14.95, 455, 546), (15.3, 455, 549), (15.65, 462, 583), (16.0, 465, 596), (16.35, 455, 622), (16.7, 455, 674)]
def game(K, shot, t):
    q = IN[shot] + t
    big = lambda s, a, c, y=806, k=104: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot in ('G1', 'G2', 'G3'): K.tag(128, 44, '효과음은 재현', 'white', 32)
    if shot in FEET:          # where the man is heading: past us, past us, straight at us
        x, y = track(FEET[shot], q); k = min(1, max(0, (t - 0.12) / 0.3)); dx, dy, c = (0, 190, 'red') if shot == 'G3' else (150, 170, 'cyan'); y += 26
        if k > 0 and y < 700: shaft(K, (int(x + (0 if shot == 'G3' else 34)), int(y)), (int(x + (0 if shot == 'G3' else 34) + dx * k), int(y + dy * k)), c, 14, 50)
    if shot in ('G1', 'G2'): big('첫 번째' if shot == 'G1' else '두 번째', 0, 'white', 150)
    if shot == 'G3':
        if q < CUT: big('세 번째…?!', 0.1, 'red', 150)
        else: K.text(492, 454, '쿵…', 'white', int(190 * (0.7 + 0.3 * pop(t, CUT - IN[shot]))), 6)
    if shot == 'G4':
        e, = track(EDGE, q); x, y = track(LINE, q); k = min(1, max(0, (t - 0.5) / 0.55))
        if k > 0: shaft(K, (int(x), int(y)), (int(x + (e - 14 - x) * k), int(y - 4 * k)), 'yellow', 14, 50)
        if t >= 1.0: z = int(300 * (0.6 + 0.4 * pop(t, 1.0))); K.text(int(min(896, (e + 984) / 2)), 400, '?', 'yellow', z, 9)
        big('안 보임!', 1.72, 'red')
COL = (184, 492, 800); HEAD = ('안 보임', '다 보임', '살짝 보임'); WORD = (('무서운 방', 'red'), ('쉬운 방', 'mint'), ('궁금한 방', 'yellow'))
def panel(K, known, now, pulse=1):          # known: how many answers are out; now: the slot on show
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    for x in (338, 646): K.line((x, 808), (x, 886), 'grey', 3, None)
    for i, x in enumerate(COL):
        on = i == now; K.text(x, 820, HEAD[i], WORD[i][1] if on else 'white', 32, 4)
        if i < known: K.text(x, 864, WORD[i][0], WORD[i][1] if on else 'grey', int(54 * pulse) if on else 46, 5)
        else: K.text(x, 864, '?', 'yellow' if on else 'grey', 54 if on else 46, 5)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); bq = v('bq')
    def say(k, s, c, a, z, m=140, dy=0, lo=130, dx=0): x, y = p(k); K.text(clamp(x + dx, m), max(lo, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    bump = lambda a: (0.72 + 0.28 * pop(t, a)) * (1 + 0.18 * max(0, 1 - (t - a) / 0.3))
    def look():          # the cat's line of sight: it ends at the wardrobe's front or reaches the chick
        if v('sk') > 0.05:
            (ax, ay), (bx, by), k = p('eye'), p('hit'), v('sk'); shaft(K, (int(ax), int(ay)), (int(ax + (bx - ax) * k), int(ay + (by - ay) * k)), 'yellow' if v('blk') else 'mint', 14, 50)
    if shot == 'D1':
        s5 = v('s5'); a = s5 + 0.6; panel(K, 1 if t >= a else 0, 0, bump(a) if t >= a else 1)
        if bq < 0.95: K.text(609, 196, '쿵…', 'white', int(128 * (0.72 + 0.28 * min(1, bq / 0.1))), 7)
        if t < s5 - 0.42 or t > v('s5') + 1.72: say('me', '덜덜…', 'cyan', -1, 62, m=110, dy=-110, dx=-185)
        look()
        if t >= s5 + 0.46: say('ward', '안 보임!', 'red', s5 + 0.46, 84, m=200, dy=34, dx=24)
        else: say('ward', '?', 'yellow', 0.15, 230, m=100, dy=0) if t >= 0.15 else None
    if shot == 'D2':
        see, s7, e7 = v('see'), v('s7'), v('e7'); a = s7 + 1.32; panel(K, 2 if t >= a else 1, 1 if t >= see else 0, bump(a) if t >= a else 1)
        if t < 1.15: say('ward', '?', 'yellow', -1, 230, m=100)
        if see + 0.08 <= t < s7: say('chick', '병아리?!', 'yellow', see + 0.08, 88, m=190, dy=52, dx=-138)
        if s7 + 0.1 <= t < s7 + 1.2: say('door', '출구!', 'mint', s7 + 0.1, 84, m=140, dy=52)
        if t >= e7 + 0.05: say('door', '나갔다!', 'mint', e7 + 0.05, 104, m=200, dy=52)
    if shot == 'D3':
        w, there = v('go') - 0.06, v('there'); panel(K, 3 if t >= w else 2, 2, bump(w) if t >= w else 1)
        look()
        if 0.2 <= t < w - 0.1: say('chick', '빼꼼', 'yellow', 0.2, 76, m=100, dy=20, dx=-96)
        if 0.5 <= t < w + 0.1: say('me', '뭐지?', 'white', 0.5, 76, m=120, dy=-80, dx=-190)
        if t >= there + 0.14: say('me', '찾았다!', 'mint', there + 0.14, 100, m=200, dy=150, lo=150, dx=-120)
    if shot == 'D4':
        ma, mb, mc, stuck = v('ma'), v('mb'), v('mc'), v('stuck'); now = 0 if t < ma else 1 if t < mc - 0.24 else 2
        if t < stuck + 0.3: panel(K, 3, now, bump((0, ma, mc - 0.24)[now]))
        else: K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(286, 848, '시켜 보니…', 'white', 58, 5); K.text(700, 848, '길이 좁다!', 'red', int(76 * bump(stuck + 0.3)), 6)
        if t < ma: say('me', '덜덜…', 'cyan', -1, 62, m=110, dy=-110, dx=-185)
        if v('in1') + 0.08 <= t < stuck - 0.5: say('dog', '나도!', 'white', v('in1') + 0.08, 92, m=150, dy=30)
        if t >= stuck: say('dog', '끼었다!', 'red', stuck, 112, m=215, dy=62, lo=150)
