"""Labels for 183: what is remembered, the picture of the yard, and the colour below each blade."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); say = cue['id'] if cue else 0; at = lambda k: marks[k][:2] if k in marks else (492, 400)
    if shot == 'D1': K.tag(492, 48, '어? 다시 자랐어!' if v('oops') else '기계 밑만 낮추면?', 'red' if v('oops') else 'yellow', 52)
    if shot == 'D2':
        K.tag(492, 48, '지나간 자리는 하얗게!' if say == 5 else '마당과 똑같은 도화지', 'mint' if say == 5 else 'yellow', 50)
        if v('on') and 'brush' in marks: K.ring(*at('brush'), 50, 'yellow', 7); K.ring(*at('mow'), 78, 'yellow', 7)
    if shot == 'D3':
        K.tag(492, 48, '까맣게 되돌리면 다시 쑥!' if v('regrow') else '발밑이 무슨 색이지?', 'red' if v('regrow') else 'yellow', 50)
        if v('white'): x, y = at('w'); K.tag(x + (54 if v('regrow') else 0), 800, '하얀색 = 짧게', 'mint', 42)
        if v('black'): x, y = at('b'); K.tag(x, 800, '까만색 = 길게', 'red', 42)
    if shot == 'D4': K.tag(492, 48, '마당에 나타났다!' if v('tada') else '도화지에 고양이를 쓱쓱', 'mint' if v('tada') else 'yellow', 50)
    if shot == 'D5':
        K.tag(492, 48, '하얀색 = 푹 꺼지기', 'mint', 50)
        if v('n') > 4: K.ring(*at('print'), 62, 'yellow', 8); K.ring(*at('bprint'), 44, 'yellow', 8)
