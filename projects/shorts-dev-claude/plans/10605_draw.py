"""Labels for 10605. Rings follow the guards on the ground 14 m below; the gust and the height are the same in both scenes."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '난간도 없는 발판…', 'white', 54)
    if shot == 'G2': K.tag(492, 60, '전망은 최고, 발밑은 아찔', 'white', 50)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); s = v('show')
    if s > 0.05:
        for i in range(3):
            if s > 0.2 * i + 0.1: a, b = p('g%d' % i); K.ring(a, b - 6, 70, 'red', 7); K.text(clamp(a, 60), b - 96, '적', 'red', 48, 8)
        if s > 0.75: a, b = p('way'); K.text(a, b + 14, '안전한 길', 'yellow', 52, 9)
    if shot == 'D1':
        K.tag(492, 48, '난간 있는 다리', 'white', 52)
        if 1.0 < t < v('gust'): K.text(clamp(x + 215, 190), y + 40, '다 보인다!', 'yellow', 70, 10)
        if v('bump') < t < v('bump') + 0.35: K.text(clamp(x + 150, 110), y + 90, '통!', 'white', 84, 11)
        elif t >= v('bump') + 0.35: K.text(clamp(x + 240, 220), y + 50, '휴, 난간 최고!', 'green', 60, 10)
    if shot == 'D2':
        K.tag(492, 48, '난간만 없앴다! 높이·바람은 그대로', 'white', 46)
        if v('pop') + 0.12 < t < v('back') + 0.3: K.text(clamp(x + 180, 150), y + 40, '어어?!', 'yellow', 80, 11)
        elif v('k2') + 0.2 < t < v('gust'): K.text(clamp(x + 180, 160), y + 60, '덜덜덜…', 'white', 72, 10)
        if v('thud') < t < v('thud') + 0.6: a, b = p('drop'); K.text(a + 175, b + 120, '…쿵!', 'white', 64, 9)
        if v('over') < t < v('hang') + 0.1: K.text(clamp(x + 180, 150), y + 90, '으악!', 'red', 92, 12)
        elif t > v('hang') + 0.1: a, b = p('paw'); K.text(clamp(a + 235, 200), b + 120, '살려줘~!', 'red', 76, 11)
