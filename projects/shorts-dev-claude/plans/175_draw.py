"""Labels for 175: the cards that count mixtures, then three slots (legs, hands, eyes) showing which action is using each part of the body."""
ACT = {'앉기': 'cyan', '마시기': 'yellow', '보기': 'mint', '책 읽기': 'violet'}
HEX = {'cyan': '#58d8f0', 'yellow': '#ffd84a', 'mint': '#79e3ce', 'violet': '#c79bff', 'red': '#ff6b6b'}
def slots(K, marks, vals, clash, t, swap=False):
    d = K.d; d.rounded_rectangle((24, 742, 960, 896), 20, fill='#0b1a2b')
    for i, (name, key, who) in enumerate((('다리', 'legs', 'knee'), ('손', 'hands', 'hand'), ('눈', 'eyes', 'eye'))):
        x = 44 + i * 304; act = vals.get(key) or ''; hit = clash > 0 and key != 'legs'; c = HEX[ACT[act]] if act else '#46566e'; blink = hit and int(t * 6) % 2 == 0
        d.rounded_rectangle((x, 758, x + 288, 880), 14, fill='#5a1f2a' if blink else '#14283d', outline='#ff6b6b' if hit else c, width=6)
        K.text(x + 62, 819, name, 'white', 44); d.line((x + 116, 774, x + 116, 864), fill='#2c435c', width=3)
        if hit: K.text(x + 202, 795, act, 'white', 34); K.text(x + 202, 847, '책 읽기?', 'red', 36)
        elif swap and key != 'legs': K.text(x + 202, 787, {'hands': '마시기', 'eyes': '보기'}[key], 'grey', 32); d.line((x + 148, 789, x + 256, 789), fill='#ff6b6b', width=5); d.rounded_rectangle((x + 124, 812, x + 280, 870), 12, fill=c); d_text(K, x + 202, 841, act)
        elif act: d.rounded_rectangle((x + 128, 785, x + 276, 853), 12, fill=c); d_text(K, x + 202, 819, act)
        else: K.text(x + 202, 819, '비어 있음', 'grey', 32)
def d_text(K, x, y, s): K.text(x, y, s, 'ink', 40, 0)
def gaze(K, a, b, c, t):
    n = 14
    for i in range(n):
        u = (i + (t * 1.6) % 1) / n; x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; r = 5; K.d.ellipse((x - r, y - r, x + r, y + r), fill=c)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0; d = K.d
    if shot == 'D1':
        if say == 2:
            names = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; seen = min(8, int(t / .22) + 1); K.tag(492, 58, f'{seen}가지', 'yellow', 52)
            for i, m in enumerate(names[:seen]):
                x, y = 30 + (i % 4) * 234, 130 + (i // 4) * 330; d.rounded_rectangle((x, y, x + 222, y + 300), 16, fill='#0b1a2b', outline='#5a7596', width=4)
                for k, (s, c) in enumerate((('앉기', 'cyan'), ('먹기', 'yellow'), ('말하기', 'mint'))):
                    yy = y + 24 + k * 90
                    if m[k]: d.rounded_rectangle((x + 16, yy, x + 206, yy + 72), 12, fill=HEX[c]); d_text(K, x + 111, yy + 36, s)
                    else: d.rounded_rectangle((x + 16, yy, x + 206, yy + 72), 12, outline='#33475f', width=3); K.text(x + 111, yy + 36, s, 'grey', 34)
        else:
            d.rounded_rectangle((70, 250, 914, 660), 26, fill='#0b1a2b', outline='#ffd84a', width=5)
            n = max(3, min(20, 3 + int((vals['since2'] - .5) / .07))); K.text(492, 340, f'행동 {n}개', 'white', 60); K.text(492, 480, f'{2 ** n:,}', 'red' if n > 9 else 'yellow', 128 if n < 17 else 116); K.text(492, 594, '가지', 'white', 52)
        return
    slots(K, marks, vals, vals['clash'], t, say == 10)
    if vals['tvOn'] > .5 and vals['sit'] >= 1: gaze(K, marks['eye'], marks['tv'], HEX['mint'], t)
    if vals['bookUp'] > .9: gaze(K, marks['eye'], marks['book'], HEX['violet'], t)
    if shot == 'D2' and say == 4:
        ex, ey = marks['eye'][:2]
        for i, (n, c, b) in enumerate((('다리', 'cyan', (ex - 104, 548, ex + 76, 662)), ('손', 'yellow', (ex - 116, 436, ex + 92, 542)), ('눈', 'mint', (ex - 48, ey - 46, ex + 48, ey + 50)))):
            if t > .9 + i * .55: d.rounded_rectangle(b, 14, outline=HEX[c], width=7); K.tag(b[2] + 70, (b[1] + b[3]) / 2, n, c, 42)
    if shot == 'D2' and say == 5:
        if 0 < vals['sit'] and vals['cup'] <= 0: K.tag(marks['knee'][0] + 150, marks['knee'][1] + 40, '다리', 'cyan', 44)
        elif 0 < vals['cup'] and vals['tvOn'] <= 0: K.tag(marks['hand'][0] + 120, marks['hand'][1] - 90, '손', 'yellow', 44)
        elif vals['tvOn'] > 0: K.tag(marks['eye'][0] + 200, marks['eye'][1] - 70, '눈', 'mint', 44)
    if shot == 'D3': K.tag(492, 62, '겹치는 곳이 없어요', 'mint', 46)
    if shot == 'D4': K.tag(492, 62, '손과 눈이 겹쳐요' if vals['clash'] > 0 else ('컵 내려놓기' if 0 < vals['cup'] < 1 else '책 들기' if vals['bookUp'] > 0 else '책을 읽어 볼까?'), 'red' if vals['clash'] > 0 else 'yellow', 46)
    if shot == 'D5' and say == 9: K.ring(marks['knee'][0] - 14, marks['knee'][1] + 24, 118, 'cyan', 7)
    if shot == 'D5': K.tag(492, 62, '다리는 처음부터 끝까지 앉기' if say == 9 else '손과 눈만 바뀌었어요', 'cyan' if say == 9 else 'violet', 44)
def game(K, shot, t):
    pass
