"""Labels for 11003. G1/G2 mini-golf courses seen whole, D1 the alley, D2 the hill on the same map, D3 the meat hill close up, G3 the ball inside the course."""
import math
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def here(K, x, y, s, c, t, a, side=1):
    """A word with an arrow to the thing it names."""
    if t < a: return
    k = pop(t, a); X, Y = x + 118 * side, y - 104
    K.arrow((X - 34 * side, Y + 34), (x + 10 * side, y - 8), 'ink', 22, 50); K.arrow((X - 34 * side, Y + 34), (x + 12 * side, y - 11), c, 9, 32); K.text(X, Y, s, c, int(40 + 32 * k), 13)
def path(K, pts, u, c):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; left = sum(L) * u; out = [pts[0]]
    for i, l in enumerate(L):
        if left <= 0: break
        k = min(1, left / l); out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)); left -= l
    for w, col in ((20, 'ink'), (9, c)):
        for i in range(len(out) - 1): K.line(out[i], out[i + 1], col, w, None)
    if len(out) > 1: K.arrow(out[-2] if math.dist(out[-2], out[-1]) > 3 else out[0], out[-1], 'ink', 2, 54); K.arrow(out[-2] if math.dist(out[-2], out[-1]) > 3 else out[0], out[-1], c, 2, 36)
def game(K, shot, t):
    st = lambda x, y, x0=400, y0=40: ((x - x0) * 0.911, (y - y0) * 0.911)
    K.tag(492, 60, {'G1': '미니 골프장 5번 코스', 'G2': '얼음 코스' if t < 1.07 else '농구 코스', 'G3': '코스 안으로!'}[shot], 'white', 52)
    if shot == 'G1':
        here(K, *st(625 + 14 * t, 420), '회전목마?', 'yellow', t, 0.10, 1); here(K, *st(1312 - 36 * t, 640 - 20 * t), '연못?', 'cyan', t, 0.45, -1); here(K, *st(1289 - 24 * t, 480 - 36 * t), '깃발?', 'mint', t, 0.80, -1)
    elif shot == 'G2':
        if t < 1.07: path(K, [st(1076, 800), st(900, 640), st(690, 445), st(790, 400), st(1000, 415), st(1086, 420)], min(1, t / 0.8), 'yellow'); K.text(492, 836, '이 길로 가 볼까?', 'yellow', 88, 15)
        else: path(K, [st(866, 806), st(962, 560), st(1062, 330), st(1140, 252)], min(1, (t - 1.07) / 0.5), 'mint'); K.text(492, 836, '골대로 슛?', 'mint', 96, 15)
    else: K.text(492, 836, '레일 타기!' if t < 1.78 else '벽 타기!', 'yellow' if t < 1.78 else 'mint', 104, 16)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); a, b = p('dog')
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    if shot != 'D3':
        # the same island from above, taken by a second camera
        for w, c in ((14, 'ink'), (6, 'white')): K.box(664, 574, 954, 784, c, w, None)
        x, y = p('pin')
        if shot == 'D2':
            for k, at in (('mlake', v('s1')), ('mtown', v('s2')), ('mmeat', v('s3'))):
                if t >= at: q = p(k); K.line((x, y), q, 'yellow', 4, (12, 9)); K.ring(q[0], q[1], 17, 'yellow', 5)
        else:
            for k in ('w0', 'w1', 'w2'): K.line((x, y), p(k), 'red', 5, None)
        K.ring(x, y, 9, 'white', 15); K.ring(x, y, 7, 'red', 12); K.tag(809, 556, '같은 맵', 'white', 34)
    if shot == 'D1':
        K.tag(492, 46, '시작 위치: 골목', 'white', 52); K.text(300, 848, '보이는 목적지', 'white', 54, 5); K.text(690, 848, '0곳', 'red', 70, 6)
        for k, at in (('wl', v('t1')), ('wr', v('t2')), ('wf', v('t3'))):
            if at < t < v('sit') + 0.1: q = p(k); K.text(clamp(q[0], 90), q[1], '벽' if k != 'wf' else '또 벽', 'red', int(60 + 36 * pop(t, at)), 15)
        if v('roll') < t < v('roll') + 1.3: q = p('weed'); K.text(clamp(q[0], 130), q[1] - 40, '휘잉~', 'white', 60, 12)
        if t > v('sit') + 0.15: K.text(492, 330, '어디로 가지...?', 'white', 84, 14)
    elif shot == 'D2':
        K.tag(492, 46, '시작 위치: 언덕 위', 'white', 52); n = sum(t >= v(k) for k in ('s1', 's2', 's3')); K.text(300, 848, '보이는 목적지', 'white', 54, 5); K.text(690, 848, f'{n}곳', 'mint' if n else 'white', int(70 + (16 * (1 - min(1, (t - max([v(k) for k in ('s1', 's2', 's3') if t >= v(k)] or [t])) / 0.2)) if n else 0)), 6)
        pick = v('pick')
        for k, s, c, at in (('lake', '백조 호수', 'cyan', v('s1')), ('town', '마을', 'white', v('s2')), ('meat', '고기?!', 'yellow', v('s3'))):
            q = p(k)
            if at <= t and (t < pick or k == 'meat'): K.text(clamp(q[0] + (125 if k == 'town' else 0), 150), q[1] - (62 if k == 'meat' and t >= pick else 20), s, c, int(44 + 24 * pop(t, at)) + (22 if k == 'meat' and t >= pick else 0), 13)
        if t >= pick:
            q = p('mid'); r = int(150 - 22 * pop(t, pick)); K.ring(q[0], q[1], r, 'ink', 17); K.ring(q[0], q[1], r, 'yellow', 9)
        if 0.12 < t < v('s1') - 0.02: K.text(clamp(a + 40, 130), b - 30, '우와!', 'yellow', 92, 15)
        if pick < t < v('off') - 0.35: K.text(clamp(a + 60, 190), b - 40, '저기부터!', 'yellow', 84, 15)
        if t > v('far'): K.text(clamp(a - 30, 150), b - 22, '다다다다', 'white', 50, 11)
    else:
        up, bite, op = v('up'), v('bite'), v('open'); now = t >= op
        if t < up + 0.35: K.tag(492, 46, '가까이 가 보니...', 'white', 52)
        K.text(262, 848, '가까이서 보니' if now else '멀리서 봤을 때', 'white', 50, 5); K.text(700, 848, '거인의 모자!' if now else '고기 언덕', 'yellow' if now else 'white', 64, 6)
        if bite < t < up: K.text(clamp(a + 200, 130), max(150, b + 40), '앙!', 'yellow', 104, 16)
        if up - 0.25 <= t < up + 0.4: K.text(492, 690, '우르르르...', 'red', 92, 15)
        if t >= op + 0.12: q = p('eye'); K.text(clamp(q[0] - 330, 150), q[1] - 60, '...누구?', 'white', 72, 13)
        if t >= op + 0.5: K.text(clamp(a + 318, 200), max(120, b + 46), '모자였어?!', 'yellow', 78, 14)
