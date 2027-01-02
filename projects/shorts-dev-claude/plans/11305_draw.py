"""13.05 labels: the time bar runs between the two moments at which the game's own sound captions appear, and the two volume bars are measured from our own tune and our own squeak in the pitch range where they overlap."""
import math, numpy as np, score, sfx
IN = dict(G1=8.45, G2=538.86, G3=860.05); DEAD, HISS, BOOM, HISS3, BOOM3 = 10.12, 540.25, 541.733, 860.60, 862.10
NEAR = [(860.0, 541, 607), (860.2, 541, 623), (860.3, 525, 607), (860.4, 499, 584), (860.5, 485, 541), (860.62, 490, 541)]; BACK = [(861.38, 285, 470), (861.5, 223, 502), (861.6, 230, 495), (861.7, 236, 479), (861.8, 230, 462), (861.9, 205, 462), (862.02, 240, 450)]          # the creeper in the cave clip
SQUEAK, LUFS, RAW = 0.18, -15, -12.9          # squeak volume in the scene, loudness of the tune in the mix, loudness of the untouched tune
W, SPF = 2048, 800; METER = {}
def meter(name):
    """Loudness per video frame in dB between 1425 and 1796 Hz, falling at most one dB per frame like the needle of a level meter."""
    if name not in METER:
        y = score.piece('party', 10.0).mean(axis=1) * 10 ** ((LUFS - RAW) / 20) if name == 'party' else np.concatenate([np.zeros(W // 2), sfx.squeak() * SQUEAK, np.zeros(W * 30)])
        w = np.hanning(W); f = np.fft.rfftfreq(W, 1 / 48000); b = (f >= 1425) & (f < 1796); out = []; now = -99.0
        for i in range(0, len(y) - W, SPF): now = max(float(10 * np.log10((np.abs(np.fft.rfft(y[i:i + W] * w)) ** 2)[b].sum() * 2 / W / (w ** 2).sum() + 1e-9)), now - 1); out.append(now)
        METER[name] = out
    return METER[name]
def read(name, t): m = meter(name); return m[min(len(m) - 1, max(0, int(t * 60)))]
def track(rows, q):
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = max(0, (q - p[0]) / (r[0] - p[0])); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c, w=9): K.ring(int(x), int(y), int(r), 'ink', w + 9); K.ring(int(x), int(y), int(r), c, w)
def row(K, x0, x1, y, c): K.box(x0, int(y - 23), x1, int(y + 22), c, 4)
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 30: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def note(K, x, y, c, k=1.0): K.ring(int(x), int(y), int(9 * k), c, int(9 * k)); K.line((x + 7 * k, y), (x + 7 * k, y - 46 * k), c, max(1, int(6 * k)), None); K.line((x + 7 * k, y - 46 * k), (x + 26 * k, y - 32 * k), c, max(1, int(7 * k)), None)
def panel(K): K.box(30, 796, 954, 898, 'navy', 4, 'ink')
def fill(K, x0, y0, x1, y1, c): K.box(int(x0), int(y0), int(x1), int(y1), c, 1, c)
def game(K, shot, t):
    q = IN[shot] + t; z = lambda k, a: int(k * 0.6 + k * 0.4 * pop(q, a))
    if shot == 'G1':
        if q < DEAD: K.tag(150, 52, '소리 없이 보기', 'white', 34)
        else: K.box(262, 164, 722, 246, 'ink', 4, 'ink'); K.text(492, 205, '범인: ???', 'yellow', z(66, DEAD + 0.25) if q >= DEAD + 0.25 else 40, 5)
        return
    a, b = (HISS, BOOM) if shot == 'G2' else (HISS3, BOOM3); K.tag(150, 52, '효과음은 재현', 'white', 32)
    if q >= a: K.tag(746 if shot == 'G2' else 492, 574 if shot == 'G2' else 582, '게임이 띄운 소리 자막', 'white', 32)
    if shot == 'G2' and q >= a: row(K, 596, 950, 724, 'yellow') if q < b else row(K, 596, 950, 628, 'red')
    if shot == 'G3' and a <= q < b: row(K, 320, 716, 672 if q < 861.565 else 712, 'yellow')
    panel(K); K.text(152, 848, '쉬익!', 'yellow' if q >= a else 'grey', z(68, a) if q >= a else 56, 6); u = min(1, max(0, (q - a) / (b - a))); fill(K, 262, 822, 706, 874, '#2a3a58')
    if u > 0.03: fill(K, 262, 822, 262 + 444 * u, 874, 'red')
    K.text(484, 848, '1.5초', 'white', 46, 5); K.text(832, 848, '펑!', 'red' if q >= b else 'grey', z(80, b) if q >= b else 56, 6)
    if shot == 'G2':
        if q < b: K.text(492, 150, '범인: 크리퍼', 'yellow', int(50 + 30 * pop(t, 0.05)), 6)
    elif q < a + 0.02: x, y = track(NEAR, q); ring(K, x, y, 88, 'red'); K.text(int(x), int(y - 132), '크리퍼!', 'red', int(48 + 22 * pop(t, 0.05)), 6)
    elif 861.38 <= q < 862.02: x, y = track(BACK, q); ring(K, x, y, 92, 'red'); K.text(492, 150, '도망!', 'green', 110, 7)
    elif a + 0.3 <= q < b: K.text(492, 150, '도망!', 'green', z(110, a + 0.3), 7)
    elif q >= b + 0.55: K.text(492, 150, '살았다!', 'green', z(104, b + 0.55), 7)
def bars(K, m, q, word, c):
    """Two volume bars on one dB scale and a verdict."""
    panel(K); K.tag(150, 786, '소리 크기', 'white', 32); u = lambda d: min(1, max(0, (d + 56) / 32))
    for y, s, d, col in ((830, '음악', m, 'cyan'), (872, '삑!', q, 'yellow')):
        K.text(106, y, s, col, 38, 4); fill(K, 176, y - 14, 676, y + 14, '#2a3a58')
        if u(d) > 0.045: fill(K, 176, y - 14, 176 + 500 * u(d), y + 14, col)
    if word: K.text(818, 850, word, c, 58, 5)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); t = v('tt') if shot != 'D1' else t; z = lambda k, a: int(k * 0.6 + k * 0.4 * pop(t, a)); ld = v('ld')
    def say(k, s, c, a, size, m=140, dy=0, dx=0, lo=130): x, y = p(k); K.text(int(clamp(x + dx, m)), int(max(lo, y - dy)), s, c, z(size, a), 6)
    steps = [v(f's{k}') for k in range(6 if shot == 'D1' else 4)]; quiet = shot == 'D3'
    if shot in ('D3', 'D4', 'D5') and not (quiet and t >= ld):
        x, y = p('spk')
        for i in range(3): e = (t * 0.9 + i / 3) % 1; s = (0.35 + 0.65 * v('mg')) * math.sin(math.pi * e) * 1.25; note(K, x - 70 + 62 * i + 14 * math.sin(7 * e + i), y - 150 - 150 * e, 'white', s) if s > 0.25 else None
    for k, a in enumerate(steps):
        if a <= t < a + 0.36: say(f'w{k}', '삑!', 'white' if quiet else 'yellow', a, 62 if quiet else 104, 90, 120 if shot == 'D1' else 0)
    if shot == 'D1':
        say('safe', '안전!', 'green', 0.15, 62, 100) if t < ld else None; panel(K); n = sum(t >= a for a in steps)
        for i, x in ((1, 176), (2, 384)): on = n >= 1 and (n % 2 == i % 2) and t < ld; K.text(x, 848, '삑!', 'yellow' if on or t >= ld else 'white', 82 if on else 66, 6)
        shaft(K, (512, 848), (656, 848), 'white', 10, 38); K.text(808, 848, '쾅!' if t >= ld else '???', 'red' if t >= ld else 'grey', z(96, ld) if t >= ld else 60, 6)
        if t >= ld: K.text(806, 300, '쾅!', 'red', z(190, ld), 9) if t < ld + 0.75 else None; say('me', '헉!', 'yellow', ld + 0.15, 72, 90, 120)
        return
    if shot == 'D2':
        last = max([a for a in steps if t >= a], default=None); panel(K); K.line((492, 812), (492, 882), 'navy', 6, None); K.text(162, 848, '눈', 'white', 58, 5); K.text(330, 848, '???', 'grey', 62, 5); K.text(610, 848, '귀', 'white', 58, 5)
        if last is None: K.text(786, 848, '…', 'grey', 62, 5)
        else: K.text(786, 848, '삑! 삑!', 'yellow', z(72, last), 6)
        if v('hear') <= t < v('run') + 0.1: say('me', '삑삑 = 쾅!', 'yellow', v('hear'), 66, 180, 130, -40)
    else:
        m = read('party', t) + 20 * math.log10(max(0.02, v('mg'))) if not (quiet and t >= ld) else -99; q = max([read('squeak', t - a) for a in steps if t >= a], default=-99); pic = '' if t < steps[0] else '묻혀요' if quiet else '들려요!' if t >= v('push') + 0.1 else ''
        if shot != 'D5' or t < v('back') - 1.45: bars(K, m, q, pic, 'red' if quiet else 'green')
        else:
            a0 = v('back') - 1.45; panel(K)
            for x, s, c, w, at0 in ((164, '배우고', 'cyan', 68, a0), (470, '들리면', 'yellow', 68, a0 + 0.68), (806, '피한다!', 'green', 74, a0 + 1.68)): K.text(x, 848, s, c if t >= at0 else 'grey', z(w, at0) if t >= at0 else 52, 6)
            for x, at0 in ((282, a0 + 0.68), (590, a0 + 1.68)): shaft(K, (x, 848), (x + 66, 848), 'white' if t >= at0 else 'grey', 8, 30)
        if shot == 'D4' and v('push') <= t < v('push') + 0.6: say('duk', '꾹!', 'white', v('push'), 62, 80, 40)
        if shot == 'D4' and v('hear') <= t < v('run') + 0.15: say('me', '들린다!', 'green', v('hear'), 76, 170, 130)
    if ld <= t < ld + 0.6: K.text(800, 470, '쾅!', 'red', z(170, ld), 9)
    if quiet and t >= ld + 0.45: say('me', '납작…', 'white', ld + 0.45, 72, 130, 120)
    if not quiet and t >= v('fl') + 0.1: say('pot', '난 꽃…' if shot == 'D2' else '우린 꽃…', 'white', v('fl') + 0.1, 58, 124, 10)
    if not quiet and t >= ld + 0.6: say('dog', '???', 'yellow', ld + 0.6, 92, 110, 120)
