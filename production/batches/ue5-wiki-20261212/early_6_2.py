"""Pictures of the scenes added to lesson 6.2: rolls of film, two computers, pins, the controller, the box with a name, the fork, practice.

Films: viewport/takes_6_2.py; the ball of the lesson is the capture 6.2-47.
"""
from late_kit import *

FASTC, SLOWC = '#6FA8FF', '#E86A5E'
ROLL = [272, 285, 298, 311, 324, 337, 350]


def chest(im, t, starts, j):
    """The variable as a box with a name tag; the press writes, Tick reads."""
    x0, y0, x1, y1 = 760, 330, 1160, 640
    on = j >= 6 and t > starts[6] + .8
    box(im, (x0, y0, x1, y1), '#3A2B22', 14, GOLD if j in (0, 1) else '#A47C4C', 6)
    ln(im, [(x0 + 16, y0 + 62), (x1 - 16, y0 + 62)], '#A47C4C', 4)
    box(im, (x0 + 100, y0 - 44, x1 - 100, y0 + 36), '#F3EAD2', 10, '#A47C4C', 3)
    tx(im, (960, y0 - 4), 'flag', 46, '#2A2018', 'mm')
    if j >= 1:
        value = ('참 (True)', '#7BE36B') if on else ('거짓 (False)', '#FF8A7E')
        base.fit_text(im, 960, y0 + 186, value[0], 58, 360, value[1], 'mm')
    if j >= 3:
        a = g.node(im, 90, 400, 440, '왼쪽 버튼', [], [('Pressed', EXEC)], HEAD['event'], edge=GOLD if j == 6 else LINE)
        b = g.node(im, 1390, 400, 440, 'Event Tick', [], [], HEAD['event'], edge=GOLD if j in (5, 7) else LINE)
        if j >= 6:
            base.shaft(im, (a['box'][2] + 16, 490), (x0 - 16, 490), COLORS['gold'], ramp(t, starts[6], starts[6] + .7), 12)
            base.fit_text(im, 645, 440, '적는다', 38, 190, GOLD, 'mm')
        if j >= 7:
            base.shaft(im, (x1 + 16, 490), (b['box'][0] - 16, 490), COLORS['green'], ramp(t, starts[7], starts[7] + .7), 12)
            base.fit_text(im, 1275, 440, '본다', 38, 190, GREEN, 'mm')
    if j in (3, 4):
        base.dashes(im, [(550 + 830 * k / 24, 760) for k in range(25)], SUB)
        base.fit_text(im, 960, 810, '서로 다른 이벤트', 44, 700, ivory, 'mm')
    if j == 5:
        base.fit_text(im, 1610, 610, '눌렸는지 모른다', 44, 420, '#FF8A7E', 'mm')


def fork(im, t, starts, j):
    p = g.node(im, 250, 330, 480, 'Branch', [('', EXEC), ('Condition', BOOL)], [('True', EXEC), ('False', EXEC)], HEAD['flow'], edge=GOLD if j == 0 else LINE)
    for k, (name, y, word, color) in enumerate((('True', 190, '참이면 이쪽', '#7BE36B'), ('False', 610, '거짓이면 이쪽', '#FF8A7E'))):
        if j < 1 + k:
            continue
        a, b = p[name], (1180, y + 90)
        g.wire(im, a, b, ramp(t, starts[1 + k], starts[1 + k] + .6), color, 9, dot=((t - starts[1 + k]) / 1.1) % 1 if j == 1 + k or j >= 6 and k else None)
        q = ramp(t, starts[1 + k] + .3, starts[1 + k] + .7)
        if q > 0:
            layer = im.copy()
            empty = k and j >= 6
            box(layer, (1180, y, 1750, y + 180), INK if empty else PANEL, 14, color if not empty else SUB, 4)
            lines = [word] if j < 4 else [('게임 끝' if k == 0 else '계속 진행') if j == 4 else ('이 일을 한다' if k == 0 else '이 일을 한다')] if not empty else ['비워 두면 그냥 끝난다']
            base.fit_text(layer, 1465, y + 90, lines[0], 50, 520, ivory if not empty else SUB, 'mm')
            im.paste(Image.blend(im, layer, q))
    word = {3: 'if (조건) { … }', 4: '점수가 찼는가?', 5: '점수가 찼는가?   열쇠가 있는가?'}.get(j)
    if word:
        base.fit_text(im, 490, 640, word, 48, 760, GOLD, 'mm')


def hand(im, t, starts, j):
    """Keyboard and mouse into the controller, from there into the game."""
    on = j >= 2
    for k, y in enumerate((230, 520)):
        box(im, (110, y, 480, y + 190), PANEL, 14, GOLD if j == 2 else LINE, 4)
        base.fit_text(im, 295, y + 95, ('키보드', '마우스')[k], 52, 320, ivory, 'mm')
    box(im, (760, 330, 1180, 610), '#2E5F86', 18, GOLD if j in (0, 1, 5) else LINE, 6)
    tx(im, (970, 425), 'Player', 52, ivory, 'mm'), tx(im, (970, 500), 'Controller', 52, ivory, 'mm')
    play(im, (1420, 290, 1860, 650), '6.2-47', 0, (.25, .1, .75, .8))
    tx(im, (1640, 710), '게임', 48, ivory, 'mm')
    if on:
        for k, y in enumerate((325, 615)):
            g.wire(im, (490, y), (750, 440 + 60 * k), ramp(t, starts[2], starts[2] + .6), GOLD, 8, dot=((t - starts[2]) / 1.) % 1)
    if j >= 3:
        g.wire(im, (1190, 470), (1410, 470), ramp(t, starts[3], starts[3] + .5), GOLD, 8, dot=((t - starts[3]) / .8) % 1)
    if j >= 4:
        base.pointer(im, (1660 + round(60 * math.sin(t * 1.7)), 470 + round(36 * math.sin(t * 2.3))))


SCENES, ZONE = table('6.2', {
'영화 필름처럼': B(strip(0, (60, 230, 1860, 640), '6.1-view', ROLL, {1: 8, 2: 14, 4: 3}, until=5), text(0, 960, 130, '멈춰 있는 그림 여러 장', 54, GOLD, until=1), text(1, 960, 130, '빠르게 넘기면 움직인다', 54, GOLD, until=3), text(3, 960, 130, '게임도 그림을 새로 그린다', 54, GOLD, until=5), text(4, 960, 740, '그림 한 장에  틱 한 번', 54, until=5),
    clip(5, '6.1-view', {5: (210, 419)}))(
    S(0, '영화 필름'), S(1, '멈춰 있는 그림을'), S(2, '빠르게 넘기면 움직인다'), S(3, '게임도 똑같다'), S(4, '그릴 때마다 틱 (Tick) 한 번'), S(5, '그때마다 조금씩 옮기면'), S(6, '미끄러지는 것처럼 보인다')),
'찾는 노드가 안 나오면': B(finder({0: 'add actor local offset', 5: 'add actor', 6: 'add actor local offset'}, '찾는 노드가 나오지 않는다', 4, (1, 2, 3), [(4, '트랜스폼  (Transformation)', 'Add Actor Local Offset', '')] + [(9, '트랜스폼  (Transformation)', w, '', (5,)) for w in ('Add Actor Local Rotation', 'Add Actor Local Transform', 'Add Actor World Offset', 'Add Actor World Rotation')]), text(5, 960, 806, '.  .  .', 60, SUB, until=6), text(6, 960, 600, '이름을 정확히 적으면 바로 나온다', 48, GOLD))(
    S(0, '검색해도 안 나오면'), S(1, 'Context Sensitive', '목록 오른쪽 위'), S(2, '켜져 있으면'), S(3, '맞는 노드만 보여 준다'), S(4, '끄면 전부 나온다'), S(5, '대신 목록이 길어진다'), S(6, '이름을 정확히 적기')),
'빠른 컴퓨터와 느린 컴퓨터': B(stage('6.2-lanes', {0: (0, 0), 1: (0, 120), 2: (0, 120), 3: (0, 269), 4: (200, 269)}, {(0, 1, 3, 4): [follow('Fast', '빠른 컴퓨터', FASTC, 80)], (0, 2, 3, 4): [follow('Slow', '느린 컴퓨터', SLOWC, 80)]}, until=5), tag(3, 1500, 90, '틱마다 똑같은 거리', 'line', 44, until=5),
    strip(5, (60, 250, 1860, 640), '6.1-view', ROLL), text(5, 960, 140, '한 대에서도 틱 사이가 달라진다', 54, GOLD), *(text(6, x, 720, w, 44, c) for x, w, c in ((430, '간단한 장면: 자주', GREEN), (1430, '복잡한 장면: 드물게', '#FF8A7E'))))(
    S(0, '컴퓨터 두 대, 같은 게임'), S(1, '빠른 쪽', '그림을 자주 그린다'), S(2, '느린 쪽', '가끔 그린다'), S(3, '틱마다 똑같은 거리를 가면'), S(4, '빠른 쪽이 훨씬 앞서 간다'), S(5, '한 대에서도 마찬가지'), S(6, '복잡하면 틱 사이가 벌어진다')),
'핀에서 끌어낸 노드': B(panel(0, (60, 130, 930, 720)), panel(0, (990, 130, 1860, 720)), text(1, 495, 195, '빈 곳을 우클릭', 46, GOLD), text(2, 1425, 195, '핀에서 끌어내기', 46, GOLD),
    graph({'a': (1, 100, 330, 350, 'Event Tick', [], [('', EXEC)], 'event'), 'b': (1, 540, 330, 350, 'Print String', [('', EXEC)], [], 'call'), 'c': (2, 1030, 330, 350, 'Event Tick', [], [('', EXEC)], 'event'), 'd': (2, 1470, 330, 350, 'Print String', [('', EXEC)], [], 'call')}, [(2, 'c.', 'd.', EXEC)], [(3, 0, None, 1.)]),
    text(1, 495, 640, '노드만 놓인다', 42), text(3, 1425, 580, '이미 이어져 있다', 42), text(4, 1425, 650, '맞는 노드만 보여 준다', 42), text(5, 960, 800, '핀에서 끌어내는 버릇', 54, GOLD))(
    S(0, '노드를 만드는 방법 두 가지'), S(1, '빈 곳을 우클릭', '노드만 놓인다'), S(2, '핀에서 끌어내기'), S(3, '이미 이어진 채로 나온다'), S(4, '맞는 노드만 추려 준다'), S(5, '핀에서 끌어내는 버릇')),
'이번에는 나란히': B(stage('6.2-lanes', {0: (270, 270), 1: (270, 599), 3: (330, 599), 4: (420, 599)}, {(0, 2, 4, 5): [follow('Slow', '드물게, 크게', SLOWC, 80)], (0, 3, 4, 5): [follow('Fast', '자주, 조금씩', FASTC, 80)]}), tag(1, 1480, 90, '거리  =  속도 × Delta Seconds', 'line', 42))(
    S(0, '두 컴퓨터를 다시'), S(1, '지난 시간을 곱해서 옮긴다'), S(2, '느린 쪽', '드물게, 대신 크게'), S(3, '빠른 쪽', '자주, 대신 조금씩'), S(4, '1초가 지나면'), S(5, '같은 자리에 와 있다')),
'컨트롤러가 하는 일': B(hand)(S(0, 'Player Controller'), S(1, '게임 안에 있는 우리의 손'), S(2, '키보드와 마우스의 신호를 받아'), S(3, '게임에 전해 준다'), S(4, '마우스 포인터도 여기서'), S(5, '그래서 컨트롤러부터')),
'선을 끊는 두 가지 방법': B(shot(0, (60, 60), 2.2, '6.2-28', {(1, 3): (132, 76, 206, 101)}, (30, 34, 520, 164), until=5), cross(2, 720, 196, 34, until=3), cross(4, 720, 196, 34, until=5), window(1, (1180, 80, 1870, 470), '핀을 우클릭', ['모든 핀 링크 끊기', '연결된 노드로 이동', '핀을 변수로 승격'], {2: 0}, until=5), press(3, 480, 640, 'Alt', 5, down=lambda s: True), text(3, 610, 636, '+   핀 클릭', 54, anchor='lm', until=5), text(4, 1200, 636, '더 빠르다', 50, GOLD, until=5),
    press(5, 700, 430, 'Ctrl', down=lambda s: True), text(5, 850, 426, '+', 60), press(5, 990, 430, 'Z', down=lambda s: s % 1.4 > .7), text(5, 1130, 426, '되돌리기', 60, GOLD, 'lm'))(
    S(0, '이어진 선을 끊는 방법'), S(1, '핀을 우클릭'), S(2, '모든 핀 링크 끊기', 'Break All Pin Links'), S(3, 'Alt + 클릭'), S(4, '더 빠르게 끊긴다'), S(5, 'Ctrl + Z', '잘못 끊었다면')),
'변수 (Variable)': B(chest)(S(0, '변수 (Variable)', '이름표를 붙인 상자'), S(1, '값을 하나 넣어 두면'), S(2, '나중에 다시 꺼내 본다'), S(3, '왜 필요할까?'), S(4, '버튼과 틱은 서로 다른 이벤트'), S(5, '틱은 버튼을 모른다'), S(6, '누른 쪽이 적어 두고'), S(7, '틱이 들여다본다')),
'Get과 Set': [S(0, '변수를 그래프로 끌어다 놓으면', pic='6.2-30'), S(1, '둘 중에 고르기', pic='6.2-30'), S(2, 'Get', '상자 안을 본다', focus=(40, 74, 176, 114), pic='6.2-30'), S(3, 'Set', '새 값을 넣는다', focus=(340, 46, 492, 124), pic='6.2-30'), S(4, 'Get에는 흰 핀이 없다', focus=(40, 74, 176, 114), pic='6.2-30'), S(5, '들여다보기만 하니까', focus=(40, 74, 176, 114), pic='6.2-30'), S(6, 'Set에는 흰 핀이 있다', '언제 바꿀지가 중요', focus=(340, 58, 492, 84), pic='6.2-30')],
'Branch는 갈림길': B(fork)(S(0, 'Branch', '갈림길'), S(1, '참이면', '위쪽으로'), S(2, '거짓이면', '아래쪽으로'), S(3, '글로 쓰면', 'if'), S(4, '점수가 차면 끝난다'), S(5, '이런 규칙이 모두 이 모양'), S(6, '거짓 쪽을 비워 두면'), S(7, '아무 일도 하지 않고 끝난다')),
'방향키 이벤트 찾기': B(window(0, (120, 90, 930, 800), '검색:  Right', [('▼  입력 → 키보드 이벤트', GREEN), '      Right', ('▼  입력 → 마우스 이벤트', GREEN), '      Right Mouse Button', ('▼  입력 → 게임패드 이벤트', GREEN), '      Gamepad Right Shoulder'], {2: 1}), shot(3, (1080, 100), 5., '6.2-42', {3: (60, 74, 130, 162), 4: (64, 74, 130, 98), 5: (60, 106, 130, 130), 6: (94, 138, 130, 162)}, (24, 36, 160, 176)))(
    S(0, '이름으로 검색'), S(1, 'Right', '여러 개가 나온다'), S(2, 'Right', '키보드 이벤트 묶음에서'), S(3, '핀이 셋'), S(4, 'Pressed', '누른 순간'), S(5, 'Released', '뗀 순간'), S(6, 'Key', '어떤 키였는지')),
'하나를 끝내고 복사하기': [S(0, '네 번 만들 필요는 없다', pic='6.2-44'), S(1, '오른쪽 하나를 먼저', pic='6.2-43'), S(2, '플레이해서 확인', pic='6.2-45'), S(3, '이동 노드를 세 번 복사', pic='6.2-44'), S(4, '바꿀 것은 키와 숫자뿐', focus=(365, 145, 610, 200), pic='6.2-44'), S(5, '확인하기 전에 복사하면', pic='6.2-44'), S(6, '같은 실수를 네 번 고친다', pic='6.2-44')],
'오늘의 과제': B(clip(0, '6.2-47', {0: (210, 210), 1: (210, 419)}, until=4), tag(0, 960, 90, '오늘의 과제', size=52, until=4), press(1, 960, 800, '→', 4, down=lambda s: True), text(4, 1560, 60, '누르는 동안 계속', 42, GOLD), film(4, (1250, 110, 1870, 460), '6.2-47', {4: (210, 419), 6: (210, 419)}, (.1, .14, .9, .86)),
    graph({'k': (4, 60, 110, 340, 'Right', [], [('Pressed', EXEC), ('Released', EXEC)], 'event'), 's': (4, 640, 90, 460, 'Set Speed', [('', EXEC), ('100', NUMBER)], [], 'value'), 'z': (4, 640, 320, 460, 'Set Speed', [('', EXEC), ('0', NUMBER)], [], 'value'),
        't': (5, 60, 560, 400, 'Event Tick', [], [('', EXEC), ('Delta Seconds', NUMBER)], 'event'), 'm': (5, 640, 690, 380, 'Speed  ×', [('Delta Seconds', NUMBER)], [('', NUMBER)], 'pure'), 'o': (6, 1250, 570, 600, 'Add Actor Local Offset', [('', EXEC), ('Delta Location Y', NUMBER)], [], 'call')},
        [(4, 'k.Pressed', 's.', EXEC), (4, 'k.Released', 'z.', EXEC), (5, 't.Delta Seconds', 'm.Delta Seconds', NUMBER), (6, 't.', 'o.', EXEC), (6, 'm.', 'o.Delta Location Y', NUMBER)], [(6, 4, None, 1.)]))(
    S(0, '오늘의 과제'), S(1, '방향키를 누르고 있는 동안'), S(2, '카메라가 계속 미끄러지게'), S(3, '필요한 것은 다 배웠다'), S(4, '누르면 속도를, 떼면 0을'), S(5, '틱에서 Delta Seconds를 곱해'), S(6, '카메라를 옮긴다'), S(7, '공을 돌릴 때와 같은 구조')),
})
