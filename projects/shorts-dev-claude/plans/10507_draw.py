"""Labels for 10507. The cliff never changes; the labels name what can be seen from the edge and the term for that state."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 858, '그런데 뛰었다!', 'yellow', 52) if t > 1.75 else K.tag(492, 858, '발밑은 안개뿐', 'white', 50)
    if shot == 'G2': K.tag(492, 60, '바나나가 먼저 떨어졌다', 'yellow', 52)
    if shot == 'G3': K.tag(492, 46, '아래엔 새로운 세상!', 'green', 50) if t > 1.12 else K.tag(492, 46, '그래서 뛰어들 수 있었다', 'white', 48)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; cx, cy = p('cat'); cx = min(800, max(150, cx)); cy = max(148, cy)
    if shot == 'D1':
        K.tag(492, 50, '착지할 곳이 보인다', 'white', 50); x, y = p('land')
        if t < v('tjump') + 0.3: b = 12 * abs((t * 2.4) % 2 - 1); K.arrow((x, y - 150 - b), (x, y - 34 - b), 'green', 16, 44); K.text(x, y - 200 - b, '여기!', 'green', 78, 10)
        elif t > v('tland'): K.text(cx, cy, '착지!', 'green', 96, 11)
        if t > 0.6: K.tag(492, 862, '확실성 (Certainty)', 'cyan', 52)
    if shot == 'D2':
        K.tag(492, 50, '구름이 전부 가렸다', 'white', 50)
        if 0.7 < t < v('tice'): K.text(cx, cy, '?', 'yellow', 120, 12)
        elif t >= v('tice'): K.text(cx + 20, cy - 6, '얼음!', '#bdf1ff', 104, 12); K.tag(492, 862, '불확실성 (Uncertainty)', 'cyan', 52)
    if shot == 'D3':
        if t < v('tcut'):
            K.tag(492, 50, '가시 끝만 살짝 보인다', 'white', 50); x, y = p('spike'); q = t - v('tback')
            K.ring(x, y, 156 + 8 * abs((t * 2.4) % 2 - 1), 'red', 10)
            if 0 < q: K.text(cx, cy, '안 해!', 'red', 92, 11)
            elif t > 0.25: K.text(cx, cy, '헉!', 'red', 100, 11)
            if t > 0.5: K.tag(492, 862, '위험 (Risk)', 'cyan', 52)
        else:
            sure = t > v('tland'); K.tag(492, 50, '물이다! 안전하다' if sure else '물고기가 튀어 오른다', 'green' if sure else 'white', 50)
            if sure: K.text(cx, cy, '풍덩!', '#bdf1ff', 104, 12)
            elif t < v('tleap') and t > v('tcut') + 0.35: K.text(cx, cy, '오!', 'yellow', 104, 12)
            K.tag(492, 862, '단서가 있으면 고를 수 있다', 'yellow', 52)
