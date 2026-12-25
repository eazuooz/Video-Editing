"""Labels for 181: visible width, angle and chosen drawing are read from the scene; the small map shows the camera's place from above."""
import math
NAME = ['앞모습', '비스듬한 앞', '옆모습', '비스듬한 뒤', '뒷모습', '비스듬한 뒤', '옆모습', '비스듬한 앞']
SHORT = ['앞', '앞옆', '옆', '뒤옆', '뒤', '뒤옆', '옆', '앞옆']
def view(K, x, y, r, th, card):
    """Plan view: the picture as a short line, the camera on a circle."""
    K.box(x - r - 40, y - r - 40, x + r + 40, y + r + 66, 'white', 0, 'ink'); K.ring(x, y, r, 'grey', 3)
    p = lambda a, q: (x - q * math.sin(math.radians(a)), y + q * math.cos(math.radians(a)))
    c = p(th, r); K.line((x, y), c, 'cyan', 4, (10, 8)); a, b = p(card + 90, r * .52), p(card - 90, r * .52); K.line(a, b, 'white', 9); K.arrow((x, y), (x, y + r * .62), 'orange', 6, 16); K.ring(c[0], c[1], 13, 'cyan', 12); K.text(x, y + r + 40, '위에서 본 모습', 'white', 26, 0)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z)
    if shot == 'D1':
        view(K, 838, 150, 92, v('th'), 0); w = v('w')
        if w > 96: bot('앞에서 보면 멀쩡한 사람')
        elif w > 12: bot(f"보이는 폭 {w:.0f}%", 'yellow', 50)
        else: bot(f"보이는 폭 {w:.0f}%… 종잇장이다!", 'red', 50)
    if shot == 'D2':
        view(K, 838, 150, 92, v('th'), v('th') * v('turn'))
        if v('th') > 150: bot('등 뒤로 왔는데 얼굴이 보인다?!', 'red', 48)
        elif v('turn') > 0.95: bot(f"보이는 폭 {v('w'):.0f}%, 이제 안 얇아진다", 'green', 46)
        else: bot('그림을 카메라 쪽으로 빙글!', 'yellow')
    if shot == 'D3':
        n = int(v('n'))
        for i in range(n): x, y = m(f'c{i}'); K.tag(x, y + 26, SHORT[i], 'ink', 28, 'white')
        bot(f"미리 그린 그림 {n}장", 'green' if n == 8 else 'yellow', 50)
    if shot == 'D4':
        x, y = m('mid'); K.tag(x, y, f"{v('deg'):.0f}도", 'red', 40)
        for i in range(8): x, y = m(f'c{i}'); K.tag(x, y + 24, SHORT[i], 'ink' if i == int(v('idx')) else 'grey', 26, 'gold' if i == int(v('idx')) else 'white')
        K.box(644, 20, 966, 342, 'white', 7); K.tag(805, 372, '카메라에 보이는 모습', 'white', 30); bot(f"각도 차이 {v('deg'):.0f}도면, {NAME[int(v('idx'))]}!", 'yellow', 48)
    if shot == 'D5':
        for i in range(5):
            x, y = m(f'p{i}'); k = int(v(f'i{i}')); K.tag(x, y - 22, SHORT[k], 'ink', 40 if i == 0 else 30, 'gold' if i == 0 else 'white')
        bot('사람은 제자리, 그림만 바뀐다', 'green')
