"""Labels for 150: loose or joined blocks, how many bodies are calculated, the centre of weight, and which blocks a cut leaves hanging."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0)
    if shot == 'D1': K.tag(492, 48, '여덟 조각이 따로따로' if v('hit') > .5 else '맞대 놓기만 했어요', 'red' if v('hit') > .5 else 'white', 44)
    if shot == 'D2':
        if v('hit') > .5: K.tag(492, 48, '뒤쪽만 밀었는데 다 같이!', 'mint', 44)
        else: K.tag(492, 48, f"붙인 곳 {int(v('n'))} / 7", 'yellow', 44)
    if shot == 'D3':
        if v('mode') > .5:
            K.tag(492, 48, '노란 점 = 무게 한가운데', 'yellow', 44); K.ring(marks['com'][0], marks['com'][1], 34, 'yellow', 7)
        elif v('n') <= 8: K.tag(492, 48, f"따로 계산하면 {int(v('n'))}개…", 'white', 44)
        else: K.tag(492, 48, '묶어서 계산하면 1개!', 'mint', 46)
    if shot in ('D4', 'D5'):
        if v('done') > .5: K.tag(492, 48, '끊긴 쪽만 떨어져요' if shot == 'D4' else '다른 길로 이어져 있어요!', 'red' if shot == 'D4' else 'mint', 44)
        elif v('trace') > .5: K.tag(492, 48, '어디까지 이어졌을까?', 'white', 44)
        elif v('cut') > .5: K.tag(492, 48, '싹둑!', 'red', 50)
        else: K.tag(492, 48, '노란 줄 = 연결' if shot == 'D4' else '받침을 하나 더 붙였어요', 'yellow', 44)
        if shot == 'D5' and v('cut') < .5: x, y = marks['brace'][:2]; K.arrow((x + 40, y + 190), (x + 8, y + 34), 'yellow', 10, 30)
A = [(1.38, 446, 400), (1.6, 417, 505), (1.8, 384, 633), (2.02, 342, 822)]; B = [(2.58, 460, 420), (3.0, 426, 585), (3.42, 378, 812)]
def at(P, t):
    for (a, x, y), (b, p, q) in zip(P, P[1:]):
        if a <= t <= b: u = (t - a) / (b - a); return x + (p - x) * u, y + (q - y) * u
def game(K, shot, t):
    if shot != 'G2': return
    c = at(A, t) or at(B, t)
    if c: K.ring(c[0], c[1], 62, 'yellow', 9); K.tag(c[0] + 215, c[1], '떨어진 조각', 'yellow', 40)
