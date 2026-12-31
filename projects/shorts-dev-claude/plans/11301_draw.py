"""11301 (level design 13.01) labels. The meter shows how strong each pitch range of the piece that is playing really is (kit/score.py levels), so the change of music can be seen without sound too."""
import math
import score
LILAC = '#C9A2FF'
_meter = {}
def pop(t, a): return 0 if t < a else min(1, (t - a) / 0.12)
def meter(K, name, at, x0, x1, base, top, c):
    if name not in _meter: _meter[name] = score.levels(name)
    e = _meter[name]; row = e[max(0, min(len(e) - 1, int(at * 60)))]; n = len(row); w = (x1 - x0) / n
    for i, v in enumerate(row): K.box(int(x0 + i * w), int(base - 10 - (top - 10) * v), int(x0 + i * w + w - 6), base, c, 1, c)
def icon(K, x, y, c, k=1.0):  # an eighth note
    K.ring(int(x), int(y), int(9 * k), c, int(9 * k)); K.line((x + 13 * k, y), (x + 13 * k, y - 46 * k), c, int(7 * k), None); K.line((x + 13 * k, y - 46 * k), (x + 32 * k, y - 32 * k), c, int(8 * k), None)
def game(K, shot, t):
    big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1': big('라디오 도둑!', 0.1, 'yellow')
    if shot == 'G2': big('평화…', 0.25, 'white')
    if shot == 'G3':
        if t >= 1.2: K.text(258, 806, '신난 연주', 'gold', int(44 + 28 * pop(t, 1.2)), 7)
        if t >= 1.65: K.text(726, 806, '조용한 연주', 'cyan', int(44 + 28 * pop(t, 1.65)), 7)
    if shot == 'G4': (big('살금살금…', 0.05, 'cyan') if t < 0.42 else big('슬쩍!', 0.42, 'yellow'))
    if shot == 'G5': big('내 모자!!', 0.1, 'gold')
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    mus = vals.get('music', ''); c = 'gold' if mus == 'calm' else LILAC; name = {'calm': '통통', 'eerie': '으스스'}.get(mus, '…')
    def say(k, s, col, a, z, m=140, dy=0, lo=50, dx=0): x, y = p(k); K.text(clamp(x + dx, m), max(lo, y - dy), s, col, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    def music(x=430):
        icon(K, x - 6, 866, c if mus else 'grey', 1.05); K.text(x + 122, 848, name, c if mus else 'grey', 60, 6)
        if mus: meter(K, mus, v('mt'), x + 232, 936, 884, 74, c)
    if shot in ('D1', 'D2'):
        K.text(112, 848, '화면', 'white', 46, 5); K.text(258, 848, '똑같음' if shot == 'D2' else '복도', 'green' if shot == 'D2' else 'white', 54, 5); K.line((362, 812), (362, 882), 'grey', 3, None); music()
    elif shot == 'D3':
        go = v('go'); K.text(104, 848, '문 너머', 'white', 36, 5); K.text(264, 848, '케이크!' if t >= go else '…?', 'green' if t >= go else 'red', 48, 5); K.line((362, 812), (362, 882), 'grey', 3, None); music()
        if 0.3 <= t < go: K.text(700, 190, '끼이익…', LILAC, int(48 + 22 * pop(t, 0.3)), 6)
        if t >= go: K.text(560, 120, '생일 축하해!', 'gold', int(60 + 38 * pop(t, go)), 8)
        if t >= go + 0.85: say('me', '…케이크?', 'yellow', go + 0.85, 62, 170, -66, 50, 30)
    elif shot == 'D4':
        fun, k = v('fun') > 0.5, int(v('k')); K.text(112, 848, '짐작', 'white', 46, 5); K.text(258, 848, '…' if k < 0 else '파티?' if fun else '유령?', 'gold' if fun and k >= 0 else LILAC, 54, 5); K.line((362, 812), (362, 882), 'grey', 3, None); music()
        if k >= 0: K.text(650, 180, '문은 그대로', 'white', int(34 + 18 * pop(t, v('p0'))), 6)
    else:
        K.text(196, 848, '같은 음악', 'white', 54, 5); K.line((362, 812), (362, 882), 'grey', 3, None); music()
        if t >= 0.2: say('me', '무서워…', LILAC, 0.2, 62, 150, 6)
        if t >= 0.75: K.text(490, 185, '명곡이네!', 'gold', int(42 + 30 * pop(t, 0.75)), 7)
