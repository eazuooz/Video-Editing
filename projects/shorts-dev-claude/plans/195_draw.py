"""Labels for 195. 'tilt', 'head', 'h1'..'h4' come from the swing actually stepped in Ep195.cs (our own teaching model, not game data)."""
NAMES = ['그대로', '① 높은 곳에', '② 길을 좁게', '③ 건물이 밀기']
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '줄은 옆 건물에, 몸은 길 한가운데로', 'cyan', 42)
    if shot == 'P1' and t >= 0.8: K.tag(492, 852, '줄 끝은 진짜 건물에 붙는다', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 852, '가고 싶은 방향만 누르면 된다', 'green', 42)
def board(K, vals, upto, live):
    K.tag(176, 52, '진행 방향이 틀어진 각도', 'white', 26)
    for k in range(upto + 1):
        done = k < upto or live
        if not done: continue
        h = abs(vals.get(f'h{k+1}', 0)); bad = k == 0
        K.tag(176, 96 + 44 * k, f'{NAMES[k]}  {h:.0f}°' + ('  벽에 충돌' if bad else ''), 'red' if bad else ('green' if k == 3 else 'yellow'), 28)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    idx = {'D1': 0, 'D2': 1, 'D3': 2, 'D4': 3}[shot]; ph = int(v('phase')); board(K, vals, idx, ph == 2)
    if ph == 1: K.tag(880, 60, f"{v('rate'):.1f}배속", 'grey', 26)
    if ph == 0:
        if not (shot == 'D4' and v('k') > 0.5): x, y = m('mid'); K.tag(x - 120, y - 6, f"줄이 누운 각도 {v('tilt'):.0f}°", 'cyan', 30)
        if shot == 'D1': x, y = m('hook'); K.tag(x + 10, y - 44, '줄을 거는 곳', 'white', 28)
        else: x, y = m('doll'); K.tag(x - 96, y - 4, '같은 출발', 'white', 26)
    if ph == 1 and v('sideNow') > 0.08: x, y = m('side'); K.tag(x + 16, y - 40, '옆으로 당기는 힘', 'red', 28)
    if ph == 1 and shot == 'D4' and v('pushNow') > 3: x, y = m('pushT'); K.tag(x - 70, y + 40, '미는 힘', 'green', 28)
    if ph == 2:
        x, y = m('wayT'); K.tag(x - 70, y - 16, '길 방향', 'white', 28); x, y = m('headT'); K.tag(x + 50, y - 20, f"{abs(v('head')):.0f}°", 'red' if shot == 'D1' else 'yellow', 34)
    if shot == 'D1':
        if ph < 2: bot('진짜 그네라면: 줄은 걸린 쪽으로 당긴다')
        else: bot('벽으로 끌려간다', 'red')
    if shot == 'D2':
        if ph < 2: bot('① 옆보다 높은 곳에 걸면', 'white')
        else: bot('줄이 서서 덜 끌려간다', 'yellow')
    if shot == 'D3':
        if v('chg') < 1: x, y = m('kerbR'); K.tag(x - 40, y - 30, '길을 좁힌다', 'white', 28)
        if ph < 2: bot('② 길을 살짝 좁히면', 'white')
        else: bot('줄이 조금 더 선다', 'yellow')
    if shot == 'D4':
        if ph == 0 and v('k') > 0.5: x, y = m('wallL'); K.tag(x + 150, y - 40, '건물이 밀어낸다', 'green', 28)
        if ph < 2: bot('③ 건물이 살짝 밀어내면', 'white')
        else: bot('거의 똑바로 나아간다', 'green')
