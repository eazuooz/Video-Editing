"""Pictures of the scenes added to lesson 7.1: the template, three viewpoints, the wide land in pieces, planting, the pawn, practice.

Films: viewport/takes_7_1.py; the run and the jump are the capture 7.1-07. Drawn fields are seen from above.
"""
import random

from late_kit import *

GRASS, SAND, LEAF, LEAF2, STONE = '#4E8F3C', '#A58A6B', '#1F5A2C', '#B9C93A', '#8D9499'


def bush(im, x, y, r=16, color=LEAF):
    circle(im, x, y, r, color, '#0F2A15', 2)
    circle(im, x - r // 4, y - r // 4, max(3, r // 3), {LEAF: '#3E8B45', LEAF2: '#E2EE78', STONE: '#C3CACD'}[color], color, 1)


def spots(rect, n, seed, edge=26):
    r = random.Random(seed)
    return [(r.randint(rect[0] + edge, rect[2] - edge), r.randint(rect[1] + edge, rect[3] - edge)) for _ in range(n)]


def pieces(im, t, starts, j):
    """The land from above as a grid; only the pieces near the player are loaded."""
    if j < 4:
        return
    n, side, x0, y0 = 13, 60, 570, 50
    px = 3.5 + 6 * (.5 - .5 * math.cos((t - starts[4]) * .8))
    py = 6.5
    for i in range(n):
        for k in range(n):
            x, y = x0 + i * side, y0 + k * side
            near = math.hypot(i + .5 - px, k + .5 - py) < 2.6
            on = near if j >= 5 else True
            box(im, (x + 3, y + 3, x + side - 3, y + side - 3), GRASS if on and j >= 5 else '#3D4A3A' if on else '#1C2226', 4, LINE, 2)
    circle(im, round(x0 + px * side), round(y0 + py * side), 15, GOLD, INK, 3)
    base.fit_text(im, 285, 380, '땅 조각', 48, 480, ivory, 'mm')
    if j >= 5:
        base.fit_text(im, 285, 460, '가까운 조각만 불러온다', 44, 500, GREEN, 'mm')
        tx(im, (1640, 420), '●', 44, GOLD, 'mm'), tx(im, (1640, 490), '플레이어', 44, ivory, 'mm')


def ground(x):
    """Height of the drawn land at x (0 .. 1920), as a screen y."""
    return 700 - 330 * math.exp(-((x - 1300) / 190) ** 2) - 150 * math.exp(-((x - 1010) / 150) ** 2) - 18 * math.sin(x / 90)


def height(im, t, starts, j):
    """Moving on the map keeps the height: the camera ends inside the hill or far above the land."""
    if j <= 1:
        box(im, (560, 110, 1360, 790), SAND, 10, LINE, 3)
        for i in range(1, 8):
            ln(im, [(560 + 100 * i, 112), (560 + 100 * i, 788)], '#8E7659', 2), ln(im, [(562, 110 + 85 * i), (1358, 110 + 85 * i)], '#8E7659', 2)
        circle(im, 720, 660, 20, GOLD, INK, 4)
        if j:
            base.shaft(im, (746, 640), (1180, 260), COLORS['gold'], ramp(t, starts[1], starts[1] + .9), 12)
            tx(im, (1610, 400), '방향과 거리', 50, GOLD, 'mm')
        tx(im, (290, 400), '지도 (위에서)', 46, ivory, 'mm')
        return
    points = [(x, ground(x)) for x in range(0, 1921, 12)]
    ImageDraw.Draw(im).polygon([*points, (1920, 913), (0, 913)], fill='#7C6448')
    ln(im, points, GRASS, 14)
    def camera(x, y, color):
        box(im, (round(x - 46), round(y - 28), round(x + 46), round(y + 28)), color, 10, INK, 4)
        ImageDraw.Draw(im).polygon([(x + 46, y - 12), (x + 78, y - 28), (x + 78, y + 28), (x + 46, y + 12)], fill=color, outline=INK)
    if j == 2:
        q = ramp(t, starts[2], starts[2] + 1.4)
        x, y = 380 + (1300 - 380) * q, 560
        base.dashes(im, [(380 + 38 * k, 560) for k in range(25)], ivory)
        camera(x, y, '#F2C230')
        tx(im, (380, 480), '높이는 그대로', 46, GOLD, 'mm')
    elif j == 3:
        camera(1300, 560, '#FF8A7E'), tx(im, (1300, 650), '산속', 50, ivory, 'mm')
    elif j == 4:
        camera(420, 150, '#FF8A7E'), tx(im, (420, 240), '하늘 높이', 50, ivory, 'mm')
    else:
        s = t - starts[5]
        up = j == 5
        y = 560 - 390 * ramp(t, starts[5] + .3, starts[5] + 1.6) if up else 170 + 130 * ramp(t, starts[6], starts[6] + 1.3)
        camera(1300, y, '#7BE36B' if j == 7 else '#F2C230')
        press(5, 330, 200, '마우스 오른쪽')(im, t, starts, j), tx(im, (520, 196), '+', 56, ivory, 'mm')
        press(5, 610, 200, 'E', down=lambda _: j == 5)(im, t, starts, j), press(5, 720, 200, 'Q', down=lambda _: j == 6)(im, t, starts, j)
        base.shaft(im, (610, 330), (610, 266), COLORS['green' if j == 5 else 'line'], 1., 9), base.shaft(im, (720, 266), (720, 330), COLORS['green' if j == 6 else 'line'], 1., 9)
        if j == 7:
            tx(im, (1300, 210), '땅이 보이는 높이', 48, GREEN, 'mm')


def green(im, t, starts, j):
    """One piece turns green, or all of them."""
    n, side, x0, y0 = 6, 116, 110, 100
    q = ramp(t, starts[5], starts[5] + 1.) if j >= 5 else 0
    for i in range(n):
        for k in range(n):
            x, y = x0 + i * side, y0 + k * side
            on = (i, k) == (2, 3) or q > 0 and (i + k) / (2 * n) < q * 1.1
            box(im, (x + 3, y + 3, x + side - 3, y + side - 3), GRASS if on else SAND, 5, GOLD if j == 2 and (i, k) == (2, 3) else '#6F5B44', 6 if j == 2 and (i, k) == (2, 3) else 2)


def field(im, rect, plants, soil=GRASS):
    box(im, rect, soil, 10, LINE, 3)
    for x, y, r, color in plants:
        bush(im, x, y, r, color)


def thick(im, t, starts, j):
    """The same bush, planted close and planted far apart."""
    if j < 4:
        return
    for k, (x, n, words) in enumerate(((80, 230, '빽빽한 숲'), (1000, 26, '듬성한 길'))):
        r = (x, 120, x + 840, 660)
        shown = spots(r, n, 3 + k)
        field(im, r, [(*p, 20, LEAF) for p in shown[:round(n * ramp(t, starts[4], starts[4] + 1.2))]])
        tx(im, (x + 420, 720), words, 48, GOLD if j == 5 else ivory, 'mm')


def ways(im, t, starts, j):
    """Single, paint, fill: three ways to plant."""
    for k, (name, below) in enumerate((('싱글 (Single)', '클릭마다 하나'), ('페인트 (Paint)', '붓처럼 문지른 곳'), ('채우기 (Fill)', '고른 땅 전체'))):
        on = {1: 0, 2: 1, 3: 2, 4: 2, 5: 2, 6: 1}.get(j) == k
        x0 = 70 + 610 * k
        r = (x0, 110, x0 + 560, 600)
        s = t - starts[k + 1] if j > k + 1 or j == k + 1 else -1
        plants = []
        if s > 0:
            if k == 0:
                spot = [(x0 + 130, 420), (x0 + 300, 240), (x0 + 430, 460)]
                plants = [(*p, 26, LEAF) for i, p in enumerate(spot) if s > .3 + .55 * i]
                here = spot[min(2, max(0, int((s - .1) / .55)))]
            elif k == 1:
                q = min(1., s / 1.8)
                path = lambda u: (x0 + 80 + 400 * u, 360 + 110 * math.sin(u * 5.2))
                here = path(q)
                rnd = random.Random(4)
                plants = [(round(path(u)[0] + rnd.uniform(-52, 52)), round(path(u)[1] + rnd.uniform(-52, 52)), 18, LEAF) for u in [i / 34 for i in range(35)] if u <= q]
            else:
                count = round((150 if j == 3 else 330) * min(1., s / 1.2))
                plants = [(x, y, 15, LEAF) for x, y in spots(r, 330, 7)[:count]]
        field(im, r, plants)
        if s > 0 and k < 2 and on:
            if k == 1:
                ImageDraw.Draw(im).ellipse((here[0] - 70, here[1] - 70, here[0] + 70, here[1] + 70), outline='#E9E36B', width=5)
            base.pointer(im, (round(here[0]), round(here[1])))
        if on:
            ImageDraw.Draw(im).rounded_rectangle((r[0] - 6, r[1] - 6, r[2] + 6, r[3] + 6), 14, outline='#FF8A7E' if j in (4, 5) else GOLD, width=7)
        tx(im, (x0 + 280, 650), name, 44, GOLD if on else ivory, 'mm')
        tx(im, (x0 + 280, 710), below, 34, SUB, 'mm')
    if j >= 4:
        base.fit_text(im, 960, 810, {4: '넓은 땅 전체를 채우면', 5: '식물이 너무 많아진다', 6: '오늘은 페인트만'}[j], 52, 1700, GREEN if j == 6 else '#FF8A7E', 'mm')


def nothing(im, t, starts, j):
    """Which kinds are ticked and the two densities decide what the brush leaves behind."""
    two, thin = j in (3, 4, 5), j >= 6
    ticks = (j >= 2 and (j > 2 or t > starts[2] + .5), two and (j > 3 or t > starts[3] + .4) or thin)
    box(im, (70, 70, 830, 470), '#22272C', 14, '#56656E', 3)
    tx(im, (104, 116), '심을 식물', 36, GOLD)
    for k, (name, color) in enumerate((('SM_Bush  (관목)', LEAF), ('작은 풀', LEAF2))):
        y = 180 + 140 * k
        box(im, (100, y, 800, y + 116), PANEL, 10, GOLD if j in (1, 2) and k == 0 or j == 3 else LINE, 4)
        m = (130, y + 32, 182, y + 84)
        box(im, m, '#0D1114', 6, '#9FB0B8', 3)
        if ticks[k]:
            ln(im, [(m[0] + 9, y + 60), (m[0] + 22, y + 74), (m[0] + 44, y + 42)], '#4AA8F0', 8)
        bush(im, 250, y + 58, 28, color)
        tx(im, (310, y + 58), name, 44, ivory)
    if j >= 4:
        for k, (name, low) in enumerate((('브러시의 밀도', j == 6), ('식물의 밀도', j == 7))):
            y = 510 + 150 * k
            box(im, (70, y, 830, y + 126), PANEL, 10, GOLD if j in (4, 5) or low else LINE, 4)
            tx(im, (100, y + 63), name, 42, ivory)
            box(im, (440, y + 45, 790, y + 81), '#0D1114', 6, LINE, 2)
            box(im, (444, y + 49, 444 + round(342 * (.06 if low else .6)), y + 77), '#FF8A7E' if low else GREEN, 4)
    r = (930, 70, 1850, 786)
    full = [(x, y) for x, y in spots(r, 110, 11, 60)]
    if j < 2 or not ticks[0]:
        shown = []
    else:
        q = ramp(t, starts[min(j, 3)] + .5, starts[min(j, 3)] + 1.4) if j <= 3 else 1
        shown = [(x, y, 24 if i % 2 == 0 or not ticks[1] else 15, LEAF if i % 2 == 0 or not ticks[1] else LEAF2) for i, (x, y) in enumerate(full[:4 if thin else 110]) if j >= 3 and i % 2 == 0 or i / 110 < q]
    field(im, r, shown)
    ImageDraw.Draw(im).ellipse((1390 - 250, 428 - 250, 1390 + 250, 428 + 250), outline='#E9E36B', width=5)
    if not shown:
        tx(im, (1390, 428), '?', 150, ivory, 'mm')


def modes(im, t, starts, j):
    """The game mode of the project reaches every level that does not name its own."""
    own = j in (4, 5)
    box(im, (90, 230, 800, 560), PANEL, 16, GOLD if j in (1, 2, 3) else LINE, 5)
    tx(im, (445, 290), '프로젝트 세팅', 50, ivory, 'mm')
    base.fit_text(im, 445, 390, '기본 게임 모드 (Default GameMode)', 38, 660, SUB, 'mm')
    base.fit_text(im, 445, 470, 'BP_ThirdPersonGameMode', 46, 660, GREEN, 'mm')
    for k, (name, y) in enumerate((('Lvl_ThirdPerson', 110), ('새 레벨', 420))):
        box(im, (1130, y, 1830, y + 250), PANEL, 16, GOLD if k and (j == 0 or j >= 4) else LINE, 5)
        tx(im, (1170, y + 52), name, 46, ivory)
        base.fit_text(im, 1170, y + 122, '월드 세팅  →  게임모드 오버라이드', 32, 620, SUB)
        value = '이 레벨만의 게임 모드' if k and own else '비워 둠 (None)'
        base.fit_text(im, 1170, y + 188, value, 42, 620, GOLD if k and own else ivory)
        if j >= 1 and not (k and own):
            base.shaft(im, (816, 395), (1114, y + 125), COLORS['green'], ramp(t, starts[1], starts[1] + .7) if j < 6 or not k else ramp(t, starts[6], starts[6] + .7), 11)
    if own:
        cross(4, 965, 470)(im, t, starts, j)
    base.fit_text(im, 960, 790, {0: '새 레벨에도 왜 캐릭터가 나타날까?', 1: '프로젝트가 정해 둔 값이 있어서', 2: '프로젝트가 정해 둔 값이 있어서', 3: '템플릿이 미리 골라 두었다', 4: '월드 세팅에서 따로 고르면', 5: '이 레벨만 그 값을 쓴다', 6: '비워 두면 프로젝트의 값을 따라간다'}[j], 54, 1760, GOLD, 'mm')


def pawns(im, t, starts, j):
    names_ = (('Pawn', False, False), ('Character', False, False), ('BP_ThirdPersonCharacter', True, True))
    heads = ('몸 (모델)', '입력', '카메라')
    for k, w in enumerate(heads):
        tx(im, (1050 + 300 * k, 130), w, 46, GOLD if j in (1, 2) and k == j - 1 or j == 5 else ivory, 'mm')
    for i, (name, *_) in enumerate(names_):
        y = 200 + 180 * i
        full = i == 2
        box(im, (90, y, 1830, y + 150), PANEL, 14, GOLD if full and j >= 4 or not full and j == 3 else LINE, 5 if full and j >= 4 or not full and j == 3 else 2)
        base.fit_text(im, 130, y + 75, name, 48, 700, ivory)
        for k in range(3):
            if j < (1 if k == 0 else 2) and not full or full and j < 5:
                continue
            x = 1050 + 300 * k
            if full:
                ln(im, [(x - 34, y + 76), (x - 8, y + 104), (x + 40, y + 44)], '#7BE36B', 13)
            else:
                cross(0, x, y + 75, 26)(im, t, starts, j)
    if j == 3:
        tx(im, (960, 790), '나타나도 움직이지 않는다', 54, '#FF8A7E', 'mm')


def stroll(im, t, starts, j):
    """Practice: start at the far end, walk back to the gate, plant where it is dull."""
    r = (90, 90, 1830, 740)
    way = lambda u: (230 + 1460 * u, 420 + 150 * math.sin(u * 6.6))
    keep = [(x, y) for x, y in spots(r, 210, 21, 34) if all(math.hypot(x - way(u / 60)[0], y - way(u / 60)[1]) > 62 for u in range(61))]
    dull = lambda x: 760 < x < 1180
    old = [(x, y, 20, LEAF if i % 4 else STONE) for i, (x, y) in enumerate(keep) if not dull(x)]
    new = [(x, y, 20, LEAF if i % 3 else STONE) for i, (x, y) in enumerate(keep) if dull(x)]
    grown = 0 if j < 4 else ramp(t, starts[4], starts[4] + 1.8)
    box(im, r, GRASS, 12, LINE, 3)
    ln(im, [way(u / 60) for u in range(61)], '#C2A878', 66)
    for x, y, a, c in old + new[:round(len(new) * grown)]:
        bush(im, x, y, a, c)
    gx, gy = way(0)
    for d in (-52, 52):
        box(im, (round(gx - 14), round(gy + d - 14), round(gx + 14), round(gy + d + 14)), ivory, 4, INK, 3)
    tx(im, (round(gx), round(gy) + 108), '입구', 40, ivory, 'mm')
    u = ramp(t, starts[1], starts[1] + 1.5) if j == 1 else 1 if j > 1 else 0
    if j >= 2:
        back = min(1., (t - starts[2]) / 6.5)
        x, y = way(1 - back)
        circle(im, round(x), round(y), 22, GOLD, INK, 4)
    x, y = way(u)
    ln(im, [(x, y), (x, y - 74)], ivory, 7)
    ImageDraw.Draw(im).polygon([(x, y - 76), (x + 58, y - 56), (x, y - 36)], fill='#4AA8F0', outline=INK)
    if j in (3, 4):
        ImageDraw.Draw(im).rounded_rectangle((770, 110, 1170, 720), 20, outline=GOLD, width=6)
        tx(im, (970, 160), '심심한 곳' if j == 3 else '더 심기', 46, ivory, 'mm')
    tx(im, (960, 810), '오늘의 과제', 50, GOLD, 'mm')


PLANTING = list_((1040, 110, 1850, 625), [(2, '얼마나 많이', '밀도'), (2, '얼마나 띄워서', '간격'), (2, '어떤 크기로', '크기')])
HOW = lambda im, t, starts, j: PLANTING(im, t, starts, j) if j < 4 else None
FIG, HERO = '7.1-07', '7.1-views'
LAND = dict(pic='7.1-10', view=(300, 110, 930, 505))

SCENES, ZONE = table('7.1', {
'왜 템플릿부터 쓸까': B(text(0, 960, 430, '캐릭터 하나를 걷게 하려면?', 64, GOLD, until=2), tile(2, 0, 4, '모델', '몸'), tilefilm(2, 0, 4, FIG, {2: (0, 0)}, .5, 1.5, .52), tile(2, 1, 4, '애니메이션', '걷기와 뛰기'), tilefilm(2, 1, 4, FIG, {2: (0, 60), 3: (0, 60)}, .5, 1.5, .4), tile(3, 2, 4, '키 입력', 'W  A  S  D'),
    press(3, 1187, 190, 'W', down=lambda s: s % 1.6 < .8), press(3, 1092, 280, 'A'), press(3, 1187, 280, 'S'), press(3, 1282, 280, 'D', down=lambda s: s % 1.6 >= .8), tile(3, 3, 4, '카메라', '뒤에서 따라오기'), tilefilm(3, 3, 4, HERO, {3: (0, 179)}, .5, 1.),
    text(4, 960, 690, '처음부터 만들면  며칠', 54, '#FF8A7E', until=5), panel(5, (60, 590, 1860, 700), GOLD, INK), text(5, 960, 645, '삼인칭 템플릿  (Third Person)', 54, GOLD), clip(6, FIG, {6: (0, 219)}))(
    S(0, '캐릭터 하나를 걷게 하려면'), S(1, '필요한 것이 많다'), S(2, '모델과 애니메이션'), S(3, '키 입력과 카메라'), S(4, '처음부터 만들면'), S(5, '템플릿에는 이미 이어져 있다'), S(6, '바로 뛰어 보고 고치기')),
'세 가지 시점': B(stage(HERO, {0: (0, 0), 1: (0, 179), 2: (180, 359), 3: (360, 539)}, until=4), tag(1, 960, 90, '삼인칭  (Third Person)', size=50, until=2), tag(2, 960, 90, '일인칭  (First Person)', size=50, until=3), tag(3, 960, 90, '탑다운  (Top Down)', size=50, until=4),
    *(p for k, (n_, b, f) in enumerate((('삼인칭', '등 뒤에서', (0, 179)), ('일인칭', '캐릭터의 눈으로', (180, 359)), ('탑다운', '위에서', (360, 539)))) for p in (tile(4, k, 3, n_, b), tilefilm(4, k, 3, HERO, {4: f, 5: f}))), text(5, 960, 770, '카메라의 자리가 게임을 바꾼다', 54, GOLD))(
    S(0, '게임 템플릿', '보는 자리부터 구별'), S(1, '삼인칭', 'Third Person'), S(2, '일인칭', 'First Person'), S(3, '탑다운', 'Top Down'), S(4, '같은 곳에 서 있어도'), S(5, '전혀 다른 게임')),
'멀리 보이는 산도 땅': B(shot(0, (106, 0), 2.32, '7.1-10', {0: (310, 118, 925, 235), 1: (310, 226, 925, 480)}, (303, 111, 928, 505), until=4), pieces)(S(0, '멀리 보이는 산'), S(1, '이어진 진짜 땅'), S(2, '걸어서 갈 수도 있다'), S(3, '다만 아주 넓다'), S(4, '여러 조각으로 나눠 두고'), S(5, '필요한 만큼만 불러온다')),
'옮겨 간 곳의 높이': B(height)(S(0, '옮겨 갔더니 이상하다?'), S(1, '지도는 방향과 거리만'), S(2, '높이는 맞춰 주지 않는다'), S(3, '산속에 파묻히거나'), S(4, '하늘 높이 떠 있거나'), S(5, '오른쪽 버튼 + E', '올라간다'), S(6, '오른쪽 버튼 + Q', '내려간다'), S(7, '땅이 보이는 높이')),
'일부만 바뀌었다면': B(green, shot(3, (900, 100), 2.5, '7.1-10', {3: (70, 372, 295, 390), 4: (70, 372, 295, 390)}, (2, 170, 300, 470), until=5), shot(5, (880, 260), 1.45, '7.1-14', {5: (290, 70, 600, 130)}, (0, 30, 700, 160)))(S(0, '일부만 잔디로?'), S(1, '여러 조각으로 나뉜 땅'), S(2, '고른 조각만 바뀐다'), S(3, '아웃라이너에서'), S(4, 'Landscape', '맨 위의 것'), S(5, '모든 조각에 함께 적용')),
'폴리지는 심는 방법까지': B(shot(0, (70, 110), .94, '7.1-15', {1: (270, 220, 660, 620)}, (2, 112, 934, 660), until=4), text(1, 508, 680, '모양: 스태틱 메시', 46, GOLD, until=4), HOW, text(3, 960, 790, '모양  +  심는 방법  =  폴리지 (Foliage)', 54, GOLD, until=4),
    thick)(
    S(0, '폴리지', 'Foliage'), S(1, '모양은 스태틱 메시가'), S(2, '몇 그루, 간격, 크기'), S(3, '방법까지 묶은 것'), S(4, '같은 관목으로'), S(5, '숲도 길도')),
'심는 방법 세 가지': B(ways)(S(0, '심는 도구 셋'), S(1, '싱글', '하나씩'), S(2, '페인트', '문지른 곳에'), S(3, '채우기', '땅 전체에'), S(4, '넓은 땅에 채우기를 쓰면'), S(5, '컴퓨터가 버거워한다'), S(6, '오늘은 페인트만')),
'칠해도 안 나온다면': B(nothing)(S(0, '칠했는데 안 나온다?'), S(1, '관목의 체크부터'), S(2, '체크한 식물만 심어진다'), S(3, '둘을 체크하면 섞인다'), S(4, '그래도 안 보이면', '밀도 (Density)'), S(5, '밀도는 두 군데'), S(6, '하나만 너무 낮아도'), S(7, '거의 심어지지 않는다')),
'새 레벨에도 나타난 까닭': B(modes)(S(0, '처음 질문의 답'), S(1, '새 레벨에도 나타난 까닭'), S(2, '기본 게임 모드', 'Default GameMode'), S(3, '템플릿이 골라 둔 것'), S(4, '월드 세팅', 'World Settings'), S(5, '이 레벨만'), S(6, '비워 두면', '프로젝트의 값')),
'나타나도 못 움직이는 폰': B(pawns, clip(6, FIG, {6: (0, 219)}))(S(0, '다른 폰도 여러 개'), S(1, '몸이 없는 폰'), S(2, '키를 받아 할 일이 없는 폰'), S(3, '나타나도 움직이지 않는다'), S(4, 'BP_ThirdPersonCharacter'), S(5, '몸과 입력과 카메라'), S(6, '고르기만 해도 뛸 수 있다')),
'오늘의 과제': B(stroll, blank(5), *(p for k, (n_, b, f) in enumerate((('플레이어의 눈높이', '걸으면서 보이는 것', (0, 179)), ('위에서', '한눈에 보이는 것', (360, 539)))) for p in (tile(5 + k, k, 2, n_, b), tilefilm(5 + k, k, 2, HERO, {5 + k: f}))))(
    S(0, '오늘의 과제'), S(1, '출발점을 길의 끝으로', 'Player Start'), S(2, '걸어서 입구까지'), S(3, '심심한 곳이 있다면'), S(4, '바위나 관목을 더'), S(5, '플레이어의 눈높이에서'), S(6, '위에서 볼 때와 다르다')),
})
