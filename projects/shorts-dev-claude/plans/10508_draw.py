"""Labels for 10508. The quest marks move, the gauge has one colour per cat so that everybody's hit is visible in the same bar."""
HUE = ['#ff8a7e', '#ffd84a', '#7ccfff', '#ffb0da']
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 42, '파티 신청도 안 했는데?', 'yellow', 50) if t > 1.05 else K.tag(492, 42, '하늘에 용이 나타났다', 'white', 50)
    if shot == 'G2': K.tag(492, 60, '보상은 각자 따로 받는다', 'green', 50)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); bob = 10 * abs((t * 2.4) % 2 - 1)
    if shot == 'D1':
        K.tag(492, 50, '괴물 넷이 네 곳에 있다', 'white', 50)
        if t < v('tarr') + 0.2:
            for i in range(4): x, y = p('s%d' % i); K.text(clamp(x, 60), y - 14 - bob, '!', HUE[i], 110, 12)
        else:
            for i in range(4): x, y = p('c%d' % i); K.text(clamp(x, 100), y - 8, '혼자…', 'white', 56, 9)
            x, y = p('mid'); K.text(x, y - 60, '휑~', '#d8e0ea', 120, 12); K.tag(492, 862, '서로 만날 일이 없다', 'red', 52)
    if shot == 'D2':
        two = t > v('tk2'); K.tag(492, 50, '같은 괴물 넷이 한곳에 있다', 'white', 50); x, y = p('goal'); n = int(v('gauge'))
        if t < v('tarr'): K.text(x, y - 4 - bob, '!', 'yellow', 130, 13)
        elif t < v('tk2') + 0.1: K.text(492, 250, '모였다!', 'green', 124, 13)
        if two or n:
            x0, x1, y0, y1 = 400, 900, 750, 806; K.box(x0 - 8, y0 - 8, x1 + 8, y1 + 8, 'white', 5, 'navy')
            for i in range(n): w = (x1 - x0) / 4; K.box(x0 + w * i, y0, x0 + w * (i + 1), y1, HUE[i], 0, HUE[i])
            K.text(224, 778, '모두의 목표', 'white', 56, 10); K.tag(492, 862, '공용 퀘스트 (Public Quest)', 'cyan', 52)
        if t > v('tdone') + 0.2: K.text(492, 250, '해냈다!', 'yellow', 124, 13)
    if shot == 'D3':
        K.tag(492, 50, '모두 같은 캠프로 돌아온다', 'white', 50)
        if t > 1.25: K.tag(492, 862, '거점 (Hub)', 'cyan', 52)
        if t > v('tbye'):
            for i, s in enumerate(['또 봐!', '수고했어!', '고마워!', '안녕!']):
                if t > v('tbye') + 0.13 * i: x, y = p('c%d' % i); K.text(clamp(x, 200) if i in (1, 2) else x + (-60 if i == 0 else 60), 726 if i in (1, 2) else y - 44, s, HUE[i], 76, 10)
        elif t > 1.3:
            x, y = p('fire'); K.text(x, y - 50 - bob, '♥', 'red', 90, 10)
