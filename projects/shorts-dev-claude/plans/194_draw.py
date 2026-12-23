"""Labels for 194: a place written on every bun, the gaps between them, and the two numbers that change."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900)
    if shot == 'D1':
        K.tag(492, 48, '빵마다 자리를 적으면?' if t < 1.6 else '적자마자 옛날 숫자!', 'yellow' if t < 1.6 else 'red', 52)
        for i in range(4):
            x, y = at(f'b{i}'); K.tag(x, y + 34, str(int(v(f'p{i}'))), 'red' if v(f'old{i}') else 'white', 54)
        K.tag(492, 850, f"다시 적은 횟수  {int(v('count'))}번", 'red', 50)
    if shot == 'D2':
        K.tag(492, 48, '간격은 그대로!' if v('same') else '빵 사이 간격 적기', 'mint' if v('same') else 'yellow', 52)
        if t < 0.55:
            for i in range(4): x, y = at(f'b{i}'); K.tag(x + 60 * t * (i - 1.5), y + 34 - 160 * t + 2600 * t * t, '?', 'red', 54)
        if v('gap'):
            for k in range(1, 4): x, y = at(f'n{k}'); K.tag(x, y + 40, str(int(v(f'g{k}'))), 'mint' if v('same') else 'white', 58)
            if v('same'): K.tag(492, 830, '움직여도  2 · 1 · 3', 'mint', 62)
    if shot in ('D3', 'D4'):
        jam = shot == 'D4'; K.tag(492, 48, ('빈틈만 하나씩 줄이기' if v('done') else '앞이 막혔다!') if jam else '딱 두 숫자만 바꾸기', ('mint' if v('done') else 'red') if jam else 'mint', 52)
        for k in range(5):
            n = int(v('front') if k == 0 else v('rear') if k == 4 else v(f'g{k}')); hot = v('on') and (k == v('hot') or k == 4); x, y = at(f'n{k}'); x = min(max(x, 42), 942)
            K.tag(x, y + 40, str(n), 'black' if hot else 'white', 66 if hot else 54, 'yellow' if hot else 'ink')
        def card(x, name, n, on):
            K.box(x - 190, 770, x + 190, 880, 'yellow' if on else 'grey', 5, 'ink'); K.text(x - 70, 825, name, 'yellow' if on else 'white', 46); K.text(x + 120, 825, str(n), 'yellow' if on else 'white', 76)
        h = int(v('hot')); card(250, '뒤쪽 끝', int(v('rear')), v('on')); card(734, '앞쪽 끝' if h <= 0 else '남은 빈틈', int(v('front') if h <= 0 else v(f'g{h}')), v('on'))
    if shot == 'D5' and v('far'):
        K.tag(492, 48, '빵 1,000개, 숫자는 2개', 'mint', 54)
        for m, k in (('endA', 'front'), ('endB', 'rear')): x, y = at(m); K.tag(x, y, str(int(v(k))), 'black', 56, 'yellow')
    elif shot == 'D5': K.tag(492, 48, '벨트를 길게 늘리면?', 'yellow', 52)
