"""Labels for 140: the pointer, rings where an arm sticks or lets go, and the pull strength bar."""
def pointer(K, x, y):
    p = [(0, 0), (0, 46), (11, 36), (19, 54), (28, 50), (20, 33), (34, 32)]
    K.d.polygon([(x + a, y + b) for a, b in p], fill='#ffffff', outline='#10203a', width=4)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0; at = lambda k: marks[k][:2] if k in marks else (492, 400)
    if shot in ('D2', 'D3', 'D4'):
        for i in range(21):
            if v(f'n{i}') > .05 and f'n{i}' in marks: K.ring(*at(f'n{i}'), 16 + 34 * (1 - v(f'n{i}')), 'mint', max(2, round(9 * v(f'n{i}'))))
            if v(f'l{i}') > .05 and f'l{i}' in marks and shot == 'D3': K.ring(*at(f'l{i}'), 16 + 34 * (1 - v(f'l{i}')), 'red', max(2, round(9 * v(f'l{i}'))))
    if shot in ('D1', 'D3', 'D4') and 'tgt' in marks: pointer(K, *at('tgt'))
    if shot == 'D1': K.tag(492, 48, '촉수가 없으면?', 'yellow', 50)
    if shot == 'D2':
        if say == 5: K.tag(492, 48, '붙이고, 당기기!', 'mint', 52)
        else: K.tag(492, 48, f"가까운 자리 {int(v('found'))}곳", 'yellow', 48)
    if shot == 'D3':
        if say == 7: K.tag(492, 48, '벽도 천장도 OK!', 'mint', 52)
        else: K.tag(320, 48, '초록: 붙이기', 'mint', 44); K.tag(680, 48, '빨강: 놓기', 'red', 44)
    if shot == 'D4':
        hot = v('pull') > .5; K.tag(492, 48, '힘이 너무 세요!' if hot else '딱 좋아요!', 'red' if hot else 'mint', 52)
        K.d.rounded_rectangle((258, 806, 726, 890), 14, fill='#10203a'); K.text(352, 848, '당기는 힘', 'white', 34); K.bar(446, 832, 256, 32, v('pull'), 'red' if hot else 'mint')
    if shot == 'D5':
        K.tag(492, 48, '촉수 소리 녹음 중', 'yellow', 48)
        if 'usb' in marks: x, y = at('usb'); K.tag(max(120, min(860, x)), max(112, min(870, y)), 'USB 케이블', 'cyan', 34)
