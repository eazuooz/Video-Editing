"""Pictures of lesson 1.2: the camera moves, or the chair moves. Format in early.py, takes in viewport/takes_1_2.py."""
from early import *

KIND = {f'1.2-{n:02d}': '5.4 화면' for n in (7, 10, 11, 12, 24, 30, 31, 39, 40, 41, 42, 44, 45, 46, 47)}
KIND.update({f'1.2-{n}': 'UE 5.8 화면' for n in range(51, 74)})          # viewport/film.py ui: the editor and its open menus, 1920 x 1080
KIND.update({f'1.2-{n}': '화면 재구성' for n in (50, 61, 63, 68, 72, 73)})          # the same panels, moved to where a fresh install has them
ALL = (0, 0, 1280, 720)


CHAIR = lambda x, y: ((x - 38, y - 40, 0), (x + 38, y + 40, 112))


# --- boards -------------------------------------------------------------------------------------

def levels(im, t, starts, j, dt):
    r = cards(im, t, starts, [(0, '방 레벨', '의자와 테이블이 있는 공간', ('1.2-modes', 40), None), (1, '마을 레벨', '집과 길이 있는 공간', ('1.2-village', VILLAGE), None),
                              (1, '동굴 레벨', '바위로 막힌 공간', ('1.2-cave', 10), None)], top=130)
    if j == 2:
        a, b = r[1], r[2]
        y = a[1] + 60
        q = ramp(dt, .1, .7)
        base.shaft(im, (a[2] - 70, y), (b[0] + 90, y), GOLD, q, 12)
        if q > .5:
            im2 = im.copy()
            tx(im2, ((a[2] + b[0]) / 2 + 10, y - 62), '입구에서 이동', 38, ivory, 'mm')
            im.paste(im2)


def whole(im, t, starts, j, dt):
    box(im, (60, 40, 1860, 880), '#121A20', 20, GREEN if j == 0 else LINE, 5 if j == 0 else 3)
    tx(im, (110, 92), 'MyProject', 46, GREEN)
    tx(im, (370, 94), '프로젝트 = 게임 전체', 36, ivory)
    cards(im, t, starts, [(0, '방 레벨', '저장되어 있음', ('1.2-modes', 40), None), ((1, 3), '마을 레벨', '다시 열면 그대로' if j == 3 else '저장되어 있음', ('1.2-village', VILLAGE), None),
                          ((1, 2), '동굴 레벨', '지금 연 레벨' if j == 2 else '저장되어 있음', ('1.2-cave', 10), None)], size=(520, 380), top=170)
    if j == 2:
        tx(im, (960, 800), '마을이 안 보여도 지워진 것이 아닙니다', 40, GOLD, 'mm')


def original(im, t, starts, j, dt):
    r = cards(im, t, starts, [((0, 2, 3), '에셋 (Asset)' if j == 3 else '의자 모델', '서랍 속 원본  ·  1개', ('1.2-alone', 10), (420, 40, 1500, 1040)),
                              ((1, 3), '액터 (Actor)' if j == 3 else '레벨', '레벨에 놓은 의자  ·  2개', ('1.2-modes', 40), None)], size=(780, 520), top=100, wait=True)
    if j <= 1:
        a, b = r
        for k, y in enumerate((330, 500)):
            base.shaft(im, (a[2] - 200, y), (b[0] + 130, y - 40 + 60 * k), GOLD, ramp(t, starts[0] + .5 + .8 * k, starts[0] + 1.1 + .8 * k), 12)


def label(im, rect, text, color=ivory):
    w = font(34).getlength(text) + 40
    x, y = rect[0] + 16, rect[1] + 14
    box(im, (x, y, round(x + w), y + 56), INK, 10, color, 3)
    tx(im, (x + w / 2, y + 28), text, 34, ivory, 'mm')


BIG, TOP, SIDE = (50, 40, 1130, 840), (1170, 40, 1870, 430), (1170, 450, 1870, 840)


def panes(im, t, starts, j, dt):
    if j == 0:
        pic = pic_of('1.2-12')
        cam = camera(pic, (0, 480, 730, 1014), None)
        im.paste(paint(pic, cam))
        return onto((341, 827, 648, 896), cam)
    play(im, BIG, '1.2-modes', 40, (.12, 0., .88, 1.))
    label(im, BIG, '원근  ·  평소에 보는 모습', GOLD if j == 1 else LINE)
    q = ramp(t, starts[2], starts[2] + .35)
    if q > 0:
        layer = im.copy()
        play(layer, TOP, '1.2-lift-top', 0, (.1, .1, .9, .894))
        play(layer, SIDE, '1.2-lift-side', 0, (.1, .1, .9, .894))
        label(layer, TOP, '위', BLUE)
        label(layer, SIDE, '옆', BLUE)
        im.paste(Image.blend(im, layer, q))


LEFT, RIGHT = (50, 100, 940, 700), (980, 100, 1870, 700)


def float_up(im, t, starts, j, dt):
    up = 200
    at = up if j < 2 else min(300, round(20 + dt * 60))
    play(im, LEFT, '1.2-lift-top', at, (.1, .02, .9, .98))
    tx(im, (LEFT[0] + 445, 745), '위에서 본 화면', 40, GOLD if j == 0 else ivory, 'mm')
    base.fit_text(im, LEFT[0] + 445, 805, '의자가 테이블 옆에 있다' if j < 2 else '올라가도 거의 그대로', 34, 860, SUB, 'mm')
    q = ramp(t, starts[1], starts[1] + .35)
    if q > 0:
        layer = im.copy()
        play(layer, RIGHT, '1.2-lift-side', at, (.1, .02, .9, .98))
        tx(layer, (RIGHT[0] + 445, 745), '옆에서 본 화면', 40, GOLD if j else ivory, 'mm')
        base.fit_text(layer, RIGHT[0] + 445, 805, '공중에 떠 있다' if j < 2 else '높이가 바로 보인다', 34, 860, SUB, 'mm')
        im.paste(Image.blend(im, layer, q))


def recap(im, t, starts, j, dt):
    if j >= 2:
        cards(im, t, starts, [(2, '큐브', '다음 시간', ('1.2-cube', 10), (480, 200, 1440, 900)), (3, '모양을 바꾸고 이어 붙여 물건 만들기', '2.1 기본 도형으로 물체 만들기', ('1.2-cube', 370), None)],
              size=(780, 520), top=100)
        return
    seconds = round(t * 60)
    a = 20 + seconds % 380
    play(im, LEFT, '1.2-wheel', a, (.083, 0., .917, 1.), GOLD if j == 0 else LINE)
    tx(im, (495, 745), '화면만 달라졌다', 40, GOLD if j == 0 else ivory, 'mm')
    tx(im, (495, 808), '의자 위치  0   117   0   →   그대로  =  카메라', 32, SUB, 'mm')
    if j == 1:
        k = 240 + min(150, round(dt * 60))
        state = states_of('1.2-cube')[k]
        play(im, RIGHT, '1.2-cube', k, (.083, 0., .917, 1.), GOLD)
        tx(im, (1425, 745), '디테일의 값이 달라졌다', 40, GOLD, 'mm')
        tx(im, (1425, 808), f"큐브 위치 X  0   →   {state['values']['Cube']['loc'][0]:.0f}   =  물건", 32, SUB, 'mm')


VILLAGE = 37
FLAG = spot('1.2-icons', 20, (0, 0, 100), 0)
START = round(FLAG[0] - 80), round(FLAG[1] - 70), round(FLAG[0] + 80), round(FLAG[1] + 70)
BAR, PORT, LIST, DETAIL, DRAWER = (8, 58, 624, 94), (303, 103, 930, 504), (2, 103, 299, 504), (935, 103, 1274, 686), (6, 691, 128, 719)
STATUE = spot('1.2-hidden', 300, (12, 0, 100))
OUT = [('Chair_A', 'item'), ('Chair_B', 'item'), ('Statue', 'item'), ('Table', 'item')]


def zone(*names, at=-1., last=()):
    """Outlines and Korean names of the editor's five areas; names in last appear one after another."""
    places = dict(툴바=(BAR, 316, 122), 뷰포트=(PORT, 616, 480), 아웃라이너=(LIST, 150, 480), 디테일=(DETAIL, 1104, 660), 콘텐츠_드로어=(DRAWER, 120, 668))
    out = []
    for i, name in enumerate((*names, *last)):
        when = at if name in names else .1 + 1.05 * (i - len(names))
        rect, x, y = places[name]
        out += [frame(rect, 'gold' if name in last else 'green', when), chip(x, y, name.replace('_', ' '), 'gold' if name in last else 'green', when, 32)]
    return out


ROOMCARD = [('의자 위치', place('Chair_B')), ('의자 크기', size('Chair_B'))]


# --- boards of the longer lesson (2026-12-26) ---------------------------------------------------

def block(im, r, text, color=LINE, size=38, sub=None, ink=None, fill=PANEL):
    box(im, r, fill, 12, color, 4)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    tx(im, (cx, cy - (20 if sub else 0)), text, size, ink or ivory, 'mm')
    if sub:
        tx(im, (cx, cy + 34), sub, 30, SUB, 'mm')


def fade(im, q, draw):
    """Draw on a copy and blend it in."""
    if q > 0:
        layer = im.copy()
        draw(layer)
        im.paste(Image.blend(im, layer, min(1., q)))


def put(im, picture, rect, color=LINE):
    """A picture cropped to the shape of rect and pasted there."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    s = max(w / picture.width, h / picture.height)
    a, b = (picture.width - w / s) / 2, (picture.height - h / s) / 2
    im.paste(picture.resize((w, h), LANCZOS, box=(a, b, a + w / s, b + h / s)), (x0, y0))
    ImageDraw.Draw(im).rectangle((x0 - 3, y0 - 3, x1 + 2, y1 + 2), outline=color, width=4)


def same(im, t, starts, j, dt):
    """Unity's Scene and Unreal's Level are one idea; the level is a file that opens with a double click."""
    if j <= 2:
        block(im, (200, 90, 860, 270), '유니티  ·  씬', GOLD if j in (0, 2) else LINE, 56, 'Scene')
        if j >= 1:
            fade(im, ramp(t, starts[1], starts[1] + .3), lambda layer: block(layer, (1060, 90, 1720, 270), '언리얼  ·  레벨', GOLD, 56, 'Level'))
        if j == 2:
            tx(im, (960, 180), '=', 90, GOLD, 'mm')
        put(im, pic_of(('1.2-modes', 40)), (510, 330, 1410, 836))
        return
    put(im, pic_of('1.2-11').crop((1442, 92, 1648, 412)), (330, 200, 680, 744), GOLD if j == 3 else LINE)
    tx(im, (505, 130), '레벨 파일', 46, GOLD if j == 3 else ivory, 'mm')
    if j >= 4:
        q = ramp(dt, 0, .5)
        base.shaft(im, (710, 470), (880, 470), GOLD, q, 12)
        tx(im, (795, 400), '더블 클릭', 38, ivory, 'mm')
        fade(im, ramp(dt, .4, .8), lambda layer: put(layer, pic_of(('1.2-modes', 40)), (910, 230, 1730, 691), GOLD))


def pairs(im, t, starts, j, dt):
    """The editor with its areas, then the windows of the two engines that do the same work."""
    if j <= 1:
        r = (240, 24, 1680, 834)
        put(im, pic_of('1.2-05'), r)
        if j == 1:
            for i, area in enumerate((BAR, PORT, LIST, DETAIL, DRAWER)):
                if dt >= .1 + .3 * i:
                    base.marker(im, tuple(round(v * 1.125 + (240, 24)[k % 2]) for k, v in enumerate(area)), GREEN)
        return
    tx(im, (520, 110), '유니티  ·  Unity', 48, SUB, 'mm')
    tx(im, (1400, 110), '언리얼  ·  Unreal', 48, SUB, 'mm')
    items = [(2, '씬 뷰', 'Scene', '뷰포트', 'Viewport'), (3, '하이어라키', 'Hierarchy', '아웃라이너', 'Outliner'), (4, '인스펙터', 'Inspector', '디테일', 'Details'),
             (2, '프로젝트', 'Project', '콘텐츠 드로어', 'Content Drawer')]
    for i, (step, a, a_en, b, b_en) in enumerate(items):
        if j < step:
            continue
        y, on = 176 + i * 168, j == step or j == 5
        wait = .6 if i == 3 else 0

        def line(layer):
            block(layer, (170, y, 870, y + 144), a, GOLD if on else LINE, 46, a_en)
            block(layer, (1050, y, 1750, y + 144), b, GOLD if on else LINE, 46, b_en)
            tx(layer, (960, y + 72), '=', 70, GOLD if on else SUB, 'mm')
        fade(im, ramp(t, starts[step] + wait, starts[step] + wait + .3), line)


def where(im, t, starts, j, dt):
    """The two windows have a search field each."""
    crops = ((4, 126, 298, 308), '1.2-32'), ((500, 1110, 900, 1357), '1.2-07')
    r = cards(im, t, starts, [((0, 2, 3), '아웃라이너', '이미 레벨에 놓은 물건', '1.2-32', crops[0][0]), ((1, 2, 3), '콘텐츠 드로어', '아직 놓지 않은 자료', '1.2-07', crops[1][0])], size=(776, 480), top=110, wait=True)
    if j >= 2:
        for (crop, _), field_, rect in zip(crops, ((56, 134, 236, 158), (563, 1131, 890, 1154)), r):
            s = 776 / (crop[2] - crop[0])
            x, y = rect[0] - crop[0] * s, rect[1] - crop[1] * s
            base.marker(im, (round(field_[0] * s + x), round(field_[1] * s + y), round(field_[2] * s + x), round(field_[3] * s + y)))


def nodes(im, t, starts, j, dt):
    """Two boxes on a line: when this happens, do that."""
    if not j:
        tx(im, (960, 150), '코드를 쓰지 않고 동작 만들기', 56, GOLD, 'mm')
    a, b = (150, 90, 850, 290), (1070, 90, 1770, 290)
    if j:
        q = ramp(t, starts[1], starts[1] + .3)
        fade(im, q, lambda layer: block(layer, a, '플레이어가 문 앞에 왔다' if j >= 2 else '노드', GOLD if j >= 2 else LINE, 46, '이 일이 일어나면' if j >= 2 else 'Node'))
        fade(im, q, lambda layer: block(layer, b, '문을 연다' if j >= 2 else '노드', GOLD if j >= 2 and dt > .8 or j > 2 else LINE, 46, '이 일을 한다' if j >= 2 else 'Node'))
        base.shaft(im, (862, 190), (1058, 190), GOLD, ramp(t, starts[1] + .5, starts[1] + 1.1), 12)
    at = 0 if j < 2 else min(200, 40 + round(max(0., t - starts[2] - .8) * 60))
    play(im, (560, 350, 1360, 850), '1.2-shot' if (CLIPS / '1.2-shot.mp4').exists() else '5.1-door', at + 200 if (CLIPS / '1.2-shot.mp4').exists() else at, (.1, 0., .9, .889))


def film(im, t, starts, j, dt):
    """The film above its timeline: the camera moves first, then the door opens."""
    here = (CLIPS / '1.2-shot.mp4').exists()
    total, clip = 5.4, 383
    at = 0. if j < 2 else min(total, max(0., t - starts[2]) * 1.) if j == 2 else min(total, 3.4 + max(0., t - starts[3]))
    if j == 2:
        at = min(3.3, at)
    play(im, (560, 30, 1360, 530), '1.2-shot' if here else '5.1-door', min(clip, round(at * 60)), (.1, 0., .9, .889), GOLD if j < 2 else LINE)
    x0, x1 = 460, 1760
    X = lambda sec: x0 + (x1 - x0) * sec / total
    box(im, (150, 570, 1790, 860), '#161C21', 12, LINE, 3)
    for s in range(6):
        tx(im, (X(s), 604), f'{s}초', 28, SUB, 'mm')
        ln(im, [(X(s), 626), (X(s), 846)], '#2A353C', 2)
    for y, name, a, b, step in ((640, '카메라', .4, 3.4, 2), (750, '문', 3.4, 5.4, 3)):
        tx(im, (190, y + 40), name, 40, GOLD if j == step else ivory)
        if j >= step:
            q = ramp(t, starts[step], starts[step] + .4)
            box(im, (round(X(a)), y, round(X(a) + (X(b) - X(a)) * max(.05, q)), y + 80), '#2F6F5C' if step == 2 else '#7A5A2A', 8, GREEN if step == 2 else GOLD, 3)
            if q >= 1:
                tx(im, ((X(a) + X(b)) / 2, y + 40), '다가가기' if step == 2 else '열리기', 36, ivory, 'mm')
    if j >= 2:
        ln(im, [(X(at), 622), (X(at), 850)], RED, 6)


def homework(im, t, starts, j, dt):
    rows(im, t, starts, [(1, '새 레벨', '파일  →  새 레벨  →  기본 레벨'), (2, '저장', '이름 붙이기  ·  Ctrl + S'), (3, '배치', '의자와 테이블 끌어다 놓기'),
                         (4, 'W  ·  E  ·  R', '옮기고, 돌리고, 크기 바꾸기'), (5, '내 레벨', '바닥 하나부터 직접 꾸미기')], title='오늘의 과제', top=160, height=120)


@functools.lru_cache(None)
def sketch():
    """An idea on paper: a cave with a fire in it."""
    im = Image.new('RGB', (1040, 640), '#EDE6D6')
    d = ImageDraw.Draw(im)
    pen = lambda pts, w=6, c='#39424A': d.line(pts, fill=c, width=w, joint='curve')
    pen([(60, 560), (110, 380), (190, 270), (260, 150), (400, 90), (560, 70), (720, 110), (840, 190), (900, 320), (960, 420), (990, 560)], 9)
    pen([(260, 560), (300, 430), (360, 330), (470, 270), (600, 270), (700, 340), (750, 440), (780, 560)], 8)
    pen([(40, 562), (1000, 562)], 8)
    for x, y, r in ((150, 540, 60), (900, 545, 54), (240, 555, 34)):
        pen([(x - r, y + 18), (x - r * .7, y - r * .6), (x + r * .2, y - r * .9), (x + r, y - r * .1), (x + r, y + 18)], 6)
    pen([(500, 552), (560, 520)], 9, '#7A5A3A'); pen([(500, 520), (560, 552)], 9, '#7A5A3A')
    d.polygon([(496, 520), (512, 450), (530, 480), (544, 420), (560, 478), (572, 520)], fill='#E8893A', outline='#C4602A')
    for a in range(-60, 61, 30):
        r = math.radians(a - 90)
        pen([(533 + 110 * math.cos(r), 480 + 110 * math.sin(r)), (533 + 150 * math.cos(r), 480 + 150 * math.sin(r))], 5, '#C98B4A')
    return im


def idea(im, t, starts, j, dt):
    cards(im, t, starts, [(0, '따라 만든 방', '누구나 할 수 있다', ('1.2-modes', 40), None), (1, '만들고 싶은 게임', '머릿속의 구상', sketch(), None),
                          ((2, 3), '내가 만든 레벨', '에셋으로 옮긴 화면', ('1.2-cave', 10), None)], top=150)


def mine(im, t, starts, j, dt):
    """What following along is for: a game of one's own, on a store or in a portfolio."""
    if j <= 3:
        if j >= 1:
            fade(im, ramp(t, starts[1], starts[1] + .3), lambda layer: block(layer, (660, 110, 1260, 320), '내 게임', GOLD, 72, '끝까지 완성하기'))
        else:
            block(im, (660, 110, 1260, 320), '따라 하기', LINE, 64, '목적이 아니라 과정')
        for step, x, name, sub in ((2, 240, '상점에 올리기', '스팀 등'), (3, 1080, '포트폴리오', '취업할 때 보여 주는 작품')):
            if j >= step:
                q = ramp(t, starts[step], starts[step] + .4)
                base.shaft(im, (860 if step == 2 else 1060, 336), (x + 300, 500), GOLD if j == step else GREEN, q, 12)
                fade(im, q, lambda layer, x=x, name=name, sub=sub, step=step: block(layer, (x, 520, x + 600, 720), name, GOLD if j == step else GREEN, 56, sub))
        return
    tx(im, (960, 110), '두 가지를 함께 키우기', 50, GOLD, 'mm')
    d = ImageDraw.Draw(im)
    for k, (y, name, color, step) in enumerate(((230, '수업 예제', '#2F6F5C', 4), (500, '내 프로젝트', '#8A6A2A', 5))):
        tx(im, (160, y + 80), name, 50, GOLD if j == step else ivory)
        if j >= step:
            for i in range(8):
                q = ramp(t, starts[step] + i * .16, starts[step] + i * .16 + .2)
                if q > 0:
                    h = 34 + i * 15
                    x = 560 + i * 150
                    d.rounded_rectangle((x, y + 160 - h * q, x + 120, y + 160), 8, fill=color, outline=GREEN if k == 0 else GOLD, width=3)
            ln(im, [(540, y + 164), (1760, y + 164)], LINE, 4)


# the 5.8 viewport toolbar in the 1920 x 1080 pictures
TOOLBAR = (440, 60, 1410, 522)
ROW = lambda a, b: (a, 108, b, 134)
TOOLS, GLOBE, SNAPS, CAMERA, SPEED, LIT, EYE, GAUGE, GEAR, DOTS = (ROW(*r) for r in ((461, 651), (608, 632), (668, 955), (971, 1082), (1088, 1132), (1139, 1196), (1203, 1242), (1249, 1288), (1295, 1334), (1341, 1358)))
ICONS = dict(표면=ROW(712, 736), 이동=ROW(765, 789), 회전=ROW(825, 849), 크기=ROW(890, 914))
STEPS = dict(표면=ROW(736, 760), 이동=ROW(789, 820), 회전=ROW(849, 885), 크기=ROW(914, 955))
SNAPVIEW = (640, 78, 980, 240)
GRID100, ANGLE90 = ROW(765, 826), ROW(825, 886)
STATVIEW, STATFPS = (1190, 90, 1680, 323), (1447, 291, 1512, 315)          # the show menu with Viewport Stats open
WINTOP, WINVIEW, WINBAR = (0, 0, 960, 457), (90, 420, 520, 625), (162, 522, 472, 547)          # no toolbar, and the Window menu at its end
THREE, SMALL, LARGE = (240, 105, 1607, 756), [(451, 105, 922, 429), (926, 105, 1397, 429)], (451, 433, 1397, 757)
PORT58 = (450, 137, 1397, 589)          # the viewport of the 5.8 pictures, as wide as the lesson area
LABEL = lambda names, color='gold', at=.1: [chip((ICONS[n][0] + STEPS[n][2]) // 2, 160, n, color, at if at < 0 else at + .2 * i, 40) for i, n in enumerate(names)]
GLOBEVIEW = (440, 78, 780, 240)
TOPLIST, LOWLIST = (0, 100, 640, 405), (0, 172, 640, 477)
MOVEROW = (690, 330, 1270, 606)
GRID, TURNS, SCALES, SURFACE = (44, 4, 108, 38), (113, 4, 184, 38), (196, 4, 272, 38), (8, 4, 37, 38)
ADDTOP, ADDLOW = (0, 90, 362, 262), (0, 270, 362, 442)
MODES, PLATFORMS, SETUP = (0, 30, 481, 259), (0, 170, 525, 420), (0, 60, 346, 225)
SIDE_VALUES = lambda color, at=-1: values(1290, 60, 'PointLight  디테일', [('라이트 컬러', color)], 570, at)
SAVE = [('지금 레벨에 저장하지 않은 변경이 있습니다.', 'text'), ('Minimal_Default', 'check')]
FILES = [('새 레벨', 'item'), ('레벨 열기', 'item'), ('현재 레벨 저장', 'item'), ('모두 저장', 'item')]
KEYS_WASD = lambda at: [key(360, 100, 'W', at), key(260, 200, 'A', at), key(360, 200, 'S', at), key(460, 200, 'D', at)]
PLAYING = lambda at=-1: chip(1700, 80, '플레이 중', 'green', at, 40, True)
ORDER = [
('1.2 에디터의 기초', [
    dict(take='1.2-zoom', track=[(30, 263), (263, 263), (263, 263)], steps=[
        S(0, '의자가 갑자기 커졌다'),
        S(1, '의자의 크기를 키웠을까', over=[chip(520, 90, '① 의자를 키웠다?', 'gold', .1, 42, True)]),
        S(2, '카메라가 다가갔을까', over=[chip(520, 90, '① 의자를 키웠다?', 'sub', -1, 42, True), chip(1400, 90, '② 카메라가 다가갔다?', 'gold', .1, 42, True)])]),
    [S(0, '1.2 언리얼 에디터의 기초', view=ALL), S(1, '무엇이 어디에 있을까', view=ALL, over=[frame(r, 'green', .1 + .25 * i) for i, r in enumerate((BAR, PORT, LIST, DETAIL, DRAWER))]),
        S(2, '카메라 따로, 의자 따로', view=(303, 103, 930, 402), over=[chip(420, 140, '카메라', 'blue', .1, 40), chip(560, 380, '의자', 'gold', .7, 40)])],
]),
('레벨과 프로젝트', [
    [S(0, '연습할 방 열기', view=(0, 0, 1540, 733)), S(1, '콘텐츠 드로어', '에디터 맨 아래', (8, 700, 122, 733), view=(0, 370, 770, 736)),
        S(2, 'StarterContent  →  Maps', '왼쪽 폴더 목록', (50, 265, 300, 288), view=(0, 90, 900, 518)), S(3, 'Minimal_Default 더블 클릭', '레벨 파일', (1442, 92, 1648, 412), view=(1010, 40, 1990, 506)),
        S(4, '의자와 테이블이 있는 방', pic=('1.2-modes', 40))],
    [S(0, '스타터 콘텐츠가 없다면', 'StarterContent 폴더', (255, 862, 345, 978), pic='1.2-51', view=(160, 760, 820, 1074)), S(1, '빈 방 만들기', '', pic='4.3-02'), S(2, '파일  →  새 레벨  →  Basic', '', (282, 50, 408, 242), pic='4.3-02'),
        S(3, '추가  →  셰이프  →  큐브', '두 개 꺼내 놓기', (74, 364, 306, 384), pic='1.2-41', view=ADDLOW), S(4, '의자와 테이블이라고 생각하기', '', pic=('1.2-cube', 10))],
    dict(board=levels, steps=[S(0, '레벨 (Level)', '게임에 나오는 공간 하나'), S(1, '공간마다 레벨 하나'), S(2, '입구에서 이어 준다')]),
    dict(board=same, steps=[S(0, '유니티의 씬 (Scene)', ''), S(1, '언리얼의 레벨 (Level)', ''), S(2, '이름만 다르다', '하는 일은 같습니다'), S(3, '레벨도 파일 하나', '콘텐츠 드로어에 저장'),
        S(4, '더블 클릭하면 열린다', '')]),
    dict(board=whole, steps=[S(0, '프로젝트', '게임 전체'), S(1, '레벨', '그 안에 있는 장소'), S(2, '동굴을 열면', '마을은 화면에서만 사라진다'), S(3, '마을 레벨을 다시 열기')]),
    [S(0, '다른 버전으로 만든 프로젝트', view=ALL),
        S(1, '프로젝트 변환 창', view=ALL, kind=REMADE, over=[dialog(540, 270, 840, '프로젝트 변환', [('다른 버전으로 만든 프로젝트입니다.', 'text'), ('이 버전으로 바꿔서 열까요?', 'text')], '사본 열기')]),
        S(2, '사본 열기 (Open a Copy)', view=ALL, kind=REMADE, over=[dialog(540, 270, 840, '프로젝트 변환', [('다른 버전으로 만든 프로젝트입니다.', 'text'), ('이 버전으로 바꿔서 열까요?', 'text')], '사본 열기', 'button', at=-1)]),
        S(3, '원본은 그대로', '사본만 새 버전으로', view=ALL, kind=REMADE, over=[chip(560, 420, '원본  ·  예전 버전 그대로', 'green', .1, 44, True), chip(1360, 420, '사본  ·  새 버전으로 변환', 'gold', .5, 44, True)])],
]),
('화면의 다섯 곳', [
    [S(0, '에디터의 다섯 곳', view=ALL), S(1, '툴바와 뷰포트', view=ALL, over=zone(last=('툴바', '뷰포트'))),
        S(2, '콘텐츠 드로어', view=ALL, over=zone('툴바', '뷰포트', last=('콘텐츠_드로어',))),
        S(3, '아웃라이너', '이 화면에서는 왼쪽', view=ALL, over=zone('툴바', '뷰포트', '콘텐츠_드로어', last=('아웃라이너',))),
        S(4, '디테일', '이 화면에서는 오른쪽', view=ALL, over=zone('툴바', '뷰포트', '콘텐츠_드로어', '아웃라이너', last=('디테일',))),
        S(5, '처음 설치한 배치', '둘 다 오른쪽', pic='1.2-50', view=(0, 0, 1920, 1080), over=[frame((1403, 105, 1913, 456), 'gold', .1), frame((1403, 462, 1913, 1036), 'green', .4)]),
        S(6, '위가 아웃라이너, 아래가 디테일', '', pic='1.2-50', view=(0, 0, 1920, 1080), over=[frame((1403, 105, 1913, 456), 'gold', -1), frame((1403, 462, 1913, 1036), 'green', -1), chip(1240, 280, '아웃라이너', 'gold', .1, 44), chip(1260, 640, '디테일', 'green', .3, 44)])],
    dict(board=pairs, steps=[S(0, '버튼이 많아서 복잡해 보이지만', ''), S(1, '하나씩 뜯어 보기', '다섯 곳만 구분하기'), S(2, '다른 엔진에도 비슷한 창', ''), S(3, '하이어라키  =  아웃라이너', '물건의 목록'),
        S(4, '인스펙터  =  디테일', '고른 물건의 값'), S(5, '엔진 하나를 익혀 두면', '다른 엔진도 금방')]),
    dict(take='1.2-hidden', track=[(0, 20), (20, 59), (60, 275), (276, 335)], steps=[
        S(0, '아웃라이너 (Outliner)', '레벨에 놓은 물건의 목록', over=[dialog(70, 90, 430, '아웃라이너', OUT)]),
        S(1, '의자 뒤에 가려진 물건', over=[dialog(70, 90, 430, '아웃라이너', OUT, at=-1), chip(960, 800, '뒤에 무엇이 있을까?', 'blue', .1, 38, True)]),
        S(2, '이름을 누르면 선택된다', 'Statue', over=[dialog(70, 90, 430, '아웃라이너', OUT, mark=2, at=-1)]),
        S(2, '의자 뒤에 있던 조각상', 'Statue', late=2.1, over=[dialog(70, 90, 430, '아웃라이너', OUT, mark=2, at=-1), chip(STATUE[0] - 250, STATUE[1] - 60, '의자 뒤에 있던 Statue', 'gold', .1, 38, True)])]),
    [S(0, '의자와 테이블만 있는 게 아니다', '아웃라이너', view=TOPLIST), S(1, '햇빛과 하늘', 'DirectionalLight  ·  SkyLight 등', (56, 229, 298, 351), view=TOPLIST),
     S(2, '안개', 'ExponentialHeightFog', (56, 250, 298, 271), view=TOPLIST), S(3, '플레이어가 시작하는 자리', 'PlayerStart', (56, 409, 298, 431), view=LOWLIST),
     S(4, '레벨에 놓여 있는 것은 모두', '이 목록에 나옵니다', (56, 209, 298, 451), view=LOWLIST)],
    [S(0, '디테일 (Details)', '위치, 회전, 크기', (946, 360, 1216, 440), view=(690, 330, 1270, 606)),
        S(1, '빛을 고르면', '밝기 (Intensity)', (952, 496, 1218, 522), pic='2.2-07', view=(690, 330, 1270, 606)),
        S(2, '이름부터 확인하기', '지금 고른 물건', (972, 132, 1062, 157), view=(690, 90, 1270, 366))],
    [S(0, '화살표를 끌어서 옮기기', '', pic=('1.2-move', 60, 220)), S(1, '숫자를 직접 넣기', '디테일의 위치', (946, 361, 1216, 387), view=MOVEROW, kind=REMADE, over=[field((1086, 364, 1121, 383), '100.0', at=.8)]),
     S(2, '대강의 자리  ·  마우스', '', pic=('1.2-move', 220, 335)), S(3, '정확한 자리  ·  숫자', '', (946, 361, 1216, 387), view=MOVEROW, kind=REMADE, over=[field((1086, 364, 1121, 383), '100.0', at=-1)])],
    [S(0, '화면에서 고르기', 'Chair_B', (652, 254, 754, 370), view=ALL), S(1, '아웃라이너의 이름', 'Chair_B', (56, 369, 298, 392), view=ALL),
         S(2, '디테일의 위치', '0,  117,  0', (946, 361, 1216, 387), view=ALL),
         S(3, '세 곳이 같은 의자', view=ALL, over=[frame((652, 254, 754, 370), 'gold', -1), frame((56, 369, 298, 392), 'gold', -1), frame((946, 361, 1216, 387), 'gold', -1), frame((972, 132, 1062, 157), 'gold', .1)])],
    [S(0, '뷰포트 (Viewport)', '레벨을 들여다보는 창', PORT, pic='1.2-05', view=ALL), S(1, '앞에서 본 의자', '등받이가 넓다', pic=('1.2-angles', 0, 71)), S(2, '옆에서 본 의자', '두께가 보인다', pic=('1.2-angles', 72, 233)),
     S(3, '놓인 물건과 빛', '', pic=('1.2-angles', 234, 330)), S(4, '지금 보는 자리에서', '어떻게 보일지 계산', pic=('1.2-angles', 330, 418)), S(5, '렌더링 (Rendering)', '계산해서 그리는 일', pic=('1.2-angles', 418))],
    [S(0, '콘텐츠 드로어 (Content Drawer)', '자료를 꺼내는 서랍', (18, 1072, 1836, 1366), view=(0, 560, 1842, 1427)),
         S(1, 'Ctrl + Space', '열고 닫기', (12, 1378, 138, 1410), view=(0, 1000, 900, 1427), over=[key(1240, 470, 'Ctrl', .1), chip(1392, 470, '+', 'sub', .1, 36, True), key(1560, 470, 'Space', .1)]),
         S(2, '모델, 소리, 재질', '폴더에서 꺼내 쓰기', (50, 185, 300, 387), pic='1.2-11', view=(0, 90, 900, 518))],
    dict(board=original, steps=[S(0, '같은 모델을 두 번 끌어다 놓기'), S(1, '레벨에 의자 두 개'), S(2, '원본은 하나'), S(3, '에셋과 액터', '원본 / 레벨에 놓은 것')]),
    dict(board=where, steps=[S(0, '레벨에 놓은 물건', '아웃라이너'), S(1, '아직 놓지 않은 자료', '콘텐츠 드로어'), S(3, '둘 다 검색 칸이 있다', '헷갈리기 쉬운 곳'), S(4, '검색해도 안 나오면', '어느 창에서 찾고 있는지 확인')]),
]),
('보는 방향', [
    [S(0, '뷰포트 툴바', '보는 방법을 바꾸는 버튼', (455, 105, 1393, 137), pic='1.2-51', view=TOOLBAR), S(2, '물이나 불이 멈춰 보인다면', '', pic='1.2-51', view=TOOLBAR),
         S(3, '계기판 모양 버튼', '성능 (Performance and Scalability)', GAUGE, pic='1.2-51', view=(1130, 90, 1480, 257)), S(4, '실시간 (Realtime Viewport)', '켜져 있어야 움직인다', (1256, 145, 1472, 167), pic='1.2-61', view=(1130, 90, 1480, 257))],
    [S(0, '옮기는 도구', '', TOOLS, pic='1.2-51', view=TOOLBAR, over=[chip(556, 165, '옮기는 도구', 'gold', .1, 40)]),
         S(1, '스냅, 카메라, 그리는 방법', '', pic='1.2-51', view=TOOLBAR, over=[frame(SNAPS, 'gold', .1), chip(811, 165, '스냅', 'gold', .1, 40), frame((971, 108, 1132, 134), 'blue', .5), chip(1040, 165, '카메라', 'blue', .5, 40), frame(LIT, 'green', .9), chip(1168, 210, '그리는 방법', 'green', .9, 40)]),
         S(2, '표시, 성능, 설정', '', pic='1.2-51', view=TOOLBAR, over=[frame(EYE, 'gold', .1), chip(1196, 165, '표시', 'gold', .1, 40), frame(GAUGE, 'blue', .5), chip(1268, 210, '성능', 'blue', .5, 40), frame(GEAR, 'green', .9), chip(1340, 165, '설정', 'green', .9, 40)]),
         S(3, '창이 좁으면 접힌다', '같은 5.8인데 버튼이 적다', (306, 104, 928, 124), pic='1.2-05', view=(303, 60, 930, 358)), S(4, '넓히면 다시 나온다', '', (455, 105, 1393, 137), pic='1.2-51', view=TOOLBAR),
         S(5, '예전 버전의 버튼', '모양과 자리가 다르다', (34, 130, 1462, 168), pic='1.2-07', view=(0, 60, 1500, 774)), S(6, '모양보다 이름으로 찾기', '마우스를 올리면 이름이 나온다', pic='1.2-51', view=TOOLBAR)],
    [S(0, '눈 모양 버튼', '표시 (Show)', EYE, pic='1.2-60', view=(1060, 90, 1620, 357)), S(1, 'Viewport Stats', '', (1215, 210, 1430, 232), pic='1.2-60', view=(1060, 90, 1620, 357)), S(1, 'FPS 켜기', 'Frames Per Second', STATFPS, pic='1.2-64', view=STATVIEW, late=1.3),
     S(2, '1초에 그리는 장수', '', pic=('1.2-modes', 40), over=[chip(1700, 70, '예)  60 FPS', 'green', .2, 44, True)]), S(3, '위쪽 버튼이 모두 사라졌다면', '창 (Window)', (153, 6, 210, 24), pic='1.2-73', view=WINTOP),
     S(4, 'Show Viewport Toolbar', '뷰포트 툴바 표시', WINBAR, pic='1.2-63', view=WINVIEW),
     S(5, '툴바 다시 켜기', 'Ctrl + Shift + T', pic='1.2-51', view=TOOLBAR, over=[key(700, 780, 'Ctrl', .1), chip(820, 780, '+', 'sub', .1, 36, True), key(950, 780, 'Shift', .1), chip(1080, 780, '+', 'sub', .1, 36, True), key(1180, 780, 'T', .1)])],
    [S(0, 'G  ·  게임 뷰 (Game View)', '', pic=('1.2-game', 0, 60), over=[key(180, 120, 'G', .6)]), S(1, '아이콘, 격자, 화살표', '모두 사라집니다', pic=('1.2-game', 60, 179), over=[key(180, 120, 'G', -1)]),
     S(2, '게임에서 보일 모습', '', pic=('1.2-game', 150, 179)), S(3, '다시 G', '원래대로', pic=('1.2-game', 150, 239), over=[key(180, 120, 'G', .1)]),
     S(4, 'F11  ·  몰입 모드 (Immersive Mode)', '', pic='1.2-05', view=ALL, over=[key(180, 120, 'F11', .1)]), S(4, '뷰포트가 화면을 가득', '', pic=('1.2-modes', 40), late=1.2), S(5, '몰입 모드', '다시 F11을 누르면 돌아옵니다', pic=('1.2-modes', 40), over=[key(180, 120, 'F11', .3)])],
    [S(0, '화면 나누기', '레이아웃 (Layout)', pic='1.2-51', view=TOOLBAR), S(1, '오른쪽 끝의 점 세 개', '', DOTS, pic='1.2-51', view=(1130, 90, 1480, 257)), S(2, 'Three Panes  ·  맨 오른쪽', '위에 둘, 아래에 하나', (1526, 328, 1558, 361), pic='1.2-62', view=(1230, 110, 1790, 377)),
     S(3, '위에 작은 화면 둘', '', pic='1.2-72', view=THREE, over=[frame(r, 'blue', .1 + .4 * i) for i, r in enumerate(SMALL)]), S(4, '아래에 큰 화면 하나', '', pic='1.2-72', view=THREE, over=[*[frame(r, 'sub', -1) for r in SMALL], frame(LARGE, 'gold', .1)]),
     S(5, '다른 방향에서 본 모습', '크기를 비교하기 좋다', pic='1.2-72', view=THREE, over=[*[frame(r, 'blue', -1) for r in SMALL]])],
    dict(board=float_up, steps=[S(0, '위에서 보면 괜찮아 보인다'), S(1, '옆에서 보면 떠 있다'), S(2, '위에서는 높이가 보이지 않는다')]),
    [S(0, 'One Pane  ·  단일 패널', '같은 점 세 개 메뉴', (1350, 171, 1399, 211), pic='1.2-62', view=(1230, 110, 1790, 377)), S(1, '화면을 하나로', '', pic=('1.2-modes', 40)), S(2, '평소', '큰 화면 하나로 작업', pic=('1.2-move', 108, 260)),
     S(3, '높이나 간격을 맞출 때', '잠깐 나눠 보기', pic=('1.2-lift-side', 0))],
    dict(take='1.2-near', track=[(0, 60), (60, 89), (90, 205), (222, 437)], steps=[
        S(0, '원근 (Perspective)', '사람이 보는 모습'),
        S(1, '같은 의자 두 개', '가까우면 크게, 멀면 작게', over=[chip(*spot('1.2-near', 80, (-250, -45, 125)), '가까운 의자', 'gold', .1, 36, True), chip(*spot('1.2-near', 80, (170, 75, 135)), '먼 의자', 'blue', .6, 36, True)]),
        S(2, '먼 의자의 크기를 키우면', over=[values(1290, 60, '먼 의자  디테일', [('크기', size('Far'))])]),
        S(3, '옆에서 보면', '한쪽만 크다', over=[values(1290, 60, '먼 의자  디테일', [('크기', size('Far'))], at=-1)])]),
    dict(take='1.2-flat', track=[(30, 110), (110, 119), (120, 179)], steps=[
        S(0, '직교 (Orthographic)', '위, 앞, 옆에서 본 모습'), S(1, '거리가 달라도 크기가 같다', over=[chip(560, 140, '앞의 의자', 'gold', .1, 36, True), chip(1420, 140, '뒤의 의자', 'blue', .4, 36, True)]),
        S(2, '높이와 간격 맞추기', '잘 보이게 색을 켠 화면')]),
    [S(0, '화면을 나누지 않고 보기', '', pic='1.2-51', view=TOOLBAR), S(1, 'Perspective 버튼', '원근', CAMERA, pic='1.2-51', view=(850, 90, 1410, 357)), S(2, 'Top  ·  위에서', '상단', (985, 237, 1256, 259), pic='1.2-57', view=(850, 110, 1410, 377)),
     S(3, 'Front  ·  앞에서', '정면', (985, 333, 1256, 355), pic='1.2-57', view=(850, 110, 1410, 377)), S(4, '그림자 없이 색만', 'Top을 고른 화면  ·  언릿 (Unlit)', pic='1.2-70', view=PORT58), S(5, '예전 버전은 선으로만', '와이어프레임 (Wireframe)', pic='1.2-70', view=PORT58, over=[chip(1690, 70, '이 화면은 5.8', 'sub', .1, 38, True)]),
     S(6, '다시 Perspective', '원래대로', (985, 190, 1256, 212), pic='1.2-57', view=(850, 110, 1410, 377))],
]),
('그리는 방법', [
    [S(0, '그리는 방법 바꾸기', '뷰 모드 (View Mode)', pic=('1.2-modes', 0, 80)), S(1, 'Lit 버튼', '뷰 모드 목록', LIT, pic='1.2-59', view=(980, 90, 1540, 357)),
        S(2, '라이팅 포함 (Lit)', '평소 모습', (1153, 190, 1392, 212), pic='1.2-59', view=(980, 90, 1540, 357)), S(3, '빛과 그림자', '', pic=('1.2-modes', 0, 60), over=[chip(300, 90, '라이팅 포함', 'gold', .1, 42, True)]),
        S(4, '의자 아래의 그림자', '', around('1.2-modes', 40, (-60, -165, 0), (60, -60, 12)), pic=('1.2-modes', 60, 80), over=[chip(300, 90, '라이팅 포함', 'gold', -1, 42, True)])],
    dict(take='1.2-modes', track=[(70, 150), (150, 170), (150, 170), (150, 170)], steps=[
        S(0, '언릿 (Unlit)', '빛을 끈 모습', over=[chip(300, 90, '언릿', 'gold', .35, 42, True)]), S(1, '물건의 색만 남는다', focus=around('1.2-modes', 40, (-60, -165, 0), (60, -60, 12)), over=[chip(300, 90, '언릿', 'gold', -1, 42, True)]),
        S(2, '안 보이던 무늬가 보인다면', over=[chip(300, 90, '언릿', 'gold', -1, 42, True)]), S(3, '조명을 고친다', over=[chip(300, 90, '언릿', 'gold', -1, 42, True)])]),
    dict(take='1.2-modes', track=[(160, 240), (240, 260), (240, 260)], steps=[
        S(0, '와이어프레임 (Wireframe)', '선으로만', over=[chip(300, 90, '와이어프레임', 'gold', .35, 42, True)]), S(1, '지운 것이 아니라 뼈대', over=[chip(300, 90, '와이어프레임', 'gold', -1, 42, True)]),
        S(2, '겹치거나 숨은 물건 찾기', over=[chip(300, 90, '와이어프레임', 'gold', -1, 42, True)])]),
    dict(take='1.2-modes', track=[(30, 60), (30, 60), (268, 330), (330, 350)], steps=[
        S(0, '의자의 어두운 줄'), S(1, '색일까, 그림자일까', focus=around('1.2-modes', 40, *CHAIR(0, -117), 0)), S(2, '디테일 라이팅 (Detail Lighting)', '원래 색을 뺀다', over=[chip(320, 90, '디테일 라이팅', 'gold', .2, 42, True)]),
        S(3, '빛과 굴곡만', '남아 있으면 그림자', over=[chip(320, 90, '디테일 라이팅', 'gold', -1, 42, True)])]),
    dict(take='1.2-modes', track=[(340, 420), (420, 440), (420, 440), (30, 60)], steps=[
        S(0, '리플렉션 (Reflections)', '모든 표면이 거울', over=[chip(300, 90, '리플렉션', 'gold', .35, 42, True)]), S(1, '주변이 비치는 모습', over=[chip(300, 90, '리플렉션', 'gold', -1, 42, True)]),
        S(2, '보는 방법만 바뀐다', over=[chip(300, 90, '리플렉션', 'gold', -1, 42, True)]), S(3, '되돌리면 원래 의자', over=[chip(300, 90, '라이팅 포함', 'gold', .1, 42, True)])]),
    dict(take='1.2-modes', track=[(30, 60), (440, 500), (500, 530), (500, 530)], steps=[
        S(0, '의자 다리 사이', '지나갈 수 있을까', focus=around('1.2-modes', 40, (-38, -157, 0), (38, -77, 45), 4)), S(1, '플레이어 콜리전 (Player Collision)', over=[chip(330, 90, '플레이어 콜리전', 'gold', .2, 42, True)]),
        S(2, '캐릭터가 부딪히는 모양', over=[chip(330, 90, '플레이어 콜리전', 'gold', -1, 42, True)]), S(3, '한 덩어리라서 막힌다', focus=around('1.2-modes', 40, *CHAIR(0, -117), 0), over=[chip(330, 90, '플레이어 콜리전', 'gold', -1, 42, True)])]),
    [S(0, '격자가 거슬리면', '', pic=('1.2-icons', 20)), S(1, '표시 (Show)  →  Grid', '눈 모양 버튼', (1215, 449, 1430, 471), pic='1.2-60', view=(1060, 300, 1620, 567)),
         S(2, '아이콘까지 한꺼번에', '', pic=('1.2-icons', 20)), S(3, 'G  ·  게임 뷰', '격자와 아이콘이 함께 사라진다', pic=('1.2-icons', 90), over=[key(180, 120, 'G', .1)]), S(4, '숨겼을 뿐, 그대로 있다', '', pic=('1.2-icons', 90)),
         S(5, '라이팅 포함으로 돌아오기', 'Lit', LIT, pic='1.2-51', view=(880, 90, 1440, 357))],
    [S(0, '표시 메뉴 (Show)', '종류별로 끄고 켜기', (1203, 133, 1439, 530), pic='1.2-60', view=(1000, 100, 1920, 538)), S(1, 'Static Meshes 끄기', '스태틱 메시', (1215, 617, 1430, 639), pic='1.2-60', view=(1060, 470, 1620, 737)), S(1, '의자, 테이블, 바닥', '한꺼번에 사라집니다', pic=('1.2-kinds', 40, 149), late=1.2),
     S(2, '하늘만 남는다', '', pic=('1.2-kinds', 149)), S(3, 'Collision 켜기', '콜리전', (1215, 377, 1430, 399), pic='1.2-60', view=(1060, 255, 1620, 522)), S(4, '부딪히는 모양이 선으로', '', pic=('1.2-kinds', 195, 299)),
     S(5, '보고 싶은 종류만', '', pic=('1.2-kinds', 299)), S(6, '골라 보는 메뉴', '표시 (Show)', pic='1.2-60', view=(1000, 100, 1920, 538))],
]),
('물건 옮기기', [
    dict(take='1.2-move', track=[(0, 44), (44, 107), (108, 335)], steps=[
        S(0, '테이블 고르기'), S(1, 'W  ·  이동 도구', over=[key(180, 120, 'W', .1)]), S(2, '파란 화살표  ·  위아래', over=[key(180, 120, 'W', -1), values(1290, 60, 'Table  디테일', [('위치  X  Y  Z', place('Table'))], 570, .1)])]),
    dict(take='1.2-turn', track=[(0, 53), (54, 269), (270, 323), (324, 515)], steps=[
        S(0, 'E  ·  회전 도구', over=[key(180, 120, 'E', .1)]), S(1, '잡아 돌리면', '방향이 바뀐다', over=[key(180, 120, 'E', -1), values(1290, 60, 'Chair_B  디테일', [('회전  Z', lambda s: f"{s['values']['Chair_B']['rot'][1]:.0f}°")], 570, .1)]),
        S(2, 'R  ·  스케일 도구', over=[key(180, 120, 'R', .1)]), S(3, '가운데를 끌면', '전체 크기', over=[key(180, 120, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('스케일', size('Chair_B'))], 570, .1)])]),
    dict(take='1.2-axes', track=[(0, 30), (30, 60), (60, 89), (90, 179)], steps=[
        S(0, '비스듬히 놓인 의자'), S(1, '앞은 어느 쪽?'), S(2, '월드 (World)', '방이 기준', over=[chip(300, 90, '월드  ·  방 기준', 'blue', .1, 42, True)]), S(3, '로컬 (Local)', '의자가 기준', over=[chip(300, 90, '로컬  ·  의자 기준', 'gold', .1, 42, True)])]),
    [S(0, '이동 도구 옆의 지구 모양', '좌표계 (Coordinate System)', GLOBE, pic='1.2-51', view=GLOBEVIEW), S(1, '누르면 월드와 로컬이 바뀐다', '', GLOBE, pic='1.2-51', view=GLOBEVIEW), S(2, '로컬  ·  상자 모양', '', GLOBE, pic='1.2-67', view=GLOBEVIEW),
        S(3, '화살표만 돌아간다', '', pic=('1.2-axes', 60, 179)), S(4, '같은 벽으로 밀기', '월드', pic=('1.2-axes', 396, 520), over=[chip(300, 90, '월드  ·  방 기준', 'blue', .1, 42, True)]),
        S(5, '앉는 방향으로 당기기', '로컬', pic=('1.2-axes', 180, 347), over=[chip(300, 90, '로컬  ·  의자 기준', 'gold', .1, 42, True)])],
    dict(take='1.2-snap', track=[(10, 41), (42, 200), (222, 330), (330, 425)], steps=[
        S(0, '스냅 (Snap)', '정해 둔 만큼씩'), S(1, '이동 스냅 10', '10센티미터씩', over=[values(1290, 60, 'Chair_B  디테일', [('위치  X', lambda s: f"{s['values']['Chair_B']['loc'][0]:.0f} cm")], 570, .05)]),
        S(2, '회전 스냅 15', '15도씩', over=[values(1290, 60, 'Chair_B  디테일', [('돌린 각도', lambda s: f"{-90 - s['values']['Chair_B']['rot'][1]:.0f}°")], 570, .05)]),
        S(3, '여섯 번이면 90도', over=[values(1290, 60, 'Chair_B  디테일', [('돌린 각도', lambda s: f"{-90 - s['values']['Chair_B']['rot'][1]:.0f}°")], 570, -1)])]),
    [S(0, '아이콘', '켜고 끄기', pic='1.2-51', view=SNAPVIEW, over=[*[frame(r, 'gold', .1 + .2 * i) for i, r in enumerate(ICONS.values())], *LABEL(ICONS)]),
         S(1, '숫자', '한 번에 움직이는 간격', pic='1.2-51', view=SNAPVIEW, over=[*[frame(r, 'blue', .1 + .2 * i) for i, r in enumerate(list(STEPS.values())[1:])], *LABEL(ICONS, at=-1)]),
         S(2, '간격 목록', '숫자를 누르면 나온다', (789, 133, 903, 364), pic='1.2-55', view=(580, 100, 1140, 367)), S(3, '자꾸 튄다면', '간격이 넓다', pic=('1.2-snap', 42, 200)),
         S(4, '숫자를 줄이거나 아이콘 끄기', '', ROW(765, 820), pic='1.2-51', view=SNAPVIEW, over=LABEL(['이동'], at=-1))],
    [S(0, '줄을 맞출 때', '눈대중으로 놓으면', pic=('1.2-tiles', 0, 130)), S(1, '틈이 생기고 삐뚤어진다', '폭 1미터 타일', pic=('1.2-tiles', 130, 251)), S(2, '이동 간격 100', '100센티미터 = 1미터', GRID100, pic='1.2-68', view=SNAPVIEW),
     S(3, '틈 없이 딱 맞는다', '', pic=('1.2-tiles', 264, 497)), S(4, '의자를 네 방향으로', '', pic=('1.2-four', 0, 173)), S(5, '회전 간격 90', '', ANGLE90, pic='1.2-69', view=SNAPVIEW)],
    [S(0, '크기 스냅', '맨 오른쪽', ROW(890, 955), pic='1.2-51', view=SNAPVIEW, over=LABEL(['크기'])), S(1, '간격 0.25', '1  →  1.25  →  1.5', pic=('1.2-grow', 0, 215), over=[values(1290, 60, 'Chair_B  디테일', [('스케일', size('Chair_B'))], 570, -1)]),
     S(3, '표면 스냅', '맨 왼쪽', ROW(712, 760), pic='1.2-51', view=SNAPVIEW, over=LABEL(['표면'])), S(4, '바닥이나 경사면에 붙는다', '', pic=('1.2-slope', 0, 275)), S(5, '물건이 갑자기 기울어진다면', '', pic=('1.2-slope', 60, 275)),
     S(6, '표면 스냅이 켜져 있는지', '파란색이면 켜진 것', ROW(712, 760), pic='1.2-51', view=SNAPVIEW, over=LABEL(['표면'], at=-1))],
]),
('카메라 움직이기', [
    dict(take='1.2-find', track=[(0, 20), (40, 107), (107, 107), (108, 236)], steps=[
        S(0, '카메라 움직이기'), S(1, '이름 고르기', 'Chair_B', over=[dialog(70, 90, 430, '아웃라이너', [('Chair_A', 'item'), ('Chair_B', 'item'), ('Table', 'item')], mark=1)]),
        S(2, 'F  ·  고른 물건으로', '뷰포트에 마우스를 올린 뒤', over=[key(180, 120, 'F', .1)]), S(3, '의자가 화면 가운데로', over=[key(180, 120, 'F', -1)])]),
    dict(take='1.2-wheel', track=[(20, 190), (190, 190), (190, 190), (290, 422)], steps=[
        S(0, '마우스 휠', '앞으로, 뒤로', over=[mouse(150, 170, 'wheel'), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, .1)]),
        S(1, '커 보여도', over=[mouse(150, 170, 'wheel', -1), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1)]),
        S(2, '의자의 값은 그대로', over=[values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1), frame((1276, 190, 1874, 352), 'gold', .1, True)]),
        S(3, '카메라가 다가간 장면', over=[mouse(150, 170, 'wheel', -1), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1)])]),
    dict(take='1.2-look', track=[(0, 47), (48, 179), (180, 221), (222, 467)], steps=[
        S(0, '오른쪽 버튼 누른 채', '마우스 움직이기', over=[mouse(150, 170, 'R')]), S(1, '그 자리에서 둘러보기', '고개 돌리기', over=[mouse(150, 170, 'R', -1)]),
        S(2, '의자가 화면 밖으로', over=[mouse(150, 170, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('위치', place('Chair_B'))], 570, .1)]),
        S(3, '의자의 위치는 그대로', over=[mouse(150, 170, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('위치', place('Chair_B'))], 570, -1)])]),
    dict(take='1.2-pan', track=[(0, 47), (48, 215), (216, 300), (300, 437)], steps=[
        S(0, '두 버튼을 함께 누르고 끌기', over=[mouse(150, 170, 'LR')]), S(1, '앞을 본 채 옆으로, 위로', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, .1)]),
        S(2, '고개를 돌릴 때와 비교', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, -1)]),
        S(3, '보는 방향은 그대로', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, -1)])]),
    dict(take='1.2-walk', track=[(20, 185), (198, 323), (336, 479), (479, 479), (479, 479)], steps=[
        S(0, '오른쪽 버튼  +  W A S D', over=[mouse(150, 170, 'R', -1), key(360, 100, 'W', .1), key(260, 200, 'A', .1), key(360, 200, 'S', .1), key(460, 200, 'D', .1)]),
        S(1, '걷듯이 움직이기', over=[mouse(150, 170, 'R', -1), key(360, 100, 'W', -1), key(260, 200, 'A', -1), key(360, 200, 'S', -1), key(460, 200, 'D', -1)]),
        S(2, 'E 위로, Q 아래로', over=[mouse(150, 170, 'R', -1), key(300, 150, 'E', .1), chip(420, 150, '위로', 'green', .1, 34, True), key(300, 260, 'Q', .8), chip(430, 260, '아래로', 'green', .8, 34, True)]),
        S(3, '버튼을 놓고 W', over=[mouse(150, 170, '', -1), key(300, 170, 'W', .1)]), S(4, '이동 도구가 켜진다', over=[mouse(150, 170, '', -1), key(300, 170, 'W', -1), chip(530, 170, '이동 도구', 'red', .1, 38, True)])]),
    dict(take='1.2-fov', track=[(20, 200), (204, 360), (372, 425), (425, 449)], steps=[
        S(0, '오른쪽 버튼  +  C', '좁게 보기', over=[mouse(150, 170, 'R', -1), key(320, 170, 'C', .1), values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, .1)]),
        S(1, '오른쪽 버튼  +  Z', '넓게 보기', over=[mouse(150, 170, 'R', -1), key(320, 170, 'Z', .1), values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)]),
        S(2, '카메라는 제자리', over=[values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)]),
        S(3, '한눈에 들어오는 넓이', '화각 (FOV)', over=[values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)])]),
    [S(0, '카메라 속도 (Camera Speed)', 'Perspective 버튼 오른쪽', SPEED, pic='1.2-51', view=(880, 90, 1440, 357)), S(2, '빠르면 낮추기', '', (1158, 167, 1362, 190), pic='1.2-58', view=(960, 90, 1520, 357)),
         S(3, '넓은 땅', '올리기', (1158, 167, 1362, 190), pic='1.2-58', view=(960, 90, 1520, 357), over=[arrow((1190, 178), (1340, 178), 'green', .1)]),
         S(4, '작은 부분', '내리기', (1158, 167, 1362, 190), pic='1.2-58', view=(960, 90, 1520, 357), over=[arrow((1340, 178), (1190, 178), 'blue', .1)]),
         S(5, '마우스 버튼을 누른 채 휠', '굴려도 바뀐다', (1106, 190, 1366, 224), pic='1.2-58', view=(960, 90, 1520, 357))],
]),
('툴바와 플레이', [
    [S(0, '메인 툴바', focus=BAR, pic='1.2-05', view=(0, 40, 640, 345)), S(1, '저장', '지금 레벨  ·  Ctrl + S', (12, 60, 42, 91), pic='1.2-05', view=(0, 40, 520, 288)),
         S(2, '물건이 안 골라지면', focus=(114, 60, 257, 92), pic='1.2-05', view=(0, 40, 520, 288)), S(3, '선택 모드 (Selection Mode)', focus=(114, 60, 257, 92), pic='1.2-05', view=(0, 40, 520, 288))],
    [S(0, '의자를 옮긴 다음 저장', 'Ctrl + S', pic=('1.2-axes', 396, 520), over=[key(180, 120, 'Ctrl', 1.), chip(300, 120, '+', 'sub', 1., 36, True), key(400, 120, 'S', 1.)]), S(1, '다른 레벨을 열었다가', '', pic=('1.2-village', 37)),
     S(2, '옮긴 자리에 그대로', '', pic=('1.2-axes', 520)), S(3, '저장하지 않고 다른 레벨을 열면', '', pic=('1.2-axes', 520)),
     S(4, '저장할지 묻는 창', '', pic=('1.2-axes', 520), kind=REMADE, over=[dialog(480, 240, 960, '저장하지 않은 내용', SAVE, '선택 항목 저장', 'button')]),
     S(5, '다른 자료까지 한꺼번에', '', pic=('1.2-axes', 520), kind=REMADE, over=[dialog(120, 110, 620, '파일', FILES)]), S(6, '파일  →  모두 저장 (Save All)', '', pic=('1.2-axes', 520), kind=REMADE, over=[dialog(120, 110, 620, '파일', FILES, mark=3, at=-1)])],
    [S(0, '선택 모드 버튼', '', (84, 34, 222, 66), view=MODES), S(1, '여러 편집 모드', '', (84, 76, 356, 212), view=MODES), S(2, '랜드스케이프 (Landscape)', '땅 만들기', (84, 104, 356, 130), view=MODES),
     S(3, '폴리지 (Foliage)', '풀과 나무 심기', (84, 131, 356, 157), view=MODES), S(4, '모델링 (Modeling)', '모양을 직접 바꾸기', (84, 186, 356, 212), view=MODES), S(5, '지금은 이름만', '', view=MODES), S(6, '평소에는 선택 모드', '', (84, 76, 356, 102), view=MODES)],
    [S(0, '추가 버튼', focus=(54, 40, 112, 77), view=(0, 0, 362, 172)), S(1, '라이트와 셰이프', '조명, 큐브', (74, 316, 306, 398), view=(0, 250, 362, 422)),
         S(2, '블루프린트', '게임의 규칙', (92, 22, 156, 63), pic='1.2-42', view=(0, 0, 546, 260)), S(3, '시퀀서', '카메라 연출', (26, 15, 84, 54), pic='1.2-44', view=(0, 0, 342, 163))],
    [S(0, '추가 메뉴', '', view=ADDTOP), S(1, '밖에서 만든 자료 가져오기', '', (58, 148, 306, 260), view=ADDTOP), S(2, '레벨에 놓을 액터', '종류별로 모여 있습니다', (58, 286, 306, 440), view=ADDLOW),
     S(3, '라이트 (Lights)', '조명', (74, 328, 306, 348), view=ADDLOW), S(4, '셰이프 (Shapes)', '기본 도형', (74, 364, 306, 384), view=ADDLOW)],
    [S(0, '포인트 라이트 (Point Light)', '라이트에서 꺼내기', pic=('1.2-redlight', 0, 59)), S(1, '테이블 위에 놓기', '', pic=('1.2-redlight', 60, 131)), S(2, '전구처럼 사방으로', '', pic=('1.2-redlight', 131), over=[SIDE_VALUES('흰색', .1)]),
     S(3, '빛의 색을 빨간색으로', '라이트 컬러 (Light Color)', pic=('1.2-redlight', 132, 200), over=[SIDE_VALUES('빨간색')]), S(4, '가까운 곳부터 붉게', '', pic=('1.2-redlight', 200, 239), over=[SIDE_VALUES('빨간색')])],
    [S(0, '줄에 마우스 올리기', '아웃라이너', (7, 233, 448, 254), pic='1.2-65', view=(0, 140, 560, 407)), S(1, '맨 왼쪽의 눈 아이콘', '', (8, 234, 30, 253), pic='1.2-65', view=(0, 140, 560, 407)), S(2, '액터를 잠깐 숨기기', '지워지지는 않습니다', (8, 234, 30, 253), pic='1.2-66', view=(0, 140, 560, 407)),
     S(3, 'DirectionalLight 숨기기', '햇빛', pic=('1.2-redlight', 200, 239)), S(4, '하늘까지 어두워집니다', '', pic=('1.2-redlight', 240, 371)), S(5, '빨간 조명이 비추는 곳만', '', pic=('1.2-redlight', 371)), S(6, '다시 누르면 원래대로', '', pic=('1.2-redlight', 360, 431))],
    dict(board=nodes, steps=[S(0, '블루프린트 (Blueprint)', '코드를 쓰지 않고 동작 만들기'), S(2, '노드 (Node)', '선으로 이어서 순서 만들기'), S(3, '문 앞에 오면 문을 연다', ''), S(5, '뒤에서 직접 만들기', '')]),
    dict(board=film, steps=[S(0, '시퀀서 (Sequencer)', '영상을 만드는 도구'), S(1, '게임 중간에 나오는 영화 같은 장면', ''), S(2, '카메라', '0.4초부터 다가가기'), S(3, '문', '카메라가 멈추면 열리기'), S(4, '시간에 맞춰 정한 장면', '')]),
    [
        S(0, '플레이 (Play)', focus=(484, 62, 510, 90), pic='1.2-05', view=(303, 40, 930, 338)), S(1, '만든 게임이 바로 실행', pic='1.2-05', view=(303, 100, 930, 398), over=[chip(400, 136, '플레이 중', 'green', .1, 34)]),
        S(2, '보던 곳과 다른 데서 시작', pic=('1.2-icons', 20)), S(3, '플레이어 스타트 (Player Start)', '시작하는 자리', START, pic=('1.2-icons', 20)), S(4, 'Esc  ·  편집 화면으로', pic='1.2-05', view=(303, 100, 930, 398), over=[key(960, 780, 'Esc', .1)])],
    [S(0, 'WASD  +  마우스', '날아다니듯 둘러보기', pic=('1.2-walk', 20, 185), over=[PLAYING(), *KEYS_WASD(.1)]), S(2, '캐릭터를 만들지 않았는데도', '', pic=('1.2-walk', 198, 323), over=[PLAYING(), *KEYS_WASD(-1)]),
     S(3, '엔진에 들어 있는 기본 조작', '', pic=('1.2-walk', 323, 479), over=[PLAYING(), *KEYS_WASD(-1)]), S(4, '레벨에 놓인 소리', '함께 재생됩니다', pic=('1.2-walk', 479), over=[PLAYING()]), S(6, '일시 정지  ·  정지', '플레이 옆의 버튼', (56, 6, 118, 48))],
    dict(take='1.2-played', track=[(10, 170), (180, 245), (245, 245), (245, 245)], steps=[
        S(0, '플레이하는 동안', over=[chip(280, 90, '플레이 중', 'green', -1, 42, True)]), S(1, '멈추면 원래 자리로', over=[chip(280, 90, '멈춤', 'gold', .1, 42, True)]),
        S(2, '계속 남기려면'), S(3, '멈춘 뒤에 고치고 저장', over=[key(830, 780, 'Ctrl', .1), key(990, 780, 'S', .1)])]),
    [S(0, '플랫폼 메뉴', '윈도우, 안드로이드', (50, 208, 262, 390), view=PLATFORMS), S(1, '기기별 이름', '', (50, 208, 262, 390), view=PLATFORMS), S(2, '그 기기에서 실행되는 파일', '', view=PLATFORMS), S(4, '패키징 (Packaging)', '실행 파일로 묶기', view=PLATFORMS),
     S(5, '경고 표시', '아직 준비되지 않은 기기', (50, 208, 262, 360), view=PLATFORMS), S(6, '지금 쓸 수 있는 것', 'Windows', (50, 362, 262, 390), view=PLATFORMS)],
    [S(0, '세팅', '자주 쓰는 세 가지', (50, 114, 330, 204), view=SETUP), S(2, '월드 세팅 (World Settings)', '지금 레벨에만', (50, 114, 330, 144), view=SETUP), S(3, '프로젝트 세팅 (Project Settings)', '게임 전체에', (50, 144, 330, 174), view=SETUP),
     S(5, '플러그인 (Plugins)', '기능을 더하는 묶음', (50, 174, 330, 204), view=SETUP), S(6, '필요할 때 하나씩', '', view=SETUP)],
]),
('확인과 정리', [
    dict(take='1.2-cube', track=[(0, 10), (10, 40), (48, 227), (240, 371), (371, 371)], steps=[
        S(0, '직접 확인해 보기'), S(1, 'X 값 적어 두기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, .1)]),
        S(2, '① 카메라로 다가갔다 물러나기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)]),
        S(3, '② 빨간 화살표로 옮기기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)]),
        S(4, 'X 값은 언제 바뀌었나?', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)])]),
    dict(board=homework, steps=[S(0, '오늘의 과제', ''), S(1, '새 레벨 만들기', ''), S(2, '저장', ''), S(3, '의자와 테이블 놓기', ''), S(4, '옮기고, 돌리고, 크기 바꾸기', ''), S(5, '내 레벨 꾸미기', '')]),
    dict(board=idea, steps=[S(0, '따라 하기', ''), S(2, '만들고 싶은 게임 떠올리기', ''), S(3, '어울리는 에셋 찾기', '레벨에 하나씩 놓기'), S(4, '구상을 화면으로', '가장 중요한 연습')]),
    dict(board=mine, steps=[S(0, '따라 하기는 과정', ''), S(1, '내 게임을 만드는 것이 목적', ''), S(2, '상점에 올리기', ''), S(3, '포트폴리오', ''), S(4, '수업 예제', ''), S(5, '내 프로젝트도 조금씩', '')]),
    dict(board=recap, steps=[S(0, '화면만 달라졌다', '카메라'), S(1, '값이 달라졌다', '물건'), S(2, '다음 시간  2.1', '기본 도형으로 물체 만들기'), S(3, '큐브와 공으로 물건 만들기')]),
]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
