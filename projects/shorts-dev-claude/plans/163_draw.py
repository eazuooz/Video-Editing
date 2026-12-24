"""Labels for 163: whether the jump works is decided by the scene's own code (the recording is a real list of positions); nothing here is a measured game value."""
import json, os
_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '163.json'), encoding='utf-8'))
_IN = {k: v['in'] for k, v in _P['shots'].items() if v['type'] == 'game'}
_OY = {k: (908 - 984 * v['crop'][3] / v['crop'][2]) / 2 for k, v in _P['shots'].items() if v['type'] == 'game'}   # the cropped picture sits centred in the 984x908 stage
# where the afterimage is in the cropped panel, read off the footage by eye every half second (source time, x, y): an editorial guide, not game data
_G1 = ((491.5, 845, 284), (491.9, 838, 284), (492.4, 761, 315), (492.9, 730, 327), (493.4, 707, 350), (493.9, 669, 404))
_G2 = ((554.9, 600, 190), (555.4, 506, 190), (555.9, 432, 200), (556.4, 298, 130))
def _at(keys, s):
    for (a, ax, ay), (b, bx, by) in zip(keys, keys[1:]):
        if a <= s <= b: k = (s - a) / (b - a); return ax + (bx - ax) * k, ay + (by - ay) * k
    return None
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=46: K.tag(492, 48, s, c, z)
    def code(mark, title, blocks):
        x, y = m(mark); x0 = x + 95; y += 70; K.box(x0, y - 78, x0 + 640, y + 92, 'grey', 3, 'ink'); K.text(x0 + 320, y - 46, title, 'white', 34, 0)
        for s, c, at, bx in blocks:
            if u > at: K.tag(x0 + bx, y + 38, s, c, 34, 'navy')
    if shot == 'D1':
        top('기술은 캐릭터의 코드 안에 묶여 있었다')
        code('mO', '시계 로봇의 코드', [('위치 기록 (늘 켜짐)', 'mint', 0.2, 190), ('되감기 버튼', 'gold', 0.38, 490)])
        code('mT', '도둑 로봇의 코드', [('빼앗기 버튼', 'cyan', 0.6, 320)])
    if shot == 'D2':
        top('늘 위치를 기록 → 버튼을 누르면 그 자리로', 'yellow', 42)
        if v('ghostO') > 0.9: x, y = m('mOG'); K.tag(x, y - 26, '2초 전 위치', 'mint', 32)
        if v('pressed') > 0.5 and v('tp') < 1.6: x, y = m('mOf'); K.tag(x, y + 62, '되감기!', 'gold', 46)
    if shot == 'D3':
        top('버튼만 빌려 오면…')
        if v('ghostO') > 0.9: x, y = m('mOG'); K.tag(x, y - 26, '위치 기록은 주인 코드에', 'mint', 30)
        x, y = m('mTB'); K.text(x, y - 46, '빌린 버튼', 'gold', 28)
        if v('pressed') > 0.5:
            x, y = m('mTf'); K.tag(x, y + 62, '돌아갈 기록이 없다!', 'red', 44)
    if shot == 'D4':
        top('기술에 필요한 것을 캡슐 하나에')
        for i, (s, c) in enumerate((('위치 기록', 'mint'), ('되감기', 'gold'), ('지속 시간', 'cyan'))):
            if v('c%d' % i) > 0.97: x, y = m('mC%d' % i); K.tag(x, y - 30, s, c, 32)
        if v('close') > 0.5: x, y = m('mCap'); K.tag(x, y + 40, '기술 캡슐', 'mint', 46)
    if shot == 'D5':
        top('캡슐째 빌리면…' if v('ok') < 0.5 else '기록도 함께 따라왔다', 'yellow' if v('ok') < 0.5 else 'mint')
        x, y = m('mTB'); K.text(x, y - 46, '빌린 캡슐', 'mint', 28)
        if v('ghostT') > 0.9: x, y = m('mTG'); K.tag(x, y - 26, '2초 전 위치', 'white', 30)
        if v('ok') > 0.5 and v('tp') < 2.2: x, y = m('mTf'); K.tag(x, y + 62, '되감기 성공!', 'mint', 46)
    if shot == 'D6':
        top('모든 캐릭터 × 거의 모든 기술')
        x, y = m('mHead'); K.text(492, y - 62, '가로 = 캐릭터 · 세로 = 기술', 'white', 32)
        n = int(v('n')); K.tag(492, 846, f'캡슐로 바꾼 기술 {n} / 24 (우리 모형)', 'mint' if n >= 24 else 'white', 38)
def game(K, shot, t):
    if shot == 'G1':
        if t > 0.5: K.tag(492, 50, '사슬로 상대의 궁극기를 빼앗는다', 'yellow', 44)
        s = _IN['G1'] + t; p = _at(_G1, s)
        if p and 491.65 <= s <= 493.6: y = p[1] + _OY['G1']; K.ring(p[0], y, 112, 'gold', 6); K.tag(p[0], y + 150, '함께 생긴 잔상', 'gold', 36)
    if shot == 'P1' and 1.4 < t < 4.4: K.tag(492, 52, '빼앗은 궁극기 사용!', 'mint', 48)
    if shot == 'G2':
        if t > 0.6: K.tag(492, 44, '빌린 기술에 딸려 온 잔상', 'yellow', 46)
        s = _IN['G2'] + t; p = _at(_G2, s)
        if p: y = p[1] + _OY['G2']; K.ring(p[0], y, 88, 'gold', 6); K.tag(p[0], y + 122, '잔상', 'gold', 34)
