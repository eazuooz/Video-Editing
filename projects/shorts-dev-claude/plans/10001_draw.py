"""Labels for 10001. The plan, the paths and the catch come from Ep10001.cs, our own model. 100 % and 3.6 % are counted over every pair of starting places by 10001_model.py (equal speed, both see each other, one step in turn)."""
ROOMS = ['기획팀', '회의실', '그림팀', '탕비실']
def game(K, shot, t):
    if shot == 'G1' and t > 2.3: K.tag(492, 852, '만든 사람 말로는, 가짜 집', 'gold', 42)
    if shot == 'G2': K.tag(492, 852, '집처럼 생긴 게임 맵', 'gold', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = vals.get('say', ''); at = lambda k: marks[k][:2]; top = lambda s, c='white': K.tag(492, 44, s, c, 40); bot = lambda s, c='white': K.tag(492, 864, s, c, 42)
    if shot == 'D1':
        top('진짜 사무실은 일하기 좋게 짓는다'); n = int(v('doors'))
        for i in range(n): x, y = at(f'w{i}'); K.ring(x, y, 46, 'gold', 7)
        bot({'hall': '긴 복도에 방을 쭉 매달고', 'door': '방마다 문은 하나씩', 'work': '조용히 일하기 딱 좋다'}[say], {'hall': 'white', 'door': 'gold', 'work': 'mint'}[say])
    if shot == 'D2':
        top('퇴근 후, 그대로 술래잡기'); x, y = at('dog')
        if say in ('start', 'run', 'trap') and x > 70: K.tag(x, y - 12, '술래', 'red', 32)
        x, y = at('cat')
        if say == 'start': K.tag(x, y - 12, '나', 'cyan', 32)
        if say in ('trap', 'got'): a, b = at('door'); K.line((a - 50, b - 22), (a + 50, b + 44), 'red', 9); K.line((a + 50, b - 22), (a - 50, b + 44), 'red', 9)
        bot({'start': '술래다!', 'run': '방으로 숨자!', 'trap': '나갈 문이 없다…', 'got': '막다른 길에서 잡혔다'}[say], {'start': 'white', 'run': 'cyan', 'trap': 'red', 'got': 'red'}[say])
    if shot == 'D3':
        top('벽은 그대로, 문 두 개만 더')
        for i in (0, 1):
            if v(f'k{i}') and say == 'open': x, y = at(f'd{i}'); K.ring(x, y + 14, 66, 'mint', 7)
        if say != 'open': x, y = at('dog'); K.tag(x, y - 10, '술래', 'red', 28)
        bot({'open': '방과 방 사이에 문을 낸다', 'slip': '옆방으로 쏙!', 'loop': '빙글빙글, 안 잡힌다'}[say], {'open': 'mint', 'slip': 'cyan', 'loop': 'mint'}[say])
    if shot == 'D4':
        K.line((492, 0), (492, 908), 'ink', 8); K.tag(246, 118, '문 하나씩', 'red', 40); K.tag(738, 118, '문 두 개 더', 'mint', 40); c = v('caught'); K.tag(246, 190, f'{c:.1f}초 만에 잡힘' if c else f'{v("time"):.1f}초', 'red' if c else 'white', 36); K.tag(738, 190, f'{v("time"):.1f}초째 도망 중', 'white' if not c else 'mint', 36); top('같은 자리, 같은 빠르기로 출발')
        if say != 'chase':
            K.text(492, 716, '술래가 반드시 이기는 시작 자리', 'white', 36); g = min(1, max(0, (t - 2.6) / .7)); K.bar(66, 752, 360, 34, g, 'red'); K.bar(558, 752, 360, 34, .036 * g, 'mint'); K.text(246, 826, f'{round(100 * g)}%', 'red', 50); K.text(738, 826, f'{3.6 * g:.1f}%', 'mint', 50)
    if shot == 'D5':
        grey = say == 'grey'; top('회색 상자로만 만들면' if grey else '책상과 문, 이름표를 붙이면', 'white' if grey else 'gold')
        for i in range(4): x, y = at(f'r{i}'); K.tag(x, y + 6, '?' if grey else ROOMS[i], 'grey' if grey else 'mint' if i == 1 and say in ('go', 'there') else 'white', 40 if grey else 34)
        bot({'grey': '회의실이 어디지?', 'look': '아, 저기구나!', 'go': '바로 달려간다', 'there': '바로 찾았다'}[say], {'grey': 'white', 'look': 'cyan', 'go': 'mint', 'there': 'mint'}[say])
