"""Labels for 11105. The rolls, the counts over 1000 caves and the doors come from Ep11105.cs, our own model.
The walk rule (1-2 left, 3-4 right, 5 down, exit where the bottom row would be left) is from Darius Kazemi's description of the original Spelunky."""
RULE = [((1, 2), '1·2 왼쪽'), ((3, 4), '3·4 오른쪽'), ((5,), '5 아래')]
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '들어갈 때마다 새 동굴', 'yellow', 42)
    if shot == 'G2': K.tag(492, 852, '길이 먼저' if t < 3.2 else '모험은 그다음', 'green' if t < 3.2 else 'gold', 42)
def rule(K, roll):
    for (nums, name), x in zip(RULE, (190, 492, 794)):
        on = roll in nums; K.box(x - 140, 14, x + 140, 74, 'gold' if on else 'grey', 5 if on else 2, 'ink'); K.text(x, 44, name, 'gold' if on else 'grey', 36 if on else 32)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    def doors(a=True, b=True):
        if a: x, y = at('in'); K.tag(x, y, '입구', 'cyan', 26)
        if b: x, y = at('out'); K.tag(x, y, '출구', 'yellow', 26)
    if shot == 'D1':
        if say != 'count': doors(); top('벽을 칸마다 제비뽑기로 놓으면'); bot('입구에서 갈 수 있는 곳까지 빛이 번진다' if say == 'go' else '막혔다! 출구에 못 간다', 'cyan' if say == 'go' else 'red')
        else: n = int(v('count')); top('칸마다 제비뽑기로 천 번 만들면'); bot(f'{n}번 중 {round(n * v("failNoise") / 1000)}번 막힘', 'red')
    if shot == 'D2':
        if u < .50: top('방이 들어갈 빈 칸 열여섯 개'); bot('네 칸씩 네 줄')
        else: rule(K, int(v('roll'))); doors(True, False); bot('맨 윗줄에서 출발!', 'cyan')
    if shot == 'D3':
        rule(K, int(v('roll'))); doors(True, say == 'exit')
        if say == 'leave': bot('맨 아랫줄인데 또 내려가라고?', 'gold')
        elif say == 'exit': bot('그럼 여기가 출구!', 'green')
        else: bot('주사위가 정하는 대로 한 칸씩')
    if shot == 'D4':
        doors(); top('사람이 미리 만들어 둔 방')
        if say == 'wrong': x, y = at('slot'); K.tag(x, y + 128, '구멍이 없다!', 'red', 36); bot('드나들 구멍이 없는 방은 탈락', 'red')
        elif say == 'right': bot('구멍끼리 맞는 방만 끼운다', 'green')
        else: bot('길 위에 방을 끼워 보자')
    if shot == 'D5':
        if say == 'count': n = int(v('count')); doors(); top('순서대로 천 번 만들면'); bot(f'{n}번 중 {n - round(n * v("failCave") / 1000)}번 이어짐', 'green')
        else: doors(); top('길은 이미 이어져 있다', 'cyan'); bot('남은 칸에도 방을 채우고' if say == 'rest' else '가시와 괴물, 금화는 마지막', 'white' if say == 'rest' else 'gold')
