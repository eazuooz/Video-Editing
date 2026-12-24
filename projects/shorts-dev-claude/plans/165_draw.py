"""Labels for 165: the gap, the weights and the thickness are read from the arm the scene really blends; nothing here is a measured game value."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=50: K.tag(492, 48, s, c, z)
    if shot == 'D1':
        top('점을 이어 만든 껍데기'); K.tag(492, 840, f'점 {int(v("pts")):,}개', 'white', 44)
    if shot == 'D2':
        top('뼈만 움직이면… 살은 그대로' if v('boneBend') > 30 else '안에 뼈를 넣는다')
        if v('bones') > 0.9:
            (ax, ay), (bx, by) = m('mA'), m('mB'); K.tag(ax, ay + 120, '위팔 뼈', 'cyan', 38); K.tag(bx + 40, by - 100 if v('boneBend') < 30 else by - 40, '아래팔 뼈', 'gold', 38)
    if shot == 'D3':
        top('점마다 뼈 하나만 따라가면…')
        if v('gap') > 0.25:
            x, y = m('mGap'); K.ring(x, y, 78, 'red', 7); K.tag(x - 40, y + 130, '틈이 벌어진다!', 'red', 46)
    if shot == 'D4':
        top('관절 근처는 두 뼈를 나눠서 따라간다' if v('mix') < 0.5 else '이 비율이 가중치(Weight)', 'yellow', 46)
        if v('mix') > 0.9:
            x, y = m('mJoint'); K.line((x + 14, y + 14), (x + 110, y + 100), 'white', 4); K.tag(x + 150, y + 130, '위팔 50% + 아래팔 50%', 'white', 38)
            (ax, ay), (bx, by) = m('mA'), m('mB'); K.tag(ax - 20, ay + 130, '위팔 뼈만', 'cyan', 36); K.tag(bx + 170, by, '아래팔 뼈만', 'gold', 36)
    if shot == 'D5':
        top('가중치를 잘못 주면…')
        x, y = m('mBad')
        if v('bend') < 40: K.ring(x, y, 70, 'red', 6); K.tag(x, y - 110, '여기를 아래팔에 붙였다', 'red', 38)
        else: K.tag(x - 30, y + 90, '엉뚱한 살이 끌려 나온다!', 'red', 44)
    if shot in ('D6', 'D7'):
        top('손목을 비틀면…' if shot == 'D6' else '비틀림을 보조 뼈에 나눠 준다', 'yellow', 48)
        th = v('thick'); K.tag(214, 838, '손목 굵기', 'white', 38); K.bar(330, 824, 400, 28, th / 100, 'mint' if th > 70 else 'red', '', 'ink'); K.tag(800, 838, f'{round(th)}%', 'mint' if th > 70 else 'red', 40)
        x, y = m('mWrist')
        if shot == 'D6' and th < 45: K.ring(x, y, 70, 'red', 6); K.tag(x - 60, y - 120, '사탕 껍질처럼 쪼그라든다', 'red', 40)
        if shot == 'D7' and v('helpers') > 0.9:
            for i, s in enumerate(('¼', '½', '¾')):
                hx, hy = m('mH%d' % i); K.tag(hx, hy - 86, s, 'red', 36)
def game(K, shot, t):
    if shot == 'G1' and t > 1.0: K.tag(492, 96, '굽혀도 매끈한 팔꿈치', 'yellow', 52)
    if shot == 'P1' and t > 0.8: K.tag(492, 96, '번쩍 들어도 멀쩡한 어깨', 'mint', 52)
    if shot == 'G2' and t > 0.6: K.tag(492, 96, '점마다 정해 둔 비율 덕분', 'yellow', 52)
