"""11201 (level design 12.01) labels: goo at the doorway and the cashout station in the trailer, counted footprints of the two goals, the guard in the corner, the test day."""
import math
IN = dict(G1=45.92, G2=48.5, G3=61.62, G4=50.79)
# stage pixels of the marked thing in the trailer: second, x, y, half width, half height
DOOR = [(46.55, 492, 500, 172, 150), (46.75, 450, 552, 150, 150), (46.95, 540, 584, 140, 130), (47.15, 470, 588, 140, 120), (47.35, 385, 588, 140, 120), (47.95, 385, 588, 140, 120)]
SAFE = [(48.66, 520, 570, 60, 110), (48.76, 392, 556, 62, 104), (48.96, 326, 540, 62, 100), (49.06, 220, 555, 66, 104)]
SAFE3 = [(61.62, 372, 460, 60, 105), (61.75, 332, 465, 62, 108), (61.95, 332, 465, 66, 112), (62.05, 344, 460, 68, 116), (62.15, 366, 474, 72, 130), (62.35, 425, 480, 86, 155), (62.55, 467, 500, 102, 190)]
SAFE4 = [(51.8, 357, 446, 56, 110), (51.87, 357, 446, 56, 110), (52.07, 371, 424, 58, 116), (52.27, 305, 424, 62, 124), (52.47, 276, 452, 74, 140), (52.9, 330, 470, 110, 190)]
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def track(rows, q):
    if q <= rows[0][0]: return rows[0][1:]
    for p, r in zip(rows, rows[1:]):
        if q <= r[0]: k = (q - p[0]) / (r[0] - p[0]); return tuple((1 - k) * a + k * b for a, b in zip(p[1:], r[1:]))
    return rows[-1][1:]
def frame(K, r, c, grow=0):
    x, y, w, h = r; w += grow; h += grow
    K.box(int(x - w), int(y - h), int(x + w), int(y + h), 'ink', 18); K.box(int(x - w), int(y - h), int(x + w), int(y + h), c, 9)
def game(K, shot, t):
    q = IN[shot] + t
    if shot == 'G1' and 46.6 <= q <= 47.75:
        frame(K, track(DOOR, q), 'gold', 40 * (1 - pop(q, 46.6))); K.text(492, 800, '문을 다 막네?', 'gold', int(60 + 36 * pop(q, 46.6)), 7)
    if shot == 'G2':
        if t >= 0.12: K.text(492, 800, '꼭꼭 숨었네?', 'white', int(60 + 36 * pop(t, 0.12)), 7)
    if shot == 'G3':
        r = track(SAFE3, q); frame(K, r, 'gold', 50 * (1 - pop(t, 0.05)))
        if t >= 0.1: K.text(max(150, int(r[0])), int(r[1] - r[3] - 48), '목표!', 'gold', int(44 + 34 * pop(t, 0.1)), 7)
    if shot == 'G4' and q >= 51.8:
        r = track(SAFE4, q); frame(K, r, 'green', 60 * (1 - pop(q, 51.8))); K.text(492, 800, '금고를 지켜라!', 'green', int(60 + 34 * pop(q, 51.86)), 7)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x))
    K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, s=62, a=52): K.text(262, 848, l, 'white', a, 5); K.text(664, 848, r, c, s, 6)
    def count(m, s): K.text(162, 848, '발자국', 'white', 48, 5); K.text(450, 848, f'가운데 {m}', 'yellow', 62, 6); K.text(776, 848, f'옆길 {s}', 'mint', 62, 6)
    if shot == 'D1':
        K.tag(492, 48, '목표: 쓰러뜨리기', 'gold', 46); count(int(v('mid')), int(v('side')))
        for i, h in enumerate((1.12, 1.95)):
            if h <= t < h + 0.5: x, y = p(f'hit{i}'); K.text(clamp(x, 100), max(170, y - 96), '퍽!', 'white', int(60 + 34 * pop(t, h)), 7)
    elif shot == 'D2':
        fl, go = v('fl'), v('go')
        if t < fl:
            K.tag(492, 48, '목표: 쓰러뜨리기', 'gold', 46)
            if t > fl - 0.42: e = min(1, (t - fl + 0.42) / 0.16); K.line((318, 52), (318 + 348 * e, 44), 'ink', 20, None); K.line((318, 52), (318 + 348 * e, 44), 'red', 11, None)
        else: K.tag(492, 48, '목표: 깃발 뺏기', 'mint', int(46 + 12 * (1 - pop(t, fl)))); 
        if t < go: K.text(664, 848, '벽과 길은 그대로', 'white', 50, 5); K.text(214, 848, '같은 맵', 'yellow', 58, 6)
        else: count(int(v('mid')), int(v('side')))
        h = v('hid')
        if h <= t < h + 0.9: x, y = p('pot'); K.text(clamp(x, 80), y + 120, '쏙!', 'white', int(44 + 28 * pop(t, h)), 6)
    elif shot == 'D3':
        gr, tw = v('gr'), v('tw')
        if t < gr: x, y = p('dog'); K.text(clamp(x, 170), y - 34, '살금살금…', 'white', 62, 6)
        if tw <= t < tw + 0.5: K.text(420, 210, '퍽!', 'gold', int(80 + 50 * pop(t, tw)), 8)
        if t < tw + 0.2: low('구석에 숨은 이유', '?', 'yellow', 72, 46)
        else: low('구석에 숨은 이유', '깃발 지키기!', 'green', 60, 46)
        if t >= tw + 0.62: K.text(300, 200, '딱 걸렸어!', 'white', int(50 + 34 * pop(t, tw + 0.62)), 7)
    else:
        bp = v('bp')
        if t < bp: low('예상', '깃발로 돌진!', 'yellow', 60, 58)
        else: low('실제', '다 제각각!', 'green', 62, 58)
        if t >= bp + 0.2: x, y = p('tom'); K.text(clamp(x + 40, 150), y - 40, '깃발 뽑기', 'white', int(34 + 22 * pop(t, bp + 0.2)), 6)
        if t >= bp + 0.6: x, y = p('dog'); K.text(clamp(x, 120), y - 44, '낮잠', 'cyan', int(34 + 24 * pop(t, bp + 0.6)), 6)
        if t >= bp + 1.0: x, y = p('pup'); K.text(x, 764, '꼬리 잡기', 'gold', int(32 + 18 * pop(t, bp + 1.0)), 6)
