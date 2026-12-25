"""Labels for 188: room numbers, the numbers drawn per room, the threshold and the count of lit windows are read from our own model. Nothing here is game data."""
R1 = [33, 37, 78, 65, 33, 53, 22, 0, 66, 36, 7, 33, 28, 82, 34, 65, 2, 7, 83, 8, 72, 86, 50, 72, 22]; R2 = [87, 57, 83, 91, 39, 25, 1, 31, 42, 93, 12, 5, 32, 23, 76, 54, 51, 72, 64, 98, 44, 19, 10, 60, 68]; TH = 40
KC = ['yellow', 'cyan', 'orange', 'green']
def legend(K, y=772):
    for k in range(4):
        x = 138 + k * 236; K.box(x - 104, y - 28, x + 104, y + 28, 'white', 3, 'ink'); K.box(x - 94, y - 18, x - 48, y + 18, KC[k], 0, KC[k]); K.text(x + 26, y, f'{k * 25}~{k * 25 + 24}', 'white', 30)
def slider(K, c, y=748):
    x0, x1 = 170, 814; K.box(x0 - 70, y - 24, x1 + 90, y + 24, 'ink', 0, 'ink'); K.line((x0, y), (x1, y), 'grey', 8); x = x0 + (x1 - x0) * c / 100; K.line((x0, y), (x, y), 'yellow', 8); K.ring(x, y, 13, 'yellow', 6)
    K.text(x0 - 36, y, '0', 'grey', 28); K.text(x1 + 48, y, '100', 'grey', 28); K.tag(x, y + 42, f'기준 {c:.0f}', 'yellow', 32)
def game(K, shot, t):
    return
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda i: marks[f'w{i}'][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z); shown = int(v('shown'))
    if shot == 'D1': bot('창문 25개가 전부 같은 방', 'red', 46)
    if shot == 'D2':
        nroom = min(25, int(max(0.0, (u - 0.05) / 0.26) * 25))
        for i in range(25):
            x, y = m(i)
            if i < shown: K.tag(x, y, str(R1[i]), 'yellow', 38)
            elif i < nroom: K.tag(x, y, f'{i + 1}호', 'white', 30)
        bot('방 번호로 주사위를 굴린다' if shown else '창문마다 방 번호를 매긴다', 'yellow' if shown else 'white', 46)
    if shot == 'D3':
        for i in range(25):
            x, y = m(i); k = R1[i] // 25
            if i < shown: K.tag(x, y + 24, str(R1[i]), KC[k], 28)
            else: K.tag(x, y, str(R1[i]), 'yellow', 38)
        legend(K); bot('숫자 구간마다 다른 방 그림', 'white', 44)
    if shot == 'D4':
        for i in range(25):
            x, y = m(i); on = R2[i] < TH
            if i < shown: K.tag(x, y + 24, str(R2[i]), 'green' if on else 'grey', 28)
            else: K.tag(x, y, str(R2[i]), 'yellow', 38)
        slider(K, TH); bot(f'숫자가 기준 {TH}보다 작은 방만 불을 켠다', 'white', 42)
    if shot == 'D5':
        slider(K, v('c')); bot(f"불 켜진 창 {int(v('lit'))}개 / 전체 {int(v('tot'))}개", 'yellow', 44)
