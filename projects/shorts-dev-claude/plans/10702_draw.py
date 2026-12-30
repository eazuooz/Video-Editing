"""Labels for 10702. The distance is measured in the scene from the cat's eye to the wall in front of it, or to its house (1 unit = 1 m)."""
def game(K, shot, t):
    if shot == 'G1': K.tag(492, 60, '영차… 영차… 절벽 오르는 중' if t < 1.6 else '여기를 다 오르면…?', 'white' if t < 1.6 else 'yellow', 50)
    if shot == 'G2': K.tag(492, 60, '와~ 여기까지 올라왔구나!', 'yellow', 52)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat'); m = int(v('see') + 0.5); far = v('clear') > 0.5; a, b = p('board'); K.text(a, b, '정상', 'white', 40, 6)
    if shot == 'D1':
        K.tag(492, 48, '힘들게 올라온 꼭대기', 'white', 50); a, b = p('note'); K.text(a, b, '꽝!', 'red', 96, 9)
        if t < v('tin') + 0.35: K.text(clamp(x - 215, 160), y + 70, '헉헉… 다 왔다!', 'white', 58, 9)
        elif t < v('tturn') + 0.1: K.text(clamp(x - 190, 120), y + 60, '…어?', 'yellow', 72, 10)
        else: K.text(clamp(x, 220), y - 26, '벽밖에 없잖아…', 'white', 64, 10)
        if t > 0.5: K.tag(492, 858, '보이는 곳: %d m 앞 벽' % m, 'red', 52)
    if shot == 'D2':
        K.tag(492, 48, '벽만 치웠다! 나머지는 그대로', 'white', 48)
        if t < v('t0') + 0.05: a, b = p('note'); K.text(a, b, '꽝!', 'red', 96, 9)
        if v('tcrash') - 0.04 < t < v('tcrash') + 0.75: K.text(492, 360, '쿠웅!', 'white', 130, 16)
        if v('tk2') + 0.05 < t < v('tk2') + 1.5: K.text(clamp(x + 215, 150), y - 60, '우와~!', 'yellow', 84, 12)
        if v('line') > 0.45: a, b = p('way'); K.text(clamp(a - 90, 160), b + 74, '올라온 길', 'yellow', 52, 9)
        if v('line') >= 0.98: a, b = p('home'); K.ring(a, b + 12, 66, 'yellow', 8); K.text(clamp(a, 130), b - 92, '우리 집!', 'white', 60, 10)
        K.tag(492, 858, '보이는 곳: %d m 밖 우리 집' % m if far else '보이는 곳: %d m 앞 벽' % m, 'green' if far else 'red', 52)
