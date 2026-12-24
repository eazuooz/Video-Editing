"""Labels for 122: the two memory slots and their fill come from the scene's own load clock; zones are named in the order they stand on the road."""
Z = ['마을', '숲', '눈밭', '사막']; C = ['gold', 'mint', 'white', 'yellow']
def slots(K, v):
    for i, (a, p) in enumerate(((int(v('b')), v('pb')), (int(v('a')), v('pa')))):
        x0 = 66 + i * 436; K.box(x0, 92, x0 + 416, 196, 'grey', 4, 'ink'); K.text(x0 + 208, 124, f'메모리 {i + 1}: ' + (Z[a] if a >= 0 and p > .01 else '비었음'), C[a] if a >= 0 and p > .01 else 'grey', 36, 0)
        K.bar(x0 + 24, 156, 368, 24, p, 'mint' if p >= 1 else 'red')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    if shot == 'D1':
        top('메모리에 다 넣을 수 있을까?')
        for k in range(4):
            if k > 1 or (k == 0 and u < .10) or (k == 1 and u < .30):
                if not (k == 2 and .56 < u < .9): x, y = m(f'z{k}'); K.tag(x, y + 14, Z[k], C[k], 32)
        for i in range(2):
            x, y = m(f's{i}'); K.tag(x, y + 30, f'메모리 {i + 1}칸', 'white', 32)
        if v('no') and u < .9: x, y = m('m2'); K.tag(x, y - 30, '자리 없음!', 'red', 44)
        K.tag(492, 852, '두 칸이 꽉 찼다' if v('full') else '한 구역씩 넣어 보기', 'red' if v('full') else 'white', 42)
        return
    slots(K, v); p = v('p')
    if shot == 'D2':
        top('가운데 선을 넘으면'); x, y = m('mMid')
        if not v('cross'): K.tag(x, y + 20, '이 선을 넘으면…', 'gold', 36)
        K.tag(492, 852, '숲은 아직 없다' if not v('cross') else f'달리는 사이 숲 불러오는 중 {int(p * 100)}%' if p < 1 else '도착하기 전에 준비 끝!', 'white' if not v('cross') else 'red' if p < 1 else 'mint', 42)
    if shot == 'D3':
        top('지나온 곳은 지운다'); x, y = m('mOld')
        if v('cross') and p < .5 and 90 < x < 900: K.tag(x, y, '마을 지우기', 'red', 36)
        K.tag(492, 852, '메모리에는 마을과 숲' if not v('cross') else f'마을 자리에 눈밭 불러오는 중 {int(p * 100)}%' if p < 1 else '메모리에는 이제 숲과 눈밭', 'white' if not v('cross') else 'red' if p < 1 else 'mint', 42)
    if shot == 'D4':
        top('너무 빨리 달리면'); K.tag(492, 852, f'경계 앞인데 사막은 {int(p * 100)}%뿐!' if v('st') > 1.86 else '불러오는 시간은 그대로 1.5초', 'red' if v('st') > 1.86 else 'white', 42)
    if shot == 'D5':
        top('넘어뜨려서 시간 벌기')
        if v('down') and p < 1: x, y = m('mHero'); K.tag(x + 40, y - 8, '꽈당!', 'red', 44)
        K.tag(492, 852, f'넘어진 사이 {int(p * 100)}%' if p < 1 and v('down') else f'사막은 아직 {int(p * 100)}%' if p < 1 else '다 됐으니 다시 출발!', 'red' if p < 1 else 'mint', 42)
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 852, '화면이 한 번도 끊기지 않는다', 'gold', 40)
