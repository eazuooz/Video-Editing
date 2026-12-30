"""Labels for 10903. G1 the sniper of the main game, G2 and G3 the monkey mode in the same game's jungle, D1/D2 one mushroom wood with two kinds of enemy."""
def game(K, shot, t):
    if shot == 'G1':
        K.tag(492, 60, '숨어서 노리는 저격수' if t > 39.27 - 38.62 else '조용한 정글...', 'white', 54)
    elif shot == 'G2':
        K.tag(492, 60, '바나나 들고 춤추는 원숭이', 'yellow', 54)
    elif shot == 'G4':
        boss = 71.95 + t < 73.77
        K.tag(492, 60, '로봇 원숭이까지 등장!' if boss else '상대만 바꿔도 새 놀이', 'white', 54)
        if not boss: K.text(492, 806, '적부터 바꾸기!', 'yellow', 88, 14)
    else:
        K.tag(492, 60, '이번엔 원숭이 잡기 놀이', 'white', 54)
        q = 65.2 + t
        if 65.5 < q < 66.4: K.text(560, 790, '명중!', 'white', 84, 13)
        if q > 66.7: K.text(560, 800, '잡았다!', 'yellow', 92, 14)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); one = shot == 'D1'
    K.tag(492, 46, '적이 멀리서 쏘는 숲' if one else '똑같은 숲, 바짝 쫓아오는 적', 'white', 50)
    if one:
        e = t - v('splT')
        if 0 <= e < 0.45: x, y = p('spl'); K.text(clamp(x + 20, 130), y - 92, '촤악!', 'cyan', 70, 12)
        if t > v('hitC') + 0.12: K.text(clamp(p('m1')[0], 130), p('m1')[1] - 120, '방패!', 'yellow', 104, 15)
        k = t > v('hitC'); K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(256, 848, '개  멀리서 쏘기', 'white', 54, 4); K.text(724, 848, '버섯  %s' % ('방패!' if k else '...'), 'yellow' if k else 'grey', 56, 4)
    else:
        f = v('fallT'); hl = v('hl')
        if 0.6 <= t < f - 0.15: K.text(492, 226, '빙글빙글~', 'yellow', 92, 14)
        if t > f + 0.12: K.text(clamp(p('dog')[0] + 10, 150), p('dog')[1] - 26, '어질어질...', 'white', 56, 10)
        for i in range(3):
            if t > hl + 0.2 * i: K.text(clamp(p('m%d' % i)[0], 120), 218, '그대로!', 'yellow', 54, 10)
        k = t > 1.05; K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(246, 848, '개  바짝 쫓기', 'white', 54, 4); K.text(706, 848, '버섯  %s' % ('뺑뺑이 기둥' if k else '...'), 'yellow' if k else 'grey', 54, 4)
