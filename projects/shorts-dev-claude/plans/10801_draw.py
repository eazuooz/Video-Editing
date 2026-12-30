"""Labels for 10801. The place of the bell is the only thing that changes; the cat's words are staged."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '여긴 어디지?' if t < 1.5 else '설명은 하나도 없다!', 'white' if t < 1.5 else 'yellow', 54)
    if shot == 'G2': K.tag(492, 60, '빛나는 건 이거 하나!' if t < 1.7 else '결과도 바로 휙!', 'white' if t < 1.7 else 'yellow', 54)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); tp = v('tp'); one = shot == 'D1'
    K.tag(492, 46, '안 보이는 초인종' if one else '문 옆 초인종', 'white', 50)
    if one:
        a, b = p('bush')
        if t > 0.95: K.text(clamp(a, 190), b - 96, '초인종은 이 뒤!', 'yellow', 46, 9); K.arrow((a + 10, b - 62), (a + 10, b + 4), 'yellow', 8, 24)
        if 0.72 < t < 1.44: K.text(clamp(x - 96, 210), y - 26, '똑똑! 열어 줘!', 'white', 58, 10)
        if 1.52 < t < 2.14: K.text(clamp(x - 96, 210), y - 26, '어떻게 열지?', 'white', 62, 10)
        if t > 2.55: K.text(clamp(x - 60, 210), y + 2, '덜덜덜…', 'cyan', 72, 11)
        K.tag(492, 862, '초인종 자리: 덤불 뒤', 'red', 52)
    else:
        a, b = p('bell')
        if 1.4 < t < 1.86: K.text(clamp(a + 40, 100), b - 74, '쏙!', 'yellow', 64, 10)
        if 1.58 < t < 2.34: K.text(clamp(x - 30, 160), y - 30, '어, 이거?', 'white', 66, 10)
        if tp <= t < tp + 0.85: K.text(clamp(a + 30, 190), b - 120, '딩동!', 'yellow', 112 if t < tp + 0.12 else 98, 14)
        if t > tp + 0.95: c, d = p('pal'); K.text(clamp(c + 10, 190), d - 22, '어서 와!', 'yellow', 78, 12)
        K.tag(492, 862, '초인종 자리: 문 바로 옆', 'cyan', 52)
