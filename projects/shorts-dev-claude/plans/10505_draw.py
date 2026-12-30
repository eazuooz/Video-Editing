"""Labels for 10505. Question marks follow the cat's glances while the three doors are equal; the dashed line is an illustration of its look, not a measured gaze."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '그래도 눈은 저 문으로', 'yellow', 50) if t > 1.35 else K.tag(492, 846, '화살표도 안내문도 없다', 'white', 50)
    if shot == 'G2': K.tag(492, 846, '어두운 복도, 밝은 곳 하나', 'yellow', 48)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    def look(i):
        (x0, y0), (x1, y1) = p('head'), p(f'd{i}'); q = min(1, (t - v('tlock')) / 0.16)
        if 0 < q and t < v('tgo') + 0.05: K.line((x0, y0 - 6), (x0 + (x1 - x0) * 0.86 * q, y0 - 6 + (y1 - y0) * 0.86 * q), 'yellow', 8, (22, 14))
        if v('tgo') - 0.1 < t < v('tgo') + 0.8: K.text(x1 + (-150 if i == 2 else 160), y1 - 20, '쏙!', 'green', 116, 12)
    if shot == 'D1':
        w = int(v('who'))
        if t < v('toff'): K.tag(492, 50, '문 셋이 똑같이 밝다', 'white', 50)
        else: K.tag(492, 50, '오른쪽 등불은 그대로, 나머지만 껐다', 'yellow', 46)
        if w >= 0: x, y = p(f'd{w}'); K.text(x, y, '?', 'yellow', 170, 14)
        look(2)
        if t > v('tgo') + 0.75: K.tag(492, 852, '대비 (Contrast)', 'cyan', 56)
    if shot == 'D2':
        K.tag(492, 50, '빛은 셋 다 똑같다', 'white', 50) if t < v('tarch') + 0.5 else K.tag(492, 50, '틀을 겹겹이 세웠을 뿐', 'yellow', 50)
        look(0)
        if t > v('tgo') + 0.75: K.tag(492, 852, '프레이밍 (Framing)', 'cyan', 56)
    if shot == 'D3':
        K.tag(492, 50, '셋 다 튀면, 튀는 문이 없다', 'red', 50)
        for i in range(3):
            if t > 0.1 + 0.22 * i: x, y = p(f'a{i}'); K.text(x, y + (10 if int(t * 6 + i) % 2 else -6), '여기!', ('red', 'green', 'cyan')[i], 78, 10)
