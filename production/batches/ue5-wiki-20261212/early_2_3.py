"""Pictures of the scenes added to lesson 2.3: why ready-made things, plants and decals, terms of use, one thing against a whole project,
three things to look at in a sample, menu and main level, the two builds, the tools for Windows, waiting, a full screen.

After the review of 2026-12-31 four finished scenes are drawn here as well, because their words or pictures changed
(the old Bridge window, Add to Project, the new level for the table, Game Default Map), and two scenes are new:
the two shops of the book that are Fab today, and the Visual Studio of the book against the one UE 5.8 takes.
Checked in the installed engine: Fab is the first entry under "Get Content" of the Window menu
(Plugins/Fab/.../FabBrowser.cpp); Config/Windows/Windows_SDK.json names Visual Studio 2022 from 17.8 (and 2026), no 2019.

Films: viewport/takes_2_3.py and the chair, the table and the little game of earlier lessons.
"""
import random

from late_kit import *

RED, BLUE_ = '#FF8A7E', '#7FD8FF'
PATH, WALL = '2.3-path', '2.3-wall'
KINDS = (0, 200, 397, 740)


def flat(im, at, points, color, width=None):
    """A shape on the wall or the floor, given in the level's centimetres."""
    p = [at(q) for q in points]
    if all(p):
        if width:
            ln(im, p, color, width)
        else:
            ImageDraw.Draw(im).polygon([tuple(q) for q in p], fill=color)


def blob(cx, cz, w, h, seed, n=30):
    r = random.Random(seed)
    k = [1 + .22 * (r.random() - .5) for _ in range(n)]
    return [(cx + w * k[i] * math.cos(2 * math.pi * i / n), -14.6, cz + h * k[i] * math.sin(2 * math.pi * i / n)) for i in range(n)]


def stain(im, at, values):
    layer = im.copy()
    flat(layer, at, blob(-190., 205., 95., 56., 3), '#6E5F4C')
    flat(layer, at, blob(-195., 207., 70., 38., 5), '#7D6C57')
    for x, low in ((-240., 85.), (-205., 60.), (-160., 105.)):
        flat(layer, at, [(x - 7, -14.6, 185.), (x + 7, -14.6, 185.), (x + 3, -14.6, low), (x - 3, -14.6, low)], '#6E5F4C')
    im.paste(Image.blend(im, layer, .62))


def crack(im, at, values):
    r, x, z, way = random.Random(8), 120., 262., []
    while z > 45:
        way.append((x, -14.6, z))
        x, z = x + r.uniform(-26., 34.), z - r.uniform(14., 30.)
    flat(im, at, way, '#2B2521', 7)
    for k, side in ((3, 46.), (6, -52.), (8, 40.)):
        a = way[k]
        flat(im, at, [a, (a[0] + side * .6, -14.6, a[2] - 16.), (a[0] + side, -14.6, a[2] - 44.)], '#2B2521', 4)


def arrow_on_floor(im, at, values):
    layer = im.copy()
    flat(layer, at, [(-60., 125., .4), (90., 125., .4), (90., 85., .4), (180., 155., .4), (90., 225., .4), (90., 185., .4), (-60., 185., .4)], '#F4C430')
    im.paste(Image.blend(im, layer, .85))


def eye_of(take, index):
    """From the level to the screen in one picture of a take."""
    state = states_of(take)[index]
    return lambda p: (seen(state, p)[0], seen(state, p)[1] - 83)


def decals(im, t, starts, j):
    """At step 4 the three pictures are laid on, one after the other."""
    if j != 4:
        return
    at = eye_of(WALL, min(299, 90 + max(0, round((t - starts[4]) * 60))))
    for k, draw in enumerate((stain, crack, arrow_on_floor)):
        q = ramp(t, starts[4] + .1 + .75 * k, starts[4] + .45 + .75 * k)
        if q > 0:
            layer = im.copy()
            draw(layer, at, None)
            im.paste(Image.blend(im, layer, q))


def button(im, x, y, words, color=BLUE_, size=44, hot=False):
    w = font(size).getlength(words) + 70
    box(im, (x - w / 2, y - 46, x + w / 2, y + 46), '#1F4E6B' if not hot else '#2E7BA6', 14, color, 6 if hot else 3)
    tx(im, (x, y), words, size, ivory, 'mm')


def product(im, t, starts, j):
    """The page of a product (drawn), the terms on it, and a note of one's own."""
    box(im, (70, 80, 960, 800), '#22272C', 16, '#56656E', 3)
    play(im, (110, 120, 920, 480), '3.2-chair', 30 + round(t * 20) % 60, (.14, .06, .86, .94), LINE)
    tx(im, (120, 540), '의자', 54, ivory)
    tx(im, (900, 540), '무료', 54, GREEN if j == 1 else ivory, 'rm')
    for k, (name, step) in enumerate((('설명', None), ('라이선스', 5), ('지원 버전', None))):
        x = 120 + 275 * k
        on = step == j
        box(im, (x, 610, x + 255, 700), '#2A3136', 10, GOLD if on else LINE, 5 if on else 2)
        tx(im, (x + 127, 655), name, 40, GOLD if on else ivory, 'mm')
    if j == 5:
        base.marker(im, (385, 600, 660, 710))
    if j >= 2:
        for k, (step, words) in enumerate(((3, '팔 게임에 넣어도 되나?'), (4, '만든 사람을 적어야 하나?'))):
            if j >= step:
                y = 170 + 150 * k
                box(im, (1040, y, 1850, y + 116), PANEL, 14, GOLD if j == step else LINE, 5 if j == step else 3)
                tx(im, (1080, y + 58), words, 48, ivory)
        if j == 2:
            tx(im, (1445, 300), '어디까지 쓸 수 있나?', 56, GOLD, 'mm')
    if j >= 6:
        box(im, (1040, 500, 1850, 780), '#F3EBD3', 10, '#B9A877', 3)
        for k, (a, b) in enumerate((('받은 날짜', '2026-12-26'), ('주소', 'fab.com/…'), ('조건', '판매 가능, 이름 적기'))):
            tx(im, (1075, 555 + 82 * k), a, 40, '#6B5A2E'), tx(im, (1310, 555 + 82 * k), b, 42, '#1B1E20')


def two_ways(im, t, starts, j):
    for k, (x0, step, take, a, n, name, words, crop) in enumerate(((60, 1, '1.2-walk', 0, 300, '의자, 재질', '프로젝트에 추가', (.2, .24, .8, .84)), (980, 2, PATH, 0, 389, '완성된 샘플', '프로젝트 생성', (.12, .1, .88, .86)))):
        x1 = x0 + 880
        if j < step:
            box(im, (x0, 80, x1, 520), '#15191C', 10, LINE, 3), tx(im, ((x0 + x1) // 2, 300), '첫째' if not k else '둘째', 64, SUB, 'mm')
            continue
        on = (j == 1) if not k else 2 <= j <= 5
        play(im, (x0, 80, x1, 520), take, a + min(n, round((t - starts[step]) * 60) % (n + 60)), crop, GOLD if on else LINE)
        tx(im, ((x0 + x1) // 2, 574), name, 54, GOLD if on else ivory, 'mm')
        if k and j >= 4:
            tx(im, ((x0 + x1) // 2, 652), '모델 + 규칙 + 설정', 44, SUB, 'mm')
        if not k:
            tx(im, ((x0 + x1) // 2, 652), '지금 프로젝트 안으로', 44, SUB, 'mm')
        elif j < 4:
            tx(im, ((x0 + x1) // 2, 652), '새 폴더에 따로', 44, SUB, 'mm')
        if j >= 6 + k:
            button(im, (x0 + x1) // 2, 770, words, GOLD, 46, j == 6 + k)


def called(im, at, who, words, color=GOLD, up=0.):
    p = at(who)
    if p:
        plate(im, p[0], p[1] - up, words, color, 42)


def kinds(im, at, values):
    for p, w in (((-420., 190., 262.), '기둥'), ((640., 0., 400.), '문'), ((380., 420., 260.), '나무'), ((-65., 0., 90.), '구슬')):
        called(im, at, p, w)


def again(im, at, values):
    for k in range(5):
        for y in (-190., 190.):
            p = at((-420. + 210. * k, y, 262.))
            if p:
                circle(im, p[0], p[1], 27, GOLD, '#101820', 4)
                tx(im, p, str(2 * k + (1 if y > 0 else 2)), 32, '#101820', 'mm')


def shown(im, at, values):
    p = [at((x, 0., 118.)) for x in (-300., -60., 180., 420., 600.)]
    for a, b in zip(p, p[1:]):
        if a and b:
            ln(im, [a, b], '#101820', 20), ln(im, [a, b], GOLD, 11)
    base.shaft(im, p[-2], p[-1], GOLD, 1., 13)
    called(im, at, (180., 0., 118.), '빛나는 구슬을 따라', GOLD, 70)


def menu(im, r, hot=False):
    """A menu: one picture and two buttons."""
    x0, y0, x1, y1 = r
    play(im, r, PATH, 0, (.0, .0, 1., 1.), LINE)
    im.paste(Image.blend(im.crop(r), Image.new('RGB', (x1 - x0, y1 - y0), '#0B1420'), .55), (x0, y0))
    cx, q = (x0 + x1) // 2, (y1 - y0) / 520
    tx(im, (cx, y0 + 130 * q), '나의 게임', round(84 * q), ivory, 'mm')
    button(im, cx, y0 + 280 * q, '시작', GOLD, 48, hot), button(im, cx, y0 + 400 * q, '끝내기', LINE, 48)


def split(im, t, starts, j):
    left, right = (60, 110, 920, 594), (1000, 110, 1860, 594)
    if j >= 4:
        return
    menu(im, left, j == 3)
    tx(im, (490, 690), '메뉴 레벨', 54, GOLD if j < 3 else ivory, 'mm')
    tx(im, (490, 764), '배경 하나와 버튼' if j < 2 else '금방 열린다', 46, SUB, 'mm')
    if j >= 3:
        base.shaft(im, (930, 390), (992, 390), COLORS['gold'], ramp(t, starts[3], starts[3] + .3), 11)
        play(im, right, PATH, min(389, round(max(0, t - starts[3] - .3) * 60)), (0., 0., 1., 1.), GOLD)
        tx(im, (1430, 690), '본편 레벨', 54, GOLD, 'mm'), tx(im, (1430, 764), '시작을 누르면 불러온다', 46, SUB, 'mm')
    else:
        box(im, right, '#15191C', 10, LINE, 3)
        tx(im, (1430, 352), '아직 불러오지 않았다', 46, SUB, 'mm')
        tx(im, (1430, 690), '본편 레벨', 54, SUB, 'mm')


def builds(im, t, starts, j):
    """Development with its log and console, Shipping without them."""
    if j < 1:
        return
    for k, (x0, step, name, sub) in enumerate(((60, 1, 'Development', '문제를 찾는 기능이 있다'), (1000, 4, 'Shipping', '빼고 난 마지막 버전'))):
        r = (x0, 90, x0 + 860, 574)
        if j < step:
            box(im, r, '#15191C', 10, LINE, 3), tx(im, (x0 + 430, 664), name, 58, SUB, 'mm')
            continue
        on = j in ((1, 2, 3, 5) if not k else (4, 6))
        play(im, r, PATH, min(389, 40 + round((t - starts[step]) * 40)), (0., 0., 1., 1.), GOLD if on else LINE)
        if not k and j >= 2:
            lines = ('LogLoad: MainWorld', 'LogInit: Display', 'LogBlueprint: Warning', 'LogTemp: count 3')
            n = len(lines) if j > 3 else min(len(lines), 1 + int((t - starts[2]) / .5))
            box(im, (x0 + 14, 104, x0 + 430, 104 + 44 * n + 16), '#0B0F12', 6)
            for i, w in enumerate(lines[:n]):
                tx(im, (x0 + 30, 134 + 44 * i), w, 30, GOLD if 'Warn' in w else '#B8C6CC')
        if not k and j >= 3:
            box(im, (x0 + 6, 516, x0 + 854, 568), '#0B0F12', 4, GREEN, 3)
            tx(im, (x0 + 26, 542), '>  stat fps', 36, GREEN)
        tx(im, (x0 + 430, 664), name, 58, GOLD if on else ivory, 'mm')
        tx(im, (x0 + 430, 736), sub if j < 5 or k and j < 6 else ('친구와 시험할 때' if not k else '세상에 내놓을 때'), 46, ivory if j >= 5 else SUB, 'mm')


def installer(im, t, starts, j):
    if j < 2:
        box(im, (420, 150, 1500, 650), '#22272C', 14, '#56656E', 3)
        tx(im, (460, 200), '플랫폼  (Platforms)', 42, GOLD)
        for k, name in enumerate(('Windows', 'Android', 'Linux')):
            y = 310 + 110 * k
            box(im, (460, y - 44, 1460, y + 44), '#2A3136', 8, GOLD if not k else LINE, 4 if not k else 2)
            tx(im, (500, y), name, 46, ivory)
        circle(im, 1000, 310, 24, '#E8B02C')
        tx(im, (1000, 310), '!', 40, '#101820', 'mm')
        tx(im, (1040, 310), 'SDK 확인 필요', 42, GOLD)
        return
    if j in (6, 7):
        for k, (name, sub, c) in enumerate((('우리가 만든 것', '블루프린트', BLUE_), ('언리얼', '프로젝트 패키지', GOLD), ('Visual Studio', 'Windows용으로 묶기', GREEN))):
            x = 330 + 630 * k
            box(im, (x - 250, 300, x + 250, 540), PANEL, 16, c, 4)
            tx(im, (x, 380), name, 54, ivory, 'mm'), tx(im, (x, 462), sub, 42, SUB, 'mm')
            if k:
                base.shaft(im, (x - 365, 420), (x - 268, 420), COLORS['gold'], ramp(t, starts[6] + .3 * k, starts[6] + .3 * k + .4), 11)
        tx(im, (960, 680), '코드를 쓰지 않아도  뒤에서 쓰인다', 52, GOLD, 'mm')
        return
    box(im, (260, 90, 1660, 760), '#22272C', 14, '#56656E', 3)
    tx(im, (310, 150), 'Visual Studio 2022  설치 프로그램', 48, GOLD)
    for k, (step, name, sub) in enumerate(((4, 'C++를 사용한 데스크톱 개발', 'Desktop development with C++'), (5, 'C++를 사용한 게임 개발', 'Game development with C++'))):
        y = 330 + 210 * k
        on = j > step or j == step and t > starts[step] + .5
        box(im, (310, y - 84, 1610, y + 84), '#2A3136', 10, GOLD if j == step else LINE, 5 if j == step else 2)
        tick(im, 390, y, on, 34)
        tx(im, (470, y - 24), name, 50, ivory), tx(im, (470, y + 36), sub, 38, SUB)
    if j == 8:
        tx(im, (960, 836), '설치한 뒤에는  에디터를 다시 켠다', 50, GOLD, 'mm')


def convert(im, t, starts, j):
    """What the level uses goes through one by one; the second time the converted files are taken from the shelf."""
    again_ = j >= 6
    u = t - starts[6] if again_ else t - starts[min(2, j)] if j >= 2 else t
    names = (('의자', BLUE_), ('탁자', GOLD), ('나무 무늬', GREEN), ('레벨', '#F06BD0'), ('바닥', BLUE_), ('빛', GOLD))
    pace = .35 if again_ else 1.5
    done = min(len(names), int(u / pace)) if j >= 2 else 0
    box(im, (60, 110, 560, 560), PANEL, 16, LINE, 3), box(im, (1360, 110, 1860, 560), PANEL, 16, GOLD if again_ else LINE, 4 if again_ else 3)
    tx(im, (310, 160), '레벨이 쓰는 자료', 42, SUB, 'mm'), tx(im, (1610, 160), 'Windows가 읽을 모양', 42, SUB, 'mm')
    box(im, (760, 240, 1160, 430), '#2A3136', 18, GOLD, 4)
    tx(im, (960, 335), '하나씩 바꾸기' if not again_ else '다시 쓰기', 48, ivory, 'mm')
    base.shaft(im, (580, 335), (740, 335), COLORS['line'], 1., 9), base.shaft(im, (1180, 335), (1340, 335), COLORS['line'], 1., 9)
    for k, (name, c) in enumerate(names):
        col, row = k % 2, k // 2
        side = 1300 if k < done else 0
        x, y = 90 + 225 * col + side, 215 + 112 * row
        if k == done and j >= 2 and done < len(names):
            q = (u / pace) % 1
            x, y = 90 + 225 * col + (820 - 90 - 225 * col) * min(1, 1.6 * q), y + (450 - y) * min(1, 1.6 * q)
        box(im, (round(x), round(y), round(x) + 210, round(y) + 88), '#15191C', 10, c, 4)
        tx(im, (round(x) + 105, round(y) + 44), name, 38, ivory, 'mm')
    if j < 2:
        tx(im, (960, 660), '생각보다 오래 걸린다' if not j else '처음에는  수십 분', 54, GOLD, 'mm')
    elif j in (4, 5):
        box(im, (360, 590, 1560, 850), '#0B0F12', 10, GOLD if j == 5 else LINE, 4)
        n = int(t / .4)
        for i in range(5):
            tx(im, (400, 622 + 48 * i), f'LogCook: Display: Cooked packages {120 + 37 * (n + i)}', 34, '#B8C6CC' if i < 4 else GREEN)
    elif again_:
        tx(im, (960, 660), '한 번 바꿔 둔 것을 다시 쓴다  =  빠르다', 54, GOLD, 'mm')


def merged(im, t, starts, j):
    """The two shops of the book, both in the Add menu of the old editor, and the one place of today."""
    tx(im, (80, 118), '책  ·  예전 에디터의 추가 메뉴', 40, SUB)
    at = g.paste_at(im, '2.3-01', 80, 170, 3.6, (176, 66, 370, 178))
    if t > starts[0] + .3:
        g.corners(im, at, (180, 111, 366, 153))
    tx(im, (429, 640), '퀵셀 브리지  +  언리얼 마켓플레이스', 42, ivory if j else GOLD, 'mm')
    if j < 1:
        return
    base.shaft(im, (800, 371), (990, 371), COLORS['gold'], ramp(t, starts[1], starts[1] + .4), 13)
    on = j in (1, 2)
    box(im, (1010, 170, 1850, 470), PANEL, 16, GOLD if on else LINE, 5 if on else 3)
    tx(im, (1430, 245), 'Fab', 96, GOLD, 'mm')
    tx(im, (1430, 335), '지금은 한 곳으로 합쳐졌다', 40, SUB, 'mm')
    if j >= 2:
        for k, words in enumerate(('가구 · 재질', '샘플 게임')):
            x = 1230 + 400 * k
            box(im, (x - 170, 378, x + 170, 446), '#2A3136', 10, GOLD if j == 2 else LINE, 3 if j == 2 else 2)
            tx(im, (x, 412), words, 38, ivory, 'mm')


def received(im, t, starts, j):
    """Check, sign in, add to the library, Add to Project: only then are the files in the Content Browser."""
    for k, (name, sub) in enumerate((('받기 전 확인', '가격 · 이용 조건 · 지원 버전'), ('로그인', '에픽게임즈 계정'), ('라이브러리에 추가', '먼저 내 것으로 담기'), ('Add to Project', '프로젝트에 추가'))):
        x0, on, done = 60 + 462 * k, j == k, j > k
        box(im, (x0, 60, x0 + 414, 230), PANEL, 14, GOLD if on else LINE, 5 if on else 2)
        circle(im, x0 + 48, 108, 25, GOLD if on or done else '#2A3136', '#9FB0B8', 2)
        tx(im, (x0 + 48, 107), str(k + 1), 30, '#101820' if on or done else SUB, 'mm')
        base.fit_text(im, x0 + 90, 108, name, 42, 296, GOLD if on else ivory if done else SUB)
        base.fit_text(im, x0 + 30, 180, sub, 32, 360, SUB)
        if k:
            base.shaft(im, (x0 - 46, 145), (x0 - 4, 145), COLORS['gold'] if j >= k else LINE, 1., 7)
    if j < 4:
        box(im, (140, 300, 1780, 793), '#15191C', 12, LINE, 3)
        tx(im, (960, 500), 'Content Browser', 54, SUB, 'mm')
        tx(im, (960, 590), '프로젝트에 추가하기 전에는  파일이 아직 없다', 42, SUB, 'mm')


def versions(im, t, starts, j):
    """The book's Visual Studio 2019 and what UE 5.8 takes (Engine/Config/Windows/Windows_SDK.json of the installed 5.8)."""
    for k, (x0, head, name, first) in enumerate(((110, '책', 'Visual Studio 2019', 1), (1010, '언리얼 엔진 5.8', 'Visual Studio 2022', 3))):
        on = j in (1, 2) if not k else j >= 3
        box(im, (x0, 130, x0 + 800, 590), PANEL if j >= first else '#15191C', 16, GOLD if on else LINE, 5 if on else 3)
        tx(im, (x0 + 400, 210), head, 46, SUB, 'mm')
        if j < first:
            continue
        tx(im, (x0 + 400, 340), name, 68, GOLD if on else SUB, 'mm')
        if not k and j >= 2:
            tx(im, (x0 + 400, 470), '책이 쓰인 때의 엔진 기준', 42, ivory if j == 2 else SUB, 'mm')
        if k:
            tx(im, (x0 + 400, 470), '2022부터 쓸 수 있다  (17.8 이상)', 42, ivory, 'mm')
    if j >= 3:
        base.shaft(im, (922, 360), (998, 360), COLORS['gold'], ramp(t, starts[3], starts[3] + .4), 11)
        tx(im, (960, 690), '엔진 설정에 적힌 가장 낮은 버전   Visual Studio 2022  17.8', 40, SUB, 'mm')
        tx(im, (960, 752), 'UE 5.8 설치 폴더  ·  Engine/Config/Windows/Windows_SDK.json', 30, '#7E8D94', 'mm')
    if j >= 4:
        tick(im, 1090, 210, True, 28, GREEN)
        tx(im, (960, 840), '지금은  Visual Studio 2022를 설치한다', 50, GOLD, 'mm')


FILE_MENU = [('새 레벨  ·  New Level...', 'item'), ('레벨 열기', 'item'), ('현재 레벨 저장', 'item'), ('모두 저장', 'item')]          # as drawn in 2.1; the English name is the one in LevelEditorActions.cpp
NEW_LEVEL = [('기본 레벨  ·  베이직 (Basic)', 'item'), ('빈 레벨 (Empty Level)', 'item')]
TOP, ROOM, MAPS = (0, 0, 560, 262), (300, 105, 1280, 572), (286, 318, 962, 500)

SCENES, ZONE = table('2.3', {
'왜 만들어진 것부터 쓸까': B(stage('3.2-chair', {0: (0, 200)}, until=1), blank(1, until=3), tile(1, 0, 2, '모양 만들기', '메시', until=3), tilefilm(1, 0, 2, '3.2-chair', {1: (240, 479)}, .5, 1.05, .5, until=3), tile(2, 1, 2, '표면 입히기', '머티리얼', until=3), tilefilm(2, 1, 2, '3.2-chair', {2: (0, 200)}, .5, 1.05, .5, until=3), text(2, 960, 850, '며칠이 걸린다', 54, RED, until=3),
    stage('1.2-walk', {3: (60, 300)}, step=3, until=4), stage('2.1-game', {4: (170, 700), 5: (300, 760)}, step=4), tag(3, 960, 90, '만들어진 것을 가져다 놓고', size=46, until=4), tag(4, 960, 90, '재미있는지부터 본다', size=46, until=5), tag(5, 960, 90, '꼭 필요한 것만  우리 것으로', size=46))(
    S(0, '의자를 직접 만들면?'), S(1, '물론 된다', '모양부터'), S(2, '표면까지', '며칠이 걸린다'), S(3, '만들어진 것을', '가져다 놓기'), S(4, '재미있는지부터'), S(5, '꼭 필요한 것만', '나중에 바꾸기')),
'식물과 데칼': B(shot(0, (420, 60), 1.45, '2.3-02', None, KINDS, until=1), mark(0, (478, 610, 790, 660), 1), mark(0, (478, 724, 790, 774), 1), text(0, 1440, 430, '예전 Bridge 창의 목록', 44, SUB, until=1), stage('2.3-strewn', {1: (0, 299)}, step=1, until=3), tag(1, 960, 90, '식물: 여러 개를 뿌려 놓는 모델', size=46, until=3),
    stage(WALL, {2: (0, 0), 3: (0, 90), 4: (90, 299), 5: (200, 299)}, {(5, 6): [stain, crack, arrow_on_floor]}, step=3), decals, tag(3, 960, 90, '데칼: 벽과 바닥에 덧붙이는 그림', size=46, until=5), tag(5, 960, 90, '벽은 그대로,  느낌만 오래되게', size=46))(
    S(0, '목록의 식물과 데칼', '3D Plants, Decals'), S(1, '식물', '여러 개를 뿌려 놓는다'), S(2, '식물은 모델', '데칼은 그림'), S(3, '벽이나 바닥 위에', '덧붙이는 얇은 그림'), S(4, '물 자국 · 금 · 표시'), S(5, '벽을 새로 만들지 않고도'), S(6, '오래된 느낌')),
'이용 조건 읽기': B(product)(
    S(0, '받기 전에', '이용 조건 읽기'), S(1, '무료라고 적혀 있어도'), S(2, '어디까지 쓸 수 있나'), S(3, '팔 게임에 넣어도 되나'), S(4, '만든 사람을 적어야 하나'), S(5, '라이선스 (License)', '상품 페이지'), S(6, '날짜와 주소도 적어 두기')),
'물건 하나와 프로젝트 전체': B(two_ways)(
    S(0, 'Fab에서 받는 두 종류'), S(1, '의자나 재질', '지금 프로젝트에 추가'), S(2, '완성된 샘플', 'Stack O Bot'), S(3, '새 프로젝트로'), S(4, '규칙과 설정까지 들어 있다'), S(5, '섞으면 뒤엉킨다'), S(6, '프로젝트에 추가', 'Add to Project'), S(7, '프로젝트 생성', 'Create Project')),
'샘플에서 볼 세 가지': B(stage(PATH, {0: (0, 200), 1: (200, 200), 2: (0, 0), 3: (0, 0), 4: (0, 389)}, {2: [kinds], 3: [again], 4: [shown]}, until=5), stage('1.2-walk', {5: (0, 300)}, step=5), tag(1, 420, 850, '세 가지만 보기', size=48, until=2), tag(2, 420, 850, '첫째:  어떤 물건으로 채웠나', size=46, until=3), tag(3, 420, 850, '둘째:  같은 물건을 몇 번 썼나', size=46, until=4), tag(4, 420, 850, '셋째:  갈 길을 무엇으로 알리나', size=46, until=5), tag(6, 960, 90, '하나만 골라  우리 방에 따라 하기', size=46))(
    S(0, '남이 만든 게임을 열면'), S(1, '세 가지만 보기'), S(2, '첫째', '장면을 채운 물건'), S(3, '둘째', '같은 물건 다시 쓰기'), S(4, '셋째', '갈 길을 알리는 것'), S(5, '다 이해하지 못해도 괜찮다'), S(6, '하나만 따라 하기')),
'메뉴와 본편을 나누는 까닭': B(split, shot(4, (180, 120), 2.1, '2.3-32', {4: (290, 340, 950, 400), 5: (290, 436, 950, 480)}, (280, 320, 1020, 490)), text(5, 960, 700, '방이 하나뿐이면  두 칸에 같은 레벨', 52, GOLD))(
    S(0, '왜 다른 레벨로 만들까?'), S(1, '메뉴 레벨', '배경 하나와 버튼'), S(2, '그래서 금방 열린다'), S(3, '본편 레벨', '시작을 누르면 불러온다'), S(4, '우리 방은 하나뿐'), S(5, '두 칸에 같은 레벨도 된다')),
'Development와 Shipping': B(shot(0, (170, 200), 2.0, '2.3-35', {0: (4, 660, 460, 688)}, (0, 610, 788, 800), until=1), builds)(
    S(0, 'Build Configuration', 'Shipping도 있다'), S(1, 'Development'), S(2, '문제를 찾는 기능'), S(3, '기록과 명령 창'), S(4, 'Shipping', '그런 것을 뺀 마지막 버전'), S(5, '친구와 시험할 때', 'Development'), S(6, '세상에 내놓을 때', 'Shipping'), S(7, '시험은 Development', '출시는 Shipping')),
'Windows에 필요한 도구': B(installer)(
    S(0, 'SDK가 없다고 나오면'), S(1, 'Windows용으로 만들 때'), S(2, 'Visual Studio 2022', '필요할 수 있다'), S(3, '켤 항목은 두 개'), S(4, 'C++를 사용한 데스크톱 개발'), S(5, 'C++를 사용한 게임 개발'), S(6, '코드를 쓰지 않더라도'), S(7, '언리얼이 뒤에서 쓴다'), S(8, '설치한 뒤에는', '에디터 다시 켜기')),
'기다리는 동안 일어나는 일': B(convert)(
    S(0, '생각보다 오래 걸린다'), S(1, '처음에는 수십 분'), S(2, '레벨이 쓰는 자료를 찾아서'), S(3, 'Windows가 읽을 모양으로'), S(4, '멈춘 것처럼 보여도'), S(5, '로그가 올라오면', '일하고 있다'), S(6, '두 번째부터는'), S(7, '바꿔 둔 것을 다시 쓴다')),
'화면을 꽉 채우면': B(stage('1.2-walk', {0: (0, 503)}, until=4), tag(0, 420, 90, '탁자와 의자를 놓은 우리 방', size=46, until=1), tag(1, 1640, 90, '닫기 버튼이 없다', size=46, until=2), press(3, 850, 760, 'Alt', 4, down=lambda s: s > .3), press(3, 1060, 760, 'F4', 4, down=lambda s: s > .6), text(3, 960, 758, '+', 60, until=4), blank(4),
    panel(4, (560, 230, 1360, 560), GOLD, until=6), text(4, 960, 320, '친구에게', 50, SUB, until=6), text(5, 960, 440, '끄는 방법:   Alt + F4', 60, ivory, until=6), film(6, (300, 60, 1620, 802), '6.3-21', {6: (0, 300)}, (0., 0., 1., 1.)))(
    S(0, '화면 전체를 채운다'), S(1, '닫기 버튼도 없다'), S(2, '아직 메뉴가 없으니까'), S(3, 'Alt + F4', '게임 끄기'), S(4, '친구에게 보낼 때도'), S(5, '끄는 방법 알려 주기'), S(6, '화면에 글자 띄우기', '6장에서')),
'두 창구가 Fab 하나로': B(merged, window(3, (1010, 510, 1850, 860), 'Window  (창 메뉴)  ·  언리얼 엔진 5.8', [('…', SUB), ('GET CONTENT', SUB), 'Fab', ('…', SUB)], {3: 2}))(
    S(0, '책의 두 창구', '퀵셀 브리지  ·  언리얼 마켓플레이스'), S(1, 'Fab', '지금은 한 곳으로 합쳐졌다'), S(2, '가구도 샘플 게임도', 'Fab에서 찾는다'), S(3, 'Window  →  Fab', '창 메뉴에서 Fab 창 열기')),
'Megascans (스캔 에셋 모음)': [
    S(0, '예전 Bridge 창', '위쪽 안내: Megascans는 Fab으로 옮겨졌다', (962, 146, 1512, 192)), S(1, 'Megascans', '실제 물체와 표면을 스캔한 자료', (462, 326, 1986, 760)),
    S(3, '3D Assets', '모양이 있는 입체 모델', (44, 214, 150, 250)), S(3, 'Surfaces', '기존 물체에 입힐 표면', (44, 614, 142, 650), late=1.2),
    S(4, 'Fab에서도 같다', '이름으로 검색  →  종류를 보고 고르기', over=[chip(1190, 762, 'Fab에서도:   이름으로 검색   →   종류를 보고 고르기', at=.2, size=40, screen=True)]),
    S(6, '돌을 검색해도', '어디에 쓸지에 따라 선택이 달라진다')],
'Add to Project (프로젝트에 추가)': B(received, shot(4, (140, 300), 1.39, '2.3-06', {4: (30, 234, 228, 252), (4,): (242, 36, 1176, 380)}, (0, 30, 1180, 385)),
    tag(4, 960, 846, '화면은 StarterContent 예시   ·   받은 모델도 이렇게 폴더와 파일로 보인다', size=34))(
    S(0, '받기 전 확인', '가격 · 이용 조건 · 지원 버전'), S(1, '로그인', '에픽게임즈 계정'), S(2, '라이브러리에 추가', '먼저 내 것으로 담기'), S(3, 'Add to Project', '프로젝트에 추가'),
    S(4, 'Content Browser', '이제 파일이 보인다')),
'미리 보기와 레벨 배치': [
    S(0, 'Static Mesh Editor', '탁자만 보이고 방은 없다', (66, 28, 272, 54)), S(1, '더블 클릭', '모델만 미리 봅니다'),
    S(2, '앞에서 쓰던 방', '의자와 탁자가 이미 놓여 있다', pic=('1.2-walk', 0, 168)),
    S(3, 'File (파일)  →  새 레벨', '레벨 탭으로 돌아가서', (56, 2, 100, 22), pic='2.3-18', view=TOP, over=[dialog(180, 110, 640, '파일', FILE_MENU, mark=0, at=.7)], kind=REMADE),
    S(4, '베이직 (Basic)', '바닥과 조명, 하늘이 있는 빈 방', pic='2.3-18', view=TOP, over=[dialog(460, 200, 1000, '새 레벨', NEW_LEVEL, '생성', mark=0, at=-1)], kind=REMADE),
    S(5, '이름을 붙여 저장', '예: DiningRoom', (12, 62, 42, 90), pic='2.3-18', view=TOP, over=[chip(1450, 600, '레벨 이름 예:   DiningRoom', at=.5, size=40, screen=True)]),
    S(6, 'Content Drawer  →  바닥', '화면은 의자까지 놓은 뒤의 모습', (560, 286, 676, 380), pic='2.3-18', view=ROOM, over=[chip(455, 548, 'Content Drawer의 SM_TableRound', at=.2, size=34), arrow((500, 524), (590, 386), at=.6)])],
'Game Default Map (게임 기본 맵)': [
    S(0, 'Game Default Map', '아래쪽이 게임의 시작 레벨', (300, 430, 940, 478), view=MAPS), S(2, '현재 설정  ·  Entry', '두 칸의 값이 같습니다', (742, 346, 942, 454), view=MAPS),
    S(3, 'Game Default Map', '저장한 레벨로 바꾸기   ·   DiningRoom은 예시 이름', (742, 429, 942, 454), view=MAPS, kind=REMADE,
      over=[field((748, 432, 910, 450), 'DiningRoom', at=.9, pad=6, size=30), chip(640, 512, '예: DiningRoom   ·   여러분이 저장한 레벨 이름을 고르세요', at=1.2, size=36)])],
'책의 2019, 지금의 2022': B(versions)(
    S(0, '책을 함께 본다면'), S(1, '책', 'Visual Studio 2019'), S(2, '책이 쓰인 때의 엔진 기준'), S(3, '언리얼 엔진 5.8', 'Visual Studio 2022부터'), S(4, '2022를 설치')),
}, {'Megascans (스캔 에셋 모음)': 'Quixel Bridge', '식물과 데칼': '연습할 가구 준비하기', '미리 보기와 레벨 배치': 'Static Mesh Editor  →  Level Editor', 'Game Default Map (게임 기본 맵)': 'Project Settings'})
