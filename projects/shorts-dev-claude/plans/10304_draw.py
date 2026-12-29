"""Labels for 10304. The numbers come from the Unity scene."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '함정으로 막는 게임', 'yellow', 50)
    if shot == 'G2': K.tag(492, 846, '길목에 놓인 함정', 'mint', 50)
def draw(K, shot, u, t, marks, vals, cue):
    at = lambda k: marks[k][:2]; v = lambda k: float(vals.get(k, 0)); got = int(v('got'))
    if shot == 'D1':
        for k, s, c, on in (('road', '길', 'cyan', v('r1') > 0.35), ('ex', '함정', 'red', v('e2') > 0.2), ('fish', '지킬 것', 'yellow', v('f1') > 0.4)):
            if on: K.tag(*at(k), s, c, 50)
        if v('f1') > 0.02: K.tag(492, 864, '파르티 Parti: 핵심만 남긴 스케치', 'cyan', 46)
    if shot == 'D2': K.tag(492, 44, '함정이 길 위', 'yellow', 54); K.tag(492, 864, '기다리면 된다  %d / 3' % got, 'mint', 54)
    if shot == 'D3':
        K.tag(492, 44, '함정만 길 옆으로', 'yellow', 54); K.tag(492, 864, '기다리면?  0 / 3' if not v('taken') else '생선 뺏김!  0 / 3', 'white' if not v('taken') else 'red', 54)
    if shot == 'D4':
        K.tag(492, 44, '같은 낙서, X만 옆에', 'yellow', 52); K.tag(492, 864, '꾀어내야 한다  %d / 3' % got, 'mint', 54)
        x, y = at('see')
        if -50 < x < 1000: K.text(x, y - 14, '뼈다귀!', 'white', 44, 6)
