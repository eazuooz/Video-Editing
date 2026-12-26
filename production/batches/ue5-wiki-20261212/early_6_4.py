"""Pictures of the scenes added to lesson 6.4: areas that send a signal, their use, the event of one box, adding and joining, going out.

Films: viewport/takes_6_4.py, the door and the coin viewport/takes_7_3.py, the finished counter the capture 6.4-21.
"""
from late_kit import *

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


GOAL, HOT, DOOR = '6.4-places', '6.4-places', '7.3-uses'
MENU = ['▼  Trigger Box 0에 대한 이벤트 추가', '      ▼  콜리전', '            On Actor Begin Overlap', '            On Actor End Overlap']
TREE = ['▼  이벤트그래프', '      BeginPlay 이벤트', '      On Actor Begin Overlap (TriggerBox0)', '      오른쪽 방향키']

SCENES, ZONE = table('6.4', {
'이번에는 물체가 신호를': B(clip(0, '6.2-47', {0: (210, 210), 1: (210, 419)}, until=2), press(0, 960, 800, '→', 2, down=lambda s: s > 1.), tag(0, 960, 90, '키보드가 보내는 신호', 'line', 46, until=2), clip(2, '6.4-21', {2: (0, 0), 3: (0, 479)}, top=True), tag(2, 1190, 90, '레벨에 놓인 물체가 보내는 신호', size=46))(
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
'나갈 때도 신호가 온다': B(stage('6.4-lamp', {0: (30, 389), 1: (180, 389), 2: (30, 389), 4: (30, 389)}, {0: [AREA()], (1, 2, 3, 4): [AREA(), follow((0., 230., 330.), 'On Actor Begin Overlap', '#7BE36B', 0, 38, IN), follow((0., 230., 330.), 'On Actor End Overlap', '#FF8A7E', 0, 38, lambda v: OUT(v) and v['Sphere']['loc'][0] > 0)]}, until=5),
    tile(5, 0, 2, '횟수 세기', '들어오는 신호만  (Begin)'), tilefilm(5, 0, 2, '6.4-21', {5: (0, 479)}, .4, 1., .42), tile(6, 1, 2, '불 켜기', '들어오고 나가는 신호 둘 다  (Begin, End)'), tilefilm(6, 1, 2, '6.4-lamp', {6: (30, 389)}, .5, 1.))(
    S(0, '들어갈 때가 있으면', '나갈 때도'), S(1, 'On Actor End Overlap'), S(2, '둘을 짝지으면'), S(3, '안에 있는 동안만'), S(4, '들어오면 켜고', '나가면 끈다'), S(5, '횟수를 셀 때', '들어오는 신호만'), S(6, '불을 켤 때', '둘 다')),
'숫자가 규칙이 된다': B(clip(0, '6.4-21', {0: (0, 479)}, until=2, top=True), *(p for k, (s, name, below, frames) in enumerate(((2, '더하면 점수', '점수  +1', (0, 239)), (2, '빼면 체력', '체력  -1', (480, 719)), (3, '다 차면 문', '세 개를 모으면 열린다', (240, 479)))) for p in (tile(s, k, 3, name, below, until=4), tilefilm(s, k, 3, DOOR, {s: frames}, .45, 1.25, .56, until=4))), rules)(
    S(0, '숫자 하나와 트리거 하나'), S(1, '많은 규칙'), S(2, '더하면 점수, 빼면 체력'), S(3, '정해진 횟수가 차면', '문이 열린다'), S(4, '어디에 들어가면', '어떤 숫자를 바꿀까?'), S(5, '답을 적으면'), S(6, '게임의 규칙')),
})
