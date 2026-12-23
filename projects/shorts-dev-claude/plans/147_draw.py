"""Labels for 147: whose turn it is, the shrinking wait bar, the vote and the mouse pointer."""
def pointer(K, x, y, press):
    k = 1.7 if press else 2.0; pts = [(0, 0), (0, 34), (8, 27), (14, 40), (20, 37), (14, 25), (25, 25)]
    K.d.polygon([(x + a * k, y + b * k) for a, b in pts], fill='#ffffff', outline='#0b2033', width=4)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0; at = lambda k: marks[k][:2] if k in marks else (492, 400)
    if shot == 'D1':
        h, s = at('hero'), at('skel')
        if say == 2:
            K.tag(492, 48, '한 칸씩, 번갈아!', 'yellow', 46)
            if v('turn') == 1: K.tag(h[0], h[1], '내 차례', 'cyan', 40)
            if v('turn') == 2: K.tag(s[0], s[1], '해골 차례', 'red', 40)
        else:
            K.tag(492, 48, '내가 멈추면 전부 멈춤', 'yellow', 46); K.tag(h[0], h[1] - 6, '생각 중…', 'cyan', 40); K.tag(s[0], s[1] - 6, '기다리는 중…', 'red', 40)
    if shot == 'D2':
        b, d = at('boss'), at('dev'); K.tag(b[0], b[1] + 74, '블리자드', 'mint', 38); K.tag(d[0], d[1] + 74, '개발자', 'yellow', 38)
        if say == 4: K.tag(492, 48, '저는 반대예요!' if v('no') > .5 else '실시간으로 바꿔 주세요!', 'red' if v('no') > .5 else 'mint', 46)
        else: K.tag(492, 48, '투표 결과는… 실시간!' if v('yes') >= 5 else '다 같이 투표!', 'mint' if v('yes') >= 5 else 'yellow', 46)
    if shot == 'D3':
        g = v('gap')
        if g > .02: K.tag(492, 48, '한 칸 가고, 기다리는 시간', 'yellow', 44); K.bar(252, 92, 480, 40, g, 'red')
        else: K.tag(492, 48, '기다림 없음 = 실시간!', 'mint', 48)
    if shot == 'D4':
        if v('smash') < .5:
            x, y = at('cur'); K.tag(492, 48, '클릭!' if v('clicked') > .5 else '해골을 눌러 볼게요', 'yellow', 46); pointer(K, x, y, v('press') > .5)
        else: K.tag(492, 48, '쾅!', 'red', 60)
    if shot == 'D5':
        K.tag(492, 48, '몇 시간 만에 완성!' if v('done') > .5 else '모두 퇴근한 저녁', 'mint' if v('done') > .5 else 'yellow', 46)
