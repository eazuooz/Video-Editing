"""Labels for 10403."""
def game(K, shot, t):
    if shot == 'G1' and t > 2.6: K.tag(492, 846, '길 연구자들은 미궁과 미로를 나눠 부른다', 'white', 40)
    if shot == 'G3': K.tag(492, 846, '갈림길투성이 지도', 'yellow', 48)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0))
    if shot == 'D1':
        K.tag(492, 44, '미궁 Labyrinth: 가운데까지 길이 하나', 'cyan', 44)
        if v('arrive'): K.tag(492, 864, '갈림길 0곳, 눈 감아도 도착!', 'mint', 52)
        elif v('one'): K.tag(492, 864, '크레타 동전의 일곱 겹 미궁 (직접 만든 예시)', 'white', 38)
    if shot == 'D2':
        K.tag(492, 44, f"미로 Maze: 갈림길 {int(v('nfork'))}곳", 'cyan', 46)
        if v('forks') > 0:
            for i in range(6): x, y, ok = marks[f'f{i}']; K.tag(x, y, '?', 'yellow', 34)
        for k, m in (('bumpA', 'cat'), ('bumpB', 'dog')):
            if v(k): x, y, ok = marks[m]; K.tag(x, y - 48, '쿵!', 'red', 46)
        if v('bumpB'): K.tag(492, 864, '막다른 길 Dead end', 'red', 48)
    if shot == 'D3':
        if v('door'): K.tag(492, 44, f"문 하나 열면 {int(v('near'))}칸!", 'mint', 56)
        else: K.tag(492, 44, f"왔던 길로 돌아가면 {int(v('count'))}칸", 'red', 50)
        if v('home'): K.tag(492, 864, '문 하나로 생긴 지름길', 'mint', 50)
        else: x, y, ok = marks['hut']; K.tag(x + 118, y + 14, '집', 'white', 42)
