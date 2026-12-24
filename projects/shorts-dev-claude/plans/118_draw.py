"""Labels for 118: bytes and point counts are read from the scene."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    if shot in ('D1', 'D2'):
        for k, s in (('l', '나'), ('r', '친구')): x, y = m(k); K.tag(x, y, s, 'white', 34)
    if shot == 'D1':
        x, y = m('sky'); K.tag(x, y - 40, '한 장에 64 KB', 'red', 36); bot(f"보낸 양 {v('kb'):.0f} KB", 'red', 46)
    if shot == 'D2':
        n = int(v('sent')); x, y = m('sky'); K.tag(x, y + 10, '점 하나에 6바이트', 'gold', 36); bot(f"보낸 양 {n * 6}바이트 (점 {n}개)", 'mint', 46)
    if shot == 'D3':
        x, y = m('tip'); K.tag(min(max(x + 40, 190), 800), max(y - 64, 60), f"가로 {int(v('x'))} · 세로 {int(v('y'))}", 'gold', 34); bot(f"{int(v('n'))}번째 점", 'white', 44)
    if shot == 'D4':
        for k, s, c in (('l', '1초에 5번', 'red'), ('r', '1초에 20번', 'mint')): x, y = m(k); K.tag(x, y, s, c, 38)
        bot(f"점 {int(v('a'))}개  /  점 {int(v('b'))}개")
    if shot == 'D5':
        for k, s, c in (('l', '나', 'white'), ('r', '친구', 'white'), ('m', '늦은 친구', 'gold')): x, y = m(k); K.tag(x, y, s, c, 32)
        s = int(v('st')); bot('아직 빈 화면' if s == 0 else f"지난 점 {int(v('have'))}개 = {int(v('have')) * 6}바이트" if s == 1 else '이제 셋이 똑같은 그림', ('white', 'gold', 'mint')[s])
def game(K, shot, t): pass
