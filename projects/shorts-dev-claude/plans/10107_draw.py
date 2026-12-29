"""Labels for 10107. Tiles and seconds are measured in the model of Ep10107.cs."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 846, '왼쪽 화면 끝으로…' if t < 1.2 else '화면이 통째로 바뀌었다!', 'white' if t < 1.2 else 'red', 46)
    if shot == 'G2': K.box(812, 150, 976, 830, 'cyan', 6); K.tag(620, 200, '새로 보이는 곳', 'cyan', 34); K.arrow((742, 200), (804, 200), 'cyan', 7, 20); K.tag(492, 868, '보인다 → 미리 뛴다', 'gold', 46)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; bot = lambda s, c='white': K.tag(492, 864, s, c, 44)
    if shot in ('D1', 'D3'):
        K.box(-12, 250, 996, 266, 'navy', 0, 'navy'); (x0, y0), (x1, y1) = at('f0'), at('f1'); K.box(x0 + 3, y0 + 3, x1 - 3, y1 - 3, 'yellow', 7); K.tag(78, 26, '맵 전체', 'white', 30); K.tag(98, 300, '게임 화면', 'yellow', 32)
        if say == 'one': bot('화면 한 장 = 방 하나', 'gold')
        if say == 'flip': bot('휙! 다음 장으로', 'gold')
        if say == 'hide':
            x, y = at('gd'); K.ring(x, y, 40, 'red', 6); x, y = at('exit'); K.tag(x - 40, y - 150, '저 너머는?', 'red', 40); bot('화면 밖은 안 보인다', 'red')
        if say in ('there', 'bump'): bot('헉, 바로 코앞!', 'red')
        if say == 'follow': bot('화면이 고양이를 따라간다', 'gold')
        if say == 'road': bot('벽이 없으니 길이 쭉!', 'mint')
    if shot == 'D2':
        P = [at(f'w{i}') for i in range(11)]; L = [((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in zip(P, P[1:])]; left = sum(L) * vals['q']
        for a, b, l in zip(P, P[1:], L):
            if left <= 0: break
            k = min(1, left / max(l, 1e-6)); K.line(a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), 'yellow', 7, (16, 12)); left -= l
        K.tag(492, 46, '방 전체가 한눈에!', 'gold', 46); x, y = at('door'); K.tag(x - 6, y - 62, '문', 'white', 36); x, y = at('spk'); K.tag(x, y + 62, '가시', 'red', 32)
        if not vals['got']: x, y = at('key'); K.tag(x, y - 58, '열쇠', 'yellow', 36)
    if shot == 'D4':
        K.box(-12, 442, 996, 466, 'navy', 0, 'navy'); K.tag(150, 36, '앞이 좁은 화면', 'red', 34); K.tag(150, 502, '앞이 넓은 화면', 'mint', 34)
        for a, b, n, c in (('a0', 'a1', '2칸', 'red'), ('b0', 'b1', '8칸', 'mint')):
            if c == 'red' and say != 'ask' or c == 'mint' and (say == 'jump' or say == 'bonk' and vals.get('seen')): continue
            (x0, y0), (x1, y1) = at(a), at(b); K.arrow(((x0 + x1) / 2, y0), (x1 - 4, y1), c, 6, 18); K.arrow(((x0 + x1) / 2, y0), (x0, y0), c, 6, 18); K.tag((x0 + x1) / 2, y0 - 40, '앞 ' + n, c, 36)
        if say in ('bonk', 'jump'): K.tag(492, 404, f"보이고 {vals['ra']:.1f}초 만에 쿵!", 'red', 40)
        if vals.get('seen') and say == 'bonk': x, y = at('bb'); K.ring(x, y, 62, 'yellow', 6); K.tag(min(x, 900), y - 96, '보인다!', 'yellow', 34)
        if say == 'jump': K.tag(492, 872, f"{vals['rb']:.1f}초 먼저 보고 폴짝!", 'mint', 40)
