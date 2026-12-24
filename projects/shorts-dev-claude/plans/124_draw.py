"""Labels for 124: blocked or passed comes from the scene's own overlap and sweep code. 'About 120 checks a second' = 30 frames x 4 steps (TASVideos)."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot == 'D1':
        top('확인하는 순간에만 위치가 바뀐다', z=40); x, y = m('mR'); K.tag(x, y - 26, '찰칵!' if v('ph') < .45 else '…', 'gold', 38)
        K.tag(492, 852, '이 게임은 1초에 약 120번 확인', 'mint', 40)
    if shot == 'D2':
        top('한 번에 조금씩 움직이면'); x, y = m('mL')
        if v('hits'): K.tag(x, y - 62, '겹침!', 'red', 40); K.tag(492, 852, '문과 겹쳤다 → 밀어내서 막는다', 'red', 42)
        else: K.tag(492, 852, f"확인 {int(v('n'))}번째: 아직 안 닿음", 'mint', 40)
    if shot == 'D3':
        top('한 번에 아주 많이 움직이면'); n = int(v('n'))
        if n >= 2: ax, ay = m('mA'); K.tag(ax, ay + 118, '문 앞: 안 닿음', 'mint', 34)
        if n >= 3:
            ax, ay = m('mA'); bx, by = m('mB'); K.tag(bx + 30, by + 118, '문 뒤: 안 닿음', 'mint', 34); K.tag(492, 852, f"겹친 적 {int(v('bad'))}번 → 막을 일이 없다", 'red', 42)
        elif n == 2: K.tag(492, 852, '다음 확인은 어디일까?', 'white', 40)
    if shot == 'D4':
        top('사이의 길까지 검사하면'); hx, hy = m('mH')
        if v('met') and not v('back'): K.ring(hx, hy, 70, 'red', 8); K.tag(492, 852, '가는 길에 문이 있다!', 'red', 44)
        elif v('back'): K.tag(492, 852, '같은 속도인데 문 앞에서 멈춘다', 'mint', 42)
        else: K.tag(492, 852, '두 위치를 잇는다', 'white', 40)
def game(K, shot, t):
    if shot == 'P1': K.tag(492, 852, '문은 한 번도 열리지 않았다', 'gold', 38)
    if shot == 'P2': K.tag(492, 852, '뛸 때마다 속도가 쌓인다', 'red', 40)
    if shot == 'G2': K.tag(492, 852, '문 앞 → 문 뒤', 'mint', 42)
