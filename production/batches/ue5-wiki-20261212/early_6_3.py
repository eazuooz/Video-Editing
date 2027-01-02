"""Pictures of the scenes added to lesson 6.3: what UI, HUD and UMG are, the designer, the way of a sentence to the screen, practice,
and of the scenes drawn again after the review of 2026-12-31 (REDRAWN).

The game behind the drawn screens is viewport/takes_6_1.py; the words on it are drawn, the finished screen is the capture 6.3-21.
"""
import functools

import numpy as np

from late_kit import *

import late_kit as kit

WIDGET = '6.3-07'
FIRST = '텍스트 블록'          # the words typed into the text block; the level writes 'Hello Widget!' over them later
CANVAS = '#262626'            # the designer's canvas in the captures
AREAS = {'palette': (2, 92, 200, 396), 'canvas': (206, 92, 944, 690), 'tree': (2, 402, 200, 690), 'details': (948, 92, 1278, 690)}


def heart(im, x, y, w, part, on=False):
    box(im, (x, y, x + w, y + round(w * .13)), '#22282C', 6, GOLD if on else ivory, 5 if on else 3)
    box(im, (x + 5, y + 5, x + 5 + round((w - 10) * part), y + round(w * .13) - 5), '#E0534A', 4)


def pause(im, x, y, r, on=False):
    box(im, (x - r, y - r, x + r, y + r), '#22282C', 10, GOLD if on else ivory, 5 if on else 3)
    for d in (-1, 1):
        box(im, (x + d * r // 3 - r // 9, y - r // 2, x + d * r // 3 + r // 9, y + r // 2), ivory, 2)


def menu(im, rect, on=False):
    x0, y0, x1, y1 = rect
    m = (x0 + x1) // 2
    box(im, rect, '#1B2A33', 6, GOLD if on else LINE, 5 if on else 3)
    base.fit_text(im, m, y0 + (y1 - y0) * .22, '나의 게임', 60, x1 - x0 - 80, ivory, 'mm')
    for k, w in enumerate(('시작하기', '설정', '끝내기')):
        y = y0 + (y1 - y0) * (.45 + .17 * k)
        box(im, (m - 150, round(y - 30), m + 150, round(y + 30)), '#E9A93B' if k == 0 else '#33464F', 10)
        tx(im, (m, round(y)), w, 34, '#1A1405' if k == 0 else ivory, 'mm')


LEFT, RIGHT = (70, 130, 910, 603), (1010, 130, 1850, 603)
RUN = game(RIGHT)


def hud(im, t, x0, y0, on=(), score='점수  120'):
    heart(im, x0 + 34, y0 + 34, 250, .7, 0 in on)
    say(im, (x0 + 420, y0 + 54), f'0:{max(0, 47 - int(t)):02d}', 46, GOLD if 1 in on else ivory, 'mm')
    pause(im, x0 + 780, y0 + 54, 30, 2 in on)
    say(im, (x0 + 34, y0 + 110), score, 36, GOLD if 3 in on else ivory)


def names(im, t, starts, j):
    """UI is every screen, HUD the part that stays while playing, UMG the tool, a widget one part."""
    if j == 0:
        for k, w in enumerate(('UI', 'HUD', 'UMG', '위젯 (Widget)')):
            if t > .25 * k:
                x = 250 + 470 * k
                box(im, (x - 200, 380, x + 200, 520), PANEL, 14, GOLD, 4)
                base.fit_text(im, x, 450, w, 58, 370, ivory, 'mm')
        return
    menu(im, LEFT)
    RUN(im, t), hud(im, t, RIGHT[0], RIGHT[1], (3,) if j == 5 else ())
    tx(im, (490, 650), '시작 메뉴', 38, SUB, 'mm'), tx(im, (1430, 650), '플레이하는 동안', 38, SUB, 'mm')
    if j == 1:
        ImageDraw.Draw(im).rounded_rectangle((36, 40, 1884, 700), 18, outline=GOLD, width=6)
    if j in (2, 3):
        base.marker(im, (RIGHT[0] + 16, RIGHT[1] + 14, RIGHT[2] - 12, RIGHT[1] + 146))
    if j == 5:
        base.marker(im, (RIGHT[0] + 22, RIGHT[1] + 82, RIGHT[0] + 240, RIGHT[1] + 140))
    word = {1: 'UI  =  사람이 보고 누르는 화면 전부', 2: 'HUD', 3: 'HUD  =  플레이하는 동안 계속 떠 있는 정보', 4: 'UMG  =  이런 화면을 만드는 언리얼의 도구', 5: '위젯 (Widget)  =  그 도구로 만든 부품 하나'}[j]
    base.fit_text(im, 960, 790, word, 56, 1760, GOLD, 'mm')
    if j == 1:
        tx(im, (960, 86), 'UI', 46, GOLD, 'mm')


def parts(im, t, starts, j):
    """The score alone, then the other parts one after another."""
    n = 0 if j < 2 else 4
    late = [starts[2] + .15 + .75 * k for k in range(4)]
    seen = [k for k in range(4) if j > 2 or j == 2 and t > late[k]]
    RUN(im, t)
    x, y = RIGHT[:2]
    say(im, (x + 34, y + 110), '점수  120', 36, GOLD if j == 0 else ivory)
    now = max(seen) if seen and j == 2 else None
    if 0 in seen: heart(im, x + 34, y + 34, 250, .7, now == 0)
    if 1 in seen: say(im, (x + 420, y + 54), f'0:{max(0, 47 - int(t)):02d}', 46, GOLD if now == 1 else ivory, 'mm')
    if 2 in seen: pause(im, x + 780, y + 54, 30, now == 2)
    if 3 in seen: menu(im, LEFT, now == 3)
    if j == 0:
        dart(0, (720, 300), (1030, 246))(im, t, starts, j)
        tx(im, (560, 300), '점수판', 60, GOLD, 'mm')
    if j == 1:
        tx(im, (490, 366), '훨씬 넓다', 60, GOLD, 'mm')
    for k, w in enumerate(('체력 막대', '남은 시간', '일시 정지 버튼', '시작 메뉴')):
        if k in seen:
            cx = 270 + 460 * k
            box(im, (cx - 210, 690, cx + 210, 780), PANEL, 12, GOLD if now == k or j == 3 else LINE, 4)
            tx(im, (cx, 735), w, 42, ivory, 'mm')


def errornode(im, t, starts, j):
    p = g.node(im, 610, 250, 700, '위젯 생성  (Create Widget)', [('', EXEC), ('Class   클래스 선택', '#7A5BD0'), ('Owning Player', OBJECT)], [('', EXEC), ('Return Value', OBJECT)], HEAD['call'], edge='#E0534A' if j >= 5 else LINE)
    x0, y0, x1, y1 = p['box']
    if j >= 5:
        errorband(5, x0, y1 + 8, x1 - x0)(im, t, starts, j)
    if j in (2, 3, 6):
        q = p['Class   클래스 선택']
        base.marker(im, (q[0] - 26, q[1] - 32, q[0] + 380, q[1] + 32))
    return p


SCREEN = (1250, 250, 1870, 610)
VIEW = game(SCREEN)


def route(im, t, starts, j, who):
    """Level -> variable -> text on the screen. who: which part the scene is about, one entry a step."""
    old, new = FIRST, 'Hello Widget!'
    way = who[j]
    has = lambda w: any(w in who[k] for k in range(j + 1))
    since = lambda w: starts[min(k for k in range(len(who)) if w in who[k])]
    written = has('write') and t > since('write') + .9
    shown = has('show') and t > since('show') + .5
    if has('level'):
        p = g.node(im, 60, 350, 430, 'SET', [('', EXEC), ('Message', STRING), ('Target', OBJECT)], [('', EXEC)], HEAD['value'], edge=GOLD if 'level' in way else LINE)
        tx(im, (275, 290), '레벨 블루프린트', 42, ivory, 'mm')
        base.fit_text(im, 275, 652, f'"{new}"', 42, 420, '#F7A8E2', 'mm')
    if has('var'):
        box(im, (650, 340, 1040, 540), '#4A2443', 16, GOLD if 'var' in way else '#F06BD0', 5)
        tx(im, (845, 290), '변수  Message', 42, ivory, 'mm')
        base.fit_text(im, 845, 440, new if written else old, 50, 350, '#F7A8E2', 'mm')
    if has('screen'):
        VIEW(im, t)
        moved = ramp(t, since('move'), since('move') + 1.) if has('move') else 0
        x, y = 1280 + round(285 * moved), 292 + round(270 * moved)
        color = '#FFD65D' if moved > .5 else ivory
        say(im, (x, y), new if shown else old, 38, color)
        tx(im, (1560, 660), '위젯의 글자', 42, ivory, 'mm')
        if 'text' in way:
            ImageDraw.Draw(im).rounded_rectangle((SCREEN[0] - 6, SCREEN[1] - 6, SCREEN[2] + 6, SCREEN[3] + 6), 8, outline=GOLD, width=6)
    if has('read'):
        base.shaft(im, (1056, 440), (1234, 440), '#F06BD0', ramp(t, since('read'), since('read') + .6), 11)
        tx(im, (1145, 390), '읽는다', 36, ivory, 'mm')
    if has('write'):
        base.shaft(im, (506, 440), (636, 440), COLORS['gold'], ramp(t, since('write'), since('write') + .6), 11)
        tx(im, (571, 390), '적는다', 36, ivory, 'mm')


HOW = ['screen text', 'screen', 'var', 'text read', 'level write', 'show text']
WHY = [('level var screen read write show'), 'level', 'text', 'text', 'move text', 'level', '']


def ask(im, t, starts, j):
    """Every picture asks the function; with many texts there are many questions."""
    changed = j >= 3 and t > starts[3] + .5
    if j < 4:
        n = int(t * 3) % 6 if j else 0
        for i in range(6):
            x = 60 + 306 * i
            r = (x, 120, x + 280, 360)
            play(im, r, '6.1-view', 230 + 30 * i, (.24, .1, .76, .87), GOLD if n == i else LINE)
            if i <= n or j == 0:
                say(im, (x + 14, 152), 'Hello Widget!' if changed else FIRST, 30)
        box(im, (640, 560, 1280, 760), '#4A2443', 16, GOLD if j == 3 else '#F06BD0', 5)
        tx(im, (960, 610), '변수  Message', 38, SUB, 'mm')
        tx(im, (960, 690), 'Hello Widget!' if changed else FIRST, 54, '#F7A8E2', 'mm')
        if j:
            x = 200 + 306 * n
            base.shaft(im, (x, 372), (960 + round((x - 960) * .25), 548), COLORS['gold'], 1., 9)
            box(im, (1340, 600, 1860, 710), INK, 12, GOLD, 3)
            tx(im, (1600, 655), '지금은 뭐라고 쓸까?', 40, ivory, 'mm')
        return
    calm = j >= 6
    beat = int(t * 6)
    for i in range(48):
        x, y = 90 + 220 * (i % 8), 110 + 84 * (i // 8)
        asks = (beat + i) % 2 == 0 if not calm else i == (int(t * 1.2) * 11 + 5) % 48
        box(im, (x, y, x + 204, y + 66), PANEL, 8, GOLD if asks else LINE, 4 if asks else 2)
        tx(im, (x + 74, y + 34), f'글자 {i + 1}', 30, ivory if asks else SUB, 'mm')
        if asks:
            tx(im, (x + 170, y + 34), '?' if not calm else '!', 40, GOLD, 'mm')
    base.fit_text(im, 960, 720, '바뀐 글자만 고쳐 쓴다' if calm else '글자마다, 그릴 때마다 묻는다', 56, 1700, GREEN if calm else GOLD, 'mm')


def task(im, t, starts, j, hint=False):
    """Two texts in the upper corners; in the hint the second is anchored to the right corner and follows it."""
    if hint:          # steps of the hint: 0 the right text, 1 its anchor, 2 what an anchor is, 3 where to set it, 4 the screen changes
        wave, j = (0 if j < 4 else .5 - .5 * math.cos((t - starts[4]) * 2.1)), (5, 6, 6, 6, 7)[j]
    else:
        wave = 0
    x0, x1 = 250, 1670 - round(430 * wave)
    r = (x0, 110, x1, 690)
    part_w = min(1., .84 * 1080 / 1920 * (x1 - x0) / 580)
    n = round(t * 60) % 418
    play(im, r, '6.1-view', 210 + (n if n < 210 else 418 - n), (.5 - part_w / 2, .08, .5 + part_w / 2, .92))
    if j >= 1:
        say(im, (x0 + 34, 164), '안녕하세요!' if j >= 2 else '글자 1', 52, GOLD if j in (1, 2) else ivory)
    if j >= 3:
        say(im, (x1 - 34, 164), '얌얌코딩', 52, GOLD if j in (3, 5) else ivory, 'rm')
    if j == 4:
        for k, (n_, x, tox) in enumerate((('Message', 560, 420), ('MyName', 1360, 1540))):
            box(im, (x - 190, 420, x + 190, 530), '#4A2443', 14, GOLD, 4)
            tx(im, (x, 475), n_, 46, '#F7A8E2', 'mm')
            base.shaft(im, (x, 408), (tox, 214), '#F06BD0', ramp(t, starts[4], starts[4] + .6), 10)
    if j >= 6:
        c = (x1 - 14, 124)
        for dx, dy in ((-1, 0), (0, 1)):
            ln(im, [c, (c[0] + 60 * dx, c[1] + 60 * dy)], GREEN, 10)
        circle(im, c[0], c[1], 14, GREEN, ivory, 3)
        if not hint:
            base.fit_text(im, (x0 + x1) / 2, 770, '앵커 (Anchor):  오른쪽 위', 52, 1300, GREEN, 'mm')
    elif not hint:
        tx(im, (960, 780), '오늘의 과제', 52, GOLD, 'mm')




# --- scenes drawn again after the review of 2026-12-31 ----------------------------------------------
# The finished scenes showed the editor after a step, not the step: the menu that makes the widget blueprint, the text
# block inside the panel, the words on the canvas, the Bind menu, the first play. Names of menus and windows are those
# of the installed 5.8 source (WidgetBlueprintFactory.cpp, SPropertyBinding.cpp, CanvasSlotCustomization.cpp, Widget.cpp).

def shown(step, paint, until=None):
    return lambda im, t, starts, j: kit._show(im, t, starts, step, paint, until)


def words(im, rect, text, on=False):
    """The text of MyWidget1 on a game picture in rect, at the place and size it has in the capture 6.3-20."""
    s = (rect[2] - rect[0]) / 1920
    x, y, size = rect[0] + round(78 * s), rect[1] + round(92 * s), max(22, round(64 * s))
    tx(im, (x + 3, y + 3), text, size, '#27364F')
    tx(im, (x, y), text, size, '#FFFFFF')
    if on:
        base.marker(im, (x - 20, y - round(size * .78), x + round(font(size).getlength(text)) + 20, y + round(size * .78)))


def played(im, rect, text, on=False):
    """The level before the level blueprint writes anything: the take of 6.2 (same level, no widget), the words drawn on it."""
    play(im, rect, '6.2-47', 0)
    words(im, rect, text, on)


@functools.lru_cache(1)
def greeting():
    """The letters of the widget as the take 6.3-21 shows them: the same view with the widget and without it (6.2-47)."""
    spot_ = (66, 52, 480, 130)
    a, b = (np.asarray(pic_of(k).convert('RGB').crop(spot_)).astype(float) for k in (('6.3-21', 0), ('6.2-47', 0)))
    share = np.clip(((a - b) / (255 - b)).min(2), 0, 1)
    return Image.fromarray((np.clip((share - .15) / .7, 0, 1) * 255).astype('uint8')), spot_[:2]


def crossing(im, t, keys=False, gap=False):
    """The finished level of 6.3-21, seen nearer: the camera goes from side to side, the words stay. The take is one
    swing of 360 frames; the ball is farthest right at frame 90 (camera left) and farthest left at 270."""
    n = (80 + round(t * 60)) % 360
    _, f = moment(('6.3-21', n, n), 0)
    im.paste(f.crop((384, 356, 1536, 904)).resize((W, EDGE), LANCZOS), (0, 0))
    mask, (x, y) = greeting()
    for d, color in ((3, '#27364F'), (0, '#FFFFFF')):
        im.paste(Image.new('RGB', mask.size, color), (x + d, y + d), mask)
    if not gap:
        base.marker(im, (54, 46, 486, 134))
    if keys:
        for k, (x, name) in enumerate(((890, '←'), (1030, '→'))):
            held = (90 <= n < 270) == bool(k)
            box(im, (x - 52, 786, x + 52, 872), '#090C0F', 12)
            box(im, (x - 52, 782 + 8 * held, x + 52, 858 + 8 * held), GOLD if held else '#F3F5F4', 12, '#9FB0B8', 3)
            tx(im, (x, 820 + 8 * held), name, 44, '#12181C', 'mm')
    if gap:
        for a, b in (((4, 92), (70, 92)), ((190, 4), (190, 54))):
            ln(im, [a, b], '#12202A', 14), ln(im, [a, b], GREEN, 7)
        plate(im, 880, 92, '모서리까지의 간격은 그대로', GREEN, 38)


def ask_umg(im, t, starts, j):
    if j < 2:
        base.fit_text(im, 960, 742, 'UMG  =  언리얼의 UI 제작 도구', 58, 1500, GOLD, 'mm')
        if j == 1 and t > starts[1] + .25:
            base.marker(im, (544, 82, 760, 138))


MENUS = (window(2, (70, 220, 590, 410), 'Content Drawer', ['＋ Add      추가'], {2: 0}),
         window(3, (690, 220, 1230, 560), 'Add 메뉴', [('…', SUB), 'User Interface  ▶     유저 인터페이스', ('…', SUB)], {3: 1}),
         window(4, (1330, 220, 1860, 480), 'User Interface', ['Widget Blueprint     위젯 블루프린트', ('…', SUB)], {4: 0}),
         dart(3, (604, 330), (676, 330)), dart(4, (1244, 390), (1316, 350)),
         text(2, 960, 700, '콘텐츠 드로어는 에디터 왼쪽 아래의 Content Drawer 버튼으로 엽니다', 38, SUB),
         text(2, 960, 110, '레벨 에디터에서', 44, ivory))


def asset(im, t, starts, j):
    """The new asset in the Content Drawer, named and opened."""
    if j != 1:
        return
    x, y = 780, 210
    box(im, (x, y, x + 360, y + 420), '#22272C', 14, GOLD, 4)
    box(im, (x + 40, y + 36, x + 320, y + 290), '#31566E', 10)
    for k in range(3):
        box(im, (x + 90, y + 100 + 56 * k, x + 270 - 40 * k, y + 128 + 56 * k), '#DCE6EA', 6)
    box(im, (x + 30, y + 318, x + 330, y + 384), '#0D1114', 8, '#4AA8F0', 3)
    tx(im, (x + 180, y + 351), 'MyWidget1', 40, ivory, 'mm')
    tx(im, (960, 110), '콘텐츠 드로어에 생긴 새 에셋', 44, ivory, 'mm')
    if t > starts[1] + 1.1:
        base.fit_text(im, 960, 720, '이름을 MyWidget1로 정하고  →  더블 클릭으로 열기', 46, 1500, GOLD, 'mm')


def tree(im, t, starts, j):
    if j >= 2:
        base.shaft(im, (382, 716), (1196, 468), COLORS['gold'], ramp(t, starts[2], starts[2] + .6), 8)
    if j >= 3 and t > starts[3] + .3:
        x = 1318
        ln(im, [(x, 372), (x, 452), (x + 56, 452)], GOLD, 6)
        base.fit_text(im, 1550, 640, '한 칸 안쪽  =  패널 안에 들어 있다', 44, 620, GOLD, 'mm')


def first_play(im, t, starts, j):
    if j == 2:
        for k, name in enumerate(('MyWidget1', 'MyMap4  레벨 블루프린트')):
            x = 560 + 800 * k
            box(im, (x - 330, 700, x + 330, 810), PANEL, 12, GOLD, 4)
            base.fit_text(im, x, 732, name, 36, 620, SUB, 'mm')
            tx(im, (x, 778), 'Compile  →  Save', 38, ivory, 'mm')
    if j >= 3:
        kit._show(im, t, starts, 3, lambda to: played(to, PLAY, FIRST, j == 4 and t > starts[4] + .25))
    if j == 4 and t > starts[4] + .3:
        plate(im, 960, 770, '왼쪽 위에 이 문구가 보이면 성공', GOLD, 44)


PLAY = (240, 44, 1680, 854)
OLD_PLAY, NEW_PLAY = (60, 150, 920, 634), (1000, 150, 1860, 634)


def before_after(im, t, starts, j):
    if j < 1:
        return
    def paint(to):
        played(to, OLD_PLAY, FIRST, j == 1)
        for r, name, below, lit_ in ((OLD_PLAY, '처음 플레이', '디자이너에 적어 둔 문구', False), (NEW_PLAY, '지금', '레벨이 써 준 문장', True)):
            cx = (r[0] + r[2]) // 2
            tx(to, (cx, r[3] + 50), name, 46, GOLD if lit_ else ivory, 'mm')
            tx(to, (cx, r[3] + 104), below, 34, SUB, 'mm')
        base.shaft(to, (926, 392), (994, 392), COLORS['gold'], 1., 10)
    kit._show(im, t, starts, 1, paint)
    if j >= 2:
        q = ramp(t, starts[2], starts[2] + .4)
        if q > 0:
            base.fit_text(im, 960, 846, '레벨의 SET Message   →   변수 Message   →   GetText_0   →   화면의 글자', 40, 1800, GOLD if j == 3 else ivory, 'mm')


def anchor_at(im, t, starts, j):
    """Where the anchor is set: the Anchors row of the Details panel, and the choice at the upper right."""
    if j == 2:
        base.fit_text(im, 960, 790, '앵커 (Anchor)  =  글자가 화면의 어디를 기준으로 삼을지', 50, 1800, GREEN, 'mm')
    if j == 3:
        box(im, (1090, 300, 1500, 650), '#22272C', 14, '#56656E', 3)          # the choice: a small screen with its upper right corner taken
        x, y = 1190, 390
        box(im, (x, y, x + 210, y + 130), '#12171B', 6, '#9FB0B8', 3)
        box(im, (x + 140, y + 12, x + 198, y + 42), GREEN, 4)
        ln(im, [(x + 210, y - 18), (x + 210, y + 30)], GREEN, 7), ln(im, [(x + 162, y), (x + 228, y)], GREEN, 7)
        base.marker(im, (x - 18, y - 26, x + 234, y + 146))
        tx(im, (1295, 600), '오른쪽 위', 42, GOLD, 'mm')
        base.shaft(im, (1016, 540), (1078, 500), COLORS['gold'], 1., 9)
        base.fit_text(im, 960, 790, 'Details에서 Anchors를 찾아  오른쪽 위를 고른다', 50, 1800, GREEN, 'mm')
    if j in (1, 4):
        base.fit_text(im, 960, 790, '앵커 (Anchor):  오른쪽 위' if j == 1 else '화면 크기가 달라져도 모서리를 따라간다', 52, 1800, GREEN, 'mm')
    if j == 0:
        tx(im, (960, 780), '오른쪽 글자의 힌트', 52, GOLD, 'mm')


TEXT04, TEXT07 = (286, 246, 360, 274), (282, 240, 420, 274)          # the text block on the canvas, small and at size 48
ZOOM = (200, 196, 760, 462)
BACK = field((284, 240, 480, 274), FIRST, CANVAS, '#FFFFFF', size=90)          # the first words again, at size 48
PANEL_TAG = chip(960, 100, '오른쪽 Details 패널을 크게 본 모습', 'green', size=36, screen=True)
FONT_TAG = chip(1500, 640, '오른쪽 Details 패널을 크게 본 모습', 'green', size=34, screen=True)
BIND = field((600, 74, 666, 94), 'Bind  ▼', '#3A3A3A', '#E6E6E6', pad=6)
PICK = field((600, 98, 738, 122), 'Create Binding', '#151515', '#F0F0F0', pad=8)

REDRAWN = {
'움직이지 않는 글자': B(lambda im, t, s, j: crossing(im, t))(
    S(0, '카메라를 옮기면 공이 화면을 가로지른다', kind=REMADE), S(1, '글자는 이 자리에', kind=REMADE)),
'화면 가장자리와 거리 재기': B(lambda im, t, s, j: crossing(im, t, True, j == 2))(
    S(0, '방향키로 카메라 옮기기', '← →', kind=REMADE), S(1, '공은 움직여 보인다', '움직인 것은 카메라', kind=REMADE), S(2, '모서리와의 간격은 그대로', kind=REMADE)),
'글자를 담을 위젯': B(shot(0, (528, 70), .45, '6.3-20', until=2), ask_umg, during(2, 99, *MENUS))(
    S(0, 'UMG', '언리얼의 UI 제작 도구', kind='UE 5.8  실습 재현'), S(1, '이 글자를 UMG로 만든다', kind='UE 5.8  실습 재현'), S(2, 'Content Drawer → Add', '추가'),
    S(2, 'User Interface', '유저 인터페이스', late=1.7), S(3, 'Widget Blueprint', '위젯 블루프린트')),
'디자이너와 그래프': B(window(0, (560, 170, 1360, 600), 'Pick Parent Class for New Widget Blueprint', [('COMMON', SUB), 'User Widget', ('ALL CLASSES    …', SUB)], {0: 1}, until=1),
    text(0, 960, 110, '위젯 블루프린트를 고르면 뜨는 창', 44, ivory, until=1), asset, shot(2, (0, 0), 1.5, '6.3-02', {2: (1041, 65, 1159, 89), 3: (1180, 65, 1258, 89)}, (0, 0, 1280, 609), color=INK))(
    S(0, 'User Widget', '부모 클래스를 고르는 창에서 선택'), S(1, 'MyWidget1', '이름을 정하고 더블 클릭으로 열기'), S(2, 'Designer', '글자를 어디에 놓을까?', kind='에디터 안내'), S(3, 'Graph', '무슨 글자를 보여 줄까?', kind='에디터 안내')),
'텍스트를 패널 안에 넣기': B(shot(0, (50, 100), 1.6, '6.3-04', {0: (6, 203, 186, 225), 1: TEXT04, (2, 3, 4): (8, 452, 200, 486)}, (0, 100, 700, 500)),
    window(2, (1230, 150, 1870, 520), '계층구조  (Hierarchy)', ['▼  [MyWidget1]', '      ▼  [Canvas Panel]', '            [Text] "Text Block"'], {2: 2, 3: 2, 4: 2}),
    text(2, 1550, 566, '[Canvas Panel]의 삼각형을 펼친 모습', 34, SUB), tree)(
    S(0, 'Palette → COMMON → Text', 'COMMON 목록을 아래로 내리면 Text', kind='에디터 안내'), S(1, '캔버스 왼쪽 위에 놓기', 'Text Block이라는 글자가 생긴다', kind='에디터 안내'),
    S(2, 'Hierarchy → [Canvas Panel]', '삼각형을 눌러 펼친다'), S(3, '한 칸 안쪽에 Text Block'), S(4, '패널 안에 들어갔다는 표시')),
'처음 보일 문구': [
    S(0, 'Text Block 선택', '캔버스나 Hierarchy에서 글자 클릭', TEXT04, pic='6.3-04', view=(0, 60, 1280, 700)),
    S(1, 'Details → Content', '오른쪽 Details 패널', (5, 46, 150, 68), over=[PANEL_TAG], kind=REMADE),
    S(2, 'Text', '텍스트 블록 입력', (318, 72, 548, 96), over=[PANEL_TAG], kind=REMADE),
    S(3, '캔버스의 글자', '입력한 문구로 바뀐다', (288, 248, 372, 272), pic='6.3-04', view=ZOOM, over=[field((290, 250, 376, 270), FIRST, CANVAS, '#FFFFFF')], kind=REMADE),
    S(4, '부품을 잘 골랐다', '', (288, 248, 372, 272), pic='6.3-04', view=ZOOM, over=[field((290, 250, 376, 270), FIRST, CANVAS, '#FFFFFF')], kind=REMADE)],
'읽기 좋은 글자 크기': [
    S(0, 'Appearance → Font', 'Details에서 Font 항목 펼치기', (5, 74, 150, 95), over=[FONT_TAG], kind=REMADE),
    S(1, 'Font Family  ·  Typeface', 'Roboto  ·  Bold', (318, 100, 468, 150), over=[FONT_TAG], kind=REMADE),
    S(2, 'Size', '48', (318, 154, 450, 177), over=[FONT_TAG], kind=REMADE),
    S(3, '캔버스의 글자', '크고 굵어진다  ·  Color and Opacity는 흰색 그대로', TEXT07, pic=WIDGET, view=ZOOM, over=[BACK], kind=REMADE)],
'한 줄에 들어갈 공간': [
    S(0, 'Hello Widget!', 'Text 칸에 넣어 너비 확인', (282, 240, 420, 274), view=ZOOM),
    S(1, '오른쪽으로 늘리기', '선택하면 생기는 오른쪽 핸들 드래그', (404, 244, 428, 272), view=ZOOM),
    S(2, '텍스트 블록으로 되돌리기', 'Text 칸에 처음 문구를 다시 입력', TEXT07, view=ZOOM, over=[BACK], kind=REMADE),
    S(3, '지금은 다른 문구로', 'Hello Widget!은 나중에 레벨이 써 준다', TEXT07, view=ZOOM, over=[BACK], kind=REMADE),
    S(6, 'Compile → Save', '툴바 왼쪽에서 차례로 클릭', (116, 64, 192, 90), view=(0, 58, 620, 353), over=[BACK], kind=REMADE)],
'언제 무엇을 띄울까?': B(shot(0, (105, 170), 1.5, '6.3-13', {0: (165, 76, 362, 100), 1: (594, 70, 864, 104)}, until=3), first_play)(
    S(0, 'BeginPlay → Create My Widget 1 Widget', '흰 선 잇기', kind='에디터 안내'), S(1, '→ Add to Viewport', '생성 다음에 화면 추가', kind='에디터 안내'),
    S(2, 'Compile → Save', '위젯과 레벨 블루프린트 각각', kind='에디터 안내'), S(3, 'Play', '처음 적은 문구가 보이는지', kind=REMADE), S(4, '왼쪽 위에 텍스트 블록', '처음 플레이의 모습', kind=REMADE)),
'표시할 문구를 함수에 묻기': [
    S(0, '글자도 따라 바뀌어야 한다', '지금은 적어 둔 문구만 보인다', TEXT07, pic=WIDGET, view=(0, 60, 1280, 700), over=[BACK], kind=REMADE),
    S(1, 'Designer', '플레이를 멈추고 MyWidget1의 Designer로', (1041, 65, 1159, 89), pic=WIDGET, view=(0, 60, 1280, 700), over=[BACK], kind=REMADE),
    S(2, 'Text 오른쪽의 Bind', 'Designer의 Details에서', (596, 70, 670, 98), pic='6.3-05', over=[PANEL_TAG, BIND], kind=REMADE),
    S(3, 'Bind → Create Binding', '펼쳐진 메뉴에서 선택', (596, 96, 742, 124), pic='6.3-05', over=[PANEL_TAG, BIND, PICK], kind=REMADE),
    S(4, 'GetText_0', '함수의 그래프가 열린다', (36, 40, 166, 96)),
    S(5, 'Return Value', '이 값이 화면의 글자가 된다', (560, 102, 726, 138))],
'문장이 바뀌었는지 확인하기': B(shot(0, (240, 44), .75, '6.3-20', {0: (58, 46, 472, 138)}, until=1), before_after, shot(1, (NEW_PLAY[0], NEW_PLAY[1]), 860 / 1920, '6.3-20', {1: (58, 46, 472, 138)}, until=None))(
    S(0, 'Compile → Save → Play', 'Hello Widget!', kind='UE 5.8  실습 재현'), S(1, '텍스트 블록  →  Hello Widget!', '처음 플레이와 견주기'), S(2, '레벨이 써 준 문장'), S(3, '바인딩 함수가 읽었다', 'GetText_0')),
'앵커라는 힌트': B(lambda im, t, s, j: task(im, t, s, j, True), anchor_at,
    window(3, (330, 300, 1010, 650), 'Details  (디테일)', [('Slot  (Canvas Panel Slot)', SUB), 'Anchors          [ Anchors  ▼ ]'], {3: 1}, until=4))(
    S(0, '오른쪽 글자의 힌트'), S(1, '앵커 (Anchor)', '오른쪽 위로'), S(2, '앵커란', '화면의 어디를 기준으로 삼을지'), S(4, 'Details → Anchors', '오른쪽 위 선택'), S(6, '화면이 달라져도 모서리를 따라간다')),
}

DESIGN = dict(pic=WIDGET, view=(0, 60, 1280, 700), over=[chip(590, 430, '다 만든 뒤의 화면으로 둘러봅니다', 'green')])
OLD = shot(0, (175, 80), 2., '6.3-08', {(1,): (200, 105, 455, 168), (0, 2, 3): (415, 92, 680, 250)})

SCENES, ZONE = table('6.3', {
'UI와 HUD, 그리고 UMG': B(names)(S(0, '비슷한 이름 넷'), S(1, 'UI', '화면 전부'), S(2, 'HUD', '그 가운데'), S(3, 'HUD', '플레이하는 동안 떠 있는 정보'), S(4, 'UMG', '언리얼의 도구'), S(5, '위젯 (Widget)', '부품 하나')),
'글자 말고도': B(parts, clip(4, '6.3-21', {4: (0, 0), 5: (0, 200)}, until=6, top=True))(S(0, 'UI = 점수판?'), S(1, '실제로는 훨씬 넓다'), S(2, '체력, 시간, 일시 정지, 메뉴'), S(3, '전부 위젯으로'), S(4, '가장 간단한 것부터'), S(5, '글자 한 줄'), S(6, '나머지도 같은 방법')),
'디자이너 둘러보기': [S(0, '디자이너 (Designer)', '선을 잇는 곳이 아니다', **DESIGN), S(1, '부품을 끌어다 놓는 곳', **DESIGN), S(2, '팔레트 (Palette)', '부품 고르기', AREAS['palette'], **DESIGN), S(3, '가운데가 게임 화면', focus=AREAS['canvas'], **DESIGN), S(4, '계층구조 (Hierarchy)', focus=AREAS['tree'], **DESIGN), S(5, '놓은 부품의 이름', focus=(2, 470, 200, 500), **DESIGN), S(6, '고른 부품의 색과 크기', focus=AREAS['details'], **DESIGN), S(7, '디테일 (Details)', focus=AREAS['details'], **DESIGN)],
'떼어 낸 노드는': B(OLD, clip(4, '6.3-21', {4: (0, 359)}, until=5, top=True), cross(5, 1270, 420, 90))(S(0, '떼어 낸 Print String'), S(1, '흰 선이 오지 않는다'), S(2, '두어도 실행되지 않는다'), S(3, '나중에 보면 헷갈린다'), S(4, '위젯의 글자가 잘 나오면'), S(5, '지우기')),
'빨간 띠가 보이면': B(window(0, (420, 260, 1500, 480), '검색:   위젯 생성', ['위젯 생성   (Create Widget)'], {1: 0}, until=2), lambda im, t, s, j: errornode(im, t, s, j) and None if j >= 2 else None, text(3, 960, 660, '비워 둔 채로 컴파일하면', 50, SUB, until=5), text(4, 960, 740, '무엇을 만들지 정하지 않았다', 54, GOLD, until=5))(
    S(0, '한국어 에디터라면'), S(1, '위젯 생성', 'Create Widget'), S(2, 'Class'), S(3, '비워 두면 오류'), S(4, '무엇을 만들지 모른다'), S(5, 'ERROR', '빨간 띠'), S(6, '이 칸부터 확인')),
'글자를 바꾸는 길': B(lambda im, t, s, j: route(im, t, s, j, HOW))(S(0, '글자를 바꿔 볼 차례'), S(1, '전체 길 먼저 보기'), S(2, '첫째', '문장을 담을 변수'), S(3, '둘째', '글자가 변수를 읽게'), S(4, '셋째', '레벨에서 새 문장 적기'), S(5, '화면의 글자가 바뀐다')),
'왜 변수를 거칠까': B(lambda im, t, s, j: route(im, t, s, j, WHY), text(1, 275, 730, '문장만 정한다', 44, GOLD), text(2, 1560, 730, '자리와 색을 맡는다', 44, GOLD))(S(0, '왜 변수를 거칠까?'), S(1, '레벨', '어떤 문장인지만'), S(2, '위젯', '그 문장을 어디에'), S(3, '위젯', '어떤 색으로'), S(4, '글자의 자리를 옮겨도'), S(5, '레벨은 고칠 것이 없다'), S(6, '서로 할 일을 나눴다')),
'묻는 노드와 답하는 노드': B(shot(0, (60, 60), 2.03, '6.3-14', {1: (36, 40, 166, 96), 2: (36, 40, 166, 96), 3: (556, 40, 736, 146), 4: (560, 102, 726, 138), 5: (130, 74, 590, 100), 6: (560, 102, 726, 138)}), text(1, 260, 340, '묻는다', 54, GOLD), text(3, 1370, 420, '답한다', 54, GOLD), text(2, 480, 640, '"무엇을 쓸까요?"', 60), dart(4, (720, 640), (1090, 640)), film(4, (1120, 545, 1740, 875), '6.3-21', {4: (0, 359), 6: (0, 359)}, (0., .0, .66, .63)))(
    S(0, '열린 그래프의 노드 두 개'), S(1, 'GetText', '왼쪽'), S(2, '무엇을 쓸지 묻는 시작점'), S(3, 'Return Node', '그 대답'), S(4, '여기에 이은 문장이 나온다'), S(5, '흰 선은 이미 이어져 있다'), S(6, '대답할 값만 채운다')),
'계속 물어보는 함수': B(ask)(S(0, '한 번만 불리는 게 아니다'), S(1, '화면을 그릴 때마다'), S(2, '지금은 뭐라고 쓸까?'), S(3, '변수만 바꿔도 따라온다'), S(4, '글자가 아주 많아지면'), S(5, '그만큼 자주 묻는다'), S(6, '큰 게임에서는'), S(7, '값이 바뀔 때만 고쳐 쓰기도')),
'오늘의 과제': B(task)(S(0, '오늘의 과제'), S(1, '글자를 하나 더'), S(2, '왼쪽 위', '인사말'), S(3, '오른쪽 위', '내 이름'), S(4, '글자마다 변수도 따로')),
**REDRAWN,
}, {'움직이지 않는 글자': '카메라를 움직여도 글자 고정하기', '표시할 문구를 함수에 묻기': '같은 자리에서 문장 바꾸기'})
