"""11203 (level design 12.03) labels: the stolen flag in the trailer, one-way pile-up, the bridge that is fast but seen, the friend on the lookout, both teams at the same time."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c): K.ring(int(x), int(y), int(r), 'ink', 19); K.ring(int(x), int(y), int(r), c, 10)
IN = {'G1': 9.12}
FLAG = [(9.08, 89, 460), (9.24, 232, 416), (9.40, 361, 414), (9.50, 470, 420)]
def game(K, shot, t):
    big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1':
        q = IN[shot] + t
        if q < 9.5: x, y = track(FLAG, q); ring(K, max(80, x), y, 78 + 34 * (1 - pop(t, 0.0)), 'gold')
        big('훔쳤다!', 0.46, 'gold')
    if shot == 'G2': big('다 몰려와!', 0.1, 'white')
    if shot == 'G3': big('깃발 지키기', 0.1, 'cyan')
    if shot == 'G4': big('힘 합치기!', 0.05, 'gold')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=54): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    def say(k, s, c, a, z, m=140, dy=26): x, y = p(k); K.text(clamp(x, m), max(60, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    if shot == 'D1':
        low('가는 길 1개', '다 뒤엉켜요!', 'red')
        if t >= v('hit') + 0.05: x, y = p('cloud'); K.text(x, y - 6 + 5 * ((int(t * 12) % 2) * 2 - 1), '우당탕!', 'gold', int(56 + 38 * pop(t, v('hit') + 0.05)), 7)
    elif shot == 'D2':
        h = v('hit1')
        if t < h: low(f"옆길 {v('round'):.1f}초", f"다리 {v('bridge'):.1f}초", 'yellow', 66, 58)
        else: low('빠르지만', '한눈에 보여요!', 'red')
        if v('t0') + 0.45 <= t < h: say('red', '다 보인다!', 'gold', v('t0') + 0.45, 66, 185)
        if v('wet') + 0.05 <= t: say('dog', '풍덩!', 'white', v('wet') + 0.05, 76, 120, 60)
        if t >= v('wet') + 0.62: say('duck', '내 거!', 'yellow', v('wet') + 0.62, 56, 90, 40)
    elif shot == 'D3':
        low('할 일 나누기', '나르기 + 막기', 'green', 62, 52)
        if v('t0') + 0.1 <= t < v('arrive') - 0.35: say('dog', '나르기!', 'yellow', v('t0') + 0.1, 64, 130, 46)
        if t >= 0.5 and t < v('arrive') + 0.05: say('friend', '막아 주기!', 'cyan', 0.5, 62, 175, 4)
        if v('land') + 0.3 <= t: say('red', '으, 차가워…', 'white', v('land') + 0.3, 50, 160, 22)
        if t >= v('arrive') + 0.05: say('dog', '만세!', 'gold', v('arrive') + 0.05, 74, 120, 60)
    else:
        r = v('run'); K.text(268, 848, f'파랑 {r:.1f}초', 'cyan', 62, 6); K.text(716, 848, f'빨강 {r:.1f}초', 'red', 62, 6)
        if t >= v('arrive') + 0.05: K.text(492, 330, '동시에 도착!', 'gold', int(52 + 34 * pop(t, v('arrive') + 0.05)), 7)
