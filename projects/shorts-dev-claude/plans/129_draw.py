"""Labels for 129: every fish position, heading and count comes from the scene's own model (three steering rules on neighbours inside a view radius, a shark that alarms the fish it reaches, all-pairs versus sorted-chunk comparisons); nothing here is a measured game value. Marks on the game shots are editorial guides read off the footage by eye."""
import json, os
_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '129.json'), encoding='utf-8'))
_IN = {k: v['in'] for k, v in _P['shots'].items() if v['type'] == 'game'}
_OY = {k: (908 - 984 * v['crop'][3] / v['crop'][2]) / 2 for k, v in _P['shots'].items() if v['type'] == 'game'}   # the cropped picture sits centred in the 984x908 stage
_SC = {k: 984 / v['crop'][2] for k, v in _P['shots'].items() if v['type'] == 'game'}
_X0 = {k: v['crop'][0] for k, v in _P['shots'].items() if v['type'] == 'game'}
_Y0 = {k: v['crop'][1] for k, v in _P['shots'].items() if v['type'] == 'game'}
CH = ('#ffe08a', '#7fd6ff', '#ff9ec4', '#b6f09c', '#d7b8ff')
# centre of the yellow school in the source frame (1920x1080), read from the footage by eye (editorial guide)
_SCHOOL = ((2.2, 1065, 517), (2.95, 1040, 430), (3.45, 880, 330), (3.7, 953, 269), (3.95, 1010, 270), (4.45, 1050, 360), (4.95, 1080, 320), (5.2, 1090, 350), (5.45, 1060, 370), (5.95, 870, 400))
def _steps(K, cur):
    for i, s in enumerate(('① 떨어지기', '② 방향 맞추기', '③ 가운데로')):
        K.tag(176 + i * 316, 118, s, 'gold' if i == cur else 'grey', 30)
def _at(keys, s):
    if s <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if s <= b[0]:
            f = (s - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return keys[-1][1:]
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    fx, fy = m('mF'); cx, cy = m('mC')
    if shot == 'D1':
        top('① 너무 가까우면 떨어진다'); _steps(K, 0)
        if v('close') > 0: K.tag(fx, fy - 205, '원 안에 이웃이 있다 · 너무 가깝다' if not v('sep') else '서로 밀어낸다', 'red', 34)
        else: K.tag(fx, fy - 205, '간격이 생겼다', 'mint', 36)
        K.tag(fx, fy + 252, '원 = 지키려는 간격 (우리 모형)', 'white', 28)
        K.tag(492, 836, '1987년 보이드 모형의 첫째 규칙', 'white', 30)
    if shot == 'D2':
        top('② 이웃과 방향을 맞춘다'); _steps(K, 1)
        K.tag(250, 800, '노랑 = 내 방향', 'gold', 32); K.tag(700, 800, '청록 = 이웃들의 평균', 'mint', 32)
        if v('dang') < 6: K.tag(492, 856, '방향이 같아졌다', 'mint', 36)
    if shot == 'D3':
        top('③ 이웃들 가운데로 모인다'); _steps(K, 2)
        nx, ny = m('mN')
        if v('gap') >= 0.62: K.tag(nx, ny - 56, '이웃들의 가운데', 'mint', 30)
        if v('gap') < 0.5: K.tag(492, 812, '한 덩어리가 됐다', 'mint', 38)
    if shot == 'D4':
        top('가까운 이웃만 보는데도 번진다', 'yellow', 42); tx, ty = m('mTop')
        if u < 0.3: K.tag(fx, fy - 176, '한 마리가 보는 범위', 'mint', 30)
        px, py = m('mP')
        if v('shark') > 0.5 and py < 850: K.tag(min(820, px + 190), py + 10, '상어 (우리 모형)', 'red', 30)
        if v('saw') > 0: K.tag(250, 836, f"상어를 본 물고기 {int(v('saw'))}", 'red', 34)
        K.tag(700, 836, f"방향을 튼 물고기 {int(v('turned'))} / 40", 'gold', 34)
    if shot == 'D5':
        top('이웃을 찾으려면 전부 비교?'); n = int(v('cmp'))
        K.tag(492, 124, f'비교 {n:,}번', 'red' if n >= 1560 else 'white', 44)
        if n >= 1560:
            K.tag(492, 786, '40마리 × 39 = 1,560번', 'white', 36); K.tag(492, 846, '1만 마리라면 약 1억 번', 'red', 38)
        else: K.tag(492, 836, '한 마리가 나머지 39마리와 거리를 잰다', 'white', 32)
    if shot == 'D6':
        top('위치 순서로 정렬 → 묶음끼리만', 'yellow', 42); k = int(v('sorted')); n = int(v('ccmp'))
        for i in range(40):
            x = 52 + i * 22 + (i // 8) * 2; on = i < k; c = CH[i // 8]
            K.box(x, 838, x + 18, 866, c if on else 'grey', 3, c if on else 'ink')
        K.tag(492, 800, '메모리에 놓인 순서 (우리 모형 · 8마리씩 묶음)', 'white', 28)
        if n > 0:
            K.tag(300, 124, '전부 비교 1,560번', 'grey', 32); K.tag(700, 124, f'묶음 안에서만 {n:,}번', 'mint', 36)
        else: K.tag(492, 124, f'가까운 물고기끼리 가까운 칸에 · {k} / 40', 'white', 32)
def game(K, shot, t):
    s = _IN[shot] + t; oy = _OY[shot]; sc = _SC[shot]; x0 = _X0[shot]; y0 = _Y0[shot]
    if shot == 'G1':
        K.tag(492, 836, '한 덩어리처럼 움직이는 떼', 'gold', 36)
        x, y = _at(_SCHOOL, s); px, py = (x - x0) * sc, (y - y0) * sc + oy
        if s < 5.7: K.ring(px, py, 222, 'gold', 6)
    if shot == 'P1':
        K.tag(492, 92, '지나가면 갈라졌다가, 다시 모인다', 'white', 36)
    if shot == 'G2':
        K.tag(492, 92, '개발자 인터뷰 · PS4에서 1만~2만 마리', 'gold', 34)
        K.tag(492, 150, '한 마리 한 마리가 따로 움직인다', 'white', 30)
