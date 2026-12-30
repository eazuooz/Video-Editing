"""Labels for 10405."""
def game(K, shot, t):
    if shot == 'G2' and 1.6 < t < 3.9: K.tag(492, 846, '트래블 링 Travel Ring: 다른 세계와 연결', 'yellow', 42)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    if shot == 'D1':
        K.tag(492, 44, '점 = 중요한 곳, 선 = 길', 'cyan', 48)
        if v('flat'): K.tag(492, 864, '분자 다이어그램 Molecule diagram', 'mint', 46)
    if shot == 'D2':
        K.tag(492, 44, '가까운데 멀리 돌아가는 두 점', 'cyan', 46)
        if v('one'): K.tag(492, 864, '지름길 Shortcut: 선 1개!', 'mint', 52)
        elif v('count'): K.tag(492, 864, f"돌아가는 길: 선 {int(v('count'))}개", 'red', 50)
    if shot == 'D3':
        K.tag(492, 44, '세 카트의 속도는 모두 똑같다', 'cyan', 46)
        if v('win'): x, y = p('k0'); K.tag(max(84, x - 10), y - 52, '1등!', 'mint', 54)
        if v('splash'): x, y = p('k2'); K.tag(x - 110, y + 6, '풍덩!', 'red', 54); K.tag(492, 864, '지름길에는 어려움도 함께', 'yellow', 46)
