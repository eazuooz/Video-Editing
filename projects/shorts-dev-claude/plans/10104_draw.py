"""Labels for 10104. The ratios are values of the models in Ep10104.cs."""
def game(K, shot, t):
    s = {'G1': '그리스', 'G2': '북유럽', 'G3': '이집트', 'G5': '그리스 신전의 기둥', 'G4': '전설의 섬 아틀란티스'}[shot]; K.tag(492, 846, s, 'gold', 62 if shot in ('G1', 'G2', 'G3') else 44)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        top('색도 장식도 있는 건물' if say == 'color' else '색과 장식을 싹 지우면', 'white' if say == 'color' else 'gold')
        for i, (k, s) in enumerate((('g', '그리스'), ('n', '북유럽'), ('e', '이집트'))):
            x, y = at(k); shown = vals.get('cnt', 0) > i; K.tag(min(860, max(124, x)), max(110, y), s if shown else '?', 'mint' if shown else 'white', 40)
        bot('모양만 봐도 안다!' if vals.get('cnt', 0) > 2 else '', 'mint') if vals.get('cnt', 0) > 2 else None
    if shot == 'D2':
        r = vals.get('ratio', 7); a, b = at('h0'), at('h1'); K.arrow(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), a, 'white', 5, 20); K.arrow(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b, 'white', 5, 20); K.tag(max(82, a[0]), (a[1] + b[1]) / 2, '높이 그대로', 'white', 30)
        c, d = at('w0'), at('w1'); y = c[1]; K.line((c[0], y - 26), (c[0], y + 26), 'gold', 7); K.line((d[0], y - 26), (d[0], y + 26), 'gold', 7); K.line((c[0], y), (d[0], y), 'gold', 7)
        top({'move': '굵기만 바꾼다', 'thick': '굵은 기둥', 'thin': '가는 기둥'}[say]); K.tag(492, 104, f'높이는 굵기의 {r:.0f}배', 'gold', 38); bot({'move': '똑같은 건물', 'thick': '묵직한 요새 같다', 'thin': '가벼운 정자 같다'}[say], {'move': 'white', 'thick': 'cyan', 'thin': 'mint'}[say])
    if shot == 'D3':
        top({'book': '로마 건축가 비트루비우스의 책', 'man': '발 길이로 키를 재면', 'col': '굵기로 높이를 재면'}[say], 'white' if say == 'book' else 'gold'); a, c = int(vals.get('a', 0)), int(vals.get('c', 0))
        if say != 'book': x, y = at('ft'); K.tag(x + 20, y + 46, '발 길이', 'gold', 32)
        if a: x, y = at('ma'); K.text(x, y, str(a), 'gold', 64)
        if say == 'col': x, y = at('tk'); K.tag(x, y + 62, '굵기', 'gold', 32)
        if c: x, y = at('mc'); K.text(x, y, str(c), 'gold', 64)
        if c >= 6: bot('둘 다 여섯 배!', 'mint')
        elif a >= 6: bot('키 = 발 길이 6개', 'mint')
    if shot == 'D4':
        for i in range(5):
            x, y = at(f'b{i}'); r = vals.get(f'r{i}', 6); K.tag(min(910, max(74, x)), y, f'1 : {r:.0f}', 'mint' if abs(r - 6) < .1 else 'red', 34)
        top({'mess': '기둥 비율도, 지붕 각도도 제각각', 'rule': '비율 하나로 맞추면', 'one': '기둥 1 : 6, 지붕 각도도 하나로'}[say], {'mess': 'red', 'rule': 'white', 'one': 'mint'}[say]); bot({'mess': '뒤죽박죽 마을', 'rule': '하나씩 맞춘다', 'one': '한 동네!'}[say], {'mess': 'red', 'rule': 'white', 'one': 'mint'}[say])
