"""Labels for 121: counts, limits and drawn numbers all come from the scene."""
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; top = lambda s, c='yellow', z=44: K.tag(492, 44, s, c, z); bot = lambda s, c='white', z=42: K.tag(492, 852, s, c, z)
    if shot in ('D1', 'D3', 'D4'):
        x, y = m('sign'); K.text(x, y, '명중률 85%', 'white', 50, 0)
    if shot == 'D1':
        bot(f"뽑은 공 {int(v('got'))}개 · 빗나감 {int(v('miss'))}개" if v('got') else '초록은 명중, 빨강은 빗나감', 'red' if v('miss') else 'white')
    if shot == 'D3':
        if u > .30: x, y = m('fan'); K.tag(x + 30, y, '이건 무조건 맞지!', 'gold', 38)
        bot('빨간 공 15개는 눈에 잘 안 들어온다' if u > .45 else '빨간 공은 여전히 15개', 'red' if u > .45 else 'white')
    if shot == 'D4':
        n = int(v('lim')); bot(f'실제 계산은 {n}%', 'white' if n == 85 else 'gold' if n < 95 else 'mint', 46)
        if n > 85: x, y = m('sign'); K.tag(x, y - 66, '표시는 그대로!', 'gold', 34)
    if shot in ('D2', 'D5'):
        h = shot == 'D5'; top('똑같은 번호, 기준만 95로' if h else '넷이 모두 맞히면 초록불')
        bot(f"다 맞힌 판 {int(v('all'))}번 / {int(v('done'))}판", 'mint' if h else 'gold')
        if v('cur') >= 0 and .08 < v('p') < .95:
            for i in range(4):
                r = int(v(f'r{i}')); x, y = m(f'pk{i}'); K.text(x, y, str(r), 'white', 34, 3)
        if h:
            for k, s, c in (('rowA', '85%', 'gold'), ('rowB', '95%', 'mint')): K.tag(66, m(k)[1], s, c, 30)
def game(K, shot, t):
    if shot == 'G1' and t < 2.6: K.ring(297, 826, 46, 'gold', 6); K.tag(492, 44, '화면에는 82%', 'gold', 42)
    if shot == 'P1':
        K.tag(560, 44, '개발자의 예: 표시 85% → 실제 95%쯤', 'mint', 36)
        if t < 2.0: K.ring(405, 826, 46, 'gold', 6)
