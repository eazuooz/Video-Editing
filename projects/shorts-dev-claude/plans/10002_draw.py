"""Labels for 10002. Rooms, jumps and the crate come from Ep10002.cs, our own model. The heights in D5 (no ledge between 3.25 m and 4 m) are the ones Emilia Schatz gives for Uncharted on 80.lv."""
def game(K, shot, t):
    if shot == 'G1' and t > 1.6: K.tag(492, 852, '잡을 곳이 한눈에', 'gold', 42)
    if shot == 'G2' and t > 2.2: K.tag(492, 852, '보이는 길 = 갈 수 있는 길', 'mint', 42)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        top('방 1  문은 어디 있을까?')
        if say == 'here': (x0, y0), (x1, y1) = at('d0'), at('d1'); K.box(x0, y0, x1, y1, 'red', 8); K.tag((x0 + x1) / 2, y0 - 40, '여기!', 'red', 40)
        elif u > .2: x, y = at('cat'); K.text(x, y - 16, '?', 'gold', 56)
        bot('문이 어디 있지…?' if say == 'seek' else '벽이랑 똑같이 생겼다', 'white' if say == 'seek' else 'red')
    if shot == 'D2':
        top('환경 아티스트 = 모습을 만드는 사람', 'gold'); x, y = at('artist')
        if x > 60 and say in ('come', 'paint'): K.tag(x, y - 14, '환경 아티스트', 'gold', 30)
        bot({'come': '문 자리는 그대로 두고', 'paint': '색과 조명만 더한다', 'go': '보인다!', 'out': '바로 찾았다!'}[say], {'come': 'white', 'paint': 'gold', 'go': 'mint', 'out': 'mint'}[say])
    if shot in ('D3', 'D4'):
        a, b = at('l0'), at('l1'); r = vals.get('reach', 1); ok = shot == 'D4'
        if (shot == 'D3' and say != 'see') or (ok and say in ('set', 'hop')): K.line(a, b, 'red' if not ok else 'mint', 7, (18, 12)); j0, j1 = at('j0'), at('j1'); K.arrow(j0, j1, 'cyan', 9, 26); K.tag(j0[0] - 8, (j0[1] + j1[1]) / 2, '점프', 'cyan', 30)
        if shot == 'D3' and say != 'see': K.tag((a[0] + b[0]) / 2, a[1] + 40, '턱', 'red', 32)
    if shot == 'D3':
        top('방 2  문은 훤히 보이는데'); bot({'see': '저기다!', 'high': '턱이 점프보다 높다', 'light': '조명을 더 달아 볼까?', 'still': '그래도 못 올라간다'}[say], {'see': 'cyan', 'high': 'red', 'light': 'gold', 'still': 'red'}[say])
    if shot == 'D4':
        top('레벨 디자이너 = 갈 길을 짜는 사람', 'gold'); x, y = at('builder')
        if x > 60 and say == 'push': K.tag(max(120, x), y - 14, '레벨 디자이너', 'gold', 30)
        bot({'push': '상자 하나만 놓는다', 'set': '같은 점프로 닿는다', 'hop': '폴짝, 폴짝', 'go': '나간다!', 'out': '나갔다!'}[say], {'push': 'gold', 'set': 'cyan', 'hop': 'cyan', 'go': 'mint', 'out': 'mint'}[say])
    if shot == 'D5':
        top('언차티드 팀이 정한 턱 높이'); h = [at(f'h{i}')[1] for i in range(4)]; x0, x1 = 150, at('h0')[0]
        for i in range(1, 6): x, y = at(f'm{i}'); K.text(x + 44, y, f'{i}m', 'white', 28)
        q = min(1, t / .5); bad = vals.get('bad', 0)
        if q > .05: K.box(x0 + 62, h[2], x0 + 62 + (x1 - x0 - 62) * q, h[1], 'red', 5); K.tag(x0 + 212, (h[1] + h[2]) / 2, '3.25~4m 턱 금지', 'red', 34)
        if t > .5: K.tag(x0 + 196, h[2] - 54, '딱 봐도 못 간다', 'grey', 32); K.tag(x0 + 196, h[1] + 46, '딱 봐도 닿는다', 'mint', 32)
        bot({'zone': '높이를 셋으로 나눈다', 'miss': '닿을까…? 헷갈린다', 'move': '애매한 턱은 내린다', 'grab': '보자마자 잡는다'}[say], {'zone': 'white', 'miss': 'red', 'move': 'gold', 'grab': 'mint'}[say])
