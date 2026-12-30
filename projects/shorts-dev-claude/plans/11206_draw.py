"""11206 (level design 12.06) labels: a room with only useful things, six things with my own face, friends with something to say, the chore board that empties the house."""
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def game(K, shot, t):
    big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1' and t < 0.84: big('인형이 몇 개야…', 0.1, 'yellow', 846, 84)
    if shot == 'G3' and t < 0.8: big('빈방', 0.22, 'white')
    if shot == 'G3' and t >= 1.02: big('짠!', 1.02, 'gold', 806, 110)
    if shot == 'G4': big('내 집 최고!', 0.12, 'yellow')
    if shot == 'G5': big('놀러 와~!', 0.15, 'yellow')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, a=56, s=76): K.text(300, 848, l, 'white', a, 5); K.text(716, 848, r, c, s, 6)
    def say(k, s, c, a, z, m=140, dy=0, lo=50): x, y = p(k); K.text(clamp(x, m), max(lo, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    if shot == 'D1':
        low('머문 시간', f"{v('stay'):.1f}초", 'red' if t >= v('gone') else 'yellow')
        if v('bite') <= t < v('bed') + 0.1: say('me', '꿀꺽', 'gold', v('bite'), 66, 110)
        if v('bed') + 0.12 <= t < v('wake'): say('me', '쿨…', 'cyan', v('bed') + 0.12, 72, 100)
        if v('run') + 0.05 <= t < v('gone'): K.text(560, 330, '볼일 끝!', 'gold', int(56 + 30 * pop(t, v('run') + 0.05)), 7)
        if t >= v('gone') + 0.14: K.text(492, 400, '휑~', 'white', int(70 + 44 * pop(t, v('gone') + 0.14)), 8)
    elif shot == 'D2':
        n = int(v('have')); low('내가 놓은 것', f'{n}개', 'green' if n else 'yellow')
        if t >= v('there'): K.text(330, 470, '짠!', 'gold', int(70 + 50 * pop(t, v('there'))), 8)
        if t >= v('there') + 0.28: K.text(600, 60, '전부 내 얼굴', 'yellow', int(50 + 30 * pop(t, v('there') + 0.28)), 7)
    elif shot == 'D3':
        s = v('stare'); n = (t >= 0.82) + (t >= 1.28) + (t >= s + 0.02); low('얘깃거리', f'{n}개', 'green' if n else 'yellow')
        if 0.82 <= t < s: K.text(p('dog')[0] - 70, p('dog')[1] - 8, '이것도 너야?', 'white', int(34 + 22 * pop(t, 0.82)), 6)
        if 1.28 <= t < s: say('pup', '저것도?', 'white', 1.28, 52, 110, -42)
        if t >= s + 0.02: say('dog', '왜 다 날 봐?!', 'yellow', s + 0.02, 72, 260, -34)
        if t >= s + 0.4: say('me', '히히', 'gold', s + 0.4, 60, 100)
    else:
        n = int(v('left')); low('집에 남은 친구', f'{n}마리', 'red' if n < 3 else 'yellow', 52, 72)
        if t >= v('drop') - 0.2:
            x, y = p('board'); K.text(x, y - 46, '오늘의 청소', 'ink', 62, 0); K.text(x, y + 46, '0 / 99', '#D83A34', 84, 0)
        if v('r0') - 0.3 <= t < v('r0') + 0.45: say('dog', '바빠서 이만!', 'white', v('r0') - 0.3, 60, 200)
        if v('r2') <= t < v('r2') + 0.6: say('me', '나, 나도!', 'gold', v('r2'), 62, 150)
        if t >= v('last') - 0.1: K.text(492, 560, '휑~', 'white', int(70 + 44 * pop(t, v('last') - 0.1)), 8)
