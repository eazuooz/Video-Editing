"""Timing strip for 171: eighteen guard cells from the press, the first ones gold, and the moment the arm touched the ring."""
GOLD, BLUE, DIM_G, DIM_B = '#ffc93d', '#4fa8ff', '#6d5a22', '#27456e'
def strip(K, x, y, cell, h, age, gold, halo, name=None):
    r = lambda a, b, fill, out='#0b2033', w=2: K.d.rectangle((x + a * cell, y, x + b * cell - 3, y + h), fill=fill, outline=out, width=w)
    for i in range(18):
        on = age >= i; g = i < gold; r(i, i + 1, (GOLD if g else BLUE) if on else (DIM_G if g else DIM_B))
    K.line((x - 4, y - 14), (x - 4, y + h + 10), 'white', 5)
    if name: K.text(x - 96, y + h / 2, name, 'white', 30)
    if halo >= 0:
        c = x + (halo + 0.5) * cell; good = halo < gold; K.d.rectangle((x + halo * cell - 3, y - 6, x + (halo + 1) * cell, y + h + 6), outline='#ffffff', width=6)
        K.arrow((c, y - 46), (c, y - 9), 'mint' if good else 'red', 8, 20); return c, good
    return None, None
def draw(K, shot, u, t, marks, vals, cue):
    if shot == 'D8':
        x, y, cell, h = 78, 782, 46, 54; strip(K, x, y, cell, h, 99, vals.get('goldN', 2), -1)
        if vals.get('pins'):
            for i in range(8): a = vals[f'p{i}']; c = x + (a + 0.5) * cell; ok = a < vals['goldN']; K.d.ellipse((c - 15, y - 40, c + 15, y - 10), fill=GOLD if ok else '#8b98ad', outline='#0b2033', width=3)
            K.tag(492, 690, f"반격한 사람 {vals['won']:.0f}명", 'yellow' if vals['won'] else 'white', 42)
        K.text(x + 9 * cell, y + h + 32, '피하기를 누른 뒤 지난 시간', 'white', 28); return
    h = marks.get('headA')
    if vals.get('win') and h: K.tag(h[0], h[1] - 46, '반격 가능!', 'yellow', 40)
    if shot == 'D5' and vals.get('strike') and marks.get('touchA'): p = marks['touchA']; K.tag(p[0] - 90, max(70, p[1] - 190), '반격!', 'yellow', 52)
    if vals.get('back'): K.tag(160, 46, '되감기', 'yellow', 32)
    elif shot == 'D6': K.tag(160, 46, '느린 화면', 'white', 32)
    if not vals.get('s0'): return
    if vals.get('s1'):
        for i, (name, y) in enumerate((('조금 일찍', 700), ('맞기 직전', 808))): strip(K, 226, y, 40, 48, vals[f'age{i}'], vals[f'gold{i}'], vals[f'halo{i}'], name)
        return
    x, y, cell, h = 78, 768, 46, 58; c, good = strip(K, x, y, cell, h, vals['age0'], vals['gold0'], vals['halo0'])
    K.text(x + 84, y + h + 30, '피하기를 누름', 'white', 28); K.text(x + 18 * cell - 60, y + h + 30, '무적 끝', 'white', 28)
    if c is not None: K.tag(c + (110 if c < 300 else 0), y - 74, '팔이 원에 닿음', 'mint' if good else 'red', 32)
