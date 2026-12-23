"""Labels for 174: what the pit allows, what the wall hints at, and the wall climbed in the real game."""
def card(K, x, y, lines):
    K.d.rounded_rectangle((x - 330, y - 92, x + 330, y + 92), 22, fill='#0b2033', outline='#e8edf5', width=4)
    for i, s in enumerate(lines): K.text(x, y - 32 + i * 64, s, 'white', 42, 0)
def button(K, x, y, down):
    r = 58 if down else 66; K.d.ellipse((x - 72, y - 62, x + 72, y + 82), fill='#0b2033'); o = 10 if down else 0
    K.d.ellipse((x - r, y - r + o, x + r, y + r + o), fill='#f2cf63' if down else '#8fa1bd', outline='#ffffff', width=5); K.text(x, y + o, '점프', 'white', 38, 0)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0
    if shot in ('D3', 'D6') or (shot == 'D1' and vals['wide'] > .98) or (shot == 'D5' and vals['slow'] < .5) or (shot == 'D2' and say == 8): p = marks['sign']; K.text(p[0], p[1], '출구', 'white', 38, 0)
    if shot == 'D1':
        if vals['card'] > .5: card(K, 492, 150, ('벽에 붙어 미끄러질 때', '점프 버튼을 누르면 벽을 찹니다'))
        elif vals['wide'] > .98:
            p, h = marks['pitMid'], marks['hero']; K.arrow((h[0], h[1] - 110), (h[0], marks['exit'][1] + 10), 'mint', 9, 28); K.tag(492, 90, '써 봐야 나갈 수 있는 방', 'mint', 42)
    if shot == 'D2':
        if vals['low'] > .5 and say == 7: p = marks['step']; K.tag(p[0], p[1] + 235, '낮은 턱', 'cyan', 42)
        if say == 8: K.tag(492, 850, '깊은 구덩이', 'red', 42)
    if shot == 'D3':
        a, b = marks['exitL'], marks['exit']; K.line((a[0], a[1]), (b[0], b[1]), 'mint', 7); K.tag((a[0] + b[0]) / 2, a[1] - 48, f"나가는 길 {vals['deepM']:.1f} m", 'mint', 40)
        if vals['peak'] > .5: a, b = marks['peakL'], marks['peakR']; K.line((a[0], a[1]), (b[0], b[1]), 'red', 7); K.tag(b[0] + 175, b[1], f"점프 {vals['peakM']:.1f} m", 'red', 40)
    if shot == 'D4':
        f = vals['first'] > .5; K.tag(330, 80, '그냥 떨어지는 벽' if f else '미끄러지는 벽', 'red' if f else 'mint', 44); K.tag(330, 158, f"바닥까지 {vals['tFree'] if f else vals['tSlide']:.1f}초", 'white', 40)
        if vals['slid'] > .5: p = marks['hero']; K.arrow((p[0] - 120, p[1] - 40), (p[0] - 120, p[1] + 70), 'mint', 9, 28)
    if shot == 'D5':
        if vals['slow'] > .5: K.tag(190, 70, '천천히 보기', 'white', 36); button(K, 850, 130, vals['press'] > .5)
        if vals['out'] > .5: p = marks['head']; K.tag(p[0], p[1] - 40, '나왔다!', 'mint', 44)
    if shot == 'D6':
        p, q = marks['floorL'], marks['floorR']; x = (p[0] + q[0]) / 2; bad = vals['spikes'] > .5
        K.line((p[0], p[1] + 8), (q[0], q[1] + 8), 'red' if bad else 'mint', 8); K.tag(x, min(860, p[1] + 58), '가시 바닥' if bad else '안전한 바닥', 'red' if bad else 'mint', 42)
def game(K, shot, t):
    if shot == 'G1' and t > 2.4: K.arrow((492, 480), (492, 60), 'cyan', 10, 30)
