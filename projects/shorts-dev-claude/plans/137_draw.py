"""Labels for 137: ears are decoration, the note with three lines, who is inside the circle, and the noise trick."""
import math
def zzz(K, x, y, t):
    for i in range(3): q = (t * 0.6 + i / 3) % 1; K.text(x - 60 * q, y - 110 * q, 'Z', 'white', int(34 + 34 * q))
def draw(K, shot, u, t, marks, vals, cue):
    v = lambda k: vals.get(k, 0); at = lambda k: marks[k][:2] if k in marks else (-900, -900)
    if shot == 'D1':
        m = v('music'); K.tag(492, 48, '음악이 쾅쾅! 그래도 쿨쿨' if m else '귀가 이렇게 큰데?', 'red' if m else 'yellow', 58); zzz(K, *at('zz'), t)
        if v('ear'):
            for k, dx in (('earL', -30), ('earR', 30)): x, y = at(k); K.tag(x + dx, y - 22, '장식', 'mint', 50)
    if shot == 'D2':
        if not v('big'): x, y = at('zz'); zzz(K, x + 300, y - 10, t)
        if v('honk'): x, y = at('horn'); K.tag(x, y - 30, '빵!', 'yellow', 78)
        if v('small'): x, y = at('small'); K.tag(x, y - 6, '쪽지!', 'mint', 54)
        K.tag(492, 48, '쪽지에는 세 가지!' if v('big') else '누가 나팔을 불었다!', 'mint' if v('big') else 'yellow', 58)
        if v('big'):
            x, y = at('cap'); K.text(x, y, '소리 쪽지', 'white', 46, 4)
            for i, (a, b) in enumerate((('어디서?', '덤불 앞'), ('얼마나 크게?', '빵!'), ('어디까지?', '원 하나만큼'))):
                if v('rows') > i: x, y = at(f'r{i}'); K.tag(x - 160, y, a, 'yellow', 48); K.tag(x + 170, y, b, 'white', 48)
    if shot == 'D3':
        up = v('up'); K.tag(492, 48, '쪽지 도착! 번쩍!' if up else '쪽지가 날아갑니다', 'mint' if up else 'yellow', 58)
        if up: x, y = at('bang'); K.text(x + 30, y, '!', 'yellow', 150, 8)
        else: zzz(K, *at('zz'), t)
    if shot == 'D4':
        b = v('bigR'); K.tag(492, 48, '크게 불면, 원도 크게!' if b else '원 안에만 배달!', 'mint' if b else 'yellow', 58)
        if v('on'): x, y = at('chick'); K.tag(x + 20, y - 20, '빠앙!' if b else '빵!', 'yellow', 66 if b else 50)
        for i, w in enumerate((v('w0'), v('w1'), 0)):
            x, y = at(f'b{i}'); K.tag(x, y - 6, '번쩍!' if w else '쿨쿨', 'mint' if w else 'grey', 50)
    if shot == 'D5':
        took = v('took'); K.tag(492, 48, '꿀단지가 사라졌다!' if took else '여기서 소리가 났다는데?' if v('there') else '쪽지에 적힌 곳으로!', 'red' if took else 'yellow', 58)
        if not v('there'): x, y = at('spot'); K.tag(x, y + 30, '여기!', 'yellow', 50)
        else: x, y = at('bear'); K.tag(x, y, '어? 없네?', 'white', 48)
        x, y = at('pot'); K.tag(x, y, '슬쩍!' if took else '꿀단지', 'mint' if took else 'white', 50)
BELL = [(0.9, 1768, 152), (1.1, 1768, 175), (1.3, 1691, 223), (1.5, 1692, 232), (1.7, 1704, 249), (1.9, 1759, 270), (2.0, 1777, 293), (2.1, 1707, 318), (2.3, 1674, 317), (2.5, 1722, 305), (2.6, 1854, 285)]   # bubble centre, seconds after 240.3 s of the footage
GOOSE = [(0, 1210, 640), (0.75, 1080, 560), (1.5, 960, 470), (2.3, 1000, 430), (3.0, 930, 510)]; MAN = [(0, 880, 330), (0.75, 840, 340), (1.5, 830, 350), (2.3, 1010, 380), (3.0, 1165, 375)]   # source pixels, seconds after 94.6 s
def track(keys, t):
    for (a, x0, y0), (b, x1, y1) in zip(keys, keys[1:]):
        if a <= t <= b: q = (t - a) / (b - a); return x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
    return keys[-1][1:] if t > keys[-1][0] else keys[0][1:]
def paper(K, x, y, k=1.0):
    w, h = 62 * k, 44 * k; K.box(x - w, y - h, x + w, y + h, '#7a5530', 5, '#fff6dc'); K.box(x - w, y - h, x + w, y - h + 22 * k, '#f08a5c', 1, '#f08a5c')
    for i in range(3): K.line((x - 40 * k, y - 8 * k + 17 * k * i), (x + 34 * k, y - 8 * k + 17 * k * i), '#9a7a56', 6)
def game(K, shot, t):
    if shot == 'P0':
        c = 984 / 1054
        if t < 0.75: K.tag((1290 - 866) * c, (430 - 104) * c, '아저씨', 'white', 50)
        elif 1.05 < t < 2.2: K.tag((1650 - 866) * c, (300 - 104) * c, '푸읍!', 'red', 76)
    if shot == 'P1':
        c = 984 / 930; s = t + 0.15
        if 0.9 <= s <= 2.6: x, y = track(BELL, s); x, y = (x - 990) * c, (y - 104) * c; K.ring(x, y, 72, 'yellow', 8); K.tag(x - 170, y, '종소리!', 'yellow', 54)
    if shot == 'G2':
        c = 984 / 1084; m = lambda p: ((p[0] - 450) * c, (p[1] - 80) * c)
        for a in (0.45, 1.15, 1.85, 2.55):
            q = (t - a) / 0.55
            if 0 <= q <= 1: (x0, y0), (x1, y1) = m(track(GOOSE, t)), m(track(MAN, t)); e = q * q * (3 - 2 * q); paper(K, x0 + (x1 - x0) * e, y0 - 40 + (y1 - y0) * e - 45 * math.sin(math.pi * q), 0.95)
            if 0 <= q <= 0.6: x, y = m(track(GOOSE, t)); K.tag(x + 90, y - 90, '꽥!', 'yellow', 66)
