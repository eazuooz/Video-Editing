"""Labels for 173: shade on or off, how many light rays one point receives, the three steps on screen, and the shade that leaves with the wardrobe."""
def draw(K, shot, u, t, marks, vals, cue):
    if shot == 'D1':
        on = vals['on'] > .5; K.tag(492, 48, '그늘 켬' if on else '그늘 끔', 'mint' if on else 'red', 46)
    if shot == 'D2':
        n, a = int(vals['free']), int(vals['all']); K.tag(492, 48, f'들어온 빛 {n} / {a}', 'yellow' if n > a * .6 else 'red', 46)
        K.tag(210, 858, '노랑: 들어옴', 'yellow', 36); K.tag(470, 858, '빨강: 막힘', 'red', 36)
        g = vals['go']; x, y = marks['p'][:2]
        if g < .02: K.tag(x, y + 62, '트인 곳', 'white', 38)
        elif g > .98: K.tag(x - 30, y + 62, '구석', 'white', 38)
    if shot == 'D3':
        s = int(vals.get('step', 0)) if hasattr(vals, 'get') else 0
        K.tag(492, 48, [f"다 재는 중… {int(vals['tile'])} / 132칸" if s == 0 else '', '1. 깊이: 가까울수록 밝게', '2. 움푹한 곳만 어둡게', '3. 그림에 합치기'][s], 'yellow' if s == 0 else 'mint', 42)
    if shot == 'D4':
        g, r = vals['gone'], vals['rt']; x, y = marks['edge'][:2]
        if g < .3: K.tag(492, 48, '옷장 옆에 그늘이 있어요', 'white', 42)
        elif r < .5:
            K.tag(492, 48, '화면 깊이만 볼 때', 'red', 42)
            if g > .97: K.tag(500, y, '그늘이 사라짐', 'red', 40); K.arrow((650, y), (776, y), 'red', 10, 30)
        else: K.tag(492, 48, '빛줄기로 셀 때', 'mint', 42); K.tag(500, y, '그늘이 돌아옴', 'mint', 40); K.arrow((650, y), (776, y), 'mint', 10, 30)
def game(K, shot, t):
    pass
