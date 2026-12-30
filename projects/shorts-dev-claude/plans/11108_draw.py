"""Labels for 11108. G1 one room too many, D1 a can by the door, D2 the can at the far end and the way out measured by the scene, D3 greed above and the blocked exit below, D4 the back door, D5 whole rooms shuffled, G2 out through the window.
The multiplier of D2 is the length of the long route divided by the length of the short one, both measured in the scene."""
IN = {'G1': 46.62, 'G2': 81.8}
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1':
        if q < 48.12: K.text(492, 700, '조금만 더 안쪽…', 'white', int(62 + 16 * pop(t, 0.05)), 18)
        elif q < 48.62: K.text(250, 300, '끼익…', 'yellow', 84, 20)
        else: K.text(492, 720, '아, 괜히 열었다!', 'red', int(74 + 24 * pop(q, 48.62)), 20)
    else:
        if q < 83.5: K.text(492, 716, '앞문은 좀비 천지!', 'white', int(60 + 16 * pop(t, 0.05)), 18)
        else: K.text(630, 722, '창문으로 탈출!', 'mint', int(70 + 22 * pop(q, 83.6)), 20)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    if shot == 'D1':
        b, d = v('b'), v('d')
        low('문 앞에 두면', '챙기고 끝!', 'yellow', 68)
        if b <= t < d: K.text(560, 420, '끝!', 'yellow', int(100 + 50 * pop(t, b)), 24)
        elif t > d + 0.3: K.text(clamp(p('dog')[0] + 300, 240), p('dog')[1] + 70, '하암~ 시시해', 'white', int(54 + 18 * pop(t, d + 0.3)), 17)
    elif shot == 'D2':
        m, b = v('m'), v('b')
        if t < b: low('물건만', '깊숙이!', 'yellow', 70)
        else: low('나올 길이', f"{round(v('mul'))}배!", 'red', 80)
        if m <= t < b - 0.1: K.text(492, 54, '어… 멀다', 'white', int(62 + 18 * pop(t, m)), 18)
        elif t > b + 0.1: K.text(492, 54, '언제 나가지?', 'red', int(64 + 20 * pop(t, b + 0.1)), 19)
    elif shot == 'D3':
        j, h = v('jam'), round(v('have'))
        low('욕심내는 동안', '출구가 막힌다', 'red', 58, 50)
        if t < j + 0.25: K.text(270, 76, '하나만 더!', 'yellow', int(58 + 6 * (h % 2) + 12 * pop(t, 0.05)), 18)
        else: K.text(270, 76, '헉!', 'white', int(84 + 34 * pop(t, j + 0.25)), 20)
        if j - 0.55 < t < j: K.text(780, 470, '으어어~', 'mint', 60, 17)
        elif t >= j: K.text(770, 474, '꽉 막힘!', 'red', int(62 + 26 * pop(t, j)), 18)
    elif shot == 'D4':
        lit, ps, fr, st = v('lit'), v('pass'), v('free'), v('stuck')
        if t < lit: low('출구가 하나면', '그냥 함정', 'red', 64, 50)
        else: low('뒷문이 있으면', '도망칠 수 있다', 'mint', 56, 50)
        if lit < t < ps: x, y = p('exit'); K.text(clamp(x + 260, 200), y, '뒷문이다!', 'yellow', int(64 + 24 * pop(t, lit)), 19)
        elif ps <= t < st - 0.05: K.text(690, 130, '통조림은 포기!', 'white', int(60 + 20 * pop(t, ps)), 18)
        if t > st: K.text(740, 340, '끼었다!', 'yellow', int(80 + 34 * pop(t, st)), 21)
        if t > fr + 0.1: K.text(118, 350, '휴~', 'mint', int(66 + 24 * pop(t, fr + 0.1)), 19)
    elif shot == 'D5':
        s0, dr = v('s0'), v('dr')
        if t < s0: low('방 모양은', '손으로!', 'yellow', 70)
        elif t < dr: low('놓는 자리는', '랜덤!', 'mint', 74)
        else: low('물건도 좀비도', '따로 랜덤!', 'mint', 64, 50)
        if s0 < t < dr: K.text(492, 60, '방째로 쓱쓱~', 'white', int(54 + 16 * pop(t, s0)), 18)
        elif t >= dr: K.text(492, 60, '매번 다른 동네!', 'yellow', int(56 + 20 * pop(t, dr)), 19)
