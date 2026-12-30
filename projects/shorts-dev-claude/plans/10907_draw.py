"""Labels for 10907. G1 the monster that asks, G2 the spare choice, G3 the result, D1/D2 one scared friend with one or two things to do, G4/G5 walking together and the trailer's own promise."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def oval(K, x, y, rx, ry, c, w):
    import math
    P = [(x + rx * math.cos(i * math.pi / 18), y + ry * math.sin(i * math.pi / 18)) for i in range(37)]
    for a, b in zip(P, P[1:]): K.line(a, b, c, w)
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 60, '싸우려는데, 몬스터가...', 'white', 54)
        if t > 0.36: K.box(592, 246, 976, 610, 'white', 4, 'white'); K.line((600, 434), (566, 446), 'white', 24); K.text(784, 356, '괴롭히지', 'ink', 88, 0); K.text(784, 490, '말아 줘...', 'ink', 84, 0)
    elif shot == 'G2':
        K.tag(492, 60, '이 게임의 버튼은...', 'white', 54); K.text(250, 830, '때리기', 'red', 84, 12)
        if t > 0.75: K.text(716, 830, '살려 주기!', 'yellow', int(92 + 14 * (1 - pop(t, 0.75))), 14)
        if 1.06 < t < 1.5: oval(K, 272, 494, 150, 52, 'ink', 15); oval(K, 272, 494, 150, 52, 'mint', 8)
    elif shot == 'G3':
        K.tag(492, 60, '살려 준 뒤에...', 'white', 54)
        if t > 0.4: oval(K, 240, 518, 176, 46, 'ink', 15); oval(K, 240, 518, 176, 46, 'mint', 8); K.text(492, 156, '이겼어요!', 'mint', int(98 + 12 * (1 - pop(t, 0.4))), 15)
    elif shot == 'G4':
        K.tag(492, 60, '몬스터 친구와 함께', 'white', 54)
    else:
        K.tag(492, 60, '예고편의 한마디', 'white', 54); K.text(492, 760, '아무도 안 죽어도 되는', 'white', 72, 12); K.text(492, 850, 'RPG!', 'yellow', 84, 13)
def button(K, x0, x1, s, state):
    c, fill, tc = {'idle': ('white', 'navy', 'white'), 'new': ('mint', 'navy', 'mint'), 'on': ('gold', 'gold', 'ink'), 'good': ('mint', 'mint', 'ink')}[state]
    K.box(x0, 810, x1, 886, c, 6, fill); K.text((x0 + x1) / 2, 847, s, tc, 50, 0)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 900, 'navy', 4, 'ink'); K.text(186, 847, '할 수 있는 일', 'white', 44, 4); x, y = p('kit')
    if shot == 'D1':
        ar, go, g, hit = v('ar'), v('p'), v('g'), v('hit'); K.tag(492, 46, '눈싸움터에 겁먹은 친구' if t < g else '친구는 그대로인데...', 'white', 50)
        button(K, 352, 632, '지나가기', 'on' if go <= t < go + 0.7 else 'idle')
        if 0.15 < t < go: K.text(clamp(x + 30, 180), y - 84, '덜덜덜...', 'cyan', 70, 13)
        if go < t < go + 0.75: a, b = p('dog'); K.text(clamp(a - 60, 110), b - 176, '쌩~', 'white', 78, 13)
        if t > g + 0.1:
            a, b = p('rock1'); c, d = p('rock2'); K.text(a - 42, b + 62, '돌', 'white', 72, 13); K.text(c + 34, d + 66, '돌', 'white', 72, 13)
            K.text(x + 8, y - 74, '이것도 돌?' if t < hit else '땡!', 'red' if t < hit else 'yellow', 84 if t < hit else 100, 15)
    else:
        b, go, hc, run, h1, h2, ar, gv, hit = (v(k) for k in ('b', 'p', 'hc', 'go', 'h1', 'h2', 'ar', 'gv', 'hit')); K.tag(492, 46, '같은 곳, 같은 친구' if t < run else '이제 같이 갈 수 있어요', 'white', 50)
        button(K, 352, 632, '지나가기', 'idle')
        if t > b: k = int(16 * (1 - pop(t, b))); button(K, 660 - k, 930 + k, '손잡기', 'good' if t >= go else 'new')
        if t < go: K.text(clamp(x + 30, 180), y - 84, '덜덜덜...', 'cyan', 70, 13)
        if hc < t < run + 0.25: a, c = p('paw'); K.text(a, c - 200, '꼭!', 'yellow', 92, 15)
        a, c = p('umb')
        for h in (h1, h2):
            if h < t < h + 0.34: K.text(clamp(a + 30, 90), c - 66, '탁!', 'white', 86, 14)
        if ar < t < gv + 0.1: K.text(clamp(x, 170), y - 130, '살았다!', 'yellow', 86, 14)
        if gv < t < hit: K.text(clamp(x + 110, 170), y - 190, '이거 써!', 'white', 84, 14)
        if t >= hit: a, c = p('dog'); K.text(clamp(a + 30, 170), c - 128, '땡!' if t < hit + 0.45 else '고마워!', 'yellow', 92, 15)
