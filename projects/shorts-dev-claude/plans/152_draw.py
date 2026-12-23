"""Labels for 152: the words on the blocks, the rule board, and the sentences lit up in the real game."""
def words(K, marks, vals):
    size = int(vals['cell'] * .42)
    for i in range(int(vals['n'])):
        x, y = marks[f'w{i}'][:2]; on = vals[f'lit{i}'] > .5; K.text(x, y, vals[f's{i}'], '#0b2033' if on else '#e9edf4', size if len(vals[f's{i}']) > 1 else int(size * 1.15), 0)
def board(K, marks, vals):
    x, y = marks['bt'][:2]; K.text(x, y, '규칙판', 'gold', 40, 0); wx = marks['eraser'][0] if 0 <= vals['wipe'] <= 1 else None; stale = vals['stale'] > .5
    rows = [vals['r0'], vals['r1']]; mid = (marks['b0'][1] + marks['b1'][1]) / 2; n = sum(bool(r) for r in rows)
    for i, s in enumerate(rows):
        if not s: continue
        cx, cy = marks[f'b{i}'][:2]; cy = mid if n == 1 else cy; size = 66 if n == 1 else 52; ws = [size * (.38 if ch == ' ' else .92) for ch in s]; px = cx - sum(ws) / 2
        for ch, w in zip(s, ws):                         # letters the eraser has passed are gone
            px += w / 2
            if ch != ' ' and (wx is None or px > wx + 20): K.text(px, cy, ch, 'red' if stale and wx is None else 'white', size, 0)
            px += w / 2
    if not n and vals['wipe'] > 1: K.text(marks['b0'][0], mid, '적힌 규칙 없음', '#8fb0a4', 46, 0)
def draw(K, shot, u, t, marks, vals, cue):
    say = cue['id'] if cue else 0
    if shot not in ('D1', 'D2') or marks['bt'][1] > 40: board(K, marks, vals)
    words(K, marks, vals); c = vals['cell']; cat = marks['cat'][:2]
    if vals['walk'] < .5 and shot in ('D1', 'D2') and cat[1] < 860: K.text(cat[0] + 34, cat[1] - 6 + 8 * __import__('math').sin(t * 3), 'z', 'white', 40, 3); K.text(cat[0] + 62, cat[1] - 38 + 8 * __import__('math').sin(t * 3 + 1), 'Z', 'white', 48, 3)
    if shot == 'D5' and vals['phase'] > 0: K.tag(marks['w1'][0] - 10, marks['w0'][1] - c * 1.05, '처음부터 다시 읽기', 'yellow', 40)
    if vals['phase'] > 0 and shot == 'D1' and 'scan' in marks:
        x, y = marks['scan'][:2]; p = int(vals['phase']); bad = vals['empty'] > .5; s = '이름 찾기' if p == 1 else ('오른쪽' if p == 2 else '아래쪽') + (' · 빈칸' if bad else ''); K.tag(x + (0 if p < 3 else 10), y + (-c * .86 if p < 3 else c * .80), s, 'yellow' if p == 1 else 'red' if bad else 'mint', 40)
    if shot == 'D1' and vals['scanned'] > .5: K.tag(492, 850, '아직 규칙이 아니에요', 'red', 44)
    if shot == 'D2' and vals['born'] > .35 and vals['cell'] > 125: K.tag(marks['w1'][0], marks['w1'][1] - c * .95, '규칙 완성!', 'mint', 46)
    if shot == 'D3':
        a, b = marks['w1'][:2], marks['b0'][:2]
        if u < .45: K.arrow((a[0] - 150, a[1] - 60), (b[0] - 150, b[1] + 92), 'mint', 9, 26); K.tag(a[0] - 40, a[1] - 118, '적기', 'mint', 40)
        else: K.line((cat[0], cat[1] - 30), (b[0], b[1] + 60), 'yellow', 6, (16, 12)); K.tag(cat[0], cat[1] + 118, '규칙판만 봐요', 'yellow', 40)
    if shot == 'D4' and vals['stale'] > .5:
        if say == 7: a, b = marks['bl'], marks['br']; K.box(a[0], a[1], b[0], b[1], 'red', 8); K.tag(492, 850, '지워지지 않은 규칙', 'red', 44)
        else: K.tag(cat[0], min(862, cat[1] + 118), '계속 걸어요?', 'red', 42)
    if shot == 'D5' and vals['scanned'] > .5: K.tag(cat[0], min(862, cat[1] + 118), '멈춤', 'mint', 44)
    if shot == 'D6' and vals['rules'] > 1.5:
        k = c * .52; p = [marks[f'w{i}'][:2] for i in range(5)]; K.box(p[0][0] - k, p[0][1] - k * .9, p[2][0] + k, p[2][1] + k * .9, 'mint', 7); K.box(p[3][0] - k, p[3][1] - k * .9, p[4][0] + k, p[4][1] + k * .9, 'yellow', 7); d = marks['duck'][:2]; K.tag(d[0] - 10, d[1] + 128, '수영!', 'yellow', 42); K.tag(cat[0], cat[1] + 118, '걷기!', 'mint', 42)
def game(K, shot, t):
    if shot == 'G1' and t < 1.35: K.ring(854, 607, 62, 'yellow', 7); K.tag(854, 700, '가만히', 'yellow', 38)
    if shot == 'G1' and t >= 1.5: K.box(82, 572, 262, 640, 'mint', 6); K.tag(240, 520, '케케는 움직인다', 'mint', 38)
    if shot == 'G1' and t >= 2.1: K.tag(690, 540, '혼자 걸어요', 'yellow', 38)
    if shot == 'G2':
        if t < 1.6: K.box(530, 625, 600, 875, 'yellow', 6); K.tag(690, 750, '해골', 'yellow', 40)
        else:
            if t < 3.65: K.box(284, 58, 356, 222, 'mint', 6); K.tag(500, 78, '해골은 상자', 'mint', 40)
            K.box(530, 625, 600, 875, 'mint', 6); K.tag(690, 750, '상자!', 'mint', 40)
    if shot == 'G3' and .9 < t < 4.0: K.box(636, 570, 708, 702, 'mint', 6); K.tag(800, 540, '깃발은 승리', 'mint', 38)
