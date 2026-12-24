"""Labels for 134: every hole is placed by the scene's own rule (aim + fixed table + random spread) and the counts are read from those positions; nothing here is a measured game value. Marks on the game shots are editorial guides read off the footage by eye."""
import json, os
_P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '134.json'), encoding='utf-8'))
_IN = {k: v['in'] for k, v in _P['shots'].items() if v['type'] == 'game'}
_OY = {k: (908 - 984 * v['crop'][3] / v['crop'][2]) / 2 for k, v in _P['shots'].items() if v['type'] == 'game'}   # the cropped picture sits centred in the 984x908 stage
PINK = '#ff9ec4'
# left edge and bottom edge of the map's overhead screen inside the cropped picture, read from the footage every 0.1 s (editorial guide)
_BX = (284,284,284,286,284,293,290,289,290,292,296,283,272,286,322,322,314,312,326,322,306,292,292,276,276,270,268,276,280,278,272,278,292,302,310)
_BY = (160,149,159,170,185,182,179,174,166,151,144,137,133,133,130,128,124,125,126,127,124,121,116,115,113,116,117,117,117,119,121,121,125,126,126)
_BOARD = tuple((258.3 + i / 10, _BX[i], _BY[i]) for i in range(len(_BX)))
def _strip(K, idx, label):
    for i in range(30):
        x = 42 + i * 30; on = i == idx
        K.box(x, 96, x + 26, 122, 'gold' if on else 'grey', 3, 'gold' if on else 'ink')
    K.text(492, 148, label, 'gold', 28)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z)
    ox, oy = m('mO'); idx = int(round(v('idx'))); fired = int(v('fired')); inr = int(v('inring'))
    if shot == 'D1':
        top('한 발마다 정해진 순서대로 밀린다'); _strip(K, idx, f'반동 순서 · {idx + 1}번째' if idx >= 0 else '반동 순서 · 서른 칸 (우리 모형)')
        K.tag(ox, oy + 100, '조준점은 그대로', 'white', 32)
        if fired >= 15: x, y = m('mLeft'); K.tag(x - 170, y - 4, '위로, 그다음 옆으로', 'gold', 30)
    if shot == 'D2':
        top('다섯 탄창 모두 같은 길'); K.tag(ox, oy + 100, f"탄창 {max(1, int(v('mags')))} / 5", 'white', 36)
        x, y = m('mRight'); K.tag(x + 170, y, '색만 다르고 길은 같다', 'white', 28)
    if shot == 'D3':
        top('방향을 매번 새로 뽑는다면 (가정)', 'yellow', 42); K.tag(ox - 300, oy, f"탄창 {int(v('mags'))} / 5", 'white', 36)
        if u > 0.55: K.tag(492, 826, '탄창마다 다른 길 → 외울 수 없다', 'red', 38)
    if shot == 'D4':
        top('마우스를 반동의 반대로'); _strip(K, idx, f'반동 순서 · {idx + 1}번째' if idx >= 0 else '반동 순서 · 서른 칸')
        x, y = m('mAim'); K.tag(x - 185, y, '조준점 (마우스)', 'white', 30)
        K.tag(ox + 230, oy, f'원 안 {inr} / {fired}', 'mint', 36)
        x, y = m('mRight'); K.tag(x + 160, y, '그냥 쏘면 가는 길', 'gold', 28)
    if shot == 'D5':
        top('남은 흩어짐 = 무작위 퍼짐')
        z = v('zoom'); K.tag(ox - 200 - 110 * z, oy, f'원 안 {inr} / {fired}', 'mint', 36)
        if v('spr') > 0.05:
            if z > 0.98: K.tag(ox + 320, oy, '무작위 퍼짐', PINK, 34)
        else: K.tag(ox, oy - 250, '퍼짐을 끄면 한 점 (우리 모형)', 'mint', 36)
    if shot == 'D6':
        top('쉬면 순서의 처음으로'); rec = v('rec'); cell = int(round(idx * (1 - rec))) if idx > 0 else idx
        _strip(K, cell, '쉬는 동안 처음으로' if (fired and (rec > 0 or v('rest') > 0.5)) else (f'반동 순서 · {cell + 1}번째' if cell >= 0 else '반동 순서 · 서른 칸'))
        K.tag(ox - 230, oy, f'원 안 {inr} / {fired}', 'mint', 36)
        x, y = m('mRight'); K.tag(x + 160, y, '계속 쏘면 가는 길', 'gold', 28)
def game(K, shot, t):
    s = _IN[shot] + t; oy = _OY[shot]
    if shot == 'G1':
        if s < 125.9: K.tag(492, 92, '연사 중 · 총이 계속 튄다', 'white', 36)
        else:
            K.tag(492, 92, '연사가 끝난 벽', 'white', 36)
            K.ring(517, 419 + oy, 74, 'gold', 6); K.tag(517, 419 + oy + 124, '방금 쏜 자국 · 한곳에', 'gold', 34)
    if shot == 'P1':
        K.tag(492, 92, '연습 맵 · 표적에 연사', 'white', 36)
        if t > 0.9: K.ring(350, 415 + oy, 84, 'gold', 6); K.tag(350, 415 + oy + 128, '표적', 'gold', 32)
    if shot == 'G2':
        if s < 262.4:
            K.tag(492, oy + 262, '쏠 때마다 같은 선이 다시 그려진다', 'gold', 34)
            if s <= _BOARD[-1][0]:
                i = min(len(_BOARD) - 2, max(0, int((s - _BOARD[0][0]) * 10))); a, b = _BOARD[i], _BOARD[i + 1]; f = min(1, max(0, (s - a[0]) * 10))
                x0 = a[1] + (b[1] - a[1]) * f; y1 = a[2] + (b[2] - a[2]) * f
                K.box(x0 - 10, oy + max(2, y1 - 156), x0 + 122, oy + y1 + 12, 'gold', 6)
        else:
            K.box(120, oy + 640, 560, oy + 706, 'mint', 5); K.tag(340, oy + 600, '맵이 센 명중 수', 'mint', 32)
