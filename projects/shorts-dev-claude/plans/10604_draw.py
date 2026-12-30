"""Labels for 10604. The golem follows one formula in both scenes; the metres are the length of the path that the cat really ran."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '아무도 없는 바다…?', 'white', 52)
    if shot == 'G2': K.tag(492, 60, '텅 빈 줄 알았는데…!', 'white', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); gx, gy = p('golem')
    if shot == 'D1':
        K.tag(492, 50, '낮은 담: 괴물이 보인다', 'white', 50)
        if t < v('go'): K.text(clamp(x, 200), y, '지나가면…', 'white', 66, 10)
        elif t < v('land'): K.text(clamp(x + 150, 120), y, '지금!', 'yellow', 84, 11)
        else: K.text(clamp(x + 190, 140), y + 60, '냠!', 'green', 90, 11)
        if t > v('land'): K.tag(492, 858, '지름길 %d m' % round(v('walked')), 'green', 56)
    if shot == 'D2':
        K.tag(492, 50, '담만 높였다! 괴물은 똑같이 순찰', 'white', 46); wx, wy = p('top')
        for i in range(3):
            if v('s%d' % i) > 0.5: a, b = p('g%d' % i); K.text(a, b, '?', 'white', 96, 11)
        if v('scare') - 0.05 < t < v('k2') - 0.05: K.text(clamp(x + 170, 150), y + 30, '히익!', 'yellow', 90, 11)
        elif v('k2') < t < v('k3'): K.text(clamp(x, 200), 762, '어디 있지?!', 'yellow', 74, 10); K.tag(492, 858, '모르는 빈칸 (Negative Space)', 'red', 52)
        if v('k3') < t < v('glass') and v('still') == 0: k = v('beat'); K.ring(clamp(wx, 80), wy, 30 + 120 * k, 'white', int(max(2, 10 * (1 - k)))); K.text(clamp(wx, 110), wy, '쿵!', 'red', 96, 12)
        if v('glass') + 0.1 < t:
            if t < v('land'): K.text(clamp(gx, 190), gy, '사실은 여기', 'cyan', 64, 10)
            K.tag(492, 858, '돌아서 %d m' % round(v('walked')) if t < v('land') else '지름길 8 m → 돌아서 %d m' % round(v('walked')), 'red', 54)
        if t > v('land'): K.text(clamp(x + 200, 140), y + 70, '헥헥…', 'white', 72, 10)
