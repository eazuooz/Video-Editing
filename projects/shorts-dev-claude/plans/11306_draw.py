"""Labels of 11306 (level design 13.06). Panel: three moments (pressed, open, all done) and the sound each one plays. Every label follows the moments the scene reports."""
import math
IN = dict(G1=908.75, G2=129.15, G3=718.05)
POSE = dict(G1=911.25, G3=719.25)
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(int(x), int(y), int(r), 'ink', 19); K.ring(int(x), int(y), int(r), c, 10)
def frame(K, r, c):
    x, y, w, h = r
    K.box(int(x - w), int(y - h), int(x + w), int(y + h), 'ink', 18); K.box(int(x - w), int(y - h), int(x + w), int(y + h), c, 9)
STAR = [(909.30, 420, 238), (909.45, 430, 238), (909.60, 444, 238), (909.75, 462, 235)]
def game(K, shot, t):
    q = IN[shot] + t
    big = lambda s, a, c, y=806, k=104: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    K.tag(128, 44, '효과음은 재현', 'white', 32)
    if shot == 'G1' and 909.3 <= q < 909.76: ring(K, *track(STAR, q), 62, 'yellow')
    if shot in POSE and q >= POSE[shot]: big('빰빠밤!', POSE[shot] - IN[shot], 'yellow')
    if shot == 'G2' and q >= 129.95: big('끼익', 129.95 - IN[shot], 'white', k=84)
COL = (184, 492, 800); HEAD = ('눌렸다', '열렸다', '다 풀었다')
def panel(K, words, heads):          # words: (text, colour, size) per slot; heads: colour per slot
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    for x in (338, 646): K.line((x, 808), (x, 886), 'grey', 3, None)
    for x, h, c in zip(COL, HEAD, heads): K.text(x, 820, h, c, 32, 4)
    for x, (s, c, z) in zip(COL, words):
        if s: K.text(x, 864, s, c, int(z), 5)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    def say(k, s, c, a, z, m=140, dy=0, lo=50, dx=0): x, y = p(k); K.text(clamp(x + dx, m), max(lo, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    hit = [v('p1'), v('p2'), v('p3')]; gr, take = v('gr'), v('take'); near = lambda a, d=0.9: a <= t < a + d; z = lambda a, k=52: k * (0.72 + 0.28 * pop(t, a)) * (1 + 0.16 * max(0, 1 - (t - a) / 0.3)) if t >= a else k * 0.9
    if shot == 'D1':
        tune = [a for a in hit if t >= a]; last = tune[-1] if tune else 99
        press = any(near(a) for a in hit); opened = near(gr + 0.1, 1.3)
        panel(K, [('빰빠밤!', 'yellow' if press else 'grey', z(last) if press else 48), ('빰빠밤!', 'yellow' if opened else 'grey', z(gr + 0.1) if opened else 48), ('빰빠밤!', 'grey', 48)], ['yellow' if press else 'white', 'yellow' if opened else 'white', 'white'])
        if near(last, 0.85): K.text(392, 148, '빰빠밤!', 'yellow', int(120 * (0.6 + 0.4 * pop(t, last))), 8)
        for a, e in ((hit[0] + 0.3, v('b1') - 0.72), (hit[1] + 0.26, v('b2') - 0.7)):
            if a <= t < e: K.text(clamp(p('me')[0] + 205, 190), 476, '다 풀었다!', 'mint', int(66 * (0.6 + 0.4 * pop(t, a))), 6)
        for k, a, dx in (('hl', v('b1'), 190), ('hr', v('b2'), -215)):
            if near(a, 0.75): say(k, '쿵!', 'red', a, 150, m=130, dy=150, dx=dx)
        if t >= gr + 0.45: say('door', '진짜 열림', 'mint', gr + 0.45, 58, m=150, dy=270)
        if t >= hit[2] + 0.72: say('me', '흥!', 'yellow', hit[2] + 0.72, 80, dy=26)
    if shot == 'D2':
        c1 = hit[0]; word = c1 + 1.08
        panel(K, [('딸깍', 'cyan', z(max(a for a in hit if t >= a))) if t >= c1 else ('?', 'yellow', z(0.7)), ('드르륵', 'mint', z(gr + 0.1)) if t >= gr + 0.1 else ('?', 'yellow', z(0.9)), ('?', 'yellow', z(1.1))], ['cyan' if t >= c1 else 'white', 'mint' if t >= gr + 0.1 else 'white', 'white'])
        for i, a in enumerate(hit):
            if near(a, 0.62 if i == 0 else 0.42): say(f'lev{i + 1}', '딸깍!', 'cyan', a, 84 if i == 0 else 66, dy=92, dx=70)
        if word <= t < v('e7') + 0.1: say('gem1', '눌렸다!', 'mint', word, 70, dy=84)
        if t >= gr:
            K.text(806, 246, '드르륵…', 'white', int(70 * (0.6 + 0.4 * pop(t, gr))), 6)
            for i in range(3):
                e = ((t - gr) * 1.6 + i / 3) % 1; r = int(40 + 150 * e)
                if e < 0.85: K.ring(1010, 470, r, 'white', max(2, int(9 * (1 - e))))
        if t >= gr + 0.22: say('me', '어?', 'yellow', gr + 0.22, 84, dy=24)
    if shot == 'D3':
        a = 1.28; panel(K, [('딸깍', 'cyan', 48), ('드르륵', 'mint', z(0.05, 56)), ('?', 'yellow', 48)], ['white', 'mint', 'white'])
        if t >= a: K.text(clamp(p('door')[0], 200), 78, '열렸다!', 'mint', int(96 * (0.6 + 0.4 * pop(t, a))), 7)
    if shot == 'D4':
        on = lambda a: t >= a
        panel(K, [('딸깍', 'cyan' if on(hit[0]) else 'grey', z(max([a for a in hit if t >= a] or [99]))), ('드르륵', 'mint' if on(gr) else 'grey', z(gr)), ('빰빠밤!', 'yellow' if on(take) or t < hit[0] - 0.1 else 'grey', z(take) if on(take) else z(0.35))], ['cyan' if on(hit[0]) else 'white', 'mint' if on(gr) else 'white', 'yellow' if on(take) or 1.2 <= t < hit[0] - 0.1 else 'white'])
        for i, a in enumerate(hit):
            if near(a, 0.36): say(f'lev{i + 1}', '딸깍!', 'cyan', a, 64, dy=48, dx=60)
        if near(gr, 1.0): say('door', '드르륵', 'white', gr, 66, m=150, dy=262)
        if t < hit[0]: say('pal', '쿨쿨…', 'white', 0, 54, m=120, dy=10)
        elif t < gr + 0.1: say('pal', '눌렀네…', 'white', hit[0], 54, m=130, dy=10)
        elif t < take + 0.25: say('pal', '열렸네…', 'white', gr + 0.1, 54, m=130, dy=10)
        elif t < v('go') + 0.05: say('pal', '다 됐다!', 'yellow', take + 0.25, 88, m=180, dy=26)
        if near(take, 1.25): K.text(492, 148, '빰빠밤!', 'yellow', int(124 * (0.6 + 0.4 * pop(t, take))), 8)
        if t >= v('there') + 0.1: say('pal', '안 봐도 안다!', 'mint', v('there') + 0.1, 58, m=200, dy=30, dx=-60)
