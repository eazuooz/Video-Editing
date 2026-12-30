"""Labels for 11002. G1/G3 the car a player built, G2 a robot being put together, D1 one marked place, D2 the guard and the box, D3 the box that walks."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    K.tag(492, 60, {'G1': '바위도 타고 넘는 자동차', 'G2': '이 로봇도 플레이어 작품!', 'G3': '상상한 대로 굴러가요'}[shot], 'white', 52)
    if shot == 'G1': K.text(492, 826, '게임에 없던 차!', 'yellow', 96, 15)
    elif shot == 'G2': K.text(492, 826, '척! 척! 붙이기', 'cyan', 96, 15)
    else: K.text(492, 826, '규칙이 만든 놀이!', 'mint', 92, 15)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); win = v('win'); a, b = p('guard'); x, y = p('dog'); c, d = p('dev')
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(230, 848, '찾은 방법', 'white', 54, 5)
    done = {'D1': 1, 'D2': 2, 'D3': 3}[shot]; hit = v('hu') if shot == 'D3' else win; now = done if t >= hit else done - 1
    K.text(640, 848, f'{now}개' if not (shot == 'D3' and t >= hit) else '3개... 또 있을까?', 'yellow' if t >= hit else 'white', int(68 if not (shot == 'D3' and t >= hit) else 56), 6)
    if shot == 'D1':
        K.tag(492, 46, '정답: 표시된 자리에 놓기', 'white', 50); e, f = p('mk')
        if 0.15 < t < v('lk'): K.text(clamp(e - 40, 170), f - 215, '여기에만!', 'red', 76, 13)
        if v('lk') < t < v('tj') + 0.25: K.text(clamp(e - 190, 130), f - 285, '딸깍!', 'mint', 84, 14)
        if win + 0.3 < t: K.text(clamp(a - 60, 190), b - 6, '또 그거야...?', 'white', 70, 13)
        if win < t: K.text(clamp(c - 110, 130), d, '정답.', 'white', 80, 14)
    elif shot == 'D2':
        K.tag(492, 46, '규칙 1: 고양이는 상자를 좋아한다', 'mint', 48); see, inn, wk = v('see'), v('inn'), v('wk')
        if t < see: K.text(a - 10, b - 20, '못 지나가!', 'white', 66, 12)
        elif t < inn - 0.35: K.text(a - 60, b - 40, '상자다!', 'yellow', 92, 15)
        if inn < t < inn + 0.7: K.text(clamp(a + 30, 130), b - 40, '쏙!', 'yellow', 110, 16)
        elif t >= inn + 0.7: K.text(clamp(a - 30, 170), b - 80, '골골골...', 'white', 76, 13)
        if wk + 0.62 < t < win: K.text(clamp(x + 10, 150), y - 6, '실례~', 'white', 66, 12)
        if t > win: K.text(clamp(c - 150, 200), d, '계획대로군', 'white', 70, 13)
    else:
        go, wo, ri, hu = v('go'), v('wo'), v('ri'), v('hu'); K.tag(492, 46, '규칙 2: 상자에 숨을 수 있다' if t < ri else '규칙 1 + 규칙 2 = ?!', 'mint' if t < ri else 'yellow', 48); e, f = p('box')
        if go < t < go + 0.42 * (wo - go): K.text(clamp(e, 170), f - 44, '살금살금...', 'white', 74, 13)
        if go + 0.5 * (wo - go) < t < wo: K.text(a - 10, b - 14, '...?', 'white', 82, 13)
        elif wo <= t < ri - 0.3: K.text(a - 90, b - 46, '상자가 걸어?!', 'yellow', 76, 14)
        if ri + 0.12 < t < v('te'): K.text(clamp(e - 250, 180), f - 40, '출발~!', 'yellow', 92, 15)
        if v('te') + 0.2 < t: K.text(clamp(e - 210, 130), f - 20, '냠!', 'mint', 110, 16)
        if t > hu: K.text(clamp(c - 200, 260), d - 10, '이건 몰랐는데?!', 'red', 68, 13)
