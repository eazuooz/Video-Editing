"""Labels for 155: what the light, the focus and the glow change in the village, and the front tree in the real game."""
def switch(K, x, y, name, on):
    K.d.rounded_rectangle((x - 146, y - 32, x + 146, y + 32), 16, fill='#0b2033', outline='#5b6b85', width=2)
    K.text(x - 48, y, name, 'white', 34, 0); a = x + 44; K.d.rounded_rectangle((a, y - 19, a + 82, y + 19), 19, fill='#2ea36b' if on else '#8b3a3a'); c = a + (62 if on else 20); K.d.ellipse((c - 15, y - 15, c + 15, y + 15), fill='#ffffff')
def shadow(K, a, b, color): K.arrow((a[0], a[1]), (b[0], b[1]), color, 9, 28)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0
    if shot == 'D1':
        if say == 5 and vals['flat']: p = marks['body']; K.ring(p[0], p[1], 118, 'yellow', 6); K.tag(p[0] - 40, p[1] - 160, '옆에서 보면 종이 한 장', 'yellow', 40)
        if say == 6 and vals['thick']: p = marks['roof']; K.tag(p[0], max(70, p[1] - 70), '두께가 있는 집', 'cyan', 40)
        if say == 7 and vals['sticker']: p = marks['body']; K.ring(p[0], p[1], 118, 'red', 6); K.tag(492, 850, '그림자도, 밝기 변화도 없는 사람', 'red', 40)
    if shot == 'D2':
        if say == 8 and vals['lit'] > .5: K.tag(492, 60, '빛을 켰어요', 'mint', 40)
        if say == 9 and vals['low'] > .6 and vals['night'] < .1:
            shadow(K, marks['feet'], marks['manTip'], 'yellow'); shadow(K, marks['houseFoot'], marks['houseTip'], 'cyan'); K.tag(492, 850, '집도 사람도 그림자가 오른쪽', 'yellow', 40)
        if say == 10 and vals['near'] > .45: p = marks['head']; K.tag(p[0], p[1] - 50, '등불 옆에서 밝아짐', 'yellow', 38)
    if shot == 'D3':
        if vals['plane']: p = marks['feet']; K.tag(p[0] - 60, p[1] + 62, '초점이 맞는 곳', 'cyan', 38)
        if vals['focus'] > .7: p = marks['head']; K.tag(300, 70, '뒤: 흐림', 'white', 40); K.tag(p[0], p[1] - 46, '사람: 또렷', 'mint', 40); K.tag(560, 850, '앞: 흐림', 'white', 40)
    if shot == 'D4':
        if vals['far']: K.tag(492, 70, '큰 마을을 멀리서 찍기', 'white', 42); K.tag(492, 850, '앞도 뒤도 전부 또렷', 'mint', 44)
        if vals['toy']: K.tag(420, 70, '작은 장난감을 가까이서 찍기', 'white', 42); K.tag(492, 850, '앞과 뒤가 흐림', 'yellow', 44)
        if vals['small']: K.tag(492, 850, '앞뒤가 흐림 → 작아 보임', 'yellow', 44)
    if shot == 'D5':
        p = marks['lamp']
        if say == 17 and vals['glow'] > .5: K.tag(p[0] - 30, p[1] - 90, '빛이 번짐', 'yellow', 40)
        if say == 18 and vals['edge'] > .5: K.tag(492, 60, '가장자리를 살짝 어둡게', 'white', 40)
    if shot == 'D6' and vals['panel']:
        for x, n, k in ((172, '빛', 's1'), (492, '초점', 's2'), (812, '번짐', 's3')): switch(K, x, 58, n, vals[k] > .5)
SRC = 146.3   # source second at the start of G2; compose passes seconds since the shot began
def game(K, shot, t):
    if shot != 'G2': return
    now = SRC + t
    if now < 149.0: K.tag(492, 60, '앞에 있는 나무: 흐림', 'white', 40)
    if now > 150.5: K.d.ellipse((-150, 270, 640, 940), outline='#79e3ce', width=7); K.tag(492, 60, '앞에 있는 나무: 또렷', 'mint', 40)
