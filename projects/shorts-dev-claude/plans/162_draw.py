"""Labels for 162: the waiting clock, distances, the hidden or visible axe, and the shiver."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0; at = lambda k: marks[k][:2] if k in marks else (492, 400)
    def clock(x, y, s, frac, color):
        K.d.ellipse((x - 58, y - 58, x + 58, y + 58), fill='#ffffff', outline='#10203a', width=8)
        K.d.pieslice((x - 44, y - 44, x + 44, y + 44), -90, -90 + 360 * min(1, frac), fill=color)
        K.tag(x + 150, y, s, 'white', 44)
    if shot == 'D1':
        K.tag(492, 48, '으악, 너무 늦어요!' if v('bonk') else '늘 같은 속도면?', 'red' if v('bonk') else 'yellow', 50)
        if v('clock') > 0: clock(380, 160, f"{v('clock'):.1f}초", v('clock') / 3, '#e0473a' if v('clock') > 1.5 else '#ffb020')
    if shot == 'D2':
        K.tag(492, 48, '1.5초 안에 전부 도착!' if v('done') else '1.5초를 넘기지 않기', 'mint' if v('done') else 'yellow', 48)
        clock(380, 150, f"{v('clock'):.1f}초", v('clock') / 1.5, '#18a978')
        for i, s in enumerate(('가까이', '중간', '멀리')):
            if f'b{i}' in marks: x, y = at(f'b{i}'); K.tag(min(890, x), y - 6, s, ('white', 'mint', 'mint')[i], 34)
        if v('fly') and 'x2' in marks: x, y = at('x2'); K.tag(max(120, x), y - 104, '속도 UP!', 'yellow', 36)
    if shot == 'D3':
        bent = v('bent') > .5; K.tag(492, 48, '휘어서 날아오면?' if bent else '똑바로 날아오면?', 'mint' if bent else 'yellow', 50)
        if v('coming') and 'x0' in marks:
            x, y = at('x0')
            if bent: K.ring(max(60, min(924, x)), max(120, min(850, y)), 74, 'mint', 9)
            else: K.tag(700, 210, '도끼가 어디 있죠?', 'red', 42)
    if shot == 'D4':
        K.tag(492, 48, '쏙! 뽑혔어요' if v('free') else '부르르…' if v('wig') else '꽉 박혀 있어요', 'mint' if v('free') else 'yellow', 52)
    if shot == 'D5':
        K.tag(492, 48, '떨림 길이만 달라요', 'yellow', 48)
        if 'h0' in marks: K.tag(max(130, at('h0')[0]), at('h0')[1], '길게 떨기', 'red', 36)
        if 'h1' in marks: K.tag(max(130, at('h1')[0]), at('h1')[1], '0.1초 떨기', 'mint', 36)
        if v('a') == 1: K.tag(at('b0')[0] - 20, at('b0')[1] - 4, '아직도 부르르…', 'red', 36)
        if v('b') and 'h1' in marks: K.tag(max(130, at('h1')[0]) + 190, at('h1')[1], '착!', 'mint', 46)
        if v('a') == 2 and 'h0' in marks: K.tag(max(130, at('h0')[0]) + 190, at('h0')[1], '착!', 'white', 46)
