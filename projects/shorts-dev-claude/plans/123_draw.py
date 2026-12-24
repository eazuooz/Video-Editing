"""Labels for 123: routes, distances and the jam all come from the scene's own search and wall-distance code."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot in ('D1', 'D3'): x, y = m('mG'); K.tag(x, y - 24, '목적지', 'mint', 36)
    if shot == 'D1':
        top('가장 짧은 선을 찾는다'); K.tag(492, 852, '틈을 지나가는 길이 가장 짧다' if u > .8 else '목적지까지 길 찾는 중…', 'white', 40)
    if shot == 'D2':
        top('그 선을 그대로 따라가면')
        if v('hit'): x, y = m('mC'); K.tag(x + 40, y - 96, '걸림!', 'red', 44); K.tag(492, 852, '선은 지나가도 몸은 못 지나간다', 'red', 42)
        else: K.tag(492, 852, '선에는 두께가 없다', 'white', 40)
    if shot == 'D3':
        top('벽을 몸 반지름만큼 부풀리면'); r = v('r')
        if v('h') <= 0 and r > .05: K.tag(492, 852, f'벽에서 {r:.2f}m는 못 가는 곳', 'red', 42)
        elif v('h') > 0: K.tag(492, 852, '남은 바닥에서만 다시 찾는다', 'mint', 42)
        if r > .8: x, y = m('mGap'); K.tag(x, y, '틈이 막힘', 'red', 36)
    if shot == 'D4':
        top('몸 크기만 다르게 넣으면'); x, y = m('mSm'); K.tag(x, y + 56, '반지름 0.36m', 'mint', 32); x, y = m('mBg'); K.tag(x, y - 28, '반지름 0.85m', 'gold', 32)
        K.tag(492, 852, '둘 다 안 걸리고 도착' if v('as') and v('ab') else '작으면 틈으로, 크면 넓은 길로', 'mint', 42)
def game(K, shot, t):
    if shot == 'P2': K.tag(492, 44, '두 대면 비탈이 꽉 찬다', 'gold', 42)
    if shot == 'G2': K.tag(492, 852, '몸이 지나갈 수 있는 길인가?', 'mint', 40)
