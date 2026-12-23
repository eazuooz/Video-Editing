"""Labels for 172: which reaction is on, how long the pause lasts, where the target is pushed, and the two health bars."""
def health(K, p, hp, late, w=270):
    x, y = p[0] - w / 2, p[1]; d = K.d; d.rounded_rectangle((x - 5, y - 5, x + w + 5, y + 33), 10, fill='#0b1a2b', outline='#ffffff', width=3)
    if late > hp + .003: d.rectangle((x + (w * hp), y, x + w * late, y + 28), fill='#ffd84a')
    d.rectangle((x, y, x + w * hp, y + 28), fill='#e2504a')
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0
    if shot == 'D1':
        K.tag(492, 70, '효과 없음', 'red', 44)
        if say == 4: p = marks['slime']; K.tag(p[0] + 60, p[1] - 220, '맞은 거야?', 'white', 42)
    if shot == 'D2': K.tag(492, 70, '불꽃 + 하얗게 번쩍', 'yellow', 44)
    if shot in ('D3', 'D3b'):
        K.tag(492, 70, '히트스톱 0.1초' if shot == 'D3' else '불꽃까지 멈춤', 'mint' if shot == 'D3' else 'red', 44)
        if vals['slow'] > .5:
            K.tag(150, 855, '5배 느리게', 'white', 36)
            if vals['held'] > 0:
                n = int(vals['held']); K.text(492, 780, f'멈춘 장면 {n} / 6', 'white', 42)
                for i in range(6): K.d.rounded_rectangle((342 + i * 52, 815, 384 + i * 52, 845), 6, fill='#79e3ce' if i < n else '#26384d', outline='#ffffff', width=2)
    if shot == 'D4':
        K.tag(492, 70, '때린 방향으로 밀기', 'cyan', 44)
        if vals['push'] > .12: a, b = marks['start'], marks['slime']; K.arrow((a[0] - 60, a[1] + 45), (b[0] + 40, a[1] + 45), 'yellow', 12, 34)
    if shot == 'D5':
        K.tag(492, 70, '화면 흔들기' if say == 10 else '늦게 줄어드는 막대', 'cyan' if say == 10 else 'yellow', 44)
        if vals['bars'] > .5: health(K, marks['bar'], vals['hp'], vals['late'])
    if shot == 'D6':
        a = vals['age']; health(K, marks['bar'], vals['hp'], vals['late'])
        if -.17 < a < .02: p = marks['ham']; K.text(max(150, p[0] - 90), p[1] - 60, '휙', 'cyan', 90, 8)
        if 0 <= a < .45: p = marks['hit']; K.text(p[0] - 130, p[1] - 250, '퍽!', 'yellow', 120, 10)
    if shot == 'D7':
        K.d.rectangle((0, 448, 984, 460), fill='#0b2033'); K.tag(170, 52, '효과 없음', 'red', 42); K.tag(200, 512, '효과 모두 켬', 'mint', 42); health(K, marks['bbar'], vals['bhp'], vals['blate'], 220)
        if 0 <= vals['bage'] < .4: p = marks['bhit']; K.text(p[0] - 40, p[1] - 150, '퍽!', 'yellow', 84, 8)
IN = 81.8   # source second at the start of G2
def game(K, shot, t):
    if shot == 'G1b': K.tag(140, 855, '7배 느리게', 'white', 36)
    if shot == 'G2' and 82.35 <= IN + t <= 84.05: K.d.rounded_rectangle((352, 28, 508, 74), 12, outline='#ffd84a', width=6); K.tag(430, 118, '방금 줄어든 체력', 'yellow', 38)
