"""Labels for 204. Part pictures, the order table and the wrong-dot counts come from our own robot (Ep204.cs), not from Diablo II data."""
NAME = {'1': '다리', '2': '몸통', '3': '머리', '4': '칼 든 팔', '5': '방패 든 팔'}
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '그림 여러 장이 겹친 캐릭터', 'yellow', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 852, '방향마다, 프레임마다 다른 순서', 'gold', 42)
    if shot == 'G2' and t >= 0.8: K.tag(492, 852, '비결은 그리는 순서', 'green', 42)
def stack(K, x, y, code, hot='5', title='위에 보이는 순서'):
    s = str(int(code))[::-1]                       # the last one drawn is on top
    K.tag(x, y, title, 'grey', 28)
    for i, c in enumerate(s): K.tag(x, y + 52 + i * 50, NAME.get(c, '?'), 'gold' if c == hot else 'white', 32)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); w = v('w'); bot = lambda s, c='white': K.tag(492, 852, s, c, 42)
    if shot == 'D1':
        if w < 0.52:
            for k, c in enumerate(str(int(v('ord')))):
                if w >= 0.08 + 0.09 * k:
                    x, y = marks['lay' + str(int(c) - 1)][:2]; K.tag(x, y + 6, NAME[c], 'gold' if c == '5' else 'white', 30)
        bot('부위마다 그림이 한 장씩' if w < 0.52 else ('차례로 겹치면' if w < 0.84 else '한 사람이 된다'), 'white' if w < 0.52 else 'gold')
    if shot == 'D2':
        stack(K, 838, 60, v('ord'))
        if w < 0.34: bot('앞을 볼 땐 방패가 맨 위')
        elif w < 0.58: bot('순서는 그대로 두고 돌아서면', 'gold')
        else: bot('방패가 등에 떠 버렸다', 'red')
    if shot == 'D3':
        stack(K, 838, 60, v('ord'))
        if w < 0.40: bot('방패를 먼저 그리면')
        else: bot('몸통이 방패를 가린다', 'green')
    if shot == 'D4':
        K.tag(235, 90, '한 가지 순서', 'red', 38); K.tag(750, 90, '프레임마다 맞춘 순서', 'green', 38)
        K.text(235, 720, '틀린 점 %d개' % int(v('wrong')), 'red', 34); K.text(750, 720, '틀린 점 %d개' % int(v('wrongB')), 'green', 34)
        bot('팔이 흔들리면 앞뒤가 바뀐다', 'gold')
    if shot == 'D5':
        stack(K, 838, 60, v('ord')); K.tag(170, 60, ('천 옷', '은 갑옷', '금 갑옷')[int(v('suit'))], ('cyan', 'white', 'gold')[int(v('suit'))], 38)
        bot('몸통 그림만 갈아 끼운다' if w < 0.62 else '순서표는 그대로', 'gold' if w < 0.62 else 'green')
