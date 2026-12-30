"""Labels for 10606. The number of snowballs that landed or were stopped comes from the scene, which computes every path against the walls."""
def game(K, shot, t):
    if shot == 'G1':
        if t < 0.95: K.tag(492, 60, '벌판에서 모닥불 쬐는 중~', 'yellow', 50); K.ring(464, 458, 62, 'yellow', 7)
        elif t < 1.5: K.tag(492, 60, '…뒤에 저거 뭐야?!', 'white', 56); K.arrow((770, 300), (600, 225), 'red', 11, 34)
        else: K.tag(492, 60, '피할 벽이 하나도 없다!', 'red', 54)
    if shot == 'G2': K.tag(492, 60, '모닥불 = 여기선 쉬어도 돼!', 'white', 50)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('c1'); fx, fy = p('fort'); n = int(v('landed') + 0.5); s = int(v('stopped') + 0.5)
    if shot == 'D1':
        K.tag(492, 48, '모닥불은 뻥 뚫린 벌판에', 'white', 50)
        if t < v('tarr'): K.text(clamp(fx, 200), fy + 60, '깜깜… 무서워', 'grey', 58, 9)
        if v('tgo') - 0.25 < t < v('tgo') + 0.4: a, b = p('fire'); K.text(clamp(a, 215), b - 50, '오, 저기 환하다!', 'yellow', 58, 9)
        if v('tarr') + 0.2 < t < v('tmad'): K.text(clamp(x, 190), y - 20, '따뜻해~ ♥', 'yellow', 68, 10)
        if v('tmad') < t < v('th0') + 0.12: a, b = p('m2'); K.text(a - 135, b + 170, '씨익…', 'red', 72, 11)
        if n and n < 15 and t < v('thit') + 0.3: k = n % 3; K.text(clamp(x + (-190, 20, 200)[k], 90), y + (30, -25, 45)[k], '퍽!', 'white', (84, 98, 90)[k], 12)
        if n >= 15: K.text(clamp(x, 160), y - 30, '에취~!', 'white', 84, 12)
        if n: K.tag(492, 858, '맞은 눈덩이 %d개' % n, 'red', 56)
    if shot == 'D2':
        K.tag(492, 48, '모닥불만 옮겼다! 벽·눈사람은 그대로', 'white', 44)
        if 0.05 < t < 0.85: a, b = p('fire'); K.text(clamp(a, 170), b - 60, '불만 이사~!', 'yellow', 62, 10)
        if v('tarr') + 0.2 < t < v('th0') + 0.25: K.text(clamp(x, 190), y - 20, '따뜻해~ ♥', 'yellow', 68, 10)
        if v('tmad') < t < v('th0') + 0.12: a, b = p('m2'); K.text(a - 135, b + 170, '씨익…', 'red', 72, 11)
        if s and s < 15 and t < v('thit') + 0.3: k = s % 3; K.text(clamp((fx - 330, fx - 215, fx + 170)[k], 60), fy + (190, -35, -45)[k], '툭!', 'white', 70, 10)
        if t > v('th0') + 0.6: K.text(clamp(x, 160), y - 20, '메롱~!', 'green', 80, 11)
        if s: K.tag(492, 858, '벽에 막힘 %d개   |   맞은 눈덩이 0개' % s, 'green', 46)
