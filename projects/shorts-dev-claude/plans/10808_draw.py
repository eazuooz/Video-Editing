"""Labels for 10808. The box over the stairs follows the gap between them: first a floor, then a pit. The panel shows which of the four steps the cat is at."""
IN = {'G1': 44.55, 'G2': 44.3}
GAP1 = [(44.35, 795), (44.51, 689), (44.66, 573), (44.82, 474), (44.97, 413), (45.89, 413), (46.05, 404), (46.20, 357), (46.35, 298), (46.51, 210), (46.66, 118)]
GAP2 = [(47.43, 905), (47.58, 856), (47.74, 797), (47.89, 734), (48.20, 734), (48.35, 722), (48.51, 686), (48.66, 628), (48.82, 547), (48.97, 441), (49.12, 335), (49.28, 232), (49.43, 130)]
STEP = ['소개', '발전', '변주', '확인']
def at(keys, q):
    for (a, x), (b, z) in zip(keys, keys[1:]):
        if q <= b: return x + (z - x) * max(0, (q - a) / (b - a))
    return keys[-1][1]
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        K.tag(492, 60, '계단을 넘었더니…' if q < 46.72 else '또 계단이라고?!', 'white' if q < 46.72 else 'yellow', 56)
        return
    first = q < 46.62; K.tag(492, 60, '첫 번째 계단' if first else '두 번째 계단', 'white', 56)
    if q < 46.55:
        x = at(GAP1, q); K.box(x - 73, 640, x + 73, 786, 'ink', 18, None); K.box(x - 73, 640, x + 73, 786, 'green', 9, None)
        K.text(max(300, min(684, x + 80)), 300, '떨어져도 바닥!', 'green', 84, 13)
    if 47.45 <= q < 49.36:
        x = at(GAP2, q); K.box(x - 73, 500, x + 73, 900, 'ink', 18, None); K.box(x - 73, 500, x + 73, 900, 'red', 9, None)
        if q < 48.64: K.text(240, 300, '진짜 구덩이!', 'red', 78, 12)
    if q >= 48.64: K.text(748, 220, '이미 해 본 점프!', 'yellow', 62, 11)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; w1, w2, w3, w4, T, R = (v(k) for k in ('vw1', 'vw2', 'vw3', 'vw4', 'jt', 'rest')); cx, cy = p('cat')
    if one:
        K.tag(492, 46, '연습도 없이 마지막 욕조부터!', 'white', 48); n = (t >= w1 + T) + (t >= w2 + T)
        if w1 + T <= t < w1 + T + 0.7: K.text(clamp(cx, 170), 300, '풍덩!', 'yellow', 104, 14)
        if t >= w2 + T: K.text(clamp(cx + 40, 250), 300, '또 풍덩!', 'yellow', 104 if t < w2 + T + 0.1 else 94, 14)
        if t < w1 - 0.05: a, b = p('milk'); K.text(clamp(a, 130), b - 30, '우유다!', 'white', 56, 10)
        K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(330, 848, '물에 빠진 횟수', 'white', 52, 3); K.text(780, 846, '%d번' % n, 'red' if n else 'grey', 74, 4); return
    h1 = w1 + T + 0.5; e4 = w4 + 3 * T + 2 * R; step = 0 if t < h1 + T else 1 if t < w2 + T else 2 if t < w3 + 2 * T + R else 3
    K.tag(492, 46, '점프는 그대로, 조건만 하나씩!', 'white', 48); done = t >= e4
    lab = [('빈 욕조', 'white'), ('물이 있는 욕조', 'cyan'), ('떠다니는 오리', 'yellow'), ('안내 없이 혼자!', 'gold')][step]
    if not done: K.tag(492, 142, lab[0], lab[1], 54)
    if w1 + T <= t < h1 + 0.1: K.text(clamp(cx + 40, 240), 420, '떨어져도 폭신~', 'green', 66, 11)
    if done:
        K.text(400, 170, '혼자서도 성공!', 'green', 84, 13)
        if t > e4 + 0.42: K.text(clamp(cx + 30, 130), cy - 60, '캬~!', 'yellow', 80, 12)
    for i, n in enumerate(STEP):
        x = 30 + 231 * i; now = i == step and not done; ok = i < step or done; K.box(x + 5, 798, x + 226, 896, 'yellow' if now else 'green' if ok else 'navy', 6 if now or ok else 4, 'ink'); K.text(x + 116, 848, '%d %s' % (i + 1, n), 'yellow' if now else 'green' if ok else 'grey', 50, 3)
