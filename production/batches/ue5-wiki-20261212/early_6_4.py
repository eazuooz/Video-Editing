"""Pictures of the scenes added to lesson 6.4: areas that send a signal, their use, the event of one box, adding and joining, going out,
and of the scenes drawn again after the review of 2026-12-31 (REDRAWN).

Films: viewport/takes_6_4.py, the door and the coin viewport/takes_7_3.py, the finished counter the capture 6.4-21.
"""
import functools

import numpy as np
from PIL import ImageFont

from late_kit import *
from early_4_1 import film as whole_view

BOX = (-140., -140., 0., 140., 140., 200.)
IN = lambda v: v['Sphere']['inside']
OUT = lambda v: not v['Sphere']['inside']
AREA = lambda words=None: zone(BOX, words=words)


def hidden(im, at, values):
    """The same area as a thin broken outline: there, but not to be seen."""
    x0, y0, z0, x1, y1, z1 = BOX
    for z in (z0, z1):
        c = [at(p) for p in ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z))]
        for a, b in zip(c, c[1:]):
            base.dashes(im, [(a[0] + (b[0] - a[0]) * k / 16, a[1] + (b[1] - a[1]) * k / 16) for k in range(17)], ivory)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        a, b = at((x, y, z0)), at((x, y, z1))
        base.dashes(im, [(a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10) for k in range(11)], ivory)


def lines(rect, title, rows, mark_at, step, until=None):
    return window(step, rect, title, rows, mark_at, until)


def glue(im, t, starts, j):
    """Adding makes one number, Append puts letters side by side."""
    def pieces(y, items, on):
        x = 330
        for words, color, w in items:
            if color:
                box(im, (x, y - 52, x + w, y + 52), PANEL, 12, color, 5 if on else 3)
            tx(im, (x + w // 2, y), words, 58, ivory if color else SUB, 'mm')
            x += w + 26
    if j <= 2:
        for k, (name, y) in enumerate((('더하기  ( + )', 260), ('Append', 600))):
            if j < k + 1 and j:
                continue
            tx(im, (330, y - 110), name, 48, GOLD if j == k + 1 or not j else ivory)
        if j >= 1:
            pieces(260, [('3', NUMBER, 130), ('+', None, 50), ('1', NUMBER, 130)] + ([('→', None, 90), ('4', NUMBER, 150)] if t > starts[1] + 1. else []), j == 1)
            tx(im, (1240, 260), '숫자를 계산한다', 46, SUB)
        if j >= 2:
            pieces(600, [('Count:', STRING, 230), ('4', STRING, 130)] + ([('→', None, 90), ('Count:4', STRING, 300)] if t > starts[2] + 1. else []), j == 2)
            tx(im, (1240, 600), '나란히 붙인다', 46, SUB)
        return
    if j >= 5:
        a = g.node(im, 640, 210, 640, 'Append', [('A    Count:', STRING), ('B', STRING)] + ([('C    번', STRING)] if j == 6 and t > starts[6] + 1.3 else []), [('Return Value', STRING)], HEAD['pure'], edge=GOLD)
        x0, y0, x1, y1 = a['box']
        box(im, (x1 - 270, y1 + 20, x1, y1 + 88), PANEL, 10, GOLD if j == 6 else LINE, 4)
        tx(im, (x1 - 135, y1 + 54), '핀 추가  +', 38, ivory, 'mm')
        if j == 6:
            base.pointer(im, (x1 - 70, y1 + 66))


def rules(im, t, starts, j):
    """Where one goes in, and which number changes."""
    if j < 4:
        return
    for k, (x, w, words) in enumerate(((160, 760, '어디에 들어가면?'), (1000, 760, '어떤 숫자를 바꿀까?'))):
        tx(im, (x + w // 2, 130), words, 54, GOLD if j == 4 else ivory, 'mm')
    for i, (a, b, c) in enumerate((('동전', '점수  +1', GREEN), ('용암', '체력  -1', '#FF8A7E'), ('결승선', '남은 바퀴  -1', '#7FD8FF'), ('스위치', '켜진 개수  +1', GOLD))):
        y = 200 + 150 * i
        box(im, (160, y, 920, y + 122), PANEL, 12, LINE, 3)
        tx(im, (540, y + 61), a, 52, ivory, 'mm')
        if j >= 5 and t > starts[5] + .3 * i:
            base.shaft(im, (934, y + 61), (988, y + 61), COLORS['gold'], 1., 9)
            box(im, (1000, y, 1760, y + 122), PANEL, 12, c, 4)
            tx(im, (1380, y + 61), b, 52, c, 'mm')


# --- the finished level, seen from above (the take of 6.4-21) -----------------------------------------
# The ball touches the first box in frame 107, the second in 271, the third in 407; it leaves the first about 211 and the
# second about 364. The take was filmed with Count:0 at the start, but the graph of the lesson leaves the greeting there until
# the first touch: until frame 107 the words are replaced by the greeting, in the letters of the take 6.3-21.
TOP, GREETING = '6.4-21', 'Hello Widget!'
ENTERS, LEAVES = (107, 271, 407), (211, 364)
COUNTER = (49, 40, 322, 133)


@functools.lru_cache(1)
def greeting():
    """The letters of the greeting: the same view with the widget and without it."""
    spot_ = (66, 52, 480, 130)
    a, b = (np.asarray(pic_of(k).convert('RGB').crop(spot_)).astype(float) for k in (('6.3-21', 0), ('6.2-47', 0)))
    share = np.clip(((a - b) / (255 - b)).min(2), 0, 1)
    return Image.fromarray((np.clip((share - .15) / .7, 0, 1) * 255).astype('uint8')), spot_[:2]


@functools.lru_cache(4)
def counter(words):
    """The upper left corner of the view from above with other words in it; 6.4-04 is the same view without a widget."""
    clean = pic_of('6.4-04').convert('RGB').crop((60, 40, 480, 140))
    if words == GREETING:
        mask, (x, y) = greeting()
        for d, color in ((3, '#4A5462'), (0, '#FFFFFF')):
            clean.paste(Image.new('RGB', mask.size, color), (x - 60 + d, y - 40 + d), mask)
        return clean
    out = pic_of((TOP, 440)).convert('RGB').crop((60, 40, 480, 140))          # Count:3
    if words == 'Count:4':
        out.paste(clean.crop((202, 0, 290, 100)), (202, 0))
        letters = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
        for d, color in ((3, '#4A5462'), (0, '#FFFFFF')):
            ImageDraw.Draw(out).text((205 + d, 74 + d), '4', font=letters, fill=color, anchor='ls')
    return out


def above(n, words=None):
    """One frame of the view from above, 1920 x 914."""
    n = int(max(0, min(479, n)))
    im = moment((TOP, n, n), 0)[1].crop((0, 0, W, EDGE))
    words = words or (GREETING if n < ENTERS[0] else None)
    if words:
        im.paste(counter(words), (60, 40))
    return im


def viewer(im, words='관찰용  ·  위에서 본 화면'):
    plate(im, 214, 868, words, GREEN, 30)


def since(t, start, n, low, high):
    """Frame n at the time start, at the take's own speed, kept between low and high."""
    return max(low, min(high, n + (t - start) * 60))


def question(im, t, starts, j):          # 1: one entry, then the ball goes on inside
    im.paste(above(since(t, starts[1], 264, 110, 318)), (0, 0))
    base.marker(im, COUNTER)
    viewer(im)


def visit(im, t, starts, j):             # 6: the boxes answer without a key
    if j >= 2:
        im.paste(above(0 if j == 2 else (t - starts[3]) * 60), (0, 0))
        viewer(im)


def two_views(im, t, starts, j):         # 2
    if j < 1:
        play(im, FULL['rect'], '6.3-21', 0, (0., 0., 1., .8462), INK)
        base.marker(im, (49, 40, 500, 133))
    elif j in (4, 5):
        for x, pic, name, below in ((70, pic_of(('6.3-21', 0)).convert('RGB').crop((0, 0, W, 1000)), '여러분 게임 화면', '옆에서 본 시점  ·  선 없음'),
                                    (1000, above(160).crop((0, 0, W, EDGE)), '이 강의의 관찰용 화면', '위에서 본 시점  ·  주황색 선을 켬')):
            w, h = 850, 404
            im.paste(pic.resize((w, round(pic.height * w / W)), LANCZOS).crop((0, 0, w, h)), (x, 150))
            on = x < 500
            ImageDraw.Draw(im).rectangle((x - 3, 147, x + w + 2, 150 + h + 2), outline=GOLD if on else LINE, width=6 if on else 3)
            base.fit_text(im, x + w / 2, 620, name, 50, w, GOLD if on else ivory, 'mm')
            base.fit_text(im, x + w / 2, 690, below, 38, w, SUB, 'mm')
    else:
        im.paste(above(160 if j == 6 else since(t, starts[1], 225, 225, 318)), (0, 0))
        if j == 1 or j == 6:
            base.marker(im, COUNTER)
        if j == 3:
            for r in ((500, 200, 760, 520), (1160, 200, 1420, 520)):
                base.marker(im, r)
        if j == 2:
            viewer(im), base.marker(im, (18, 830, 412, 906))
        else:
            viewer(im)
        if j == 6 and t > starts[6] + .8:
            plate(im, 640, 560, '안에 멈춰 있는 동안  Count:1', GOLD, 40)


def collision(im, t, starts, j):         # 12: the group the search result does not show
    if j < 1:
        return
    box(im, (150, 70, 1770, 590), '#1E2226', 14, '#56656E', 3)
    tx(im, (190, 116), 'Details   (디테일)', 38, GOLD), tx(im, (1730, 116), 'TriggerBox0', 36, SUB, 'rm')
    ln(im, [(152, 156), (1768, 156)], LINE, 2)
    tx(im, (190, 200), '▼  Collision', 38, ivory)
    rows_at = (('Generate Overlap Events', None), ('▼  Collision Presets', 'Trigger'), ('      Collision Enabled', 'Query Only (No Physics Collision)'))
    for i, (name, value) in enumerate(rows_at):
        y = 244 + 110 * i
        box(im, (180, y, 1740, y + 94), '#272D32', 8)
        tx(im, (220, y + 47), name, 38, ivory)
        if value:
            box(im, (900, y + 14, 1700, y + 80), '#0D1114', 8, '#56656E', 2)
            tx(im, (930, y + 47), value, 36, ivory)
        else:
            tick(im, 930, y + 47, True)
        if j == i and t > starts[j] + .2 or i == 2 and j == 3:
            base.marker(im, (190, y + 4, 1730, y + 90))
    if j == 1:
        base.fit_text(im, 960, 720, '검색을 지우면 Collision 묶음에 함께 보인다', 46, 1700, GOLD, 'mm')
    if j >= 2:
        base.fit_text(im, 960, 680, 'Collision Enabled가  No Collision 이면', 46, 1700, '#FF8A7E', 'mm')
    if j == 3:
        base.fit_text(im, 960, 780, '공이든 박스든 한쪽만 꺼져 있어도  →  겹쳐도 신호가 없다', 46, 1760, '#FF8A7E', 'mm')


def stay(im, t, starts, j):              # 28: the greeting, the touch, the ball at rest
    if j < 1:
        play(im, FULL['rect'], '6.3-21', 0, (0., 0., 1., .8462), INK)
        base.marker(im, (49, 40, 500, 133)), viewer(im, '여러분 게임 화면')
        return
    im.paste(above(since(t, starts[2], ENTERS[0], 20, 160)), (0, 0))
    base.marker(im, (49, 40, 500, 133) if j == 1 else COUNTER)
    viewer(im)
    if j >= 4:
        plate(im, 630, 570, '안에 있는 동안은 그대로', GOLD, 42)


def route(im, t, starts, j):             # 30: the whole way at its own speed
    n = min(479, t * 60)
    im.paste(above(n), (0, 0))
    base.marker(im, (49, 40, 500, 133) if n < ENTERS[0] else COUNTER)
    viewer(im)
    for k, (at, x, y) in enumerate(zip(ENTERS, (630, 1290, 1390), (168, 168, 540))):
        if n >= at - 60:
            plate(im, x, y, f'{k + 1}번째', GOLD if n >= at else LINE, 32)
    if any(a <= n < a + 50 for a in ENTERS) or n >= 470:
        plate(im, 520, 88, '새로 겹침   +1', GREEN, 38)
    if any(a <= n < a + 42 for a in LEAVES):
        plate(im, 540, 88, '나옴   숫자 그대로', SUB, 38)


def again(im, t, starts, j):             # 32: out of the box completely, then in once more
    n = 0 if j < 1 else since(t, starts[1], 0, 0, 160)
    im.paste(above(n, 'Count:4' if n >= ENTERS[0] else 'Count:3'), (0, 0))
    base.marker(im, COUNTER), viewer(im)
    if j >= 1:
        base.marker(im, (500, 200, 760, 520))
        plate(im, 630, 162, '아까 갔던 박스', GOLD, 32)
    if n >= ENTERS[0]:
        plate(im, 530, 88, '새 진입   +1', GREEN, 38)
    if j == 3:
        plate(im, 1240, 600, '완전히 나왔다가  →  다시 들어가면  3 + 1 = 4', GOLD, 42)


def lamp(im, t, starts, j):              # 31: 97 in, 270 out
    if j > 5:
        return
    k = 2 if j == 3 else j
    n = int(since(t, starts[k], *{0: (50, 50, 215), 1: (262, 262, 389), 2: (70, 70, 389), 4: (85, 85, 200), 5: (222, 222, 389)}[k]))
    at, values = whole_view(im, '6.4-lamp', n), states_of('6.4-lamp')[n]['values']
    AREA()(im, at, values)
    if 97 <= n < 165:
        plate(im, 420, 120, 'On Actor Begin Overlap', '#7BE36B', 42), tx(im, (420, 196), '들어온 순간 한 번', 38, '#12181C', 'mm')
    elif 165 <= n < 270:
        plate(im, 420, 120, '안에 있는 중', SUB, 42)
    elif n >= 270:
        plate(im, 1480, 120, 'On Actor End Overlap', '#FF8A7E', 42), tx(im, (1480, 196), '나간 순간 한 번', 38, '#12181C', 'mm')


GOAL, HOT, DOOR = '6.4-places', '6.4-places', '7.3-uses'
MENU = ['▼  Trigger Box 0에 대한 이벤트 추가', '      ▼  콜리전', '            On Actor Begin Overlap', '            On Actor End Overlap']
TREE = ['▼  이벤트그래프', '      BeginPlay 이벤트', '      On Actor Begin Overlap (TriggerBox0)', '      오른쪽 방향키']

REDRAWN = {
'숫자가 바뀌는 순간': B(question)(S(0, '구역에 들어간 횟수', '왼쪽 위 숫자', kind='UE 5.8  실습 재현'), S(1, '선을 넘으면', 'Count:1  →  Count:2', kind='UE 5.8  실습 재현'), S(2, '안에서 더 움직이면?', kind='UE 5.8  실습 재현')),
'구역에 들어간 횟수': B(two_views)(
    S(0, '지난번에 만든 위젯', '화면 왼쪽 위의 Hello Widget!', kind='UE 5.8  실습 재현'), S(2, '공이 네 구역에 들어간 횟수', kind='UE 5.8  실습 재현'), S(3, '카메라를 위로', '이 강의의 관찰용 화면', kind='UE 5.8  실습 재현'),
    S(4, '주황색 선', '구역이 보이도록 잠깐 켠 표시', kind='UE 5.8  실습 재현'), S(5, '여러분 게임 화면', '시점이 다르다'), S(6, '선도 나오지 않는다'), S(7, '한 구역에 멈춰 있으면', '한 번만', kind='UE 5.8  실습 재현')),
'공과 박스 양쪽 확인하기': B(shot(0, (174, 120), 2., '6.4-06', {0: (8, 90, 360, 116)}, until=1), text(0, 960, 820, '박스 네 개를 하나씩 선택해서 체크', 46, GOLD, until=1), collision)(
    S(0, 'Generate Overlap Events', '박스 네 개도 각각 체크', kind='에디터 안내'), S(1, 'Collision Presets', 'Trigger'), S(2, 'Collision Enabled', '충돌 검사를 켜고 끄는 칸'), S(3, '한쪽만 꺼져 있어도', '겹침을 감지하지 못한다')),
'안에 멈춰 보기': B(stay)(
    S(0, 'Compile → Save → Play', 'Hello Widget!', kind='UE 5.8  실습 재현'), S(1, '처음에는 인사말', '첫 박스로 이동', kind=REMADE), S(2, '닿으면', 'Count:1', kind=REMADE), S(3, '손을 떼고 기다리기', kind=REMADE), S(4, '안에서는', 'Count:1 그대로', kind=REMADE)),
'진입과 이탈 구별하기': B(route)(
    S(0, '처음부터 다시 보기', '왼쪽 위', kind=REMADE), S(1, '오른쪽 위, 오른쪽 아래', kind=REMADE), S(2, '나올 때', '숫자 그대로', kind=REMADE), S(3, '새로 겹칠 때만', '+1', kind=REMADE)),
'같은 박스에 다시 들어가면?': B(again)(
    S(0, '출발점에 돌아와도', 'Count:3', kind=REMADE), S(1, '아까 갔던 박스에 다시', kind=REMADE), S(2, '완전히 나왔다가', kind=REMADE), S(3, '다시 들어가면 새 진입', 'Count:3  →  Count:4', kind=REMADE)),
'공만 세는 응용 과제': B(graph({
        'e': (0, 60, 110, 720, 'On Actor Begin Overlap (TriggerBox0)', [], [('', EXEC), ('Overlapped Actor', OBJECT), ('Other Actor', OBJECT)], 'event'),
        'q': (2, 760, 520, 330, 'Equal   ( == )', [('A', OBJECT), ('B', OBJECT)], [('같은가?', BOOL)], 'pure'),
        's': (3, 250, 640, 320, 'Sphere', [], [('공', OBJECT)], 'value'),
        'b': (4, 1080, 110, 430, 'Branch', [('', EXEC), ('Condition', BOOL)], [('True', EXEC), ('False', EXEC)], 'flow'),
        'c': (5, 1585, 110, 300, 'SET   counter', [('', EXEC), ('Counter', NUMBER)], [], 'value')},
        [(2, 'e.Other Actor', 'q.A', OBJECT), (3, 's.공', 'q.B', OBJECT), (4, 'q.같은가?', 'b.Condition', BOOL), (4, 'e.', 'b.', EXEC), (5, 'b.True', 'c.', EXEC)]),
    mark(1, (520, 300, 780, 370)), text(2, 925, 790, '핀에서 선을 끌어 Equal 검색', 40, GOLD, until=3), text(5, 1500, 440, '공일 때만 +1', 48, GOLD), text(5, 1500, 520, '박스마다 하나씩 만든다', 40, SUB))(
    S(0, '공만 세고 싶다면', '들어온 물체 확인'), S(1, 'Other Actor', '방금 들어온 물체'), S(2, 'Equal', '같은지 비교하는 노드'), S(3, 'Sphere', '아래 칸에 연결'), S(4, 'Branch  ·  Condition', '비교한 결과'), S(5, 'True  →  SET counter', '연습 과제')),
}

SCENES, ZONE = table('6.4', {
'이번에는 물체가 신호를': B(clip(0, '6.2-47', {0: (210, 210), 1: (210, 419)}, until=2), press(0, 960, 800, '→', 2, down=lambda s: s > 1.), tag(0, 960, 90, '키보드가 보내는 신호', 'line', 46, until=2), visit, tag(2, 1190, 90, '레벨에 놓인 물체가 보내는 신호', size=46))(
    S(0, '지금까지', '키보드가 신호를 보냈다'), S(1, '누르면 움직였다'), S(2, '이번에는', '레벨에 놓인 물체가'), S(3, '아무도 누르지 않아도'), S(4, '들어오면 알려 준다'), S(5, '저절로 일어나는 일은'), S(6, '대부분 이렇게 시작된다')),
'트리거는 어디에 쓸까': B(stage(DOOR, {0: (240, 240), 1: (240, 479)}, {(0, 1): [zone((-90., -110., 0., 210., 110., 215.))]}, until=2), stage(GOAL, {2: (0, 239), 3: (240, 479)}, {2: [zone((22., -180., 0., 95., 180., 215.))], 3: [zone((-20., -180., 0., 320., 180., 190.), '#FF5A3C')]}, step=2, until=4), stage('1.2-cave', {4: (0, 35)}, step=4, until=5),
    tag(1, 960, 90, '문이 열린다', size=48, until=2), tag(2, 960, 90, '기록이 멈춘다', size=48, until=3), tag(3, 960, 90, '체력이 줄어든다', size=48, until=4), tag(4, 960, 90, '음악이 바뀐다', size=48, until=5), stage('6.4-lamp', {5: (0, 389)}, {(5, 6): [AREA('보이지 않는 영역 하나')]}, step=5))(
    S(0, '이런 영역은 어디에?'), S(1, '가까이 가면', '문이 열린다'), S(2, '결승선을 지나면', '기록이 멈춘다'), S(3, '용암에 들어서면', '체력이 줄어든다'), S(4, '동굴에 들어서면', '음악이 바뀐다'), S(5, '보이지 않는 영역 하나가'), S(6, '이 모든 일을 시작한다')),
'안 보여도 고장이 아니다': B(stage('6.4-lamp', {0: (0, 0), 1: (30, 389), 2: (120, 120), 3: (30, 389), 5: (150, 150)}, {(2, 3, 4): [hidden], (5, 6): [ring((0., 0., 100.), 145., '#FF8A3C')]}), tag(6, 420, 110, '트리거 스피어  (Trigger Sphere)', size=44))(
    S(0, '플레이하면', '상자가 보이지 않는다'), S(1, '부딪히지도 않는다'), S(2, '고장이 아니다'), S(3, '보이지도 막지도 않지만', '신호는 보낸다'), S(4, '그게 트리거의 일'), S(5, '둥근 영역이 필요하면'), S(6, '트리거 스피어', 'Trigger Sphere')),
'박스 이름이 안 보이면': B(shot(0, (60, 90), 1.62, '6.4-03', {1: (543, 256, 600, 322)}, (300, 110, 935, 505), until=4), window(0, (1150, 180, 1880, 420), '그래프에서 우클릭', ['이벤트 추가…', '(박스 이름이 없다)'], {0: 1}, until=2), window(2, (1150, 180, 1880, 620), '그래프에서 우클릭', [(MENU[0], GREEN), MENU[1], MENU[2], MENU[3]], {2: 2, 3: 0}, until=4),
    window(4, (90, 140, 860, 620), '내 블루프린트  (My Blueprint)', TREE, {4: 2, 5: 2}), graph({'e': (6, 1010, 270, 800, 'On Actor Begin Overlap (TriggerBox0)', [], [('', EXEC), ('Overlapped Actor', OBJECT), ('Other Actor', OBJECT)], 'event')}), dart(6, (880, 400), (990, 400)), text(5, 475, 700, '더블 클릭', 52, GOLD))(
    S(0, '목록에 박스 이름이 없다면'), S(1, '레벨에서 박스를 먼저 클릭'), S(2, '다시 우클릭'), S(3, '골라 둔 액터의 이벤트만'), S(4, '만들어 둔 이벤트를 찾을 때'), S(5, '내 블루프린트에서 더블 클릭', 'My Blueprint'), S(6, '그래프가 그 자리로')),
'복사한 노드의 Target': B(shot(0, (200, 200), 1.8, '6.4-08', {(0, 1, 2): (104, 48, 326, 160), }, (0, 30, 846, 200), until=3), text(1, 960, 640, 'Ctrl + C,   Ctrl + V', 54, GOLD, until=3), cross(2, 236, 398, 40, until=3), shot(3, (560, 130), 3., '6.3-17', {3: (412, 128, 512, 152), 4: (412, 128, 512, 152)}, (380, 30, 640, 180), until=5), text(4, 960, 690, '어느 위젯?', 58, GOLD, until=5),
    shot(5, (150, 110), 2.05, '6.4-13', {5: (118, 222, 200, 292)}, until=6), graph({'s': (6, 640, 240, 640, 'SET', [('', EXEC), ('Message', STRING), ('Target   self', OBJECT)], [('', EXEC)], 'value')}), errorband(6, 640, 500, 640))(
    S(0, 'Set Message'), S(1, '만든 것을 복사해도 된다'), S(2, '이어 둔 선은 따라오지 않는다'), S(3, 'Target', 'self라고 적혀 있다면'), S(4, '어느 위젯인지 모른다'), S(5, 'mywidget 이어 주기'), S(6, '빠뜨리면', '컴파일할 때 오류')),
'더하기와 Append': B(glue, shot(3, (140, 180), 1.82, '6.4-15', {(3, 4): (294, 74, 474, 158)}, until=5), text(4, 960, 720, '정수 (Integer)   →   문자열 (String)', 54, GOLD, until=5))(
    S(0, '비슷해 보이지만 다르다'), S(1, '더하기', '숫자를 계산한다'), S(2, 'Append', '글자를 나란히 붙인다'), S(3, '정수는 바로 넣지 못한다'), S(4, '글자로 바꾸는 노드'), S(5, '붙일 글자가 더 있다면'), S(6, '핀 추가', 'Add Pin')),
'나갈 때도 신호가 온다': B(lamp,
    tile(6, 0, 2, '횟수 세기', '들어오는 신호만  (Begin)'), tilefilm(6, 0, 2, '6.4-21', {6: (190, 479)}, .4, 1., .42), tile(7, 1, 2, '불 켜기', '들어오고 나가는 신호 둘 다  (Begin, End)'), tilefilm(7, 1, 2, '6.4-lamp', {7: (30, 389)}, .5, 1.))(
    S(0, '들어갈 때가 있으면', '나갈 때도'), S(1, 'On Actor End Overlap', '나간 순간'), S(2, '둘을 짝지으면'), S(3, '안에 있는 동안만'), S(4, '들어오면 켜고', 'Begin'), S(4, '나가면 끈다', 'End', late=1.2), S(5, '횟수를 셀 때', '들어오는 신호만'), S(6, '불을 켤 때', '둘 다')),
'숫자가 규칙이 된다': B(clip(0, '6.4-21', {0: (190, 479)}, until=2, top=True), lambda im, t, s, j: viewer(im) if j < 2 else None, *(p for k, (s, name, below, frames) in enumerate(((2, '더하면 점수', '점수  +1', (0, 239)), (2, '빼면 체력', '체력  -1', (480, 719)), (3, '다 차면 문', '세 개를 모으면 열린다', (240, 479)))) for p in (tile(s, k, 3, name, below, until=4), tilefilm(s, k, 3, DOOR, {s: frames}, .45, 1.25, .56, until=4))), rules)(
    S(0, '숫자 하나와 트리거 하나'), S(1, '많은 규칙'), S(2, '더하면 점수, 빼면 체력'), S(3, '정해진 횟수가 차면', '문이 열린다'), S(4, '어디에 들어가면', '어떤 숫자를 바꿀까?'), S(5, '답을 적으면'), S(6, '게임의 규칙')),
**REDRAWN,
}, {'숫자가 바뀌는 순간': '구역에 들어간 횟수 세기', '공과 박스 양쪽 확인하기': '박스의 오버랩 이벤트 켜기', '안에 멈춰 보기': '실행해서 횟수 확인하기', '공만 세는 응용 과제': '숫자가 안 바뀔 때 점검하기'})
