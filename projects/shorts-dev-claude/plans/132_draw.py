"""Labels for 132: attack tickets, whose turn it is, and rings on the opponents who are waiting in the last game shot."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0
    if shot == 'D1':
        if v('struck') > .5: K.tag(492, 48, '피할 곳이 없어요!', 'red', 46)
        else: K.tag(492, 48, '여섯 명이 동시에 온다면?', 'white', 44)
    if shot == 'D2':
        if say == 3 and u > .06: K.tag(492, 48, '공격 표 = 때려도 된다는 허락', 'yellow', 44)
        elif say == 4: K.tag(492, 48, '표를 받은 사람만 공격!' if v('have') > .5 else '표가 날아가요', 'yellow', 44)
        elif say == 5: K.tag(492, 48, '때렸으면 돌려주기' if v('turns') < 1.5 else '이제 다음 사람 차례', 'mint', 44)
    if shot == 'D3':
        if v('struck') > .5: K.tag(492, 48, '하나는 피했는데, 하나는 맞았어요', 'red', 44)
        else: K.tag(492, 48, '이번엔 둘이 같이 와요', 'yellow', 44)
    if shot == 'D4':
        if say == 7: K.tag(492, 48, '표 두 장을 혼자 다 써요', 'yellow', 44)
        elif v('free') < .5: K.tag(492, 48, '표가 돌아왔어요' if v('back') > .5 else '표가 모두 나갔어요', 'yellow', 44)
        else: K.tag(492, 48, '센 주먹은 언제나 하나씩', 'mint', 44)
        if v('given') > .5 and v('back') < .5 and 'big1' in marks: x, y = marks['big1'][:2]; K.tag(min(x, 850), y - 20, '표가 없어서 대기', 'white', 38)
WAIT = {  # seconds from the start of the last shot: centre of the upper body in panel pixels
    'right': [(0, 822, 290), (.10, 830, 290), (.35, 906, 290), (.60, 940, 296), (.85, 918, 316), (1.10, 934, 330), (1.35, 936, 330), (1.60, 906, 318), (1.75, 850, 304)],
    'back': [(0, 420, 206), (.10, 424, 206), (.35, 440, 206), (.60, 442, 212), (.85, 432, 216), (1.10, 488, 208), (1.35, 536, 198), (1.60, 570, 196), (1.85, 582, 194), (2.10, 554, 216), (2.35, 496, 216), (2.65, 452, 210), (2.85, 446, 206), (3.0, 462, 206), (3.6, 520, 206)],
    'left': [(0, 290, 380), (.10, 280, 385), (.35, 212, 385), (.60, 96, 356), (.85, 92, 362), (1.10, 70, 382)],
    'cap': [(1.45, 372, 240), (1.60, 362, 240), (1.85, 308, 258), (2.10, 194, 262), (2.30, 120, 280)]}
def at(keys, t):
    if not keys[0][0] <= t <= keys[-1][0]: return None
    for (a, x0, y0), (b, x1, y1) in zip(keys, keys[1:]):
        if a <= t <= b: q = (t - a) / max(b - a, 1e-6); return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
def game(K, shot, t):
    if shot != 'G3' or t < .15: return
    for name, keys in WAIT.items():
        p = at(keys, t)
        if p: K.ring(p[0], p[1], 74, 'yellow', 8)
