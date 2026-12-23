"""One time line for 151: where the light comes on, where the knocks are heard, and where the stick really lands."""
X0, X1, Y = 90, 894, 822
def draw(K, shot, u, t, marks, vals, cue):
    R = vals['round']; px = lambda s: X0 + (X1 - X0) * s / R; tau, lit, hit = vals['tau'], vals['lit'], vals['hit']
    K.d.rounded_rectangle((40, 742, 944, 890), 18, fill='#0b1a2b'); K.d.line((X0, Y, X1, Y), fill='#5a6b86', width=6)
    head = px(min(tau, R)); K.d.line((X0, Y, head, Y), fill='#c8d4e6', width=6)
    for k in ('k1', 'k2'):
        if vals[k] >= 0 and tau >= vals[k]:
            x = px(vals[k]); K.d.ellipse((x - 15, Y - 15, x + 15, Y + 15), fill='#58d8f0'); K.text(x, Y - 46, '똑', 'cyan', 40)
    if shot != 'D1' or tau >= lit:
        x = px(lit); K.d.line((x, Y - 34, x, Y + 34), fill='#ffd84a', width=8); K.text(x - (34 if shot in ('D1', 'D4') else 0), Y + 48, '불', 'yellow', 36)
    if tau >= hit:
        x = px(hit); ok = abs(hit - lit) < .02; c = '#79e3ce' if ok else '#ff6b6b'; K.d.ellipse((x - 17, Y - 17, x + 17, Y + 17), fill=c, outline='#ffffff', width=3)
        if not ok: K.d.line((px(lit), Y, x, Y), fill='#ff6b6b', width=12)
        K.text(x + (150 if not ok else 130), Y - 46, '딱 맞음!' if ok else f'{hit - lit:.1f}초 늦음', 'mint' if ok else 'red', 44)
    K.d.ellipse((head - 7, Y - 7, head + 7, Y + 7), fill='#ffffff')
    if tau >= hit and tau < hit + .4: p = marks['drum']; K.text(p[0] + 10, p[1] - 130, '쿵!', 'mint' if abs(hit - lit) < .02 else 'red', 84, 8)
    title = {'D1': ('보고 나서 움직이기', 'red'), 'D2': ('똑, 똑, 쿵!', 'cyan'), 'D3': ('귀로만 세기', 'mint'), 'D4': ('소리가 0.1초 늦음', 'red')}[shot]; K.tag(492, 66, title[0], title[1], 44)
PATH = [(4.40, .65, .25), (4.53, .614, .28), (4.70, .517, .34), (4.80, .41, .46)]   # the red block, read off the source frames
def game(K, shot, t):
    if shot != 'G1b': return
    K.tag(150, 855, '6배 느리게', 'white', 36); s = 4.4 + .16 * t
    if 4.47 <= s < 4.66: K.tag(250, 560, '칼은 벌써 위로', 'yellow', 44)
    for a, b in zip(PATH, PATH[1:]):
        if a[0] <= s < b[0]:
            k = (s - a[0]) / (b[0] - a[0]); x, y = [984 * (a[1] + (b[1] - a[1]) * k), 908 * (a[2] + (b[2] - a[2]) * k)]; r = 46 + 60 * max(0, (s - 4.6) / .2)
            K.d.ellipse((x - r, y - r, x + r, y + r), outline='#79e3ce', width=6)
            if s < 4.76: K.tag(x + 190, y + r + 44, '상자는 아직 멀어요', 'mint', 42)
