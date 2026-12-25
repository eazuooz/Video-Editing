"""Labels for 170: the numbers on the counting machine are the real sum of its lit switches."""
W = [-128, 64, 32, 16, 8, 4, 2, 1]
def num(v): return str(v)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=44: K.tag(492, 852, s, c, z)
    if shot in ('D1', 'D2', 'D3'):
        hide = v('hide') > 0.5
        for k in range(8):
            x, y = m(f'w{k}')
            if k == 0 and hide: K.text(x, y, '?', 'grey', 40)
            elif k == 0: K.text(x, y, '-128', 'red', int(20 + 14 * max(0.2, v('pop'))) if shot == 'D2' else 34)
            else: K.text(x, y, str(W[k]), 'yellow' if v(f'b{k}') > 0.5 else 'grey', 38)
        x, y = m('disp'); s = v('sum'); K.text(x, y, '목숨 ' + num(round(s)), 'red' if s < 0 else 'yellow', 66)
        lit = [W[k] for k in range(8) if v(f'b{k}') > 0.5]
        if shot == 'D1': bot('켜진 칸: ' + ' + '.join(map(str, lit)) + (f' = {sum(lit)}' if len(lit) > 1 else ''), 'mint', 46)
        if shot == 'D2':
            if v('full') < 0.5: bot('목숨이 쏟아진다!', 'mint')
            elif hide: bot('64 + 32 + 16 + 8 + 4 + 2 + 1 = 127', 'yellow', 42)
            else: bot('맨 왼쪽 칸만 마이너스', 'red', 46)
        if shot == 'D3': bot('-128' if v('done') > 0.5 else ('오른쪽부터 차례로 꺼진다' if v('ripple') > 0.5 else '127 + 1 = ?'), 'red' if v('done') > 0.5 else 'white', 54 if v('done') > 0.5 else 46)
    if shot == 'D4':
        x, y = m('pile'); K.tag(x, y, f"진짜 목숨 {v('real'):.0f}개", 'mint', 38)
        x, y = m('read'); K.text(x, y - 34, '게임이 읽은 수', 'white', 28); K.text(x, y + 28, num(round(v('sum'))), 'red', 76)
        x, y = m('ask'); K.tag(x, y, '0보다 작다!' if v('bad') > 0.5 else '0보다 작나?', 'red' if v('bad') > 0.5 else 'white', 32)
        if v('signOn') > 0.5: x, y = m('sign'); K.text(x, y, '게임 오버', 'red', 104)
        bot('-126 - 1 = -127' if v('minus') > 0.5 else '130개 = -128 + 2 = -126', 'red' if v('minus') > 0.5 else 'white', 42)
    if shot == 'D5':
        for p, c, name in (('u', 'red', '그냥 더하기'), ('l', 'mint', '꽉 찼는지 보고 더하기')):
            for k in range(8): x, y = m(f'{p}w{k}'); K.text(x, y, num(W[k]), ('red' if k == 0 else 'yellow') if v(f'{p}b{k}') > 0.5 else 'grey', 30)
            x, y = m(f'{p}disp'); s = round(v(f'{p}sum')); K.tag(x, y, f'{name}: {num(s)}', 'red' if s < 0 else ('mint' if p == 'l' else 'white'), 42)
        if v('shut') > 0.8 and v('die') < 0.5: x, y = m('gate'); K.tag(x, y, '이미 꽉 참!', 'mint', 38)
        if v('down') > 0.9: x, y = m('mu'); K.tag(x, y, '게임 오버', 'red', 46)
        if v('back') > 0.5: x, y = m('ml'); K.tag(x, y, '다시 도전!', 'mint', 46)
        if v('die') > 0.5: K.tag(492, 852, '똑같이 한 번 죽었을 때', 'white', 42)
        elif v('bad') > 0.5: K.tag(492, 852, '목숨 셋을 더 주면, 위는 마이너스!', 'red', 42)
def game(K, shot, t):
    k = 984 / 1152
    if shot == 'G1' and 1.32 <= t <= 2.1: y = 462 - 229 * (t - 1.35); K.ring(394, y, 58, 'yellow', 6); K.tag(610, y, '목숨 +1', 'yellow', 48)
    if shot == 'P1' and 0.25 <= t <= 2.2: K.box(420 * k, 470 * k, 720 * k, 570 * k, 'yellow', 6); K.tag(570 * k, 640 * k, '지금 목숨 4개', 'yellow', 44)
