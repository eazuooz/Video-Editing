"""Pictures of lesson 3.1: what a material is, the first material, one material on two objects. Format in early.py, takes in viewport/takes_3_1.py."""
from nodes import *

ZONE = [(2, '3.1 머티리얼의 기본'), (6, '모양과 겉모습'), (9, '여러 물체에 쓰기'), (14, '머티리얼 에디터'), (19, '노드와 핀'), (21, '그래프 다루기'),
        (25, '색 준비하기'), (29, '결과 노드에 잇기'), (33, '레벨에서 쓰기'), (38, '함께 쓰는 머티리얼'), (41, '확인과 정리')]
KIND = {f'3.1-{n}': '5.4 화면' for n in (10, 11, 16, 17, 18, 19, 25, 26, 27)}
ONE = ('3.1-shared', 0, 89)
BALLS = {'Wood': -130, 'Metal': 0, 'Brick': 130}
GREY, RED_, WHITE = 20, 100, 180                                  # frames of 3.1-ball
SQUARE = (.5 - .28125, 0., .5 + .28125, 1.)
APPLY, SAVE = (108, 61, 182, 94), (13, 63, 36, 92)               # 3.1-13
PREVIEW, DETAILS, GRAPH, TOOLS = (0, 96, 250, 389), (0, 392, 250, 686), (256, 96, 1244, 556), (0, 60, 1278, 94)
RGBA, R_PIN, BASE = (231, 83), (231, 113), (486, 76)             # 3.1-22, 3.1-23
PIN = {name: (120, y - 15, 240, y + 15) for name, y in (('base', 88), ('metal', 124), ('rough', 194), ('emit', 258))}
NORMAL = (120, 340, 290, 376)


def word(text, x=300, color='gold', at=-1, y=90):
    return chip(x, y, text, color, at, 42, True)


def done(x, y, at=-1, size=36):
    """3.1-13 is the editor of a finished material (M_Red_04, red sphere); the screen says so while it is shown."""
    return chip(x, y, '다 만들어 둔 머티리얼의 화면', 'gold', at, size, True)


def fall(name, y, text, color, at):
    return chip(*spot('3.1-three', 60, (0, y, 122)), text, color, at, 40, True)


# --- boards -------------------------------------------------------------------------------------

HALF = (60, 90, 930, 690), (990, 90, 1860, 690)
WIDEST = (.5 - .3667 * 1.2, .06, .5 + .3667 * 1.2, .06 + .9)


def two(im, t, starts, j, dt):
    """Shape on the left, surface on the right, both moving."""
    parts = [(HALF[0], [(0, 59), (60, 149), (149, 149), (149, 149)], '모양', '메시 (Mesh)', 0), (HALF[1], [None, None, (150, 299), (299, 299)], '겉모습', '머티리얼 (Material)', 2)]
    for rect, track, title, below, first in parts:
        if j < first:
            continue
        a, b = track[j]
        now_ = j == 3 or (first == 0) == (j < 2)
        play(im, rect, '3.1-boxes', min(b, a + round(dt * 60)), (.5 - .4078, 0., .5 + .4078, 1.), GOLD if now_ else LINE)
        x = (rect[0] + rect[2]) / 2
        base.fit_text(im, x, 746, title, 50, 800, GOLD if now_ else ivory, 'mm')
        if j == 3:
            base.fit_text(im, x, 816, below, 38, 800, SUB, 'mm')


def surface(im, t, starts, j, dt):
    cards(im, t, starts, [(1, '색', '무슨 색으로 보일지', ('3.1-shared', 40), (420, 180, 1500, 960)), (1, '굴곡', '올록볼록한 정도', ('3.1-rock', 330), (660, 330, 1260, 830)),
                          (2, '빛이 비치는 모습', '반짝임과 비치는 풍경', ('3.1-gold', 150), (460, 120, 1460, 960))], top=180)
    tx(im, (960, 96), '머티리얼 (Material)  =  표면을 다루는 에셋', 50, GOLD, 'mm')


def road(im, t, starts, j, dt):
    """Two road meshes, one asphalt. The pair starts in the middle and makes room for the material."""
    q = ramp(t, starts[2], starts[2] + 1.)
    tone = tuple(round(a + (b - a) * q) for a, b in zip((120, 126, 132), (62, 65, 70)))
    line = '#E8D46A' if q > .5 else '#9AA0A6'
    pair = Image.new('RGB', (1180, 660), INK)
    d = ImageDraw.Draw(pair)
    for k, x in enumerate((20, 620)):
        box(pair, (x, 20, x + 540, 550), PANEL, 16)
    d.rectangle((210, 40, 370, 530), fill=tone)
    for y in range(60, 520, 90):
        d.rectangle((282, y, 298, y + 46), fill=line)
    d.pieslice((670 - 440, 530 - 440, 670 + 440, 530 + 440), 270, 360, fill=tone)
    d.pieslice((670 - 240, 530 - 240, 670 + 240, 530 + 240), 270, 360, fill=PANEL)
    for a in range(278, 356, 14):
        u, v = math.radians(a), math.radians(a + 7)
        ln(pair, [(670 + 340 * math.cos(u), 530 + 340 * math.sin(u)), (670 + 340 * math.cos(v), 530 + 340 * math.sin(v))], line, 14)
    for k, x in enumerate((20, 620)):
        on = j == 1 or j == 0 and (k == 0 or dt > .9)
        box(pair, (x, 20, x + 540, 550), None, 16, GOLD if on else LINE, 5 if on else 2)
        tx(pair, (x + 270, 610), ('곧은 도로  메시', '굽은 도로  메시')[k], 42, ivory, 'mm')
    left = round(370 - 300 * q)
    im.paste(pair, (left, 90))
    if j >= 2:
        layer = im.copy()
        for y in (300, 400):
            ln(layer, [(1350, y), (left + 1166, y)], GOLD, 6)
        box(layer, (1360, 180, 1800, 530), PANEL, 16, GOLD, 5)
        circle(layer, 1580, 320, 96, (62, 65, 70), '#8A8F96', 4)
        tx(layer, (1580, 476), '아스팔트', 44, ivory, 'mm')
        tx(layer, (1580, 590), '머티리얼 하나' if j == 3 else '머티리얼', 46, GOLD, 'mm')
        im.paste(Image.blend(im, layer, ramp(t, starts[2] + .4, starts[2] + 1.)))
        if j == 3:
            tx(im, (960, 810), '모양마다 메시는 따로,  겉모습은 함께', 46, GOLD, 'mm')


def travel(im, t, starts, j, dt):
    cards(im, t, starts, [(0, 'M_Rock_Basalt', '머티리얼 파일 하나', ('3.1-rock', 330), (660, 330, 1260, 830)), (1, '다른 레벨', '콘텐츠 드로어에서 끌어다 놓기', ('1.2-cave', 10), None),
                          (3, '다른 프로젝트', '이주 (Migrate)', '1.1-28', None)], top=150)


def icon(im, t, starts, j, dt):
    if j == 2:
        pic = pic_of('3.1-11')
        q = ramp(dt, 0, .5)
        s = .62 * (.6 + .4 * q)
        w, h = round(1953 * s), round(1342 * s)
        small = pic.resize((w, h), LANCZOS)
        im.paste(small, ((W - w) // 2, 24 + round((832 - h) / 2)))
        return
    box(im, (700, 90, 1220, 800), '#2A2C2F', 16, GOLD if j == 0 else LINE, 5)
    pic = pic_of('3.1-11').crop((40, 262, 352, 574)).resize((480, 480), LANCZOS)
    im.paste(pic, (720, 110))
    ImageDraw.Draw(im).rectangle((720, 590, 1200, 602), fill='#4FA36C')
    tx(im, (740, 660), 'M_YamYami', 46, ivory)
    tx(im, (740, 740), '머티리얼', 34, SUB)
    if j == 1:
        tx(im, (1560, 400), '정한 것이', 48, SUB, 'mm')
        tx(im, (1560, 474), '아직 없다', 48, SUB, 'mm')


def parts(im, t, starts, j, dt):
    """A node, its inputs and its output."""
    p = node(im, 660, 210, 600, '노드 (Node)', ('입력 1', '입력 2', '입력 3'), ('출력',), lit=() if j == 0 else ('입력 1', '입력 2', '입력 3') if j == 1 else ('출력',), edge=GOLD if j == 0 else LINE, size=42)
    move = (dt * .7) % 1
    if j == 1:
        for k in range(3):
            y = p[f'입력 {k + 1}'][1]
            wire(im, (300, y), p[f'입력 {k + 1}'], 1, SUB, 5, min(1., move))
        tx(im, (270, p['입력 2'][1]), '받는 값', 44, GOLD, 'rm')
    if j == 2:
        y = p['출력'][1]
        wire(im, p['출력'], (1600, y), 1, SUB, 5, move)
        tx(im, (1640, y), '결과', 44, GOLD)
    label = ('그래프에 놓는 상자', '왼쪽  =  입력 핀', '오른쪽  =  출력 핀')[j]
    tx(im, (960, 640), label, 50, GOLD, 'mm')


def times(im, t, starts, j, dt):
    p = node(im, 700, 230, 520, '곱하기 (Multiply)', ('A', 'B'), (' ',), lit=('A', 'B') if j == 0 else (' ',) if j == 1 else ('A', 'B', ' '), size=42)
    q = min(1., dt / .8)
    for name, value, y in (('A', '3', p['A'][1] - 60), ('B', '2', p['B'][1] + 60)):
        wire(im, (380, y), p[name], 1, SUB, 5, q if j == 0 else None)
        circle(im, 330, y, 48, INK, GOLD if j != 1 else LINE, 5)
        tx(im, (330, y), value, 52, ivory, 'mm')
    if j:
        y = p[' '][1]
        wire(im, p[' '], (1510, y), 1 if j == 2 else q, SUB, 5, q if j == 1 else None)
        circle(im, 1570, y, 56, INK, GOLD, 5)
        tx(im, (1570, y), '6', 56, ivory, 'mm')
    tx(im, (960, 640), ('받을 핀  2개', '내보낼 핀  1개', '핀을 보면 하는 일이 보인다')[j], 50, GOLD, 'mm')


RESULT = ('베이스 컬러', '메탈릭', '러프니스', '노멀')


def flow(im, t, starts, j, dt):
    """The value runs along the cable; the order of placing does not matter."""
    a = node(im, 200, 200, 460, '색 노드', (), (' ',), head='#6A5A22', swatch='#E8261A', lit=(' ',) if j < 3 else (), size=40)
    b = node(im, 1200, 170, 520, 'M_YamYami', RESULT, (), head='#5E5348', lit=('베이스 컬러',) if j == 2 else (), size=40)
    wire(im, a[' '], b['베이스 컬러'], 1, ivory, 7, (dt * .55) % 1 if j != 3 else None, '1, 0, 0')
    if j == 3:
        for (x0, y0, x1, y1), n in ((a['box'], '나중에 놓은 노드'), (b['box'], '먼저 놓은 노드')):
            tx(im, ((x0 + x1) / 2, y1 + 60), n, 40, SUB, 'mm')
        tx(im, (960, 760), '놓은 차례가 아니라,  이어진 선을 따라간다', 50, GOLD, 'mm')
    else:
        tx(im, (960, 700), ('선  =  값이 지나가는 길', '왼쪽에서 만든 값', '결과 노드로 들어간다')[j], 50, GOLD, 'mm')


def four(im, t, starts, j, dt):
    """The pins are those of the engine (UE 5.8, MaterialExpressions.cpp): RGBA, R, G, B, A, RGB with names on a
    Constant4Vector, four pins without names (all, red, green, blue) on a Constant3Vector."""
    names = (('R', '빨강', '#E8261A'), ('G', '초록', '#2FBF4A'), ('B', '파랑', '#2F6BFF'), ('A', '알파', '#8D949B'))
    three_ = j >= 2
    if three_:
        a = node(im, 150, 170, 560, 'Constant3Vector', (), ((' ', ivory), ('  ', '#E8261A'), ('   ', '#2FBF4A'), ('    ', '#2F6BFF')), head='#6A5A22', size=40)
        for name, note in ((' ', '색 전체'), ('  ', '빨강'), ('   ', '초록'), ('    ', '파랑')):
            tx(im, (a[name][0] - 30, a[name][1]), note, 28, SUB, 'rm')
        tx(im, (430, a['box'][3] + 46), '핀에 이름이 없고, 맨 위가 색 전체', 32, SUB, 'mm')
    else:
        a = node(im, 150, 170, 560, 'Constant4Vector', (), (('RGBA', ivory), ('R', '#E8261A'), ('G', '#2FBF4A'), ('B', '#2F6BFF'), ('A', '#8D949B'), ('RGB', ivory)), head='#6A5A22', size=40)
        for name, note in (('RGBA', '색 전체'), ('RGB', '알파를 뺀 색')):
            tx(im, (a[name][0] - 30 - font(31).getlength(name) - 24, a[name][1]), note, 28, SUB, 'rm')
        tx(im, (430, a['box'][3] + 46), '맨 위 핀이 색 전체 (RGBA)', 32, SUB, 'mm')
    for i, (n, ko, c) in enumerate(names):
        y = a['box'][1] + 100 + ROW * i
        shown = i < 2 if j == 0 else i < 4 if j == 1 else i < 3
        q = ramp(dt, .15 * (i % 2), .3 + .15 * (i % 2)) if j == i // 2 and j < 2 else 1
        if not shown and not (three_ and i == 3):
            continue
        x, yy = 960, 200 + 128 * i
        off = three_ and i == 3
        layer = im.copy()
        box(layer, (x, yy, x + 760, yy + 104), PANEL, 14, LINE if off else c, 2 if off else 4)
        tx(layer, (x + 40, yy + 52), n, 52, SUB if off else ivory)
        tx(layer, (x + 150, yy + 52), ko, 46, SUB if off else ivory)
        if not off:
            box(layer, (x + 560, yy + 22, x + 730, yy + 82), c, 8)
        else:
            tx(layer, (x + 645, yy + 52), '빼도 된다', 32, SUB, 'mm')
        im.paste(Image.blend(im, layer, q))
    tx(im, (960, 96), '색만 정할 때는 값 세 개로 충분하다' if j >= 2 else '색 하나  =  값 네 개', 50, GOLD, 'mm')


GX, GY, GS = 60, 130, 1.42


def bench(im, ball, stem='3.1-22', edge=LINE):
    """The graph on the left, the preview sphere on the right."""
    at = paste_at(im, stem, GX, GY, GS)
    play(im, (1250, 130, 1870, 750), '3.1-ball', ball, SQUARE, edge)
    base.fit_text(im, 1560, 800, '미리 보기', 40, 600, SUB, 'mm')
    base.fit_text(im, 628, 800, '그래프', 40, 600, SUB, 'mm')
    return at


def waiting(im, t, starts, j, dt):
    at = bench(im, GREY, edge=GOLD if j == 1 else LINE)
    if j == 0:
        corners(im, at, (150, 68, 256, 99))
    if j >= 2:
        corners(im, at, (74, 43, 251, 250) if j == 2 else (474, 58, 584, 94))
        tx(im, (628, 84), '빨강은 준비됐다' if j == 2 else '어디에 쓸지 아직 안 정했다', 46, GOLD, 'mm')


def join(im, t, starts, j, dt):
    q = ramp(dt, .5, 1.9) if j == 0 else 1.
    at = bench(im, GREY if j == 0 else RED_, edge=GOLD if j == 1 else LINE)
    a, b = at(*RGBA), at(*BASE)
    wire(im, a, b, q, ivory, 6)
    circle(im, *a, 9, ivory)
    if j == 0:
        base.marker(im, (a[0] - 74, a[1] - 24, a[0] + 26, a[1] + 24))
        tx(im, (628, 84), 'RGBA  →  베이스 컬러 (Base Color)', 46, GOLD, 'mm')
        x, y = along(a, b, q)
        circle(im, x, y, 13, GOLD, INK, 3)
    else:
        circle(im, *b, 9, ivory)
    if j == 2:
        for k, name in enumerate(('적용 (Apply)', '저장 (Save)')):
            r = (330 + 330 * k, 54, 640 + 330 * k, 116)
            box(im, r, INK, 12, GOLD, 4)
            tx(im, ((r[0] + r[2]) / 2, 85), name, 38, ivory, 'mm')


def wrong_pin(im, t, starts, j, dt):
    at = bench(im, (RED_, RED_, GREY, WHITE)[j] if j != 2 else RED_ if dt < .5 else WHITE, edge=GOLD if j == 3 else LINE)
    a, b = at(*(RGBA if j == 0 else R_PIN)), at(*BASE)
    if j == 0:
        wire(im, a, b, 1, ivory, 6)
        tx(im, (628, 84), 'RGBA  =  색 전체  (1, 0, 0, 1)', 46, GOLD, 'mm')
    elif j == 1:
        tx(im, (628, 84), 'R  =  빨강의 양  1', 46, '#FF8A80', 'mm')
    else:
        wire(im, a, b, ramp(dt, 0, .5) if j == 2 else 1, '#FF5A4D', 6)
        tx(im, (628, 84), '1  →  1, 1, 1', 50, GOLD, 'mm')
    base.marker(im, (a[0] - 74, a[1] - 20, a[0] + 26, a[1] + 20))


def light(im, t, starts, j, dt):
    """Red light and green light overlap."""
    if j == 0:
        at = paste_at(im, '3.1-33', 80, 170, 1.36)
        corners(im, at, (12, 40, 196, 250))
        tx(im, (662, 100), 'R  1     G  1     B  0', 50, GOLD, 'mm')
        tx(im, (1560, 420), '?', 200, GOLD, 'mm')
        return
    play(im, (80, 130, 1110, 709), '3.1-shared', 300, (.14, .1, .86, .82), GOLD if j == 1 else LINE)
    tx(im, (595, 780), '노란색', 54, '#FFE14A', 'mm')
    if j == 2:
        q = ramp(dt, 0, .9)
        d = Image.new('RGB', (680, 460), (8, 10, 12))
        import numpy as np
        yy, xx = np.mgrid[0:460, 0:680]
        r = 150
        ca, cb = 340 - 190 + 95 * q, 340 + 190 - 95 * q
        arr = np.zeros((460, 680, 3), np.uint8) + 10
        arr[..., 0] = np.where((xx - ca) ** 2 + (yy - 230) ** 2 < r * r, 255, 10)
        arr[..., 1] = np.where((xx - cb) ** 2 + (yy - 230) ** 2 < r * r, 255, 10)
        im.paste(Image.fromarray(arr), (1170, 170))
        ImageDraw.Draw(im).rectangle((1167, 167, 1852, 632), outline=LINE, width=3)
        tx(im, (1510, 700), '빨간빛  +  초록빛  =  노란빛', 42, ivory, 'mm')
        tx(im, (1510, 770), '화면의 색은 빛을 더한 것', 36, SUB, 'mm')


def apart(im, t, starts, j, dt):
    """Same colour, two materials."""
    if j < 2:
        i = min(419, 390 + round(dt * 60)) if j == 0 else min(500, 420 + round(dt * 60))
        play(im, (0, 0, 1920, 914), '3.1-shared', i, (0, 83 / 1080, 1, 997 / 1080), None)
        return
    for k, (name, c) in enumerate((('M_YamYami', '#2FBF4A'), ('M_Other', '#2FBF4A' if j == 2 else '#2FBF4A'))):
        x = 250 + 760 * k
        c = ('#E8261A' if k == 0 and j == 3 else '#E8261A') if j == 2 or k == 1 else '#2F6BFF'
        box(im, (x, 150, x + 660, 660), PANEL, 16, LINE, 2)
        circle(im, x + 330, 350, 140, c)
        circle(im, x + 285, 300, 34, tuple(min(255, v + 90) for v in ImageColor(c)))
        tx(im, (x + 330, 570), name, 52, GOLD, 'mm')
    tx(im, (960, 750), '색은 같아 보여도 이름이 다르다' if j == 2 else '한쪽을 바꿔도 다른 쪽은 그대로', 50, ivory, 'mm')


def ImageColor(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def recap(im, t, starts, j, dt):
    if j == 0:
        cards(im, t, starts, [(0, '모양', '메시', ('3.1-boxes', 120), (380, 100, 1540, 980)), (0, '겉모습', '머티리얼', ('3.1-boxes', 280), (380, 100, 1540, 980))], size=(820, 540), top=90)
    elif j < 3:
        a = node(im, 200, 230, 460, '색 노드', (), (' ',), head='#6A5A22', swatch='#E8261A', lit=(' ',), edge=GOLD if j == 1 else LINE, size=40)
        b = node(im, 860, 200, 460, 'M_YamYami', RESULT, (), head='#5E5348', lit=('베이스 컬러',) if j == 2 else (), size=40)
        if j == 2:
            wire(im, a[' '], b['베이스 컬러'], ramp(dt, 0, .8), ivory, 7)
        play(im, (1430, 230, 1860, 660), '3.1-ball', GREY if j == 1 or dt < .8 else RED_, SQUARE, LINE)
        tx(im, (960, 740), '색을 준비한다' if j == 1 else '결과 노드에 이어야 보인다', 50, GOLD, 'mm')
    else:
        cards(im, t, starts, [(3, '금속', '메탈릭', ('3.1-gold', 60), (460, 120, 1460, 960)), (3, '유리', '투명한 정도', ('3.1-glass', 60), (460, 120, 1460, 960))], size=(820, 540), top=90)


CUBE_BUTTON = (137, 104, 160, 128)                               # 3.1-13: Sphere, Cylinder, Plane, Cube above the preview


def trial(im, t, starts, j, dt):
    """The editor's own preview on the left, the level on the right. No capture shows a cube in the preview:
    the cube under the real row of buttons is a take of the stage, and the step says so."""
    s, x0, y0 = 2.4, 150, 96
    at = paste_at(im, '3.1-13', x0, y0, s, crop=(0, 96, 254, 390), edge=GOLD if j == 0 else LINE)
    w, low = round(254 * s), y0 + round(294 * s)
    swap = 0. if j == 0 else ramp(dt, .8, 1.2) if j == 1 else 1.
    if swap > 0:
        top = round(at(0, 131)[1])
        cube = pic_of(('3.1-boxes', 280)).resize((w, low - top), LANCZOS, box=(960 - 392, 140, 960 + 392, 940))
        layer = im.copy()
        layer.paste(cube, (x0, top))
        box(layer, (x0, low - 58, x0 + w, low), '#0E1318', 0)
        tx(layer, (x0 + w / 2, low - 29), '큐브로 바꾼 모습  ·  재현', 30, SUB, 'mm')
        im.paste(Image.blend(im, layer, swap))
    base.fit_text(im, x0 + w / 2, low + 50, '미리 보기  ·  머티리얼 에디터', 38, 700, GOLD if j < 2 else SUB, 'mm')
    if j == 0:
        tx(im, (1360, 400), '미리 보기의 구', 54, ivory, 'mm')
        tx(im, (1360, 486), '시험용', 54, GOLD, 'mm')
        return
    play(im, (880, 200, 1840, 740), '3.1-shared', 30, color=GOLD if j == 2 else LINE)
    base.fit_text(im, 1360, 794, '레벨  ·  물체의 모양은 그대로' if j == 2 else '레벨', 38, 900, GOLD if j == 2 else SUB, 'mm')
    if j == 1:
        draw_over(im, [chip(x0 + w + 150, round(at(0, 116)[1]), '큐브 단추', 'gold', .3, 36, True)], dt, None)
        return tuple(round(v) for v in (*at(*CUBE_BUTTON[:2]), *at(*CUBE_BUTTON[2:])))


def detail(im, t, starts, j, dt):
    """The colour node and a drawn Details panel: closed, opened with the arrow, then the four numbers.
    The numbers on the card are those of the node's title in the capture beside it (3.1-15: 0,0,0,1; 3.1-22: 1,0,0,1)."""
    red = j > 3 or j == 3 and dt > .35
    at = paste_at(im, '3.1-22' if red else '3.1-15', 70, 130, 2.9, crop=(56, 26, 270, 262))
    base.fit_text(im, 380, 862, '그래프  ·  고른 노드', 36, 600, SUB, 'mm')
    open_ = 0. if j == 0 else ramp(dt, 1.1, 1.45) if j == 1 else 1.
    x, y, w, row = 900, 130, 930, 92
    h = 190 + round(row * 4 * open_) + 26
    box(im, (x + 10, y + 12, x + w + 10, y + h + 12), '#07090B', 14)
    box(im, (x, y, x + w, y + h), '#22272C', 14, GOLD if j == 0 and dt > .9 else '#56656E', 3)
    tx(im, (x + 34, y + 44), '디테일 (Details)', 38, ivory)
    ln(im, [(x + 2, y + 84), (x + w - 2, y + 84)], '#3E4F59', 2)
    cy = y + 84 + 53
    ax = x + 58
    if open_ < .5:
        ImageDraw.Draw(im).polygon([(ax - 11, cy - 15), (ax + 13, cy), (ax - 11, cy + 15)], fill=ivory)
    else:
        ImageDraw.Draw(im).polygon([(ax - 15, cy - 10), (ax + 15, cy - 10), (ax, cy + 14)], fill=ivory)
    tx(im, (x + 100, cy), 'Constant', 38, ivory)
    box(im, (x + 420, cy - 26, x + 820, cy + 26), '#F01208' if red else '#050505', 8, '#56656E', 2)
    marked = None
    values = ('1.0' if red else '0.0', '0.0', '0.0', '1.0')
    if open_ > 0:
        layer = im.copy()
        for i, (name, value) in enumerate(zip('RGBA', values)):
            ry = y + 190 + row * i + row // 2 - 8
            tx(layer, (x + 140, ry), name, 40, ivory)
            box(layer, (x + 420, ry - 32, x + 820, ry + 32), '#0F0F0F', 8, '#56656E', 2)
            tx(layer, (x + 444, ry), value, 38, ivory)
        if j == 5:
            tx(layer, (x + w / 2, y + h + 66), 'A (알파)는 1 그대로  ·  낮춰도 이것만으로는 투명해지지 않는다', 32, GOLD, 'mm')
        im.paste(Image.blend(im, layer, open_))
        rows_ = lambda a, b: (x + 110, y + 190 + row * a - 2, x + 850, y + 190 + row * (b + 1) - 14)
        if j == 2:
            marked = rows_(0, 3)
        elif j == 3:
            marked = rows_(0, 0) if dt < 1.15 else rows_(1, 3)
        elif j > 3:
            marked = rows_(3, 3)
    if j == 0:
        (a, b), (c, d) = at(72, 41), at(253, 252)
        return tuple(round(v) for v in (a, b, c, d))
    if j == 1 and open_ < 1:
        return ax - 34, cy - 34, ax + 34, cy + 34
    return marked


TILE = (1118, 637, 1312, 722)                                    # 3.1-25: M_YamYami while it is dragged
FACE = (1017, 509)                                               # 3.1-slot: middle of the cube's large side


def drop(im, t, starts, j, dt):
    """From the Content Drawer onto the cube of the next shot. Nobody filmed the drag: the tile is the one of the
    old capture, moved over the take, and the step says that the picture is put together."""
    if j == 0:
        at = paste_at(im, '3.1-25', 5, 2, 1.8, crop=(390, 1083, 1451, 1588))
        (a, b), (c, d) = at(798, 1420), at(938, 1586)
        draw_over(im, [chip(round((a + c) / 2), round(b) - 52, 'M_YamYami', 'gold', .5, 36, True)], dt, None)
        return tuple(round(v) for v in (a, b, c, d))
    index = 40 if j == 1 else min(149, 60 + round(dt * 60)) if j == 2 else 149
    play(im, (0, 0, W, EDGE), '3.1-slot', index, (0, 83 / 1080, 1, 997 / 1080), None)
    if j == 1:
        q = ramp(dt, .35, 1.75)
        q = q * q * (3 - 2 * q)
        x, y = 300 + (FACE[0] - 300) * q, 800 + (FACE[1] - 800) * q
        tile = pic_of('3.1-25').resize((368, 162), LANCZOS, box=TILE)
        im.paste(tile, (round(x) - 184, round(y) - 81))
        ImageDraw.Draw(im).rectangle((round(x) - 186, round(y) - 83, round(x) + 185, round(y) + 82), outline='#0A0C0E', width=3)
        base.pointer(im, (x + 96, y + 34))
        draw_mouse(im, dict(x=150, y=170, press='L' if q < 1 else ''))
        if q >= 1:
            draw_over(im, [chip(FACE[0], FACE[1] - 150, '큐브의 면 위에서 놓는다', 'gold', 0., 38, True)], dt - 1.75, None)
            return round(x) - 196, round(y) - 93, round(x) + 196, round(y) + 93


# --- scenes -------------------------------------------------------------------------------------

BOTTOM = (0, 1000, 966, 1460)
EDITOR = (0, 40, 1280, 650)                                      # 3.1-13
NAME = (60, 30, 360, 180)                                        # 3.1-12: the title of the result node
TAKE = 'UE 5.8  실습 재현'
MENU = (0, 250, 700, 583)
FIND = (560, 90, 1139, 366)
CUBE_ = (-55, -55, 0), (55, 55, 104)
TOP3 = (0, 30, 485, 261)
SCENES = {
    1: dict(take='3.1-three', track=[(0, 60), (60, 120), (120, 170), (170, 359)], steps=[
        S(0, '크기도 모양도 같은 구'), S(1, '나무, 금속', over=[fall('Wood', -130, '나무', 'gold', .3), fall('Metal', 0, '금속', 'blue', 1.1)]),
        S(2, '벽돌', over=[fall('Wood', -130, '나무', 'gold', -1), fall('Metal', 0, '금속', 'blue', -1), fall('Brick', 130, '벽돌', 'red', .1)]), S(3, '무엇이 다를까?')]),
    2: [S(0, '3.1 머티리얼의 기본', pic=('3.1-three', 120, 359)), S(1, '물체의 겉모습', pic=('3.1-three', 200, 359)), S(2, '머티리얼 (Material)', '직접 만들어 보기', pic=('3.1-three', 280, 359)), S(3, '구와 큐브를 빨갛게', pic=ONE)],
    3: dict(board=two, steps=[S(0, '모서리가 둥근 상자가 필요하면'), S(1, '모양을 바꾼다'), S(2, '빨간 상자가 필요하면', '겉만 칠한다'), S(3, '모양은 메시, 겉모습은 머티리얼')]),
    4: dict(board=surface, steps=[S(0, '머티리얼 (Material)', '표면을 다루는 에셋'), S(1, '색과 굴곡'), S(2, '빛이 비치는 모습')]),
    5: dict(take='3.1-gold', track=[(0, 60), (60, 130), (130, 200), (200, 299)], steps=[
        S(0, '금색 구'), S(1, '정한 색은 하나'), S(2, '밝은 곳과 어두운 곳', over=[chip(*spot('3.1-gold', 165, (0, 0, 122)), '밝은 곳', 'gold', .1, 40, True), chip(*spot('3.1-gold', 165, (0, 0, 6)), '어두운 곳', 'blue', .8, 40, True)]),
        S(3, '하늘과 바닥이 비친 것', over=[chip(*spot('3.1-gold', 230, (0, 0, 122)), '하늘이 비친 곳', 'gold', .1, 40, True), chip(*spot('3.1-gold', 230, (0, 0, 6)), '바닥이 비친 곳', 'blue', .8, 40, True)])]),
    6: dict(take='3.1-glass', track=[(0, 120), (120, 299)], steps=[S(0, '유리', '색만으로는 모자라다'), S(1, '뒤쪽이 얼마나 보일까', '투명한 정도')]),
    7: dict(board=road, steps=[S(0, '곧은 도로와 굽은 도로'), S(1, '모양이 다르면 메시도 따로'), S(2, '똑같은 아스팔트'), S(3, '머티리얼은 하나')]),
    8: dict(take='3.1-rock', track=[(0, 49), (50, 214), (215, 290), (290, 394)], steps=[
        S(0, 'StarterContent  →  Materials', 'M_Rock_Basalt'), S(1, '같은 돌을 차례로 입히기', over=[word('M_Rock_Basalt', 330)]), S(2, '모서리와 그림자는 그대로'), S(3, '겉만 돌로 바뀐다')]),
    9: dict(board=travel, steps=[S(0, '머티리얼도 파일'), S(1, '다른 레벨에서도'), S(2, '이주 (Migrate)', '첫 시간에 해 본 것'), S(3, '다른 프로젝트로')]),
    10: [S(0, '머티리얼 만들기', pic='3.1-10', view=(0, 730, 1399, 1396)), S(1, '콘텐츠 드로어', focus=(2, 1032, 1390, 1360), pic='3.1-10', view=(0, 730, 1399, 1396)),
         S(2, '추가  →  머티리얼', '+ Add  →  Material', (26, 326, 170, 369), pic='3.1-10', view=MENU), S(3, '이름  M_YamYami', pic='3.1-10', view=BOTTOM, over=[dialog(1050, 90, 700, '새 머티리얼', [('M_YamYami', 'item')], mark=0, at=.1)])],
    11: dict(board=icon, steps=[S(0, '새 머티리얼', '어두운 회색'), S(1, '아직 정한 것이 없다'), S(2, '더블 클릭', '머티리얼 에디터가 열린다')]),
    12: [S(0, '머티리얼 에디터', '다 만들어 둔 머티리얼의 화면', pic='3.1-13', view=EDITOR, over=[done(1540, 250, .5)]),
         S(2, '이름이 다르고, 구도 벌써 빨갛다', pic='3.1-13', view=EDITOR, over=[done(1540, 250), frame((384, 104, 484, 132), 'gold', .1), frame((16, 150, 240, 372), 'gold', 1.1)]),
         S(3, '네 곳만 보기', pic='3.1-13', view=EDITOR, over=[done(1540, 250)]),
         S(4, '툴바와 미리 보기', view=EDITOR, pic='3.1-13', over=[done(1540, 250), frame(TOOLS, 'gold', .1), frame(PREVIEW, 'blue', 1.)]),
         S(5, '디테일', focus=(0, 392, 250, 646), pic='3.1-13', view=EDITOR, over=[done(1540, 250)]),
         S(5, '그래프', focus=GRAPH, pic='3.1-13', view=EDITOR, late=1.5, over=[done(1540, 250), chip(700, 579, '노란 글은 오류가 아닙니다', 'sub', .8, 30)])],
    13: [S(0, '적용과 저장', focus=(0, 60, 616, 94), pic='3.1-13', view=(0, 20, 620, 315), over=[done(1180, 830, size=34)]), S(1, '적용 (Apply)', '바꾼 내용을 레벨에 반영', APPLY, pic='3.1-13', view=(0, 20, 560, 287), over=[done(1180, 830, size=34)]),
         S(2, '저장 (Save)', '파일로 남기기  ·  Ctrl + S', SAVE, pic='3.1-13', view=(0, 20, 560, 287), over=[done(1180, 830, size=34)])],
    14: dict(board=trial, steps=[S(0, '미리 보기는 시험용', kind='에디터 안내'), S(1, '돌려 보거나 큐브로 바꿔도', '위쪽 도형 단추', kind=REMADE), S(2, '레벨의 물체는 그대로', kind=REMADE)]),
    15: dict(board=parts, steps=[S(0, '노드 (Node)'), S(1, '왼쪽 핀', '값을 받는다'), S(2, '오른쪽 핀', '결과를 내보낸다')]),
    16: dict(board=times, steps=[S(0, '받을 핀 두 개'), S(1, '내보낼 핀 하나'), S(2, '무엇을 넣고 무엇을 꺼낼까')]),
    17: [S(0, '처음부터 있던 노드', pic='3.1-12', view=(0, 20, 485, 420)), S(1, '오른쪽 핀이 없다', focus=(236, 50, 300, 415), pic='3.1-12', view=(0, 20, 485, 420)), S(2, '모든 값을 받아서', focus=(112, 72, 236, 415), pic='3.1-12', view=(0, 20, 485, 420)),
         S(3, '표면을 그리는 마지막 노드', pic='3.1-12', view=(0, 20, 485, 420)), S(4, '결과 노드', focus=(108, 44, 299, 412), pic='3.1-12', view=(0, 20, 485, 420)),
         S(5, '맨 위에 적힌 것은 머티리얼 이름', focus=(110, 46, 297, 76), pic='3.1-12', view=NAME, over=[chip(1500, 224, '머티리얼 이름', 'gold', .5, 38, True)]),
         S(6, '이름은 강의 화면과 달라도 된다', '강의 화면: M_YamYami_01, M_Red_30 …', (110, 46, 297, 76), pic='3.1-12', view=NAME, over=[chip(1500, 224, '내 화면에는 내가 지은 이름', 'gold', .1, 38, True)])],
    18: [S(0, '베이스 컬러 (Base Color)', '기본 색', PIN['base'], pic='3.1-12', view=TOP3), S(1, '메탈릭, 러프니스', '금속성, 거칠기', pic='3.1-12', view=TOP3, over=[frame(PIN['metal'], 'gold', .1), frame(PIN['rough'], 'gold', .7)]),
         S(2, '노멀 (Normal)', '표면의 방향', NORMAL, pic='3.1-12', view=(0, 200, 485, 431)), S(3, '이미시브 컬러 (Emissive Color)', '스스로 내는 빛', PIN['emit'], pic='3.1-12', view=(0, 130, 485, 361)), S(4, '오늘은 베이스 컬러만', focus=PIN['base'], pic='3.1-12', view=TOP3)],
    19: dict(board=flow, steps=[S(0, '선은 값이 지나가는 길'), S(1, '왼쪽에서 만든 값'), S(2, '결과 노드로'), S(3, '놓은 차례와는 상관없다')]),
    20: [S(0, '오른쪽 버튼 누른 채 끌기', '그래프 이동', pic='3.1-15', view=(60, 0, 800, 352), over=[mouse(1700, 640, 'R')]), S(1, '휠', '크게, 작게', pic='3.1-15', view=(200, 20, 690, 253), over=[mouse(1700, 640, 'wheel')]),
         S(2, '왼쪽 버튼으로 노드 옮기기', focus=(74, 43, 251, 250), pic='3.1-15', view=(0, 0, 740, 352), over=[mouse(1700, 640, 'L')])],
    21: [S(0, '노드 여러 개 고르기', pic='3.1-22', view=(0, 0, 790, 376)), S(1, '빈 곳에서 끌어 네모로 묶기', pic='3.1-22', view=(0, 0, 790, 376), over=[frame((56, 26, 670, 372), 'gold', .1), mouse(1700, 640, 'L')]),
         S(2, 'Ctrl  +  클릭', '하나씩 더하기', pic='3.1-22', view=(0, 0, 790, 376), over=[key(960, 800, 'Ctrl', .1), frame((72, 41, 253, 252), 'gold', .1), frame((466, 26, 654, 372), 'gold', .7)])],
    22: [S(0, '빨간색 준비하기', pic='3.1-12', view=(0, 20, 485, 251)), S(1, '빈 곳을 오른쪽 클릭', '노드 목록이 열린다', pic='3.1-16', view=(430, 80, 1139, 418)),
         S(2, 'Constant4Vector', 'Vectors 아래에 있다  ·  이름을 검색해도 된다', (662, 549, 1130, 576), pic='3.1-16', view=(430, 322, 1139, 660), over=[]), S(3, '값 네 개를 하나로 묶는 노드', focus=(74, 43, 251, 250), pic='3.1-15', view=(0, 0, 740, 352))],
    23: dict(board=four, steps=[S(0, '빨강, 초록'), S(1, '파랑, 알파'), S(2, '색만 정할 때는'), S(3, 'Constant3Vector', '값이 세 개')]),
    24: dict(board=detail, steps=[S(0, '노드를 고르고 디테일에서', kind=REMADE), S(1, 'Constant 옆의 화살표', '눌러서 펼치기', kind=REMADE), S(2, 'R, G, B, A 칸', kind=REMADE),
                                  S(3, 'R  1,   G와 B  0,   A  1', kind=REMADE), S(4, 'A  =  알파', kind=REMADE), S(5, '알파만 낮춰서는 투명해지지 않는다', kind=REMADE)]),
    25: [S(0, '숫자 대신 눈으로', pic='3.1-22', view=(40, 0, 640, 286)), S(1, '색 칸 더블 클릭', focus=(156, 72, 179, 95), pic='3.1-22', view=(40, 0, 440, 190), over=[mouse(1700, 640, 'L')]),
         S(2, '색 선택 창', '원에서 고르기', (112, 242, 352, 486), pic='3.1-18', view=(74, 140, 644, 570))],
    26: dict(board=waiting, steps=[S(0, '노드의 작은 칸은 빨강'), S(1, '미리 보기는 그대로'), S(2, '색은 준비됐다'), S(3, '어디에 쓸지 안 정했다')]),
    27: dict(board=join, steps=[S(0, '출력 핀을 끌어서 잇기'), S(1, '구가 빨개진다'), S(2, '적용과 저장')]),
    28: dict(board=wrong_pin, steps=[S(0, '맨 위 핀', '색 전체'), S(1, 'R 핀', '빨강의 양만'), S(2, 'R을 베이스 컬러에 이으면'), S(3, '세 값이 모두 1', '하얀색')]),
    29: [S(0, '색이 안 나온다면', '선부터 보기', pic='3.1-24', view=(150, 0, 650, 238)), S(1, '왼쪽 끝', '맨 위 핀 (RGBA)', (222, 64, 266, 88), pic='3.1-24', view=(140, 20, 480, 182)), S(2, '오른쪽 끝', '베이스 컬러 (Base Color)', (418, 58, 510, 82), pic='3.1-24', view=(230, 20, 570, 182))],
    30: dict(board=drop, steps=[S(0, '레벨로 돌아가기', '콘텐츠 드로어', kind='5.4 화면'), S(1, '큐브 위로 끌어다 놓기', kind=REMADE), S(2, '큐브가 빨개진다', kind=TAKE), S(3, '모양과 크기는 그대로', kind=TAKE)]),
    31: [S(0, '디테일의 머티리얼', pic=('3.1-slot', 100), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_YamYami', 'item')], at=.1)], kind=REMADE),
         S(1, '엘리먼트 0', 'M_YamYami', pic=('3.1-slot', 100), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_YamYami', 'item')], mark=1, at=-1)], kind=REMADE),
         S(2, '여기서 다른 머티리얼로', pic=('3.1-slot', 100), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_YamYami', 'item'), ('M_Rock_Basalt', 'item'), ('M_Wood_Oak', 'item')], mark=1, at=-1)], kind=REMADE)],
    32: [S(0, '같은 빨강, 다른 밝기', pic=('3.1-boxes', 280), kind=TAKE),
         S(1, '햇빛을 비스듬히 받는 면', '더 어둡게 보인다', pic=('3.1-boxes', 280), kind=TAKE, over=[chip(*spot('3.1-boxes', 280, (0, 0, 100)), '밝은 면', 'gold', .1, 38, True), chip(*spot('3.1-boxes', 280, (-50, 0, 58)), '어두운 면', 'blue', .8, 38, True), chip(*spot('3.1-boxes', 280, (-50, 0, 40)), '햇빛을 비스듬히 받는다', 'sub', 1.3, 30, True)]),
         S(3, '정말 같은 색일까', pic='3.1-23', view=(40, 0, 640, 286)), S(3, '그래프의 값으로 확인', '1, 0, 0, 1', (78, 45, 170, 66), pic='3.1-23', view=(40, 0, 440, 190), late=1.3)],
    33: [S(0, '나무 고르기', 'M_Wood_Oak', pic=('3.1-slot', 120, 200), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_Wood_Oak', 'item')], mark=1, at=.3)], kind=REMADE),
         S(1, '겉만 나무로', '크기와 위치는 그대로', pic=('3.1-slot', 200), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_Wood_Oak', 'item')], at=-1)], kind=REMADE),
         S(2, '되돌리기 화살표', pic=('3.1-slot', 200), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     M_Wood_Oak   ←', 'item')], mark=1, at=-1)], kind=REMADE),
         S(3, '메시에 원래 있던 머티리얼로', pic=('3.1-slot', 230, 320), over=[dialog(1200, 90, 640, '큐브  디테일', [('머티리얼', 'text'), ('엘리먼트 0     기본 머티리얼', 'item')], at=.2)], kind=REMADE)],
    34: [S(0, '구와 큐브에 같은 머티리얼', 'M_YamYami', pic=ONE), S(1, 'R을 0으로', pic='3.1-29', view=(0, 0, 640, 305), focus=(14, 40, 194, 66)), S(2, 'G를 1로', '적용', (104, 72, 124, 92), pic='3.1-29', view=(0, 0, 420, 200)),
         S(3, '어느 쪽이 초록이 될까?', pic=('3.1-shared', 60), over=[chip(*spot('3.1-shared', 60, (0, -85, 118)), '구 ?', 'gold', .1, 44, True), chip(*spot('3.1-shared', 60, (0, 85, 120)), '큐브 ?', 'gold', .3, 44, True)])],
    35: [S(0, '둘 다 초록으로', pic=('3.1-shared', 70, 179)), S(1, '머티리얼 하나를 함께 쓴다', pic=('3.1-shared', 150), over=[chip(930, 96, 'M_YamYami  하나', 'gold', .1, 44, True)]), S(2, '레벨에서는 고르지 않았다', pic=('3.1-shared', 150))],
    36: dict(board=apart, steps=[S(0, '한쪽만 바꾸고 싶다면'), S(1, '엘리먼트 0에 다른 머티리얼'), S(2, '색이 같아 보여도'), S(3, '머티리얼이 다르면 따로')]),
    37: [S(0, '파랑만 1', '0, 0, 1, 1', (14, 40, 194, 66), pic='3.1-31', view=(0, 0, 640, 305)), S(1, '밝은 면과 어두운 면은 그 자리', pic=('3.1-shared', 160, 269)), S(2, '바꾼 것은 색, 빛이 아니다', pic=('3.1-shared', 250))],
    38: dict(board=light, steps=[S(0, '빨강과 초록을 함께 1로'), S(1, '노란색'), S(2, '빛을 더한 색')]),
    39: [S(0, '돌 머티리얼 열어 보기', 'M_Rock_Basalt', pic='3.1-35', view=(0, 90, 1280, 700)), S(1, '노드가 훨씬 많다', focus=(258, 130, 500, 326), pic='3.1-35', view=(200, 96, 1010, 482)), S(2, '베이스 컬러에서 시작', focus=(706, 174, 786, 192), pic='3.1-35', view=(380, 110, 910, 362)),
         S(3, '선 하나만 거꾸로', '선은 화면 밖 왼쪽 위로 이어진다', pic='3.1-35', view=(380, 110, 910, 362), over=[arrow((702, 182), (622, 153), 'gold', .1)])],
    40: [S(0, '구와 큐브에 M_YamYami', pic=ONE), S(1, '초록으로', pic=('3.1-shared', 70, 170)), S(2, '구에만 나무', '그다음 파랑으로', pic=('3.1-shared', 380, 500)),
         S(3, '어느 쪽이 파래질까?', pic=('3.1-shared', 490), over=[chip(*spot('3.1-shared', 490, (0, -85, 118)), '구 ?', 'gold', .1, 44, True), chip(*spot('3.1-shared', 490, (0, 85, 120)), '큐브 ?', 'gold', .3, 44, True)])],
    41: dict(board=recap, steps=[S(0, '모양은 메시, 겉모습은 머티리얼'), S(1, '색은 노드에서 준비'), S(2, '결과 노드에 잇기'), S(3, '다음 시간  3.2', '금속과 유리'), S(4, '표면의 성질 바꾸기')]),
}
