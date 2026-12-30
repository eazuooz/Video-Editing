"""Labels for 10409."""
def game(K, shot, t): pass
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]
    K.line((0, 454), (984, 454), 'white', 8); K.tag(120, 498, '옆에서 보면', 'cyan', 38)
    if shot == 'D3':
        K.line((492, 0), (492, 450), 'white', 8); K.tag(150, 36, '내 화면 (3인칭)', 'mint', 36); K.tag(642, 36, '술래 화면', 'red', 38)
        if v('me'): x, y = p('dogA'); K.ring(x, y, 62, 'mint', 8)
        if v('you'):
            K.tag(738, 410, '아무도 없네?', 'yellow', 42); x, y = p('stop2'); K.text(x, y, 'X', 'red', 76, 8)
        K.tag(370, 866, '나는 보고, 술래는 못 본다' if v('you') else '카메라 → 술래: 보인다', 'yellow' if v('you') else 'mint', 44)
        return
    K.tag(130, 36, '1인칭 화면' if v('arrive') else '3인칭 화면', 'red' if v('arrive') else 'cyan', 40)
    if v('show') >= 1 and v('vis'): x, y = p('dogA'); K.ring(x, y, 74, 'mint', 8)
    if shot == 'D1':
        x, y = p('wall'); K.text(x, y, '벽', 'white', 44, 7)
        if v('show') > 0.5: x, y = p('cam'); K.tag(x, y - 14, '카메라', 'yellow', 40)
        if v('show') >= 1: K.tag(370, 866, '카메라 → 술래: 보인다', 'mint', 44)
    if shot == 'D2':
        if v('arrive'):
            x, y = p('stop'); K.text(x, y, 'X', 'red', 76, 8); K.tag(370, 866, '눈 → 술래: 벽에 막힌다', 'red', 44)
        else: K.tag(370, 866, '바꾸는 것은 카메라 자리뿐!', 'yellow', 44)
