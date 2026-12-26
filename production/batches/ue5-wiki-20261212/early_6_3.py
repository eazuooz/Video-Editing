"""Pictures of the scenes added to lesson 6.3: what UI, HUD and UMG are, the designer, the way of a sentence to the screen, practice.

The game behind the drawn screens is viewport/takes_6_1.py; the words on it are drawn, the finished screen is the capture 6.3-21.
"""
from late_kit import *

WIDGET = '6.3-07'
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
    old, new = '안녕!', 'Hello Widget!'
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
                say(im, (x + 14, 152), 'Hello Widget!' if changed else '안녕!', 30)
        box(im, (640, 560, 1280, 760), '#4A2443', 16, GOLD if j == 3 else '#F06BD0', 5)
        tx(im, (960, 610), '변수  Message', 38, SUB, 'mm')
        tx(im, (960, 690), 'Hello Widget!' if changed else '안녕!', 54, '#F7A8E2', 'mm')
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


def task(im, t, starts, j):
    """Two texts in the upper corners; the second is anchored to the right corner and follows it."""
    wave = 0 if j < 7 else .5 - .5 * math.cos((t - starts[7]) * 2.1)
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
        base.fit_text(im, (x0 + x1) / 2, 770, '앵커 (Anchor):  오른쪽 위', 52, 1300, GREEN, 'mm')
    else:
        tx(im, (960, 780), '오늘의 과제', 52, GOLD, 'mm')


DESIGN = dict(pic=WIDGET, view=(0, 60, 1280, 700))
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
'오늘의 과제': B(task)(S(0, '오늘의 과제'), S(1, '글자를 하나 더'), S(2, '왼쪽 위', '인사말'), S(3, '오른쪽 위', '내 이름'), S(4, '글자마다 변수도 따로'), S(5, '오른쪽 글자의 힌트'), S(6, '앵커 (Anchor)', '오른쪽 위로'), S(7, '화면이 달라져도 모서리를 따라간다')),
})
