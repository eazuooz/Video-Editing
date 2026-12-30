"""Labels for 10404: the tile counts and the number of birds come from the Unity layout."""
def game(K, shot, t):
    if shot == 'G2': K.tag(492, 846, '넓은 운동장: 숨을 데가 없다' if t < 2.1 else '좁은 복도: 피할 데가 없다', 'yellow', 44)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    gap, room, see = int(round(v('gap'))), int(round(v('room'))), int(v('see'))
    if shot == 'D1':
        K.tag(492, 44, '좁은 복도 Narrow space', 'cyan', 46)
        if v('wayW') and not v('bump'):
            a, b = p('wl'), p('wr'); K.line(a, b, 'gold', 9); K.line((a[0], a[1] - 18), (a[0], a[1] + 18), 'gold', 9); K.line((b[0], b[1] - 18), (b[0], b[1] + 18), 'gold', 9); K.tag(b[0] + 142, b[1], '복도 2칸', 'gold', 42)
        if v('monW') and not v('bump'): x, y = p('side'); K.tag(x + 150, y, '괴물 2칸', 'red', 42)
        if v('bump'): x, y = p('head'); K.tag(x + 170, y + 40, '쿵!', 'red', 60); K.tag(492, 864, '피할 틈 0칸', 'red', 56)
    if shot == 'D2':
        K.tag(492, 44, '괴물은 그대로, 벽만 이동', 'cyan', 46); K.tag(492, 864, f'복도 {gap}칸 - 괴물 2칸 = 피할 틈 {room}칸', 'mint', 44)
        if v('pass') and t < 99: x, y = p('mon'); K.tag(x - 108, y + 6, '?', 'yellow', 60)
    if shot == 'D3':
        K.tag(492, 44, '아주 넓은 곳 Open space', 'cyan', 46)
        for i in range(4):
            if v(f's{i}'): a, b = p(f'b{i}'), p('cat'); n = max(1, ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5); K.line((a[0] - (a[0] - b[0]) * 44 / n, a[1] - (a[1] - b[1]) * 44 / n), (b[0] + (a[0] - b[0]) * 62 / n, b[1] + (a[1] - b[1]) * 62 / n), 'red', 6, (18, 12)); x, y = p(f'b{i}'); K.tag(x, y - 74, '!', 'red', 44)
        if v('bonk'): x, y = p('head'); K.tag(x + 96, y, '콩!', 'yellow', 56)
        K.tag(250, 864, f'피할 틈 {room}칸', 'mint', 46); K.tag(716, 864, f'나를 보는 새 {see}마리', 'red' if see else 'white', 46)
