"""Labels for 10904. G1-G4 the partner's flat in Unpacking (the diploma card is our own drawing, the trailer does not show it), D1/D2 one room with the same props, G5 the same pig in three homes."""
def cert(K, x, y, k=1.0):
    a, b = 104 * k, 70 * k
    K.box(x - a - 9, y - b - 9, x + a + 9, y + b + 9, 'ink', 8, 'ink'); K.box(x - a, y - b, x + a, y + b, 'gold', 10, 'white'); K.text(x, y - 14 * k, '졸업장', 'navy', int(56 * k), 0); K.line((x - 60 * k, y + 32 * k), (x + 24 * k, y + 32 * k), 'grey', 5); K.ring(x + 56 * k, y + 34 * k, 10 * k, 'red', 9)
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.14)
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 60, '연인이 먼저 살던 방', 'white', 54)
    elif shot == 'G2':
        K.tag(492, 60, '졸업장 걸 자리는...', 'white', 54); e = pop(t, 0.35)
        if e: cert(K, 752, 372, 0.6 + 0.4 * e); K.arrow((752, 462), (752, 540), 'ink', 26, 44); K.arrow((752, 464), (752, 532), 'red', 12, 34)
        if t > 0.9: K.text(470, 800, '변기 위?!', 'red', 104, 15)
    elif shot == 'G3':
        K.tag(492, 60, '나중에는...', 'white', 54); e = min(1, max(0, (t - 0.15) / 0.55)); e = e * e * (3 - 2 * e); x, y = 540 + 190 * e, 330 + 450 * e
        cert(K, x, y, 0.95 - 0.1 * e)
        if t > 0.8: K.text(330, 806, '침대 밑!', 'red', 104, 15)
    elif shot == 'G4':
        q = 72.9 + t; K.tag(492, 60, '옷장도 벌써 꽉!', 'yellow', 56)
        if q > 74.0: K.text(640, 800, '겨우 한 장...', 'white', 84, 14)
    else:
        q = 92.75 + t
        K.text(492, 92, '똑같은 인형', 'white', 88, 12)
        K.text(492, 818, '한 집,' if q < 93.75 else '두 집,' if q < 94.75 else '세 집에서!', 'yellow', 92, 12)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'; done = t > v('land')
    K.tag(492, 46, ('차곡차곡 쌓아 올린 방' if done else '정리된 방') if one else ('안에서 문을 막은 방' if done else '이번엔 어디로?'), 'white', 50)
    if one and t < v('land') - 0.8:
        if t > v('t1'): x, y = p('chair'); K.text(x, y - 20, '의자', 'yellow', 62, 12)
        if t > v('t2'): x, y = p('box'); K.text(x, y - 30, '상자 둘', 'yellow', 62, 12)
        if t > v('t3'): x, y = p('jar'); K.text(x + 190, y, '간식 단지', 'yellow', 62, 12)
    if one and done:
        e = min(1, (t - v('land')) / 0.35); a = p('base'); b = p('top'); y = a[1] + (b[1] - a[1]) * e
        K.line((a[0], a[1]), (a[0], y + 30), 'ink', 26); K.line((a[0], a[1]), (a[0], y + 30), 'yellow', 12); K.arrow((a[0], y + 50), (a[0], y), 'ink', 2, 66); K.arrow((a[0], y + 46), (a[0], y + 8), 'yellow', 2, 46)
        x, y = p('jar'); K.text(clamp(x + 238, 160), y, '텅 비었네?', 'white', 58, 11)
    if not one:
        if v('kn') > 0.12: x, y = p('win'); K.text(clamp(x - 175, 120), y - 60, '쾅!', 'red', 92, 14)
        if done and 1.0 < t < v('pop'): x, y = p('tail'); K.ring(x, y, 62, 'ink', 16); K.ring(x, y, 62, 'yellow', 8); K.text(clamp(x + 40, 150), y - 108, '꼬리?', 'yellow', 72, 13)
        if t > v('pop') + 0.3: x, y = p('face'); K.text(clamp(x + 20, 190), y - 40, '범인 발견!', 'yellow', 76, 13)
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(232, 848, '물건은 그대로', 'white', 54, 4)
    K.text(682, 848, '짐작  ' + ('누가 훔쳤다!' if one and done else '...' if one else '누가 숨었다!' if done else '...'), 'yellow' if done else 'grey', 54, 4)
