"""Labels for 10504. The strip at the bottom is the word list: spring = jump, spikes = ouch, button = door. An entry is written when the cat has tried the object once."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 836, '물음표 = 뭔가 나온다', 'yellow', 50) if t > 1.75 else K.tag(492, 836, '저 물음표는 뭘까?', 'white', 50)
    if shot == 'G2': K.tag(492, 846, '같은 물음표, 바로 친다', 'green', 48)
def icon(K, kind, x, y):
    if kind == 'spring':
        K.line((x - 30, y + 40), (x + 30, y + 40), '#ff7a4a', 12, None); K.line((x - 30, y - 40), (x + 30, y - 40), '#ff7a4a', 12, None); pts = [(x + (24 if i % 2 else -24), y + 32 - i * 13) for i in range(6)]
        for a, b in zip(pts, pts[1:]): K.line(a, b, 'white', 7, None)
    if kind == 'spike':
        for i in (-1, 0, 1): K.line((x + i * 30 - 14, y + 36), (x + i * 30, y - 34), '#c9d5e6', 8, None); K.line((x + i * 30, y - 34), (x + i * 30 + 14, y + 36), '#c9d5e6', 8, None)
        K.line((x - 48, y + 38), (x + 48, y + 38), '#8fa0ba', 9, None)
    if kind == 'button': K.box(x - 46, y + 18, x + 46, y + 40, '#8fa0ba', 0, '#8fa0ba'); K.box(x - 32, y - 18, x + 32, y + 16, '#e8413c', 0, '#e8413c')
def strip(K, state, live=-1):
    K.box(-4, 694, 988, 912, 'navy', 0, 'navy'); K.line((0, 694), (984, 694), 'white', 5); K.text(74, 724, '단어장', 'grey', 36, 4)
    for i, (kind, word, color) in enumerate((('spring', '점프', 'green'), ('spike', '아야', 'red'), ('button', '문', 'gold'))):
        x = 14 + i * 322; on = state[i]; K.box(x, 752, x + 310, 888, 'yellow' if live == i else 'white' if on else 'grey', 7 if live == i else 4, 'ink')
        if on: icon(K, kind, x + 76, 820); K.text(x + 152, 820, '=', 'white', 60, 4); K.text(x + 230, 820, word, color, 64, 6)
        else: K.text(x + 155, 820, '?', 'grey', 76, 5)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        a, b, c = t > v('tspr') + 0.2, t > v('tspk') + 0.1, t > v('tdoor') + 0.05; strip(K, (a, b, c), 2 if c else 1 if b else 0 if a else -1)
        if v('tspr') + 0.12 < t < v('tspr') + 0.95: x, y = p('cat'); K.text(x + 170, max(70, y + 30), '점프!', 'green', 84, 10)
        if v('tspk') < t < v('tspk') + 0.5: x, y = p('spike'); K.text(x + 60, y - 70, '아야!', 'red', 96, 11)
        if c: x, y = p('door'); K.text(min(x, 860), max(60, y - 30), '열렸다!', 'gold', 76, 10)
    if shot == 'D2':
        a, c = t > v('tspr'), t > v('tbtn'); strip(K, (1, 1, 1), 2 if c else 1 if t > v('tspr') + 0.45 else 0 if a else -1); seen = v('camx') > 6.6
        K.tag(492, 44, '역시 열려 있다!' if seen else '문은 탑 뒤에 있어 안 보인다' if c else '셋이 섞여 나온다', 'green' if seen else 'yellow' if c else 'white', 48)
    if shot == 'D3':
        K.box(-4, 694, 988, 912, 'navy', 0, 'navy'); K.line((0, 694), (984, 694), 'white', 5); K.text(74, 724, '단어장', 'grey', 36, 4); K.text(560, 820, '텅 비었다', 'red', 72, 6)
        for i in range(3): K.box(14 + i * 100, 772, 104 + i * 100, 868, 'grey', 4, 'ink'); K.text(59 + i * 100, 820, '?', 'grey', 60, 5)
        K.tag(492, 44, '모르는 물건만 다섯 개', 'red', 48)
        for i in range(5):
            if t > 0.12 + 0.2 * i: x, y = p(f'q{i}'); K.text(x, y, '?', 'yellow', 92, 11)
