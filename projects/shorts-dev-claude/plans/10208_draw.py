"""Labels for 10208. Positions in the game pictures were read off the trailer (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '집을 하나씩 놓는 중' if t < 1.2 else '길도 집도 구불구불', 'yellow' if t < 1.2 else 'mint', 48)
    if shot == 'G2': K.tag(492, 846, '이 게임은 칸부터 비뚤비뚤', 'cyan', 48)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); n = int(vals.get('n', 0)); c = int(vals.get('turns', 0)); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, {'want': '분홍 점선 = 만들고 싶은 길', 'snap': '네모 칸에 착!'}.get(say, '걸어 보면'), 'white', 50)
        K.tag(492, 864, '격자 맞춤 Grid Snapping' if say != 'turn' else '직각 꺾임 %d번' % c, 'cyan' if say != 'turn' else 'red', 50)
    if shot == 'D2':
        K.tag(492, 44, {'big': '큰 네모 칸', 'half': '칸을 반으로', 'quarter': '또 반으로', 'tired': '조각이 너무 많다'}.get(say, ''), {'tired': 'red'}.get(say, 'white'), 52)
        K.tag(492, 864, '길 조각 %d개' % n if say in ('big', 'half') else '길 조각 34개 → %d개' % max(34, n), 'yellow' if say in ('big', 'half') else 'red', 54)
        if say == 'tired': x, y = at('cat'); K.text(min(860, x - 70), y - 30, '헥헥', 'white', 44, 6)
    if shot == 'D3':
        K.tag(492, 44, {'back': '다시 큰 칸으로', 'bend': '칸을 구부린다'}.get(say, '같은 길, 같은 도착점'), {'back': 'white', 'bend': 'yellow'}.get(say, 'mint'), 52)
        if say == 'seven': K.tag(492, 864, '길 조각 %d개' % n, 'mint', 60)
