"""Labels for 10705. The distance (12 m) and the number of doors passed are read from the scene; the cat's words are staged."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '저 안에 뭐가 있지?', 'white', 54)
    if shot == 'G2': K.tag(492, 60, '뭔가 비치는데…' if t < 1.05 else '우와, 열렸다!', 'white' if t < 1.05 else 'yellow', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); m = round(v('dist')); at = v('arrive')
    one = shot == 'D1'; K.tag(492, 46, '문이 없는 길' if one else '종이문 세 겹', 'white', 50); a, b = p('king')
    if one:
        if 0.12 < t < 0.98: K.text(clamp(a, 150), b - 62, '다 보인다!', 'yellow', 66, 10)
        if t > at + 0.18: K.text(clamp(x, 220), y - 40, '벌써 끝이야?', 'white', 70, 10)
        K.tag(650, 858, '보물까지 %d m' % m, 'yellow', 54)
    else:
        if 0.62 < t < v('o0') + 0.1: K.text(clamp(x + 40, 200), y - 34, '안 보여!', 'white', 66, 10)
        if v('o0') + 0.35 < t < v('o1') + 0.05: K.text(clamp(x + 60, 220), y - 34, '오, 그림자!', 'white', 64, 10)
        if v('o1') + 0.45 < t < v('o2') + 0.05: K.text(clamp(x + 60, 220), y - 34, '더 커졌다!', 'yellow', 72, 11)
        if t > v('o2') + 0.3: K.text(clamp(a, 235), b - 74, '황금 생선이다!', 'yellow', 74, 11)
        n = int(v('passed')); K.tag(650, 858, '보물까지 똑같이 %d m' % m if t < v('tk2') else '지나온 문: %d개' % n, 'yellow' if t < v('tk2') else 'cyan', 54)
