"""Labels for 10103. The share of the floor seen at a glance is counted in Ep10103.cs with lines from the camera to a grid on the floor of our own model."""
def game(K, shot, t):
    if shot == 'G2' and t > 1.4: K.tag(492, 852, '어두운 끝에 밝은 문 하나', 'gold', 42)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        K.box(0, 440, 984, 468, '#0b2033', 1, '#0b2033'); K.tag(190, 38, '기둥 없이 밝은 방', 'white', 34); K.tag(196, 506, '기둥 + 어두운 끝', 'gold', 34); K.tag(492, 454, '높이도, 길이도 똑같다' if say == 'same' else '그런데 어느 쪽이 더 커 보일까?', 'mint' if say == 'same' else 'gold', 42)
    if shot in ('D2', 'D3'):
        K.box(0, 624, 984, 642, '#0b2033', 1, '#0b2033'); v = vals.get('vis', 1); top({'none': '텅 빈 방', 'cols': '기둥을 세우면', 'lit': '기둥은 그대로 두고', 'off': '안쪽 불만 끄면', 'gone': '방의 끝이 사라졌다!'}[say], 'gold' if say == 'gone' else 'white')
        K.tag(492, 120, f'한눈에 보이는 바닥 {round(100 * v)}%', 'mint' if v > .9 else 'yellow' if v > .45 else 'red', 38); K.tag(150, 668, '위에서 본 방', 'white', 32); x, y = at('eye'); K.tag(max(70, x), y + 74, '보는 곳', 'cyan', 30)
        if shot == 'D3' and say != 'lit':
            x, y = at('wall'); K.line((x, y - 118), (x, y + 118), 'gold', 9); K.tag(x - 128, y, '끝 벽은 그대로', 'gold', 32)
    if shot == 'D4':
        if say == 'count': top('카르나크 신전의 큰 홀 (단순 모형)'); bot(f'기둥 {int(vals.get("count", 0))}개', 'gold')
        else:
            top('지붕이 있던 시절의 모습'); bot('한낮에도 어둑어둑', 'gold'); x, y = at('cat')
            if y > 90: K.tag(x + 176, y, '사람 키는 이 정도', 'white', 32); K.line((x + 40, y + 6), (x + 14, y + 34), 'white', 5)
    if shot == 'D5':
        top('다 숨기면 길을 잃는다' if say == 'lost' else '끝에 불빛 하나만 남기면', 'red' if say == 'lost' else 'white'); x, y = at('cat')
        if say == 'lost' and y > 60: K.text(x, y, '?', 'gold', 74)
        if say == 'light' and vals.get('go', 0) < .3:
            x, y = at('door'); K.arrow((x, y - 190), (x, y - 96), 'yellow', 11, 34)
        bot({'lost': '어디가 앞이지?', 'light': '저기다!', 'door': '도착!'}[say], {'lost': 'white', 'light': 'gold', 'door': 'mint'}[say])
