"""13.04 labels: the ring the game itself draws is traced, the door numbers are the loudness the Unity run hands to the mix, and the two ear meters are measured from our own water sound."""
import math, score
IN = dict(G1=7.76, G2=68.75)
RING = [(9.53, 471, 476, 250), (9.56, 471, 484, 300), (9.64, 470, 500, 312), (9.72, 473, 522, 316), (9.80, 475, 537, 320), (9.88, 470, 520, 316), (9.96, 458, 523, 318), (10.04, 422, 526, 320), (10.12, 414, 529, 326), (10.40, 398, 540, 330)]
EAR = []
def ears(az):
    """Left and right loudness of our water sound for this direction, dB, from the same head model as the mix."""
    if not EAR: EAR.extend(score.ear_levels('falls'))
    i = (az % 360) / 360 * len(EAR); k = int(i); f = i - k; return [(1 - f) * a + f * b for a, b in zip(EAR[k % len(EAR)], EAR[(k + 1) % len(EAR)])]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def ring(K, x, y, r, c, w=10): K.ring(int(x), int(y), int(r), 'ink', w + 9); K.ring(int(x), int(y), int(r), c, w)
def shaft(K, a, b, c, w=12, head=46):
    d = math.dist(a, b)
    if d < 30: return
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; m = (b[0] - ux * head * 0.8, b[1] - uy * head * 0.8); K.line(a, m, 'ink', w + 12, None); K.arrow(a, (b[0] + ux * 13, b[1] + uy * 13), 'ink', 2, head + 28); K.line(a, m, c, w, None); K.arrow(a, b, c, 2, head)
def game(K, shot, t):
    q = IN[shot] + t; z = lambda k, a: int(k * 0.6 + k * 0.4 * pop(t, a))
    if shot == 'G1':
        if q >= 9.53: x, y, r = track(RING, q); ring(K, x, y, r, 'yellow', 8)
        if q >= 9.60: K.text(716, 196, '이게 소리!', 'yellow', z(88, 9.60 - IN['G1']), 7)
    elif shot == 'G2':
        if q >= 70.44: K.text(720, 585, '쿵!!', 'yellow', z(140, 70.44 - IN['G2']), 8)
        if q >= 70.84: K.text(338, 330, '여기까지 들려요', 'cyan', z(70, 70.84 - IN['G2']), 7); shaft(K, (250, 384), (96, 520), 'cyan')
def doors(K, cells):
    K.box(30, 796, 954, 898, 'navy', 4, 'ink'); K.tag(128, 786, '소리 크기', 'white', 32)
    for i, (s, c, z, on) in enumerate(cells):
        x = 184 + 308 * i; K.text(x - 82, 848, f'{i + 1}번', 'white' if on else 'grey', 48, 5); K.text(x + 44, 848, s, c, z, 6)
        if i: K.line((x - 154, 818), (x - 154, 878), 'navy', 6, None)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); z = lambda k, a: int(k * 0.6 + k * 0.4 * pop(t, a))
    if shot != 'D5':
        near = int(v('near')); pc = [round(100 * v(f'g{i}')) for i in range(3)]; sx, sy = p('sign'); hide = -1
        title, tc = '폭포를 찾아라!', 'white'
        if shot == 'D2' and t >= v('op') + 0.1: title, tc = '꽝!', 'yellow'; hide = 0 if t < v('sl') else -1
        if shot == 'D4' and t >= v('bt') + 0.1: title, tc = '정답! 3번', 'yellow'; hide = 0 if t >= v('pop') + 0.5 else -1
        K.text(int(sx), int(sy), title, tc, 62, 5)
        for i in range(3):
            x, y = p(f'n{i}')
            if i != hide: K.text(int(x), int(y), str(i + 1), 'navy', 58, 0)
        if shot == 'D1' and t >= v('tq') or shot == 'D2':
            for i in range(3):
                x, y = p(f's{i}')
                for j in range(2): q = (t * 1.5 + j * 0.5) % 1; K.ring(int(x), int(y), int(58 + 44 * q), 'cyan', max(1, int(8 * (1 - q))))
    if shot == 'D1':
        doors(K, [('50', 'cyan', 72, near == i) if near >= i else ('?', 'grey', 60, False) for i in range(3)])
        if near >= 0: x, y = p('me'); K.text(int(clamp(x, 120)), int(y), '쏴아~', 'cyan', z(68, v('at')), 6)
    elif shot == 'D2':
        doors(K, [('50', 'red', 72, True)] * 3); x, y = p('me')
        if t < v('go'): K.text(int(clamp(x, 110)), int(y), '???', 'yellow', z(78, 0.05), 6)
        elif t < v('op') - 0.05: K.text(int(clamp(x, 110)), int(y - (52 if t > v('op') - 0.3 else 0)), '찍자!', 'yellow', z(78, v('go')), 6)
        if v('op') + 0.1 <= t < v('sl'): x, y = p('wet'); K.text(int(clamp(x, 122)), int(p('n0')[1]), '꺄악!', 'red', z(88, v('op') + 0.1), 7)
        if t >= v('hit') and t < v('hit') + 0.9: x, y = p('me'); K.text(int(x + 130), int(y - 10), '콩!', 'yellow', z(84, v('hit')), 6)
    elif shot == 'D3':
        col = ['white', 'cyan', 'green']; size = [56, 72, 92]
        doors(K, [(str(pc[i]), col[i], size[i], near == i) if near >= i else ('?', 'grey', 60, False) for i in range(3)])
        if near < 0 and t >= v('sw') + 0.25: K.text(492, 262, '스피커는 치우고!', 'yellow', z(76, v('sw') + 0.25), 6)
        if near in (0, 1): x, y = p('me'); K.text(int(clamp(x, 120)), int(y), ('쏴…', '쏴아~')[near], ('white', 'cyan')[near], z((46, 72)[near], v('at')), 6)
        if near == 2: x, y = p('me'); K.text(int(x - 300 + 5 * math.sin(t * 70)), int(y + 40 + 4 * math.sin(t * 83)), '쏴아아!!', 'yellow', z(124, v('at')), 8)
    elif shot == 'D4':
        doors(K, [(str(pc[i]), ('white', 'cyan', 'green')[i], (56, 72, 92)[i], True) for i in range(3)])
        if v('pop') + 0.5 <= t: x, y = p('wet'); K.text(int(clamp(x, 170)), int(y - 24), '또 너야?!', 'white', z(74, v('pop') + 0.5), 6)
    elif shot == 'D5':
        a, b = ears(v('ambAz')); lv = [min(1, max(0.1, (d + 6.5) / 11)) for d in (a, b)]; who = ['왼쪽 귀', '오른쪽 귀']; hot = 0 if a > b else 1; K.box(30, 796, 954, 898, 'navy', 4, 'ink')
        K.tag(128, 786, '소리 크기', 'white', 32); hx, hy = p('hd')
        for i in (0, 1):
            x0 = 52 + 456 * i; c = 'yellow' if i == hot and abs(a - b) > 1 else 'cyan'; K.text(x0 + 88 + 12 * i, 848, who[i], c, 44 if i == 0 else 42, 5); xa = x0 + 190 + 22 * i; K.box(xa, 826, xa + 190, 870, '#3a4668', 2, '#3a4668'); K.box(xa, 826, int(xa + 190 * lv[i]), 870, c, 2, c)
            if t < v('l2') - 0.05:
                x, y = p('el' if i == 0 else 'er'); d = max(1, math.dist((x, y), (hx, hy))); m = max(d, 96); x, y = hx + (x - hx) * m / d, hy + (y - hy) * m / d; ring(K, x, y, int(16 + 44 * lv[i]), c, 9)
                if c == 'yellow': K.text(int(x + (0 if abs(x - hx) < 60 else 190 if x > hx else -190)), int(y - (92 if y < hy or abs(x - hx) >= 60 else -92)), who[i] + '!', 'yellow', 74, 6)
        if t < v('l2') - 0.05: K.text(492, 142, '이어폰으로 들어 보세요', 'white', 50, 5)
        elif v('l2') + 0.12 <= t < v('um'): x, y = p('hd'); fx, fy = p('fall'); K.text(770, int(y - 10), '바로 뒤!', 'yellow', z(92, v('l2') + 0.12), 7); shaft(K, (744, y - 76), (fx + 66, fy + 34), 'yellow')
        elif t >= v('um') + 0.06: x, y = p('me'); K.text(int(x), int(max(150, y - 46)), '찾았다!', 'yellow', z(100, v('um') + 0.06), 7)
