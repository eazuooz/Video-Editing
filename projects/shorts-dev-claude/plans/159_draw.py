"""Labels for 159: the distances are read back from the distance picture that the scene really renders."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 54)
    sx = v('vSplit') * 984; ph = v('vPh'); hx, hy = at('mHead'); wx, wy = at('mWall'); cx, cy = at('mCrease')
    if shot == 'D1':
        top('비슷한 색 속에 숨은 로봇')
        if v('vWave') > 0.5: x, y = at('mHand'); K.tag(min(x + 130, 850), y - 6, '여기예요!', 'mint', 42)
    if shot == 'D2':
        top('점마다 카메라까지의 거리')
        if sx > hx + 40: K.tag(hx + 215, hy - 30, f'가까움 {v("dRobot"):.1f} m', 'mint', 38)
        if sx > wx + 40: K.tag(wx - 70, wy - 20, f'멂 {v("dWall"):.1f} m', 'white', 38)
        if sx > 700: K.tag(492, 862, '밝을수록 가깝다', 'yellow', 38)
    if shot == 'D3':
        top('색 화면에도 선이 생겼다!' if ph and sx > 400 else '거리가 확 달라지는 곳 = 선', 'mint' if ph and sx > 400 else 'yellow')
        if not ph and sx > hx + 40: K.tag(hx + 215, hy - 30, f'로봇 {v("dRobot"):.1f} m', 'mint', 38); K.tag(wx - 70, wy - 20, f'벽 {v("dWall"):.1f} m', 'white', 38)
    if shot == 'D4':
        z = v('vZoom'); top('꺾인 모서리는 거리가 거의 같다', 'red')
        if z > 0.97:
            ax, ay = at('mCA'); bx, by = at('mCB'); K.ring(cx, cy, 58, 'red', 6); K.tag(cx - 150, cy - 118, f'{v("dC1"):.2f} m', 'white', 40); K.tag(cx + 150, cy - 118, f'{v("dC2"):.2f} m', 'white', 40); K.line((cx - 150, cy - 92), (ax, ay), 'white', 3); K.line((cx + 150, cy - 92), (bx, by), 'white', 3)
            if t > 1.9: K.tag(cx, cy + 108, '선이 없다!', 'red', 42)
    if shot == 'D5':
        top('방향이 꺾이는 곳에도 선!' if ph and sx > cx else '면이 바라보는 방향 = 색', 'mint' if ph and sx > cx else 'yellow')
        if ph and sx > cx + 30: K.ring(cx, cy, 58, 'mint', 6)
    if shot == 'D6':
        done = sx > 900; top('거리 선 + 방향 선 = 또렷!' if done else '두 선을 합치면…', 'mint' if done else 'yellow')
        if 90 < sx < 894: K.tag(max(sx - 96, 90), 862, '선 있음', 'mint', 36); K.tag(min(sx + 96, 894), 862, '선 없음', 'white', 36)
    if shot == 'D7':
        k = v('vK'); bad = k > 0.55; top('기준이 너무 낮으면 선투성이!' if bad else '선을 긋는 기준을 낮추면…', 'red' if bad else 'yellow')
        K.tag(196, 858, '기준값', 'white', 38); K.bar(292, 845, 440, 26, max(0.03, 1 - k), 'red' if bad else 'mint', '', 'ink')
def game(K, shot, t):
    if shot == 'G1' and t > 1.2: K.tag(492, 96, '물건마다 검은 테두리', 'yellow', 54)
    if shot == 'P1' and t > 1.0: K.tag(492, 96, '색이 비슷해도 또렷!', 'mint', 54)
    if shot == 'G2' and t > 0.6: K.tag(492, 96, '거리·방향이 바뀌는 곳 = 선', 'yellow', 50)
