"""Labels for 10101. The share of the stairs and the door seen from the gate is counted with rays in Ep10101.cs, our own model. The marks for "stays in memory" are our own judgment."""
def game(K, shot, t):
    if shot == 'G2' and t > 1.1: K.tag(492, 852, '가운데는 비우고, 계단이 바로', 'mint', 42)
def pct(v): return f'{round(100 * v)}%'
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    def seen(c):
        k = vals.get('show', 0)
        if k > .02: K.tag(492, 120, f'입구에서 길이 보이는 정도 {pct(vals["seen"] * k)}', c, 36)
    if shot == 'D1':
        top('거대한 조각상이 한가운데'); seen('red'); x, y = at('cat')
        if say == 'lost' and y > 60: K.text(x, y, '?', 'gold', 64)
        bot({'in': '성문이 열렸다', 'wow': '우와, 멋지다!', 'lost': '그런데 어디로 가지?'}[say], {'in': 'white', 'wow': 'gold', 'lost': 'red'}[say])
    if shot == 'D2':
        top('조각상만 치우면'); seen('mint' if vals.get('seen', 0) > .9 else 'red'); bot({'off': '통째로 치운다', 'clear': '계단이다!', 'bare': '…그런데 좀 휑하다'}[say], {'off': 'white', 'clear': 'mint', 'bare': 'grey'}[say])
    if shot == 'D3':
        top('같은 조각상을 반씩 나눠 양옆에'); seen('mint'); bot({'half': '없애지 말고', 'side': '길 양쪽으로', 'both': '길도 보이고, 웅장하다'}[say], {'half': 'white', 'side': 'gold', 'both': 'mint'}[say])
    if shot == 'D4':
        top('로마 건축가 비트루비우스', 'gold')
        if not vals.get('a'): K.tag(492, 850, '기원전 1세기에 쓴 건축서', 'white', 42)
        for i, (k, s, c) in enumerate((('a', '튼튼하다', 'cyan'), ('b', '쓸모 있다', 'mint'), ('c', '아름답다', 'gold'))):
            if vals.get(k): K.tag(212 + 280 * i, 850, s, c, 46)
    if shot == 'D5':
        y = lambda i: 100 + 268 * i
        for a in ((0, 0, 984, 100), (0, 0, 16, 908), (556, 0, 984, 908), (0, y(0) + 256, 984, y(1)), (0, y(1) + 256, 984, y(2)), (0, y(2) + 256, 984, 908)): K.box(*a, '#0b2033', 1, '#0b2033')
        top('세 배치를 세 가지로 살펴보면'); ok = ((1, 0, 1), (1, 1, 0), (1, 1, 1)); n = int(vals.get('r', 0))
        for i in range(3):
            K.tag(110, y(i) + 32, ('한가운데', '없앰', '양옆')[i], ('red', 'white', 'mint')[i], 34)
            for r in range(3):
                b = y(i) + 48 + 80 * r; good = ok[i][r]; shown = r < n; K.text(716, b, ('잘 돌아간다', '길이 보인다', '기억에 남는다')[r], 'grey' if not shown or not good else 'white', 38)
                if shown and good: K.line((880, b + 2), (896, b + 18), 'mint', 10); K.line((896, b + 18), (930, b - 20), 'mint', 10)
                if shown and not good: K.line((886, b - 18), (924, b + 18), 'red', 10); K.line((924, b - 18), (886, b + 18), 'red', 10)
