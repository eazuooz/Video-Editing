"""Labels for 182: what changed on the road, the upside-down street, the reused splash clip and the two switches."""
def switch(K, x, y, name, on, hot, w=196):
    K.d.rounded_rectangle((x - w, y - 34, x + w, y + 34), 16, fill='#0b2033', outline='#ffdf59' if hot else '#5b6b85', width=6 if hot else 2)
    K.text(x - 56, y, name, 'white', 34, 0); a = x + w - 104; K.d.rounded_rectangle((a, y - 19, a + 82, y + 19), 19, fill='#2ea36b' if on else '#8b3a3a'); c = a + (62 if on else 20); K.d.ellipse((c - 15, y - 15, c + 15, y + 15), fill='#ffffff')
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0
    if shot == 'D1':
        if say == 5: K.tag(492, 60, '높이와 속도가 모두 같음', 'red', 38)
        if say == 6 and vals.get('vary'): K.tag(492, 60, '높이와 속도가 조금씩 다름', 'mint', 38)
        if vals.get('dry'): K.tag(492, 850, '비가 오는데 바닥은 바싹 마름', 'red', 40)
    if shot == 'D2':
        if say == 8: K.tag(492, 60, '빗줄기는 그대로', 'white', 38)
        if say == 9 and vals['dark'] > .5: K.tag(492, 640, '1. 어두워짐', 'cyan', 44)
        if say == 10 and vals['shine'] > .5: K.tag(492, 850, '2. 불빛이 길게 비침', 'yellow', 44)
    if shot == 'D3':
        if vals['through'] > .75: K.tag(180, 210, '진짜 거리', 'white', 40); K.tag(210, 800, '거꾸로 놓은 거리', 'yellow', 40)
        if vals['closed'] > .7: K.tag(492, 850, '바닥을 살짝 비치게', 'mint', 44)
    if shot == 'D4':
        if vals.get('slow'): K.tag(150, 52, '느린 화면', 'white', 32)
        if say == 14 and vals['pud'] > .7: p = marks['puddle']; K.tag(p[0], p[1] - 70, '물웅덩이', 'cyan', 40)
    if shot == 'D5':
        if not vals.get('many'): K.tag(492, 96, '물 튐 영상 1개', 'yellow', 44); K.tag(492, 856, f"{vals.get('frame', 1):.0f} / 24번째 그림", 'white', 34)
        else: K.tag(492, 70, '크기를 바꾸고, 좌우를 뒤집어서', 'mint', 42); K.tag(492, 850, f"{vals['copies']:.0f}번 다시 쓰는 중", 'white', 36)
    if shot == 'D6':
        p = marks['roofTop']; a, b = marks['roofL'], marks['roofR']
        if vals['roof']: K.line((a[0], a[1]), (b[0], b[1]), 'mint', 7); K.tag(p[0], max(56, p[1] - 60), '여기서 멈춤', 'mint', 42)
        elif say == 19: q = marks['inside']; K.ring(q[0], q[1], 150, 'red', 7); K.tag(q[0], q[1] - 190, '지붕 밑인데?', 'red', 42)
    if shot == 'D7' and vals.get('panel'):
        h = vals['hot']; switch(K, 252, 62, '빗줄기', vals['swRain'] > .5, h == 1); switch(K, 732, 62, '젖은 바닥', vals['swRoad'] > .5, h == 2)
SRC, FIT = 52.3, 984 / 1170
# Positions read from the real footage (source second, x and y inside the crop). They follow the reflections, not game data.
POLE = [(52.70, 372, 520, 640), (53.03, 311, 560, 720), (53.37, 218, 600, 850), (53.55, 140, 640, 900)]
GREEN = [(54.00, 376, 588), (54.37, 329, 627), (54.70, 262, 668), (55.05, 250, 690)]
def at(rows, now):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= now <= b[0]: q = (now - a[0]) / (b[0] - a[0]); return [a[i] + (b[i] - a[i]) * q for i in range(1, len(a))]
def game(K, shot, t):
    if shot != 'G2': return
    now = SRC + t; p = at(POLE, now); g = at(GREEN, now)
    if p: x, y0, y1 = (v * FIT for v in p); K.box(x - 34, y0, x + 34, y1, 'yellow', 6); K.tag(x + 150, y1 + 10, '거꾸로 비친 전봇대', 'yellow', 36)
    if g: x, y = (v * FIT for v in g); K.d.ellipse((x - 108, y - 62, x + 108, y + 62), outline='#79e3ce', width=7); K.tag(x + 90, y + 104, '길에 비친 초록 불빛', 'mint', 36)
