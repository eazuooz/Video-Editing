"""Labels for 186. The tick rows count frames: a tall tick is a frame on which the picture (footage) or the pose (our model) changed.
On the footage the ticks are our own measurement of the recording (difference between neighbouring frames inside the shown crop), not game data."""
import math
FLAGS = '###########.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#...#.#.#...#.#.#.#.#...#.#.#.#.#...#.#.#.#.#.#.#.#.#.#.#...#.#.#.#.#.###.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.#.......#.....#######################################################################################################################################################################################.###.##'  # shot P1 from its first frame: '#' the picture changed against the frame before, '.' it stayed the same
def strip(K, cx, y, w, per, n, kind, tall=26, low=7):
    """kind(i) -> colour of a tall tick, or None for a short grey one (same picture as before)."""
    a = (n // per) * per
    for i in range(a, n + 1):
        x = cx - w / 2 + (i - a + 0.5) * w / per; c = kind(i)
        if c: K.line((x, y - tall), (x, y + tall), c, 5)
        else: K.line((x, y - low), (x, y + low), 'grey', 3)
def game(K, shot, t):
    if shot != 'P1' or t < 0.35: return
    n = min(len(FLAGS) - 1, int(t * 60 + 0.5)); K.box(16, 716, 968, 892, 'white', 0, 'ink'); strip(K, 492, 768, 900, 120, n, lambda i: 'gold' if FLAGS[i] == '#' else None)
    c = FLAGS[max(0, n - 59):n + 1].count('#')
    if n < 60: K.tag(492, 846, '노란 눈금 = 그림이 바뀐 순간', 'yellow', 40)
    else: K.tag(492, 846, f'지난 60장 중 새 그림은 {c}장', 'red' if c <= 20 else 'yellow', 44)
def nums(K, m, n, pick=-1):
    for k in range(n):
        x, y = m(f'h{k}'); K.tag(x, y - 12, str(k + 1), 'ink', 36 if k == pick else 28, 'gold' if pick < 0 or k == pick else 'white')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); m = lambda k: marks[k][:2]; bot = lambda s, c='white', z=46: K.tag(492, 852, s, c, z); f = int(v('f'))
    if shot == 'D1':
        n = int(v('n')); nums(K, m, n); bot(f'정해 둔 자세 {n}개', 'green' if n == 6 else 'yellow', 50)
    if shot == 'D2':
        nums(K, m, 6); ph = v('ph'); k = min(5, int(ph)); a = m(f'k{k}'); step = m('k1')[0] - m('k0')[0]; x = a[0] + step * (ph - k); K.box(x - 74, a[1] - 112, x + 74, a[1] + 100, 'mint', 7)
        strip(K, 492, 790, 900, 120, f, lambda i: 'gold' if i % 5 == 0 else 'mint'); bot('노랑은 정한 자세, 초록은 컴퓨터가 채움', 'mint', 40)
    if shot == 'D3':
        idx = int(v('idx')); nums(K, m, 6, idx); x, y = m(f'k{idx}'); K.box(x - 74, y - 112, x + 74, y + 100, 'gold', 7)
        strip(K, 492, 790, 900, 120, f, lambda i: 'gold' if i % 5 == 0 else None); bot('노랑만 남기고, 그사이 4장은 그대로', 'yellow', 42)
    if shot == 'D4':
        a, b = m('a'), m('b'); K.tag(a[0], a[1] - 34, '사이를 이었다', 'mint', 40); K.tag(a[0], a[1] + 16, '1초에 새 자세 60번', 'white', 28); K.tag(b[0], b[1] - 34, '뚝뚝 끊었다', 'yellow', 40); K.tag(b[0], b[1] + 16, '1초에 새 자세 12번', 'white', 28)
        fa, fb = m('fa'), m('fb'); strip(K, fa[0], 790, 420, 60, f, lambda i: 'gold' if i % 5 == 0 else 'mint', 20, 6); strip(K, fb[0], 790, 420, 60, f, lambda i: 'gold' if i % 5 == 0 else None, 20, 6)
        K.line((492, 150), (492, 740), 'white', 4, (14, 12)); bot('끊은 쪽이 한 장씩 그린 만화 같다', 'green', 44)
    if shot == 'D5':
        ra, rb = m('ra'), m('rb'); g, gt = int(v('g')), max(1, int(v('gt'))); P = lambda i: (ra[0] + (rb[0] - ra[0]) * i / gt, ra[1] + (rb[1] - ra[1]) * i / gt)
        K.line(ra, rb, 'grey', 3, (8, 8))
        if g > 0:
            K.line(ra, P(g), 'mint', 10)
            for i in range(0, g + 1, 5): x, y = P(i); K.line((x, y - 24), (x, y + 24), 'gold', 5)
        K.tag(492, 76, '초록 줄: 위치는 매 장면 이동', 'mint', 38); K.tag(492, 140, '노란 눈금: 자세는 5장마다 교체', 'yellow', 38); bot('자세만 멈추고, 게임은 1초에 60번', 'green', 44)
