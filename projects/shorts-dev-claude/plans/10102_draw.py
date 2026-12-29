"""Labels for 10102. The lit strip on the floor is computed in Ep10102.cs from the sunrise direction of the day; the passage is drawn straight, so this is an explanation and not a survey."""
def game(K, shot, t):
    if shot == 'G2' and t > 1.3: K.tag(492, 852, '빛 아래에 보물', 'gold', 44)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        top('뉴그레인지 · 약 5,000년 전 무덤', 'gold')
        if say == 'hole':
            x, y = at('hole'); K.ring(x, y, 62, 'yellow', 9); K.arrow((x + 190, y - 150), (x + 62, y - 48), 'yellow', 9, 30); K.tag(min(800, x + 230), y - 180, '작은 구멍', 'yellow', 44)
        else: bot('돌을 쌓아 만든 무덤 언덕')
    if shot in ('D2', 'D3'):
        K.box(0, 498, 984, 518, '#0b2033', 1, '#0b2033'); K.tag(640, 44, '위에서 본 모습 (그림)', 'white', 38); K.tag(196, 552, '안쪽 방에서 본 모습', 'white', 34)
        for k, s, c, on in (('s0', '여름', 'grey', say == 'summer'), ('s1', '봄·가을', 'grey', say == 'autumn'), ('s2', '동지', 'grey', shot == 'D3')):
            x, y = at(k); dx, dy = {'s0': (0, -54), 's1': (-104, -14), 's2': (-6, 56)}[k]; K.tag(max(76, x + dx), min(452, y + dy), s, 'gold' if on else c, 32)
        x, y = at('end')
        if shot == 'D2': K.line((x - 15, y - 15), (x + 15, y + 15), 'red', 10); K.line((x + 15, y - 15), (x - 15, y + 15), 'red', 10); K.tag(min(780, x + 120), y + 62, '벽에 막힘', 'red', 36); K.tag(at('room')[0], at('room')[1] - 92, '안쪽 방', 'white', 34); bot('안쪽 방은 여전히 캄캄하다', 'grey')
        elif say == 'full':
            x, y = at('room'); K.tag(x, y - 92, '도착!', 'mint', 42); m = vals.get('min', 0); bot(f'빛이 든 지 {round(m)}분' if m > .5 else '통로와 방향이 딱 맞았다!', 'gold')
        elif say == 'gone': bot('약 17분 뒤엔 다시 캄캄', 'grey')
        else: bot('해 뜨는 곳이 점점 옮겨 간다', 'white')
    if shot == 'D4':
        top('캄캄한 방에 문이 세 개')
        for i, k in enumerate(('q0', 'q1', 'q2')):
            x, y = at(k)
            if say == 'which': K.text(x, y, '?', 'gold', 74)
            elif i == 2: K.arrow((x, y - 78), (x, y - 6), 'yellow', 11, 34)
        bot({'which': '어디로 가지?', 'light': '빛이 비추는 문이다!', 'there': '여기가 길이네!'}[say], {'which': 'white', 'light': 'gold', 'there': 'mint'}[say])
    if shot == 'D5':
        top('빛의 자리만 옮기면'); bot({'left': '발걸음도 따라간다', 'chest': '저기 뭐가 있나?', 'open': '숨은 보물 발견!'}[say], {'left': 'white', 'chest': 'gold', 'open': 'mint'}[say])
