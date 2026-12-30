"""Labels for 10310."""
def game(K, shot, t):
    if shot == 'G1' and t > 1.2: K.tag(492, 846, '닌텐도 공식 인터뷰에서 나온 이야기', 'white', 42)
    if shot == 'G2': K.tag(492, 846, '재밌지만, 처음 하는 사람에겐 어려운 판', 'white', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); x, y, ok = marks['dog']; cx, cy, cok = marks['cat']
    if shot == 'D1':
        K.tag(492, 44, '첫 판부터 만들면?', 'yellow', 52)
        if v('place') == 1: K.tag(492, 864, '첫 판: 수영 교실', 'white', 50)
        elif v('err'): K.tag(492, 864, '다음 판: 물이 없다?!', 'red', 52)
    if shot == 'D2':
        if v('show'): K.tag(492, 44, '대표 레벨 Representative Level: 제일 재밌는 판', 'cyan', 40)
        if v('ask'): K.tag(max(x, 120), y - 26, '이게 뭐지?', 'white', 42)
        if v('err'): K.tag(492, 864, '스프링 쓰는 법을 모른다', 'red', 50)
    if shot == 'D3':
        K.box(0, 448, 984, 460, 'ink', 0, 'ink')
        K.tag(300, 500, '재밌는 판: 스프링 + 가시', 'yellow', 44)
        K.tag(492, 40, '첫 판: 똑같은 스프링, 가시만 없음' if v('show') else '첫 판: 아직 빈칸', 'mint' if v('show') else 'white', 44)
    if shot == 'D4':
        K.tag(492, 44, '첫 판에서 배운 스프링으로!', 'yellow', 50)
        if v('ask') and ok and x > 90: K.tag(max(x, 130), y - 26, '아까 그거다!', 'mint', 42)
        if v('ok'): K.tag(492, 864, '가시를 넘었다!', 'mint', 52)
