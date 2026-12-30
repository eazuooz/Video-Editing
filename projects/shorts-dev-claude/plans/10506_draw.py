"""Labels for 10506. The word on the board exists only in the first town; later the roof alone carries the meaning, until the factory borrows it."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '뒤에 나온 작품에선 글자가 사라졌다', 'yellow', 46) if t > 2.65 else K.tag(492, 60, '첫 작품엔 문 옆에 POKé 글자', 'white', 48)
    if shot == 'G2': K.tag(492, 52, '들어가면 언제나 회복', 'green', 48)
def hearts(K, x, y, q):
    if 0 < q < 1:
        for i in range(3): K.text(x - 90 + 90 * i, y + 70 - 90 * ((q * 1.6 + i / 3) % 1), '♥', '#ff9db0', 64, 8)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        x, y = p('sign'); K.text(x, y, '병원', '#0f7f7a', 70, 0); healed = t > v('tout')
        K.tag(492, 50, '빨간 둥근 지붕 = 나았던 곳', 'yellow', 50) if healed else K.tag(492, 50, '첫 마을, 간판이 있다', 'white', 50)
        hearts(K, *p('top'), (t - v('tin')) / max(0.1, v('tout') - v('tin')))
        if t < v('tin'): x, y = p('cat'); K.text(max(110, x), y, '아야…', 'red', 66, 9)
        elif healed: x, y = p('cat'); K.text(min(820, max(170, x)), y - 14, '다 나았다!', 'green', 84, 11)
    if shot == 'D2':
        sure = t > v('tsee'); last = t > v('tlast'); K.tag(492, 50, '빨간 둥근 지붕 = 병원' if last else '옆 마을, 간판이 없다', 'yellow' if last else 'white', 50)
        x, y = p('cat')
        if 0.6 < t < v('tsee'): K.text(x, y, '?', 'yellow', 120, 12)
        elif sure and t < v('tsee') + 0.85: K.text(min(x, 760), y - 6, '저기다!', 'green', 92, 11)
        elif t > v('tback'): K.text(min(820, max(170, x)), y - 14, '♥', 'red', 96, 10)
        hearts(K, *p('top'), (t - v('tthere')) / max(0.1, v('tback') - v('tthere')))
        if last:
            import math
            (cx, cy), (ex, _), (_, ty) = p('roof'), p('edge'), p('top'); rx, ry = ex - cx + 18, cy - ty + 22; q = min(1, (t - v('tlast')) / 0.7); n = max(1, int(30 * q))
            pts = [(cx - rx * math.cos(math.pi * i / 30), cy - ry * math.sin(math.pi * i / 30)) for i in range(n + 1)]
            for a, b in zip(pts, pts[1:]): K.line(a, b, 'yellow', 17)
            K.tag(492, 862, '건축 유형 (Building Type)', 'cyan', 52)
    if shot == 'D3':
        K.tag(492, 50, '지붕은 병원, 속은 공장' if t > v('tboom') else '공장에 같은 지붕을 씌웠다', 'red' if t > v('tboom') else 'white', 50)
        if v('tboom') < t < v('tboom') + 0.9: x, y = p('soot'); K.text(min(800, max(180, x + 40)), max(150, y - 20), '으악!', 'red', 110, 12)
