"""Labels for 166: how many pictures are drawn, the bones inside the doll, how small the camera picture is, and which key moved."""
BONES = [('jHip', 'jNeck'), ('jNeck', 'jHead'), ('jfS', 'jfE'), ('jfE', 'jfH'), ('jfT', 'jfK'), ('jfK', 'jfF'), ('jT', 'jK'), ('jK', 'jF'), ('jS', 'jE'), ('jE', 'jH')]
def card(K, marks, i, c, w=7, r=74): x, y = marks[f'k{i}'][:2]; K.box(x - r, y - r, x + r, y + r, c, w)
def draw(K, shot, u, t, marks, vals, cue):
    if shot == 'D1':
        n = int(vals['count'])
        if vals['redo'] < .5: K.tag(492, 44, f'그린 그림 {n}장', 'mint', 42)
        else: K.tag(492, 44, f'기사 옷으로 다시 {n} / 12', 'red', 42)
    if shot == 'D2':
        a = vals['bones']
        if a > 0:
            for p, q in BONES: K.line(marks[p][:2], marks[q][:2], '#10233f', 15)
            for p, q in BONES: K.line(marks[p][:2], marks[q][:2], 'mint', 8)
            for j in {j for b in BONES for j in b}: x, y = marks[j][:2]; K.d.ellipse((x - 11, y - 11, x + 11, y + 11), fill='#ffe36b', outline='#10233f', width=3)
        K.tag(492, 48, '노란 점 = 구부러지는 곳', 'yellow', 42)
    if shot in ('D3', 'D4', 'D5', 'D6'):
        (x0, y0), (x1, y1) = marks['v0'][:2], marks['v1'][:2]; c, s = 'yellow', 46
        for x, y, dx, dy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)): K.line((x, y), (x + dx * s, y), c, 6); K.line((x, y), (x, y + dy * s), c, 6)
    if shot == 'D3':
        n = int(vals['size']); K.tag(737, 30, f'가로 {n}칸' + (' = 도트!' if n == 48 else ''), 'mint' if n == 48 else 'white', 38); K.tag(247, 30, '카메라에 찍히는 곳', 'yellow', 34)
    if shot in ('D4', 'D5', 'D6') and vals['cur'] >= 0: card(K, marks, int(vals['cur']), 'yellow')
    if shot == 'D4': K.tag(492, 30, '한 동작 완성! 12장' if vals['fin'] > .5 else f"찰칵 {int(vals['count'])} / 12", 'mint' if vals['fin'] > .5 else 'white', 38)
    if shot == 'D5':
        k = int(vals['outfit']); K.tag(492, 30, ['모험가 12장', '기사 12장', '요리사 12장', '마법사 12장'][k] + ('' if k == 0 else '  저절로 완성'), 'white' if k == 0 else 'mint', 42)
    if shot == 'D6':
        k = vals['key']; new = vals['ver'] > .5; K.tag(492, 30, '더 오래 멈췄다가 때려요' if new else '때리는 순간을 뒤로 옮기기', 'mint' if new else 'white', 38)
        y = 876; X = lambda i: 90 + i * 804 / 11
        K.box(40, 846, 944, 904, '#10233f', 1, '#10233f'); K.line((X(0), y), (X(11), y), '#6f86ad', 6)
        for i in range(12): K.line((X(i), y - 9), (X(i), y + 9), '#6f86ad', 4)
        K.line((X(3), y), (X(k), y), 'yellow', 12); x = X(k); K.d.polygon([(x, y - 21), (x + 21, y), (x, y + 21), (x - 21, y)], fill='#ff8f78', outline='white')
        K.text(x + 62, y - 1, '때림', 'white', 32, 3); K.text((X(3) + X(k)) / 2, y - 1, '멈춤', '#10233f' if False else 'white', 30, 3)
