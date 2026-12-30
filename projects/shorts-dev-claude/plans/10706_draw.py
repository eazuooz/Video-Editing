"""Labels for 10706. The slices are counted in the scene; the number in the middle is six minus that count. The question mark and the cat's words are staged."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '빈칸이 열두 개나?!' if t < 1.05 else '하나 채우고, 또 하나…', 'white' if t < 1.05 else 'yellow', 54)
    if shot == 'G2': K.tag(492, 60, '이제 몇 칸 안 남았다!' if t < 1.12 else '차원문이 열렸다!', 'white' if t < 1.12 else 'yellow', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); n = int(v('filled')); here = int(v('here')); full = v('full'); a, b = p('pan')
    late = shot == 'D1'; K.tag(492, 46, '마지막에 한꺼번에' if late else '방마다 한 조각씩', 'white', 50)
    if t < full:
        if late: K.text(a, b, '?', 'red', 150 + int(12 * abs((t * 2) % 2 - 1)), 16)
        else: K.text(a, b - 26, str(6 - n), 'yellow', 128, 15); K.text(a, b + 62, '칸 남음', 'white', 44, 9)
    elif not late: K.text(300, 640, '피자 완성!', 'yellow', 92, 13)
    say = lambda s, z: K.text(clamp(x, 200), y - 30 if y > 190 else y + 172, s, 'white', z, 10)
    if late:
        if here == 2: say('얼마나 왔지?', 60)
        if here >= 4 and t < full: say('언제 끝나…', 62)
        if t > full + 0.1: say('이제야…', 70)
    K.tag(492, 862, '받은 조각: %d개' % n, 'green' if n else 'red' if late else 'cyan', 54)
