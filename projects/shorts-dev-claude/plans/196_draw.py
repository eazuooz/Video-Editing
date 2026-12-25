"""Labels for 196. 'pct', 'nf', 'nl', 'nw' are counted in Ep196.cs from the squares actually painted on our own stage (a teaching model, not game data)."""
MX0, MY0, MX1, MY1 = 645, 560, 930, 813   # the frame of the camera that looks straight down
def game(K, shot, t):
    if shot == 'G1' and t >= 1.0: K.tag(492, 852, '벽도 칠해지는데, 점수는 안 오른다', 'cyan', 42)
    if shot == 'P1' and t >= 0.6: K.tag(540, 70, '결과는 위에서 내려다본 지도', 'yellow', 42)
    if shot == 'G2' and t >= 1.0: K.tag(492, 852, '칠한 벽을 타고 위층으로', 'green', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    pct = v('pct'); total = max(1, v('total')); first, last = v('first'), v('last')
    # the map and the count
    K.box(MX0 - 2, MY0 - 2, MX1 + 2, MY1 + 2, 'white', 3)
    x, y = m('mLedge'); K.tag(MX0 - 44, y, '위층', 'white', 24)
    x, y = m('mFloor'); K.tag(MX0 - 54, y, '아래층', 'white', 24)
    K.tag(262, 644, '위에서 내려다본 지도로 센다', 'white', 28)
    K.tag(262, 712, f'칠한 넓이 {pct:.0f}%', 'yellow', 58)
    # names on the stage
    x, y = m('floorL'); K.tag(x - 50, y + 6, '아래층 바닥', 'white', 24)
    x, y = m('wallL'); K.tag(x - 96, y, '벽', 'yellow' if shot in ('D2', 'D3') else 'white', 26)
    x, y = m('ledgeL'); K.tag(x - 84, y - 6, '위층 바닥', 'white', 24)
    if shot == 'D1':
        if pct > 0.5: K.tag(262, 780, f'바닥 +{pct:.0f}%', 'green', 40)
        if u < last + 0.05: bot('바닥을 칠하면')
        else: bot('지도에도 보이고, 넓이가 늘어난다', 'green')
    if shot == 'D2':
        a, b = m('mEdgeL'), m('mEdge')
        if v('nw') > 0:
            K.line(a, b, 'red', 5); K.tag(MX0 - 36, a[1], '벽', 'red', 24)
            K.tag(262, 780, f"벽 {v('nw'):.0f}칸 칠함 → +0%", 'red', 38)
        if u < last + 0.05: bot('같은 잉크로 벽을 칠하면')
        else: bot('위에서는 선 하나: 넓이는 그대로', 'red')
    if shot == 'D3':
        x, y = m('wall')
        if v('wipe') < 0.5: K.tag(x + 40, y - 150, '벽 칠하기 삭제', 'red', 30)
        if u > first and u < last + 0.12: xr, yr = m('wallR'); K.tag(xr + 30, yr + 40, '안 묻는다', 'white', 26)
        if u < first: bot('개발 중 한때: 벽 칠하기를 뺐다')
        elif u < last + 0.1: bot('어차피 넓이에는 안 들어가니까')
        else: bot('그런데 재미가 줄었다', 'yellow')
    if shot == 'D4':
        st = int(v('stage')); dl = 100.0 * v('nl') / total
        if st in (1, 2, 3): x, y = m('blob'); K.tag(x + 130, y - 10, '잉크 속을 헤엄친다', 'cyan', 28)
        if st == 4 and dl < 0.5: x, y = m('head'); K.tag(x + 90, y - 6, '위층 도착', 'green', 28)
        if dl > 0.5: K.tag(262, 780, f'위층 +{dl:.0f}%', 'green', 40)
        if st == 0: bot('잉크 속을 헤엄치게 되자')
        elif st < 4: bot('칠한 벽을 타고 오른다', 'cyan')
        else: bot('벽은 점수가 아니라 길', 'green')
