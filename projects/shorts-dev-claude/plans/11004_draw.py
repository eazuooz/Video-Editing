"""Labels for 11004. G1 a crate fills a hole, G2 the next area has the same crate and hole, D1 crate + button, D2 crate + water, D3 both rules in a room without a sign, D4 the same crate sinks, G3 the same rule once more."""
import math
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def down(K, x, y, s, c, t, a, size=60):
    """A word with an arrow that points straight down at the thing it names."""
    if t < a: return
    k = pop(t, a); K.line((x, y - 92), (x, y - 40), 'ink', 24, None); K.arrow((x, y - 60), (x, y), 'ink', 3, 58); K.line((x, y - 92), (x, y - 36), c, 11, None); K.arrow((x, y - 52), (x, y - 5), c, 2, 38); K.text(x, y - 122, s, c, int(size * (0.6 + 0.4 * k)), 13)
def ring(K, x, y, r, c, t, a):
    if t < a: return
    r = int(r * (1.5 - 0.5 * pop(t, a))); K.ring(x, y, r, 'ink', 17); K.ring(x, y, r, c, 9)
def game(K, shot, t):
    if shot == 'G1':
        # crop 90,480,650,600: one source pixel is 1.514 stage pixels
        K.tag(492, 60, '처음 나온 구덩이', 'white', 52); hx, hy = 406, 668
        if t < 0.66: ring(K, hx, hy, 62, 'red', t, 0.05); K.text(hx - 90, hy - 116, '구덩이', 'red', 64, 13)
        elif t < 1.15: K.text(hx, hy - 116, '쏙!', 'yellow', int(78 + 26 * pop(t, 0.66)), 16)
        if t > 1.2: K.text(492, 836, '길이 됐다!', 'mint', 100, 16)
    elif shot == 'G2':
        # crop 740,250,650,600: crate and black hole side by side, the crate drops in at t = 1.30
        K.tag(492, 60, '바로 다음 구역', 'white', 52); cx, cy = 393, 411; hx, hy = 514, 411
        if t < 1.18: ring(K, cx, cy, 62, 'yellow', t, 0.05); K.text(216, cy + 122, '상자...', 'yellow', 74, 13)
        if 0.42 <= t < 1.18: ring(K, hx, hy, 62, 'red', t, 0.42); K.text(738, hy - 6, '구덩이...', 'red', 74, 13)
        if 1.30 < t < 1.72: K.text(hx + 6, hy - 118, '쏙!', 'yellow', int(78 + 26 * pop(t, 1.30)), 16)
        if 1.42 < t: K.text(492, 836, '밀어 넣기!', 'mint', 104, 16)
    elif shot == 'G3':
        # crop 440,380,715,660: 1.376
        K.tag(492, 60, '또 상자, 또 구덩이', 'white', 52); hx, hy = 663, 616
        if 0.26 < t < 0.85: K.text(hx, hy - 112, '쏙!', 'yellow', int(78 + 26 * pop(t, 0.26)), 16)
        if t > 0.8: K.text(492, 836, '규칙은 그대로!', 'mint', 96, 16)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); a, b = p('dog')
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    if shot == 'D1':
        on = v('press'); K.tag(492, 46, '첫 번째 방', 'white', 52); K.text(170, 847, '규칙 1', 'cyan', 60, 5); K.text(600, 847, '상자로 누르면 문이 열린다', 'mint' if t >= on else 'white', 50, 5)
        if 0.1 < t < on - 0.05: K.text(clamp(a, 130), b - 34, '영차!', 'white', 72, 14)
        if on <= t < on + 0.55: q = p('btn'); K.text(q[0], q[1] - 210, '딸깍!', 'yellow', int(76 + 30 * pop(t, on)), 16)
        if t > on + 0.45: q = p('door'); K.text(clamp(q[0], 150), q[1] - 34, '열렸다!', 'mint', 76, 14)
    elif shot == 'D2':
        spl, go, over = v('spl'), v('go'), v('over'); K.tag(492, 46, '두 번째 방', 'white', 52); K.text(170, 847, '규칙 2', 'cyan', 60, 5); K.text(600, 847, '상자는 물에 뜬다', 'mint' if t >= go else 'white', 56, 5)
        if 0.05 < t < spl - 0.12: q = p('fish'); K.text(q[0] + 60, q[1] - 40, '딱! 딱!', 'red', 66, 13)
        if spl <= t < spl + 0.42: q = p('pool'); K.text(q[0], q[1] - 190, '풍덩!', 'cyan', int(78 + 26 * pop(t, spl)), 16)
        if spl + 0.5 <= t < over: q = p('pool'); K.text(q[0], q[1] - 252, '둥둥~', 'cyan', 84, 15)
        if t > over: K.text(clamp(a, 190), b - 40, '건넜다!', 'mint', 88, 15)
    elif shot == 'D3':
        s1, s2, go, ta, re, pr = (v(k) for k in ('s1', 's2', 'go', 'ta', 're', 'pr')); K.tag(492, 46, '세 번째 방', 'white', 52); x, y = p('board'); K.text(x, y, '설명 없음', 'ink', 46, 0)
        if t < pr: K.text(492, 847, '규칙 1  +  규칙 2  =  ?', 'white', 60, 5)
        else: K.text(492, 847, '규칙 1  +  규칙 2  =  해결!', 'mint', int(60 + 10 * (1 - pop(t, pr))), 5)
        if t < go + 0.2: q = p('pool'); down(K, q[0], q[1] - 26, '띄우고', 'cyan', t, s1); q = p('btn'); down(K, q[0], q[1] - 40, '누르고', 'yellow', t, s2)
        if go + 0.05 < t < pr - 0.1 and not ta < t < re: K.text(clamp(a, 200), b - 40, '영차 영차!', 'white', 66, 13)
        if ta + 0.3 <= t < re - 0.05: q = p('pool'); K.text(q[0], q[1] - 190, '풍덩!', 'cyan', int(78 + 26 * pop(t, ta + 0.3)), 16)
        if pr <= t < pr + 0.45: q = p('btn'); K.text(q[0], q[1] - 215, '딸깍!', 'yellow', int(76 + 30 * pop(t, pr)), 16)
        if t > pr + 0.5: K.text(clamp(a + 75, 260), b - 62, '스스로 풀었다!', 'mint', 74, 14)
    else:
        spl, sink, air, fall, wet, bite, land = (v(k) for k in ('spl', 'sink', 'air', 'fall', 'wet', 'bite', 'land')); bad = t >= sink + 0.2
        if t < bite - 0.05: K.tag(492, 46, '네 번째 방', 'white', 52)
        K.text(170, 847, '규칙 2', 'grey' if bad else 'cyan', 60, 5); K.text(600, 847, '...가라앉는다?!' if bad else '상자는 물에 뜬다', 'red' if bad else 'white', 60 if bad else 56, 5)
        if bad: K.line((78, 850), (78 + int(184 * pop(t, sink + 0.2)), 846), 'red', 9, None)
        if 0.12 < t < spl - 0.1 or spl + 0.35 < t < sink: K.text(clamp(a, 215), b - 36, '배운 거네~', 'white', 70, 14)
        if spl <= t < spl + 0.35: q = p('pool'); K.text(q[0], q[1] - 190, '풍덩!', 'cyan', 92, 16)
        if sink + 0.15 < t < fall: q = p('pool'); K.text(q[0] + 235, q[1] + 170, '꼬르륵...', 'white', 72, 14)
        if air + 0.12 < t < fall + 0.05: K.text(clamp(a + 30, 100), b - 40, '어...?', 'yellow', 92, 15)
        if wet <= t < bite - 0.05: q = p('pool'); K.text(q[0], q[1] - 120, '풍덩!!', 'cyan', int(90 + 30 * pop(t, wet)), 17)
        if t >= bite: K.text(clamp(a - 20, 230), max(88, b - 56), '앙!' if t < bite + 0.3 else '아야야야!', 'red' if t < bite + 0.3 else 'yellow', 100 if t < bite + 0.3 else 84, 16)
