"""Labels for 148: every tag shows the dimension value the scene's own code holds for that object; what is drawn, hit or triggered is decided by that code. Marks on the game shots are editorial guides read off the footage by eye."""
import json, os
_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '148.json'), encoding='utf-8'))
_IN = {k: v['in'] for k, v in _P['shots'].items() if v['type'] == 'game'}
_OY = {k: (908 - 984 * v['crop'][3] / v['crop'][2]) / 2 for k, v in _P['shots'].items() if v['type'] == 'game'}   # the cropped picture sits centred in the 984x908 stage
# where the character that casts the ultimate is in the cropped panel (source time, x, y)
_CASTER = ((360.6, 156, 328), (360.9, 189, 353), (361.2, 254, 344), (361.5, 107, 476), (361.8, 156, 476), (362.1, 156, 443), (362.4, 156, 435), (362.7, 131, 459))
CAST, BACK = 362.85, 369.95          # the screen turns into the other realm / returns, read off the footage
NAME = {1: ('기본', 'white'), 2: ('죽음', 'cyan'), 3: ('모든 차원', 'gold')}
ORDER = ('A', 'B', 'C1', 'C2', 'Can', 'Trap', 'Tow')
def _at(keys, s):
    for (a, ax, ay), (b, bx, by) in zip(keys, keys[1:]):
        if a <= s <= b: k = (s - a) / (b - a); return ax + (bx - ax) * k, ay + (by - ay) * k
    return None
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    shown = int(v('tags'))
    for i, e in enumerate(ORDER):
        if i >= shown: continue
        for k in (0, 1):
            if v(f'v{e}{k}') > 0.5: x, y = m(f'm{e}{k}'); s, c = NAME[int(v('d' + e))]; K.tag(x, y - 16, s, c, 28)
    if v('two') > 0.5:
        x, y = m('mF0'); K.text(x + 180, y + 26, '기본 차원에서 본 화면', 'white', 32)
        x, y = m('mF1'); K.text(x + 200, y + 28, '죽음의 세계에서 본 화면', 'cyan', 32)
    if shot == 'D1':
        top('처음 시도: 둘 사이 관계를 하나하나')
        hot = v('hitch') > 0.5
        K.tag(492, 610, f"맺어야 할 관계 {int(v('links'))}개", 'red' if hot else 'white', 54); K.text(492, 676, '(우리 모형에서 센 수)', 'grey', 28)
        if hot: K.tag(492, 760, '물체가 늘 때마다 또 맺는다 → 서버가 멈칫', 'red', 36)
    if shot == 'D2':
        top('모든 물체에 차원 값을 하나씩')
        if u > 0.5:
            K.text(492, 580, '차원 값은 세 가지', 'white', 38)
            K.tag(220, 670, '기본', 'white', 42); K.tag(480, 670, '죽음의 세계', 'cyan', 42); K.tag(780, 670, '모든 차원', 'gold', 42)
    if shot == 'D3':
        top('확인할 때마다 차원부터 비교')
        K.text(492, 560, '보이는지 · 부딪히는지 · 맞는지', 'white', 34)
        hit = v('chk') == 1
        K.tag(492, 650, '먼저 · 차원이 같은가?' + ('  기본 = 기본, 통과' if hit else ''), 'mint' if hit else 'yellow', 38)
        if hit and v('chkAge') >= 0: K.tag(492, 740, '그다음 · 닿았는가?  → 맞는다!', 'mint', 38)
        else: K.tag(492, 740, '그다음 · 닿았는가?', 'grey', 38)
    if shot == 'D4':
        cast = v('cast') > 0.5
        top('값만 바꿨는데 서로 없는 것처럼' if cast else '두 로봇의 값만 바꾸면…', 'cyan' if cast else 'yellow', 42 if cast else 44)
        if cast:
            for e in ('A', 'B'): x, y = m(f'f{e}0'); K.ring(x, y - 8, 44, 'grey', 3)
        if v('chk') == 1: x, y = m('fB0'); K.tag(x, y + 50, '기본 = 기본 → 맞는다', 'mint', 30)
        if v('chk') == 2:
            x, y = m('fB0'); K.tag(x, y + 50, '기본 ≠ 죽음 → 확인 끝', 'red', 32)
            x, y = m('fB1'); K.tag(x, y + 50, '포탄이 오지 않는다', 'cyan', 30)
    if shot == 'D5':
        top('미리 깔아 둔 함정은 원래 차원에', 'yellow', 42)
        x, y = m('fTrap1'); K.ring(x, y - 4, 40, 'grey', 3)
        if v('ax') > 0.0 and v('snap') < 0: K.tag(x, y + 52, '여기엔 함정이 없다 → 그냥 지나감', 'cyan', 30)
        if 0 <= v('snap') < 3: x, y = m('fC10'); K.tag(x, y + 52, '같은 차원 → 걸렸다!', 'red', 32)
    if shot == 'D6':
        top("건물은 '모든 차원' → 양쪽에 다 있다", 'yellow', 42)
        for k in (0, 1): x, y = m(f'mTow{k}'); K.bar(x - 70, y - 72, 140, 22, v('hp') / 6, 'red')
        K.tag(492, 856, '어느 쪽에서 때려도 같은 건물이 닳는다 (우리 모형)', 'white', 30)
def game(K, shot, t):
    s = _IN[shot] + t; oy = _OY[shot]
    if shot == 'G1':
        if s < CAST: K.tag(492, 92, '궁극기 전 · 주변에 미니언이 있다', 'yellow', 42)
        else: K.tag(492, 92, '궁극기 후 · 맵에 둘만 남았다', 'cyan', 44)
        p = _at(_CASTER, s)
        if p and 360.75 <= s <= 362.6: K.ring(p[0], p[1] + oy, 100, 'gold', 6); K.tag(p[0] + 60, p[1] + oy - 128, '궁극기를 쓰는 캐릭터', 'gold', 32)
    if shot == 'P1':
        if s < CAST: K.tag(492, 92, '궁극기 전 · 주변에 미니언이 있다', 'yellow', 42)
        elif s < BACK:
            K.tag(492, 92, '죽음의 세계 · 맵에는 둘뿐', 'cyan', 46)
            if t > 1.0: K.tag(492, 816, '미니언도 아군도 보이지 않는다', 'white', 36)
    if shot == 'G2':
        if s < BACK:
            K.tag(492, 112, '죽음의 세계 안 · 건물은 그대로 보인다', 'cyan', 40)
            if t > 0.25: K.ring(761, 148 + oy, 135, 'gold', 6)
        elif s > BACK + 0.15:
            K.tag(492, 112, '궁극기가 끝나자 미니언이 다시 보인다', 'yellow', 40)
            if 370.45 <= s <= 371.3: K.ring(158, 522 + oy, 64, 'gold', 6)
            if s >= 371.6: K.ring(160, 415 + oy, 135, 'gold', 6)
