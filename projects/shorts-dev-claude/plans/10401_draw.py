"""Labels for 10401."""
def game(K, shot, t):
    if shot == 'G1' and t > 0.5: K.tag(492, 846, '어디가 길이고 어디가 막힌 걸까?', 'white', 46)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0))
    if shot == 'D1':
        if v('plan'): K.tag(492, 44, '피겨–그라운드 Figure–Ground: 건물은 검게, 길은 하얗게', 'cyan', 36)
        else: K.tag(492, 44, '색깔 가득한 도시', 'white', 48)
        if v('route'): K.tag(492, 864, '길과 광장만 남는다', 'mint', 52)
    if shot == 'D2':
        K.tag(492, 44, '놀리의 1748년 로마 지도 방식 (직접 그린 예시)', 'cyan', 40)
        if v('inn') and not v('years'):
            x, y, ok = marks['inside']; K.ring(x, y, 92, 'red', 8); K.tag(492, 864, '들어갈 수 있는 곳은 안쪽까지 밝게', 'yellow', 46)
        if v('years'):
            q = v('years'); x0, x1, y = 200, 784, 800; K.box(60, 742, 924, 900, 'ink', 0, 'ink'); K.line((x0, y), (x1, y), 'grey', 10, None); K.line((x0, y), (x0 + (x1 - x0) * q, y), 'gold', 14, None); K.ring(x0 + (x1 - x0) * q, y, 16, 'gold', 9)
            K.text(x0, y + 58, '1748년', 'white', 44, 0); K.text(x1, y + 58, '1970년대', 'gold' if q >= 1 else 'grey', 44, 0)
            if q >= 1: K.text(492, y + 58, '220년 넘게!', 'mint', 44, 0)
    if shot == 'D3':
        if v('flood'): K.tag(492, 44, f"갈 수 있는 칸 {int(v('nok'))} · 끊긴 칸 {int(v('nno'))}", 'red', 50)
        else: K.tag(492, 44, '이 건물 하나만 두 칸 아래로', 'yellow', 48)
        if v('bump'): K.tag(492, 864, '길이 막혔다!', 'red', 54)
    if shot == 'D4':
        K.tag(492, 44, '실제로는 높이가 다르다' if v('real') else '지도에선 똑같이 하얀 길', 'red' if v('real') else 'yellow', 50)
        if v('real'):
            a, b = marks['foot'], marks['edge']; K.line((a[0], a[1]), (b[0], b[1]), 'red', 8, None); K.line((a[0] - 14, a[1]), (a[0] + 14, a[1]), 'red', 8, None); K.line((b[0] - 14, b[1]), (b[0] + 14, b[1]), 'red', 8, None)
        if v('bump'): K.tag(492, 864, '콩! 하얘도 못 가는 곳', 'red', 50)
