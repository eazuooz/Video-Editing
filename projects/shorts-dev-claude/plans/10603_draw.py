"""Labels for 10603. The giant on the wall is the projected shadow of the mouse; the words name what the cat can and cannot know."""
import json
PATH = [(3.75, 505, 540), (3.9, 508, 480), (4.0, 508, 445), (4.25, 510, 448), (4.45, 510, 530), (4.8, 495, 550), (5.0, 528, 492), (5.25, 530, 448), (5.45, 505, 540), (5.6, 498, 500), (5.75, 495, 458), (6.0, 498, 468), (6.25, 470, 475), (6.5, 440, 462), (6.75, 442, 456), (6.98, 500, 535), (7.09, 458, 525), (7.2, 440, 485), (7.31, 450, 470), (7.42, 440, 490), (7.53, 455, 555), (7.64, 445, 565), (7.76, 432, 560)]
UMB = [(11.39, 223, 330), (11.49, 340, 361), (11.58, 435, 392), (11.67, 496, 438), (11.77, 551, 499), (11.86, 539, 545), (11.95, 535, 575), (12.05, 545, 615), (12.14, 560, 646), (12.23, 594, 692), (12.33, 630, 759), (12.42, 685, 814)]
def at(path, q):
    if q <= path[0][0]: return path[0][1:]
    for a, b in zip(path, path[1:]):
        if q <= b[0]: k = (q - a[0]) / (b[0] - a[0]); return tuple(a[i] + (b[i] - a[i]) * k for i in (1, 2))
    return path[-1][1:]
IN = json.load(open(__file__.replace('_draw.py', '.json'), encoding='utf-8'))['shots']
def game(K, shot, t):
    q = IN[shot]['in'] + t
    if shot == 'G1': x, y = at(PATH, q); K.ring(x, y, 66, 'yellow', 7); K.text(x, y - 104, '스킴', 'yellow', 56, 9); K.tag(492, 60, '그림자 속에서만 지내는 작은 생물', 'white', 46)
    if shot == 'G2':
        K.tag(492, 60, '그림자만 봐도 우산 쓴 사람', 'white', 50)
        if 11.45 < q < 12.36: x, y = at(UMB, q); K.ring(x, y, 112, 'yellow', 7)
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: float(vals.get(k, 0)); p = lambda k: marks[k][:2]; clamp = lambda x, m: min(984 - m, max(m, x)); x, y = p('cat')
    if shot == 'D1':
        K.tag(492, 50, '촛불이 꺼진 방', 'white', 50); gx, gy = p('guard')
        if v('shut') - 0.25 < t < v('open') - 0.15 and -80 < gx < 1060: K.text(clamp(gx, 230), max(150, gy - 40), '앞이 안 보여…', 'grey', 66, 9)
        if v('shut') < t < v('open'): K.text(clamp(x, 120), y + 30, '쉿…', 'cyan', 60, 9)
        elif t > v('open'): K.text(clamp(x, 245), y + 14, '휴~ 안 들켰다', 'green', 70, 10)
        if t > v('shut') + 0.2: K.tag(492, 858, '그늘 (Shade): 나를 숨겨 준다', 'cyan', 50)
    if shot == 'D2':
        gx, gy = p('giant'); K.tag(492, 50, '같은 방, 촛불만 켰다', 'white', 50)
        if t < v('seen'): K.text(clamp(x, 235), y + 6, '생선 그림이다~', 'white', 62, 9)
        elif t < v('seen') + 1.1: K.text(clamp(x, 170), y, '으악!!', 'yellow', 104, 12)
        if v('seen') + 0.2 < t < v('there') - 0.75: K.text(clamp(gx, 120), gy, '?', 'yellow', 190, 14)
        if v('k2') < t < v('there') - 0.75: K.tag(492, 858, '그림자 (Shadow): 누가 온다는 신호', 'red', 48)
        if t > v('there'):
            mx, my = p('mouse'); K.text(clamp(mx + 205, 120), my + 96, '안녕?', 'white', 80, 11); K.text(clamp(x, 170), y, '너였어?!', 'yellow', 72, 10); K.tag(492, 858, '불빛에 가까울수록 그림자는 커진다', 'cyan', 48)
