"""Labels for 10201. Positions in the game pictures were read off the recordings (stage pixels)."""
def follow(keys, t):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]: k = (t - a[0]) / (b[0] - a[0]); return tuple(x + (y - x) * k for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
PIPE = [(1.09, 825), (1.45, 748), (1.82, 630), (2.18, 540), (2.91, 540), (3.27, 456), (3.64, 344), (4.0, 285)]
GAP = [(1.84, 688), (2.29, 430), (2.75, 420), (3.21, 420), (3.67, 355)]
PIT = [(4.59, 855), (5.05, 765), (5.51, 682), (5.96, 630), (6.42, 405), (6.88, 152)]
def game(K, shot, t):
    if shot == 'G1' and t > 1.3:
        x, = follow(PIPE, t); c = 'white' if t < 2.0 else 'red' if t < 2.5 else 'mint'; K.box(x - 66, 546, x + 66, 802, c, 7); K.tag(x, 500 if t < 2.5 else 850, '높은 파이프' if t < 2.0 else '막혔다!' if t < 2.5 else '뛰어야 지나간다', c, 46)
    if shot == 'G2': K.tag(318, 846, '금 간 벽이 앞을 막는다' if t < 2.7 else '들이받기 연습 끝!', 'white' if t < 2.7 else 'mint', 46)
    if shot == 'G3':
        if 2.0 < t < 3.7: x, = follow(GAP, t); K.tag(max(200, x), 854, '떨어져도 땅', 'mint', 46)
        if 4.5 < t < 6.8: x, = follow(PIT, t); K.box(x - 64, 802, x + 64, 904, 'red', 7); K.tag(min(max(x, 160), 824), 738, '진짜 구덩이', 'red', 44)
def draw(K, shot, u, t, marks, vals, cue):
    say = vals.get('say', ''); at = lambda k: marks[k][:2]; p, j = int(vals.get('pass', 0)), int(vals.get('jump', 0))
    count = lambda: (K.tag(250, 48, f'지나감 {p}', 'white', 44), K.tag(734, 48, f'점프 {j}번', 'yellow' if j else 'grey', 44))
    if shot == 'D1': x, y = at('sign'); K.tag(x, y - 62, '점프하세요', 'red', 44); count(); K.tag(492, 864, '안 뛰어도 지나간다', 'red' if p else 'white', 44)
    if shot == 'D2':
        count(); x, y = at('lead')
        if say == 'bonk': K.tag(x, y - 48, '쿵!', 'yellow', 58)
        if say == 'think': K.text(x + 10, y - 40, '?', 'yellow', 84, 4)
        K.tag(492, 864, {'run': '팻말 대신 벽', 'bonk': '그냥은 못 지나간다', 'think': '그냥은 못 지나간다', 'jump': '뛰어야 지나간다!'}[say], {'run': 'white', 'jump': 'mint'}.get(say, 'red'), 44)
    if shot in ('D3', 'D4') and (t > 0.7 or shot == 'D4'): x, y = at('lo'); K.line((x, y), (x, y + 76), 'white', 4); K.tag(x, y + 98, '걸어서 넘는 높이', 'white', 36)
    if say in ('high', 'fail') or shot == 'D4': x, y = at('hi'); K.tag(x + 10, y - 34, '점프 최고 높이', 'yellow', 36)
    if shot == 'D3': K.tag(492, 864, {'ask': '벽 높이만 바꿔 보자', 'low': '너무 낮다: 뛸 일이 없다', 'high': '벽만 더 높게', 'fail': '너무 높다: 뛰어도 막힌다'}[say], {'low': 'red', 'fail': 'red'}.get(say, 'white'), 44)
    if shot == 'D4':
        if t > 3.38: x, y = at('top'); K.arrow((x, y - 190), (x, y - 16), 'ink', 14, 40); K.tag(x, y - 226, '바로 여기!', 'mint', 50)
        K.tag(492, 864, {'walk': '벽을 두 선 사이로', 'bonk': '걸으면 막히고', 'jump': '뛰면 넘는다!'}[say], 'mint' if say == 'jump' else 'white', 44)
