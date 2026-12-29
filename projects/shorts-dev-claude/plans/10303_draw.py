"""Labels for 10303. Positions in the game pictures were read off the trailer (stage pixels)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '지금은 다섯 줄', 'yellow', 50)
    if shot == 'G2': K.tag(492, 846, '이번엔 지붕 위!', 'mint', 50)
def draw(K, shot, u, t, marks, vals, cue):
    stop, esc, all_, done = (int(vals.get(k, 0)) for k in ('stop', 'esc', 'all', 'done')); at = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '처음부터 다섯 줄', 'yellow', 54); K.tag(492, 864, '뚫린 젤리 %d' % esc, 'red' if esc else 'white', 56)
        x, y = at('cat'); K.text(max(128, x), y - 22, '어디부터?!', 'white', 44, 6)
    if shot == 'D2': K.tag(492, 44, '딱 한 줄', 'yellow', 54); K.tag(492, 864, '막은 젤리 %d / %d' % (stop, all_), 'mint', 54)
    if shot == 'D3':
        K.tag(492, 44, '체력도 속도도 그대로, 줄만 셋', 'yellow', 48); K.tag(492, 864, '가까운 줄부터! 막은 젤리 %d / %d' % (stop, all_), 'mint', 46)
    if shot == 'D4':
        K.tag(492, 44, '아까 그 젤리 7마리' if t < 1.75 else '비계 Scaffolding: 하나씩 쌓아 배우기', 'yellow' if t < 1.75 else 'cyan', 52 if t < 1.75 else 44)
        K.tag(492, 864, '막은 젤리 %d / %d' % (stop, all_), 'mint', 54)
