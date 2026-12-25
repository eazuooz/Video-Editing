"""Labels for 154."""
# outline of the shadow on the snow in the first game shot: seconds since the cut -> corners in stage pixels
KEY = {0.45: [(205, 165), (250, 147), (320, 165), (345, 195), (300, 232), (262, 240), (225, 205)],
       0.85: [(95, 165), (150, 140), (240, 165), (265, 200), (235, 262), (190, 275), (130, 215)],
       1.25: [(5, 150), (50, 135), (200, 180), (255, 215), (235, 300), (150, 330), (40, 230)]}
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        K.tag(186, 358, '게임 화면', 'white', 30); x, y = m('cam'); K.tag(x, y, '카메라', 'mint', 30); K.tag(850, 712, '건너뛴 나무', 'grey', 32)
        bot(f"그리기 {v('n'):.0f}그루, 건너뛰기 {10 - v('n'):.0f}그루", 'mint', 42)
    if shot == 'D2':
        for i in range(1, 11):
            x, y = m(f't{i}'); K.text(x, y, str(i), 'white', 40, 5)
        K.box(640, 26, 970, 882, 'grey', 3, 'ink'); K.text(705, 62, '번호', 'grey', 26); K.text(790, 62, '자리', 'grey', 26); K.text(900, 62, '그리기', 'grey', 26)
        for i in range(1, 11):
            y = 118 + (i - 1) * 79; on = v(f'e{i}') > 0.5
            K.text(705, y, str(i), 'white', 38); K.text(790, y, f"{v(f'x{i}'):.0f}, {v(f'z{i}'):.0f}", 'yellow', 34); K.text(900, y, '그린다' if on else '쉰다', 'mint' if on else 'grey', 36)
    if shot == 'D3':
        if v('k') > 0.5: x, y = m('sun'); K.tag(x, y, '해 쪽 카메라', 'yellow', 34)
        if v('win') > 0.9: K.tag(762, 16 + v('winh') + 34, '해가 본 모습', 'yellow', 30)
        if v('on') < 0.5: x, y = m('skip'); K.tag(x, y, '내 눈에는 안 보이는 나무', 'grey', 30); bot('초록 점 = 내 눈 목록', 'mint', 40)
        else: K.tag(255, 852, '초록 = 내 눈 목록', 'mint', 38); K.tag(700, 852, f"노랑 = 해 목록 {v('on'):.0f}그루", 'yellow', 38)
    if shot == 'D4':
        if v('e') < 0.02: x, y = m('pic'); K.tag(x, y, '해가 본 그림', 'yellow', 36); bot('등 뒤 나무도 찍혀 있다', 'mint')
        elif v('e') < 0.999: bot('햇빛 방향으로 내려놓기', 'yellow')
        else: bot('그림자 완성', 'mint', 50)
        if v('win') > 0.9: K.tag(778, 400, '게임 화면', 'white', 30)
    if shot == 'D5':
        K.tag(250, 40, '목록이 하나뿐이면', 'red', 38); K.tag(222, 502, '목록이 둘이면', 'mint', 38); x, y = v('sx'), v('sy')
        if v('e6') < 0.5 and v('sz') > 0 and 60 < x < 940: K.ring(x, y, 46, 'red', 6); K.tag(x, y + 78, '그림자가 사라졌다', 'red', 32); K.ring(x, y + 462, 46, 'mint', 6); K.tag(x, y + 540, '그대로 있다', 'mint', 32)
def game(K, shot, t):
    if shot != 'G1' or not 0.30 <= t <= 1.38: return
    ks = sorted(KEY); a = max([k for k in ks if k <= t], default=ks[0]); b = min([k for k in ks if k >= t], default=ks[-1]); f = 0 if a == b else (t - a) / (b - a)
    if t < ks[0]: a, b = ks[0], ks[1]; f = (t - a) / (b - a)
    if t > ks[-1]: a, b = ks[-2], ks[-1]; f = (t - a) / (b - a)
    p = [((x0 + (x1 - x0) * f) * 2.05, (y0 + (y1 - y0) * f) * 2.05) for (x0, y0), (x1, y1) in zip(KEY[a], KEY[b])]
    for i in range(len(p)): K.line(p[i], p[(i + 1) % len(p)], 'yellow', 7)
    x = sum(q[0] for q in p) / len(p); y = min(q[1] for q in p); K.tag(max(150, x), y - 44, '이 그림자', 'yellow', 40)
