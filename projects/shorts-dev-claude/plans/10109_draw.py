"""Labels for 10109. Positions in the game pictures were read off the recordings (stage pixels)."""
def follow(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]: k = (t - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
HERO = [(0, 445), (0.36, 415), (0.73, 660), (1.09, 628), (1.45, 556), (1.82, 544), (2.18, 540), (2.55, 460), (2.91, 423), (3.27, 419), (3.64, 560)]
BUSH = [(0, 740), (0.33, 655), (0.65, 570), (0.98, 550), (1.31, 505), (1.64, 420), (1.96, 388)]
def game(K, shot, t):
    if shot == 'G1': x, = follow(HERO, t); K.arrow((x, 800), (x, 690), 'yellow', 12, 34); K.tag(max(150, x), 838, '숨은 주인공', 'yellow', 44)
    if shot == 'G2':
        x, = follow(BUSH, t); K.box(x - 74, 698, x + 74, 806, 'cyan', 6); K.tag(max(x, 120), 654, '풀숲' if t < 2.45 else '그냥 그림', 'cyan', 42)
    if shot == 'G3': K.tag(492, 846, '빨간 풀숲으로 쏙!' if t < 2.5 else '끝이 빨간 풀 = 숨을 수 있다', 'white' if t < 2.5 else 'mint', 46)
    if shot == 'G4': K.tag(492, 846, '나무도 쓰러진다!' if t < 2.65 else '할 일이 있는 숲', 'gold' if t < 2.65 else 'mint', 46)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; bot = lambda s, c='white': K.tag(492, 864, s, c, 44)
    for x, (n, key) in zip((170, 492, 814), (('부딪힘', 'swA'), ('가림', 'swB'), ('베기', 'swC'))):
        on = vals.get(key); K.tag(x, 48, n + (' 켬' if on else ' 끔'), 'ink' if on else 'grey', 42, 'mint' if on else 'ink')
    if shot == 'D1':
        if say == 'through': x, y = at('hit'); K.ring(x, y, 84, 'red', 7); K.tag(x, y - 122, '쑥 통과!', 'red', 42)
        if say == 'caught': x, y = at('cat'); K.tag(min(x, 860), y - 30, '잡혔다!', 'red', 46)
        bot('할 수 있는 일: 달리기뿐', 'red' if say == 'caught' else 'white')
    if shot == 'D2':
        if say == 'bonk': x, y = at('dog'); K.tag(x - 20, y - 30, '쿵!', 'yellow', 54)
        bot({'off': '스위치 하나만 켜면?', 'on': '나무 사이로 돌아간다', 'bonk': '나무에 막혔다!'}[say], 'white' if say == 'off' else 'mint')
    if shot == 'D3':
        x, y = at('cat'); a, b = at('dog'); hid = say == 'hidden'; K.tag(x + 40, y - 12, '안 보인다!' if hid else '들켰다!', 'mint' if hid else 'red', 42); K.text(a, b - 26, '?' if hid else '!', 'yellow' if hid else 'red', 70, 4); bot('나무가 시야를 막는다' if hid else '시야가 나무를 뚫는다', 'mint' if hid else 'red')
    if shot == 'D4':
        if say == 'bridge': x, y = at('log'); K.tag(x, y - 168, '통나무 다리!', 'mint', 46)
        bot({'chop': '쾅! 쾅!', 'fall': '넘어간다!', 'bridge': '강을 건널 수 있다'}[say], 'mint' if say == 'bridge' else 'gold')
    if shot == 'D5':
        for i, (n, c) in enumerate((('달리기', 'white'), ('돌아가기', 'yellow'), ('숨기', 'mint'), ('다리 놓기', 'cyan'))):
            if vals.get(f's{i}'): x, y = at(f'm{i}'); K.tag(x, y + (46 if i == 0 else -58), f'{i + 1} {n}', c, 40)
        if vals.get('s2'): x, y = at('h'); K.ring(x, y - 14, 30, 'mint', 7)
        if vals.get('c'): bot(f"할 수 있는 일 {int(vals['c'])}가지", 'gold')
