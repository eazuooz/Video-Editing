"""Labels for 161: the roof that is skipped while the character is inside, low camera-side walls and the round window."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900); top = lambda s, c='yellow': K.tag(492, 48, s, c, 56)
    hx, hy = at('mHero')
    if shot == 'D1':
        h = v('vHid'); top('지붕에 가려서 안 보여요!' if h else '위에서 내려다보는 카메라', 'red' if h else 'yellow')
        if h: K.tag(hx, hy + 30, '?', 'red', 76)
    if shot == 'D2':
        i = v('vIn'); top('선을 넘었다! 지금은 안!' if i else '안에 있나? 계속 확인 중…', 'mint' if i else 'yellow'); x, y = at('mZone'); K.tag(x + 40, y + 46, '집 둘레의 선', 'mint' if i else 'white', 40)
        if not i: K.tag(hx, hy - 6, '밖', 'white', 46)
    if shot == 'D3':
        r = v('vRoof'); top('지붕 그리기: 끔!' if r < 0.5 else '주인공이 안에 있으면…', 'mint' if r < 0.5 else 'yellow')
        if r < 0.05: K.tag(hx, hy - 8, '보인다!', 'mint', 48)
    if shot == 'D4':
        top('안 보여도 지붕은 그대로!', 'mint'); x, y = at('mEdge'); K.tag(x - 40, y + 62, '비가 여기서 멈춰요', 'white', 40)
    if shot == 'D5':
        c = v('vCut'); top('앞쪽 벽은 낮게 그리기!' if c > 0.5 else '이번엔 앞쪽 벽이 가리네요', 'mint' if c > 0.5 else 'red')
        if c > 0.9: x, y = at('mFar'); K.tag(x, y - 30, '뒤쪽 벽은 그대로', 'white', 40); x, y = at('mNear'); K.tag(x + 60, y + 70, '낮게!', 'mint', 46)
    if shot == 'D6':
        h = v('vHole'); b = v('vBehind'); top('주인공 둘레만 동그랗게!' if h > 0.5 else '어? 집에 가려졌어요' if b else '집 뒤로 돌아가면…', 'mint' if h > 0.5 else 'red' if b else 'yellow')
        if h > 0.5: x, y = at('mChest'); K.ring(x, y, 114, 'mint', 6)
    if shot == 'D7':
        r = v('vRoof'); top('밖으로 나오면 다시 그리기!' if r > 0.5 else '이제 밖으로 나가 볼까요?', 'mint' if r > 0.5 else 'yellow')
def game(K, shot, t):
    if shot == 'G1':
        if t < 1.3: K.ring(473, 463, 58, 'yellow', 5); K.tag(473, 380, '주인공', 'yellow', 42)
        if t > 1.8: K.tag(492, 96, '지붕이 사라졌다!', 'yellow', 56)
    if shot == 'P1':
        if t > 1.5: K.tag(492, 96, '나오니까 다시 생겼다!', 'mint', 54)
    if shot == 'G2':
        if t < 1.4: K.tag(711, 365, '이 벽을 보세요', 'white', 40)
        if t > 1.6: K.tag(492, 96, '앞쪽 벽이 투명하게!', 'mint', 54)
    if shot == 'G3':
        if 1.3 < t < 2.95: K.tag(492, 96, '지붕을 안 그리는 중', 'yellow', 54)
        if t > 3.15: K.tag(492, 96, '지붕을 다시 그렸다!', 'mint', 54)
