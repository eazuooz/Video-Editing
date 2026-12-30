"""11205 (level design 12.05) labels: on the way to the kitten, the hidden tower, one flattened hill, the same sock with and without walls, the slide that leads forward."""
import math
IN = dict(G1=54.0, G2=128.0, G3=155.3, G4=94.8)
# the ruin on the hill: (source second, x, y, half width, half height) on the stage
RUIN = [(155.3, 232, 130, 206, 114), (156.8, 226, 133, 206, 116), (158.3, 232, 135, 208, 118), (158.9, 262, 137, 222, 120)]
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
    q = IN[shot] + t; big = lambda s, a, c, y=806, k=94: K.text(492, y, s, c, int(k * 0.6 + k * 0.4 * pop(t, a)), 7) if t >= a else None
    if shot == 'G1': big('직진!', 0.3, 'white')
    if shot == 'G2': big('티격태격', 0.25, 'gold')
    if shot == 'G3':
        if t >= 0.5: frame(K, track(RUIN, q), 'yellow', 40 * (1 - pop(t, 0.5))); K.text(330, 330, '저긴 뭐지?', 'yellow', int(56 + 34 * pop(t, 0.6)), 7)
    if shot == 'G4' and q >= 95.9: K.text(492, 806, '언제 와…?', 'white', int(60 + 34 * pop(q, 95.9)), 7)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); K.box(30, 796, 954, 898, 'navy', 4, 'ink')
    def low(l, r, c, a=54, s=66): K.text(300, 848, l, 'white', a, 5); K.text(716, 848, r, c, s, 6)
    def say(k, s, c, a, z, m=140, dy=20, lo=70): x, y = p(k); K.text(clamp(x, m), max(lo, y - dy), s, c, int(z * 0.6 + z * 0.4 * pop(t, a)), 6)
    if shot in ('D1', 'D2'):
        K.tag(140, 50, '게임 화면', 'cyan', 34); K.tag(166, 442, '위에서 본 지도', 'cyan', 34)
        n = int(v('seen')); low('화면에 보이는 곳', f'{n}곳', 'green' if n > 1 else 'yellow', 54, 76)
    if shot == 'D1':
        if t >= 0.35: say('kitA', '아빠~!', 'white', 0.35, 52, 110, 4)
        a = v('line') + 0.35
        if t >= a:
            x, y = p('stop'); r = int(24 * (0.6 + 0.4 * pop(t, a)))
            for w, c in ((24, 'ink'), (12, 'red')): K.line((x - r, y - r), (x + r, y + r), c, w, None); K.line((x - r, y + r), (x + r, y - r), c, w, None)
            say('towB', '숨은 탑', 'yellow', a, 48, 120, 40, 460)
    elif shot == 'D2':
        a = v('press')
        if a <= t < a + 0.62: K.text(560, 120, '꾹!', 'gold', int(80 + 50 * pop(t, a)), 8)
        if v('look') + 0.1 <= t < v('go') + 0.5: say('towA', '탑이다!', 'yellow', v('look') + 0.1, 64, 392, 6)
        if t >= v('go') + 0.05: say('dadB', '슬금슬금', 'gold', v('go') + 0.05, 52, 140, 4, 470)
        if t >= v('go') + 0.55: say('kitB', '아빠…?', 'white', v('go') + 0.55, 50, 110, 0, 470)
    elif shot == 'D3':
        K.tag(150, 50, '속이 다 보임', 'red', 36); K.tag(134, 442, '살짝 가림', 'green', 36)
        if t < v('lv'): low('같은 탑,', '같은 양말', 'white', 60, 62)
        elif t < v('hop'): low('속이 다 보임', '그냥 통과', 'red', 58, 66)
        else: low('살짝 가림', '쏙!', 'green', 60, 80)
        if v('arr') + 0.15 <= t < v('lv') + 0.5: say('a', '양말이네', 'white', v('arr') + 0.15, 54, 150, 0)
        if v('arr') + 0.45 <= t < v('hop'): say('b', '뭐지? 뭐지?', 'yellow', v('arr') + 0.45, 54, 170, 0, 470)
        if t >= v('pop'): K.text(720, 520, '또 양말?!', 'gold', int(48 + 28 * pop(t, v('pop'))), 7)
    else:
        low('되돌아 걷기', '0걸음', 'green', 60, 76)
        if v('s0') <= t < v('la'): K.text(560, 150, '휘이잉~', 'gold', int(56 + 34 * pop(t, v('s0'))), 7)
        if v('la') + 0.35 <= t: x, y = p('back'); K.text(clamp(x, 190), 746, f"{int(v('steps'))}걸음 절약", 'yellow', int(34 + 16 * pop(t, v('la') + 0.35)), 5)
        if v('s1') <= t < v('no'): say('kit', '아빠!', 'white', v('s1'), 60, 100, 4)
        if v('no') <= t < v('run') + 0.35: say('dad', '어, 나비다!', 'yellow', v('no'), 60, 190, 40)
        if t >= v('run') + 0.4: say('kit', '아빠?!', 'white', v('run') + 0.4, 66, 110, 4)
