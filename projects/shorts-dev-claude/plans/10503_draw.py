"""Labels for 10503. The strip at the bottom is a small dictionary: what the red square has meant so far, with one mark for every time it was tried."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '빨간 네모 = 달려가서 밟는 곳', 'yellow', 46)
    if shot == 'G2': K.tag(492, 846, '빨간색은 또 길이었다', 'green', 48)
def strip(K, meaning, color, marks):
    K.box(-4, 694, 988, 912, 'navy', 0, 'navy'); K.line((0, 694), (984, 694), 'white', 5)
    K.box(50, 744, 158, 852, 'white', 0, 'white'); K.box(60, 754, 148, 842, '#f02f2f', 0, '#f02f2f'); K.text(208, 798, '=', 'white', 84, 6); K.text(470, 798, meaning, color, 66, 7)
    K.text(842, 740, '지금까지', 'grey', 34, 4)
    for i, ok in enumerate(marks):
        x, y = 760 + i * 56, 812
        if ok: K.line((x - 18, y), (x - 5, y + 16), 'green', 10, None); K.line((x - 5, y + 16), (x + 20, y - 20), 'green', 10, None)
        else: K.line((x - 18, y - 18), (x + 18, y + 18), 'red', 10, None); K.line((x + 18, y - 18), (x - 18, y + 18), 'red', 10, None)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        one, two, aha = t > v('open') + 0.2, t > v('open2') + 0.2, t > v('aha')
        strip(K, '여기로 가라!' if aha else '문이 열린다?' if one else '???', 'cyan' if aha else 'yellow' if one else 'white', [1] * (one + two))
        if t < 0.95: x, y = p('plain'); K.tag(x, y, '안 열린다', 'white', 44)
        if v('open') - 1.0 < t < v('open'): x, y = p('cat'); K.text(x - 90, y - 10, '?', 'yellow', 110, 12)
        if v('open') + 0.05 < t < v('next') - 0.05: x, y = p('sign'); K.text(x - 215, y + 60, '열렸다!', 'green', 76, 10)
        if two and t < v('aha') + 0.3: x, y = p('sign'); K.text(x + 330, y + 60, '또 열렸다!', 'green', 76, 10)
    if shot == 'D2':
        won = t > v('open') + 0.15; strip(K, '여기로 가라!', 'cyan', [1] * (2 + won)); K.tag(492, 44, '설명 없이 바로 간다' if won else '이번엔 문이 네 개', 'green' if won else 'white', 48)
    if shot == 'D3':
        bad = t > v('trap') + 0.05; late = t > v('next') + 0.3
        strip(K, '못 믿겠다' if late else '함정?!' if bad else '여기로 가라!', 'red' if bad else 'cyan', [1, 1, 1] + ([0] if bad else []))
        if not late: K.tag(492, 44, '약속이 깨졌다' if bad else '함정 문에도 같은 네모를', 'red' if bad else 'white', 48)
        if bad and t < v('trap') + 0.75: x, y = p('glove'); K.text(x + 120, y, '으악!', 'red', 104, 12)
        if late: K.tag(492, 44, '진짜 길일까, 또 함정일까', 'yellow', 48); x, y = p('cat'); K.text(x, y - 40, '?', 'yellow', 120, 12)
