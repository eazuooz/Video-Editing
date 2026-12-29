"""Labels for 10205. Positions in the game pictures were read off the recordings (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1':
        a, b = 38.15 - 36.78, 39.983 - 36.78
        K.tag(492, 846, '불난 주방' if t < a else '가운데로 차가 다닌다' if t < b else '바다로 갈라진 주방', 'red' if t < a else 'yellow' if t < b else 'cyan', 48)
    if shot == 'G2': K.tag(492, 846, '문 열기 전: 자리 옮기기' if t < 9.4 - 6.95 else '문 열고: 바로 요리', 'yellow' if t < 9.4 - 6.95 else 'mint', 48)
NAMES = ('재료', '도마', '냄비', '손님')
# how far each name stands from its thing, so that it never covers the cooking
OFF = {'cr': (16, -44), 'bo': (0, 96), 'pot': (0, 176), 'ha': (136, 6)}
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); n = int(vals.get('n', 0)); at = lambda k: marks[k][:2]
    if shot in ('D1', 'D3') and say in ('run', 'done'):
        for k, s in zip(('cr', 'bo', 'pot', 'ha'), NAMES): x, y = at(k); K.tag(x + OFF[k][0], y + OFF[k][1], s, 'white', 40)
        col = 'yellow' if say == 'run' else 'red' if shot == 'D1' else 'mint'
        K.tag(492, 864, '%d걸음' % n if say == 'run' else '수프 한 그릇에 %d걸음' % n, col, 58)
    if shot == 'D1': K.tag(492, 44, '재료 두 개로 수프 만들기', 'white', 46)
    if shot == 'D2':
        for i, s in enumerate(NAMES):
            if t > 0.8 + 0.2 * i: x, y = at('c%d' % i); K.text(x, y, s, 'ink', 56, 0)
        K.tag(492, 44, {'circle': '동그라미 = 하는 일', 'line': '선 = 오가는 사이', 'thick': '굵은 선 = 자주 오간다'}.get(say, ''), 'yellow' if say == 'thick' else 'white', 50)
        if t > 2.65: K.tag(492, 864, '버블 다이어그램 Bubble Diagram', 'cyan', 48)
        c = int(vals.get('c', 0))
        if say == 'thick' and c: x, y = at('m1'); K.tag(x, y - 84, ('한 번', '두 번', '세 번!')[c - 1], 'red' if c == 3 else 'white', 54)
    if shot == 'D3' and say == 'move' and t < 1.06:
        for i, s in enumerate(NAMES): x, y = at('c%d' % i); K.text(x, y, s, 'ink', 56, 0)
        K.tag(492, 44, '냄비만 옮긴다', 'yellow', 50)
    if shot == 'D3' and (say != 'move' or t >= 1.06): K.tag(492, 44, '똑같은 순서로 다시', 'white', 46)
    if shot == 'D4':
        if say != 'walls':
            for i, (k, s) in enumerate(zip(('e4', 'a4', 'm4', 'x4'), ('입구', '싸움터', '회복약', '출구'))):
                if t > 0.2 + 0.16 * i: x, y = at(k); K.text(x, y, s, 'ink', 50 if k != 'a4' else 62, 0)
        top = '게임 맵의 동그라미' if t < 1.75 else '싸움터 바로 옆에 회복약' if say == 'same' else '누구 옆인지 먼저' if say == 'first' else '벽은 맨 나중에'
        K.tag(492, 44, top, 'white' if t < 1.75 else 'yellow' if say in ('same', 'first') else 'mint', 50)
