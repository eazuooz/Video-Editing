"""Labels for 10108. Positions in the game pictures were read off the recording every 0.1 s (stage pixels)."""
def follow(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]: k = (t - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
IN1, IN2 = 146.4, 158.9
BOX1 = [(149.4, 348, 49), (149.5, 247, 81), (149.6, 272, 49), (149.7, 292, 20), (149.8, 240, 0), (149.9, 195, 81), (150.0, 219, 72), (150.1, 340, 29), (150.2, 420, 0), (150.5, 461, 0), (150.7, 510, 0), (151.6, 520, 0)]
LAMP = [(159.6, 409, 864), (159.7, 420, 674), (159.8, 457, 496), (159.9, 461, 388), (160.0, 469, 258), (160.1, 441, 121), (160.2, 440, 40)]
def game(K, shot, t):
    if shot == 'G1':
        s = IN1 + t
        if s < 149.35: K.tag(492, 846, '상자는 어디에?', 'white', 48)
        else: x, y = follow(BOX1, s); K.arrow((x, y + 190), (x, y + 62), 'yellow', 12, 34); K.tag(max(130, x), y + 226, '머리 위!', 'yellow', 48)
    if shot == 'G2':
        s = IN2 + t
        if 159.6 <= s < 160.12: x, y = follow(LAMP, s); K.box(x - 78, y - 56, x + 78, y + 56, 'yellow', 7); K.tag(x, y - 92 if y > 200 else y + 92, '따뜻한 조명', 'yellow', 40)
        elif 160.12 <= s < 161.9: K.arrow((492, 128), (492, 24), 'yellow', 12, 32); K.tag(700, 70, '위에 따뜻한 조명', 'yellow', 40)
    if shot == 'G3' and t > 1.2: K.arrow((760, 300), (760, 120), 'yellow', 12, 34); K.tag(760, 340, '위!', 'yellow', 48)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; bot = lambda s, c='white': K.tag(492, 868, s, c, 42)
    if shot in ('D1', 'D3'):
        K.box(-12, 442, 996, 466, 'navy', 0, 'navy'); K.tag(116, 34, '옆에서 보면', 'white', 32); K.tag(148, 500, '눈에 보이는 화면', 'yellow', 32); bx, by = at('bx'); lx, ly = at('bl')
        if say in ('seen', 'found'): K.ring(bx, by, 52, 'yellow', 6); K.ring(lx, ly, 62, 'yellow', 6)
        if say == 'seen': K.tag(min(lx + 150, 880), max(ly, 500), '보인다!', 'yellow', 36)
        if say in ('gone', 'lost'): K.ring(bx, by, 52, 'red', 6); K.tag(bx - 170, by - 6, '시야 밖!', 'red', 36); K.arrow((492, 590), (492, 486), 'red', 12, 32); K.tag(492, 626, '화면 밖으로 나갔다', 'red', 38)
        if say == 'edge': K.arrow((492, 640), (492, 530), 'yellow', 12, 32); K.tag(492, 676, '점점 위로…', 'yellow', 38)
        if say == 'lost': x, y = at('eye'); K.text(x - 30, y - 100, '?', 'yellow', 74, 4); bot('포탈 개발자 해설에 나온 말')
        if say == 'wait': bot('새 한 마리', 'white')
        if say == 'fly': bot('눈이 새를 따라간다', 'gold')
        if say == 'found': bot('상자도 찾았다!', 'mint')
    if shot == 'D2':
        x, y = at('bx')
        if say == 'off': K.tag(150, 46, '조명 끔', 'white', 44); bot('찾는 상자는 어느 것?', 'white')
        else: K.tag(150, 46, '조명 켬', 'yellow', 44); K.ring(x, y, 92, 'yellow', 7); bot('똑같은 상자인데 바로 보인다!', 'mint')
    if shot == 'D4':
        for i, (n, c) in enumerate((('빛', 'gold'), ('눈길', 'cyan'), ('길', 'mint'))):
            if vals.get(f'c{i}'): x, y = at(f'l{i}'); K.tag(x, y, n, c, 46)
        if say == 'why': x, y = at('q'); K.tag(x + 120, y, '왜 올려다봤지?', 'yellow', 46)
