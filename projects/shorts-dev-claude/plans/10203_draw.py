"""Labels for 10203. Positions in the game pictures were read off the recordings (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '옆에서 보면 뛰는 틈', 'yellow', 48)
    if shot == 'G2': K.tag(492, 846, '위에서 보면 걷는 길', 'mint', 48)
    if shot == 'G3': K.tag(492, 846, '위에서 상자를 놓고' if t < 1.4 else '옆에서 밟는다', 'mint' if t < 1.4 else 'yellow', 48)
    if shot == 'G4': K.tag(492, 846, '위 + 옆 = 길', 'yellow', 50)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '위에서 본 지도', 'white', 46); (x0, y), (x1, _) = at('ea'), at('eb')
        if say == 'near':
            K.line((x0, y - 34), (x0, y + 34), 'ink', 6); K.line((x1, y - 34), (x1, y + 34), 'ink', 6); K.arrow(((x0 + x1) / 2, y), (x0, y), 'ink', 8, 26); K.arrow(((x0 + x1) / 2, y), (x1, y), 'ink', 8, 26); K.tag((x0 + x1) / 2, y - 66, '가깝다!', 'yellow', 48)
        c = at('cat')
        if say in ('bonk', 'fall'): K.tag(c[0] + 20, c[1] - 120, '쿵!', 'yellow', 62)
        if say == 'swim': K.text(c[0] + 70, c[1] - 90, '?', 'yellow', 110, 7); K.tag(492, 864, '왜 못 건널까?', 'red', 46)
    if shot == 'D2':
        K.tag(492, 44, {'cut': '길을 따라 자르고', 'turn': '옆으로 돌리면', 'side': '옆에서 자른 그림'}[say], 'yellow' if say != 'side' else 'white', 46)
        if t > 1.72:
            (cx, cy), (tx, ty) = at('c0'), at('cb'); K.arrow((cx - 46, cy), (cx - 46, ty), 'red', 14, 40); K.line((cx - 250, cy), (cx, cy), 'white', 4, (14, 10)); K.tag(cx + 170, (cy + ty) / 2, '훨씬 높다', 'red', 48)
            p = at('pk'); K.tag(p[0], p[1], '내 점프', 'white', 42)
    if shot == 'D3':
        K.box(0, 442, 984, 466, 'ink', 1, 'ink'); (ax, ay), (bx, by) = at('sa'), at('sb')
        for x in (ax, bx): K.line((x, 0), (x, 442), 'ink', 4, (12, 10)); K.line((x, 466), (x, 900), 'ink', 4, (12, 10))
        K.tag(150, 44, '위에서', 'white', 42); K.tag(150, 510, '옆에서', 'white', 42); K.tag(800, 44, '그대로', 'yellow', 44)
        k = int(say[1]); st = vals.get('st', ''); done = st in ('land', 'walk', 'stand'); bad = st in ('bonk', 'fall', 'swim')
        K.tag(790, 860, ('같은 높이', '조금 높게', '더 높게')[k], 'white', 44); x, y = at('scat')
        if done: K.tag(x, max(500, y - 30), '성공!', 'mint', 46)
        if bad: K.tag(300, 600, '막혔다!', 'red', 50)
    if shot == 'D4':
        K.box(482, 0, 502, 908, 'ink', 1, 'ink'); K.box(0, 442, 482, 466, 'ink', 1, 'ink')
        K.tag(150, 40, '평면도', 'yellow' if say == 'plan' else 'white', 42); K.tag(150, 506, '단면도', 'yellow' if say == 'section' else 'white', 42); K.tag(744, 40, '플레이 화면', 'yellow' if say == 'play' else 'white', 42)
        for k, b in (('plan', (4, 4, 478, 438)), ('section', (4, 470, 478, 904)), ('play', (506, 4, 980, 904))):
            if say == k: K.box(*b, 'yellow', 8)
        if say == 'play' and marks['ring'][2] and vals.get('st') in ('run', 'jump'): x, y = at('ring'); K.tag(min(860, max(640, x)), max(150, y - 120), '내릴 자리', 'mint', 42)
