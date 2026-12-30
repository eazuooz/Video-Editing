"""Labels for 10502. The strip at the bottom counts how many new things a room asks the player to learn at once."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '글도 말도 없다', 'yellow', 50)
    if shot == 'G2': K.tag(492, 846, '하나 풀면 다음 판이 이어진다', 'gold', 46)
def strip(K, items):
    K.text(178, 846, '새로 배울 것', 'white', 42, 6); n = len(items); w = 150
    for i, (name, color, mark) in enumerate(items):
        x = 340 + i * (w + 12); K.box(x, 806, x + w, 886, color, 5, 'ink'); K.text(x + w / 2, 846, name + mark, color, 40, 5)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        won = t > v('tdoor') + 0.15; strip(K, [('바람', 'green' if won else 'yellow', '' if won else '?')])
        if t < v('tpot'): K.tag(492, 44, '처음 보는 물건 하나', 'white', 48)
        elif not won: K.tag(492, 44, '틀려도 다치지 않는다', 'yellow', 48)
        else: K.tag(492, 44, '바람이 문에 닿으면 열린다', 'green', 48)
        if v('tpot') < t < v('tpot') + 1.1: x, y = p('pot'); K.text(x - 150, y + 60, '휘잉~', 'white', 64, 8)
        if v('tpot') + 0.85 < t < v('tdoor') - 1.0: x, y = p('door'); K.tag(x + 80, y - 30, '그대로', 'white', 46)
        if won and t < v('tdoor') + 1.2: x, y = p('door'); K.text(x + 30, y - 46, '열렸다!', 'green', 82, 10)
    if shot == 'D2':
        won = t > v('tdoor') + 0.15; strip(K, [('바람', 'green', ''), ('거리', 'green' if won else 'yellow', '' if won else '?')])
        K.tag(492, 44, '같은 규칙이 또 통한다' if won else '문만 더 멀리 옮겼다', 'green' if won else 'white', 48)
        if not won: x, y = p('old'); K.text(x - 10, y + 34, '앞 방의 문 자리', 'white', 36, 6)
        if won and t < v('tdoor') + 1.2: x, y = p('door'); K.text(x - 30, y - 46, '열렸다!', 'green', 82, 10)
    if shot == 'D3':
        lost = t > v('thit') + 0.1; c = 'red' if lost else 'yellow'; strip(K, [(s, c, '?') for s, at in (('바람', 0), ('불', 0.77), ('괴물', 1.2), ('시간', 1.75)) if t >= at])
        left = max(0, int((v('thit') - t) / 0.55) + 1) if t < v('thit') else 0
        K.tag(492, 44, '왜 졌는지 알 수 없다' if lost else '모두 한꺼번에!', 'red' if lost else 'white', 48); K.text(860, 150, '0' if lost else str(min(left, 9)), 'red', 120, 12)
        if lost and t < v('thit') + 0.7: K.text(470, 250, '으악!', 'red', 110, 12)
