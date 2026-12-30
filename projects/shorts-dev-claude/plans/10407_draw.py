"""Labels for 10407."""
def game(K, shot, t): pass
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '소시지를 따라가는 강아지' if not v('name') else '멀리서 끌어당기는 건물', 'cyan', 48)
        if v('name'): K.tag(630, 852, '위니 Wienie = 소시지!', 'yellow', 50)
        return
    K.line((0, 454), (984, 454), 'white', 8)
    K.tag(170, 40, '강아지 눈에는' if not v('done') else '바로 도착!', 'cyan', 42); K.tag(150, 498, '옆에서 보면', 'cyan', 42)
    if shot == 'D2':
        if v('huh'):
            x, y = p('stop'); K.text(x, y, 'X', 'red', 74, 8); x, y = p('dog'); K.text(x - 8, y - 6, '?', 'yellow', 76, 8)
            K.tag(492, 864, f"성이 보이는 길: {round(v('phi'))}%", 'red', 50)
    if shot == 'D3':
        K.tag(492, 864, f"성이 보이는 길: {round(v('phi'))}% → {round(v('plo'))}%" if v('low') else '바꾼 것은 벽 높이뿐!', 'mint' if v('low') else 'yellow', 50)
