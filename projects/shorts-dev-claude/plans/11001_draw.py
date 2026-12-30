"""Labels for 11001. G1-G3 three people in one town, D1 exit only, D2 the wall picture and the hidden room, D3 the blocked hatch, G4 one more way to play."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    K.tag(492, 60, {'G1': '같은 마을에서, 한 명은...', 'G2': '또 한 명은...', 'G3': '이 사람은...', 'G4': '낚시만 하는 사람도 있어요'}[shot], 'white', 52)
    if shot == 'G1': K.text(492, 826, '동굴에서 싸움만!', 'cyan', 92, 15)
    elif shot == 'G2':
        K.text(492, 826, '열기구 데이트만!', 'yellow', 92, 15)
        if t > 0.5: K.text(282, 560, '♥', 'red', int(96 + 16 * (1 - pop(t, 0.5))), 13)
    elif shot == 'G3': K.text(492, 826, '무슨 글씨지...?', 'yellow', 92, 15)
    else: K.text(492, 826, '하는 일은 달라도, 같은 마을!', 'yellow', 70, 13)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); w = v('w'); x, y = p('dog'); a, b = p('king')
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.text(170, 848, '목표', 'white', 54, 5); K.text(610, 848, '빨리 나가기' if shot == 'D1' else '비밀 찾기', 'yellow' if shot == 'D1' else 'mint', 64, 6)
    if w < 0.04: c, d = p('exit'); K.text(c, d, '출구', 'white', 46, 5)
    if shot == 'D1':
        ex, wake, sad = v('ex'), v('wake'), v('sad'); K.tag(492, 46, '던전에 들어간 강아지' if t < sad else '아래에 누가 있었는데...', 'white', 50)
        if t < wake: c, d = p('room'); K.text(c, d, '비밀 방', 'white', 50, 9)
        if 0.35 < t < ex: c, d = p('exit'); K.box(c - 78, d - 46, c + 78, d + 46, 'ink', 17, None); K.box(c - 78, d - 46, c + 78, d + 46, 'yellow', 9, None)
        if 0.5 < t < ex - 0.55: K.text(clamp(x - 90, 110), y - 40, '쌩~', 'white', 78, 13)
        if wake + 0.05 < t < ex + 0.05: K.text(a + 60, b - 6, '손님?!', 'yellow', 74, 13)
        if w > 0.6: K.text(clamp(a + 90, 250), b - 44, '또 그냥 갔네...', 'white', 84, 14)
    elif shot == 'D2':
        rd, gq, ps, fall, ld, tale = (v(k) for k in ('rd', 'gq', 'ps', 'fall', 'ld', 'tale')); K.tag(492, 46, '같은 던전, 같은 강아지' if t < fall else '비밀 방에 도착!', 'white', 50)
        if rd - 0.1 < t < gq + 0.1: c, d = p('m0'); e, f = p('m1'); K.box(c, d, e, f, 'ink', 17, None); K.box(c, d, e, f, 'mint', 9, None)
        if rd < t < gq: K.text(118, 300, '오?!', 'mint', 88, 14)
        if ps - 0.02 < t < fall: K.text(p('knob')[0] + 118, p('knob')[1] - 34, '꾹!', 'yellow', 92, 15)
        if fall + 0.04 < t < ld: K.text(clamp(x + 150, 200), 250, '으아아~!', 'white', 92, 15)
        if ld + 0.08 < t < tale: K.text(clamp(a + 130, 260), b - 96, '손님이다!!!', 'yellow', 104, 16)
        if t > tale: K.text(clamp(a + 150, 280), b - 110, '옛날 옛적에...', 'white', 92, 15)
    else:
        sl, ps, p2, lv, sad = (v(k) for k in ('sl', 'ps', 'p2', 'lv', 'sad')); K.tag(492, 46, '목표는 그대로, 문만 막았어요' if t < sad else '읽을 이야기가 있었는데...', 'white', 50)
        if sl < t < sl + 0.5: K.text(p('plug')[0], p('plug')[1] + 92, '쾅!', 'red', 108, 16)
        elif t >= sl + 0.5 and w < 0.04: K.text(p('plug')[0], p('plug')[1], '막음', 'red', 66, 12)
        for h in (ps, p2):
            if h < t < h + 0.3: K.text(p('knob')[0] + 122, p('knob')[1] - 34, '달칵', 'white', 76, 13)
        if ps - 0.05 < t < lv + 0.2: K.text(a - 44, b - 6, '여기야!', 'yellow', 74, 13)
        if lv < t < sad - 0.05: K.text(clamp(x - 240, 170), y + 36, '볼 게 없네', 'white', 64, 12)
        if w > 0.6: K.text(clamp(a + 60, 200), b - 40, '흑흑흑...', 'cyan', 96, 15)
