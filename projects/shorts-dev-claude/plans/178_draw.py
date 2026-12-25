"""Labels for 178."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        for k, s, on in (('pass', '스치는 다리', v('side') < 0), ('reach', '뻗은 다리', v('side') > 0)): x, y = m(k); K.tag(x, y, s, 'gold' if on else 'white', 36)
        bot('번갈아 보여 주기만 하면' if v('move') > 0.5 else '손으로 만든 자세는 이 둘뿐', 'red' if v('move') > 0.5 else 'white')
    if shot == 'D2': bot('부드러운 곡선으로 잇기' if v('mode') > 1.5 else '곧은 선으로 잇기', 'mint' if v('mode') > 1.5 else 'white'); K.tag(492, 40, '팔이 흔들리는 각도', 'white', 34)
    if shot == 'D3':
        x, y = m('top'); K.tag(x, y, '시간에 맞춘 발', 'red', 36); x, y = m('low'); K.tag(x, y, '거리에 맞춘 발', 'mint', 36); K.tag(300, 868, f"초속 {v('v'):.1f} m", 'white', 36); K.tag(690, 868, '빨간 막대 = 발이 미끄러진 길이', 'red', 32)
    if shot == 'D4': a = v('acc'); bot('빨라질 때는 앞으로' if a > 1.2 else '멈출 때는 뒤로' if a < -1.2 else '튀는 높이는 중력대로', 'mint' if a > 1.2 else 'red' if a < -1.2 else 'gold')
    if shot == 'D5':
        for k, s, c in (('l', '용수철 없음', 'red'), ('r', '용수철로 이음', 'mint')): K.tag(m(k)[0], 858, s, c, 40)
def game(K, shot, t): pass
