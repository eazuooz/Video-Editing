"""Labels for 169: grid sizes and colour counts are the ones the scene really renders with; the eye width is computed from the same camera."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); top = lambda s, c='yellow': K.tag(492, 48, s, c, 54)
    dev = int(round(v('vDev'))); names = ['게임보이 (1989)', '게임보이 어드밴스 (2001)', '스위치 (2017)']
    ry, rh = v('r0y'), v('r0h'); foot = lambda s, c='white': K.tag(492, min(ry + rh + 44, 872), s, c, 44)
    if shot == 'D1': top('요즘 화면'); foot('1280 × 720칸')
    if shot == 'D2':
        top(names[0] if dev == 0 else '요즘 화면'); foot('160 × 144칸' if dev == 0 else '1280 × 720칸', 'yellow' if dev == 0 else 'white')
    if shot == 'D3':
        top(names[0]); foot('밝기 4단계' if v('vWipe') > 0.5 else '160 × 144칸', 'yellow')
    if shot == 'D4':
        top('눈 하나에 몇 칸?', 'red')
        if v('vZoom') > 5.3:
            n = round(v('eyePx')); w = n * v('cellPx'); x, y = v('eyeX'), v('eyeY') - w * 0.5 - 22
            K.line((x - w / 2, y), (x + w / 2, y), 'yellow', 6); K.line((x - w / 2, y - 14), (x - w / 2, y + 14), 'yellow', 6); K.line((x + w / 2, y - 14), (x + w / 2, y + 14), 'yellow', 6)
            K.tag(x, y - 50, f'가로 약 {n}칸', 'yellow', 46)
    if shot == 'D5':
        top(names[1] if dev == 1 else names[0], 'mint' if dev == 1 else 'yellow')
        if v('vZoom') < 1.05: foot('240 × 160칸 · 32,768색' if dev == 1 else '160 × 144칸 · 밝기 4단계', 'mint' if dev == 1 else 'yellow')
    if shot == 'D6':
        top(names[2] if dev == 2 else names[1], 'mint'); foot('1280 × 720칸' if dev == 2 else '240 × 160칸 · 32,768색', 'mint')
    if shot == 'D7':
        top('같은 캐릭터, 다른 칸 수와 색 수')
        if v('vP2') > 0.9: K.tag(220, 108, '160×144 · 4단계', 'yellow', 34)
        if v('vP1') > 0.9: K.tag(738, 128, '240×160 · 32,768색', 'mint', 34)
        if v('vTrio') > 0.95: K.tag(492, 434, '1280×720', 'white', 34)
def game(K, shot, t):
    if shot == 'G1' and t > 1.0: K.tag(600, 84, '1996년 게임보이', 'yellow', 48)
    if shot == 'P1' and t > 0.8: K.tag(492, 96, '2019년 스위치', 'mint', 54)
    if shot == 'G2' and t > 0.6: K.tag(492, 96, '칸과 색이 늘어난 만큼', 'yellow', 52)
