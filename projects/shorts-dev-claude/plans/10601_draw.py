"""Labels for 10601. Hearts sit above each cat; both halls show the same start, and only the rule named at the top of each half differs."""
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 34, '기본 난이도는 저절로 낫지 않는다', 'white', 44); K.ring(880, 696, 66, 'yellow', 7); K.text(880, 596, '체력', 'yellow', 60, 9)
        if 2.3 < t: K.text(440, 470, '퍽!', 'red', 170, 16)
    if shot == 'G2': K.tag(492, 864, '가장 쉬운 난이도는 위급하면 저절로 낫는다', 'white', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    def hearts(x, y, n, pop=0):
        for i in range(3): K.text(x + (i - 1) * 62, y, '♥', 'red' if i < n else 'grey', 70 + (22 if pop and i >= pop else 0), 8)
    if shot == 'D1':
        K.line((492, 0), (492, 908), 'navy', 12, None); K.tag(246, 50, '쉬면 낫는 곳', 'green', 54); K.tag(738, 50, '약으로만 낫는 곳', 'red', 50)
        for i in (0, 1):
            x, y = p('cat%d' % i); n = int(v('h%d' % i)); hearts(x, y, n)
            for a in ('a1', 'a2'):
                if v(a) < t < v(a) + 0.3: K.text(x, y + 78, '아야!', 'yellow', 78, 10)
        if v('safe') < t: K.tag(492, 862, '숨어서 쉰 시간 %d초' % int(t - v('safe')), 'white', 48)
        if v('r2') + 0.1 < t: x, y = p('cat0'); K.text(x, y - 88, '휴~ 다 나았다', 'green', 60, 9)
        if v('k2') + 1.5 < t: x, y = p('cat1'); K.text(x, y - 88, '왜 안 나아?!', 'red', 72, 10)
    if shot == 'D2':
        x, y = p('cat1'); hearts(x, y, int(v('h1'))); K.tag(492, 50, '바뀐 건 약의 자리 하나', 'white', 50); X = clamp(x, 200)
        if v('away') + 0.75 < t < v('go'): K.text(X, y - 88, '저기까지…?!', 'yellow', 74, 10)
        elif v('go') < t < v('grab'): K.text(X, y - 88, '으아아아!', 'red', 78, 10)
        elif v('grab') < t < v('grab') + 0.4: K.text(x - 200, y + 20, '꿀꺽!', 'green', 84, 11)
        elif t > v('home'): K.text(X, y - 92, '살았다!', 'green', 104, 12)
        if t > v('k2') + 1.65: K.tag(492, 862, '위험과 보상 (Risk–Reward)', 'cyan', 54)
        elif v('away') + 0.7 < t < v('home') + 0.5: K.tag(492, 862, '빨간 바닥은 대포가 보는 곳', 'red', 50)
