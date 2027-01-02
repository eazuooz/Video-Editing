"""Pictures of the scenes added to lesson 7.3: what a touch starts, events and calls, the other pins, sorting, a door, copies.

Films: viewport/takes_7_3.py and the pushed balls of 7.2.
"""
from late_kit import *

PHYS, NEW, SIGNAL = '#E86A5E', '#9FB0B8', '#7BE36B'
taken = lambda v: v['Coin'].get('taken')
opened = lambda v: v['Slab'].get('open')
struck = lambda v: v['Shot'].get('hit')
IMPULSE, HIT, SELF = (108, 164, 232, 186), (174, 194, 232, 222), (138, 107, 230, 136)
SPHERE = (40, 110, 216, 150)


def outliner(im, t, starts, j):
    """Scene 5, the last two steps: nothing is selected in the Outliner, then the ball is. Drawn, because every capture of the lesson has the cone in it."""
    if j < 8:
        return
    x0, y0, x1, y1 = 110, 110, 900, 770
    box(im, (x0, y0, x1, y1), '#22272C', 14, '#56656E', 3)
    tx(im, (x0 + 30, y0 + 42), '아웃라이너  (Outliner)', 36, GOLD)
    ln(im, [(x0 + 2, y0 + 80), (x1 - 2, y0 + 80)], LINE, 2)
    tx(im, (x0 + 50, y0 + 120), 'Item Label', 30, SUB), tx(im, (x1 - 290, y0 + 120), 'Type', 30, SUB)
    for k, (name, kind) in enumerate((('…', ''), ('CameraActor', 'CameraActor'), ('Landscape', 'Landscape'), ('PlayerStart', 'PlayerStart'), ('Sphere', 'StaticMeshActor'))):
        y = y0 + 200 + 100 * k
        on = name == 'Sphere' and j == 9 and t > starts[9] + .6
        box(im, (x0 + 20, y - 42, x1 - 20, y + 42), '#1F4E8C' if on else '#2A3136', 8, '#8FB7DD' if on else LINE, 3 if on else 2)
        tx(im, (x0 + 50, y), name, 40, ivory if on else SUB), tx(im, (x1 - 290, y), kind, 32, ivory if on else SUB)
    if j == 9 and t > starts[9] + .2:
        base.marker(im, (x0 + 8, y0 + 548, x1 - 8, y0 + 652))
    tx(im, (1400, 320), '묶음이 아예 없다면', 50, ivory, 'mm')
    if j >= 9:
        tx(im, (1400, 430), '레벨에서 구를 먼저 선택', 54, GOLD, 'mm')
        tx(im, (1400, 530), '그다음 그래프에서 다시 우클릭', 40, SUB, 'mm')


def capsule(im, t, starts, j):
    """Scene 20: the other side of an overlap is the capsule of the character; where it is opened and what is looked at."""
    tx(im, (500, 76), '원뿔  ·  디테일 (Details) › Collision', 38, GOLD, 'mm')
    if j < 2:
        return
    x0, y0, x1, y1 = 1010, 120, 1880, 700
    box(im, (x0, y0, x1, y1), '#22272C', 14, '#56656E', 3)
    tx(im, ((x0 + x1) // 2, 76), '캐릭터  ·  BP_ThirdPersonCharacter', 38, GOLD, 'mm')
    if j < 4:
        tx(im, ((x0 + x1) // 2, y0 + 170), '캐릭터의 캡슐', 54, ivory, 'mm')
        tx(im, ((x0 + x1) // 2, y0 + 250), 'Capsule Component', 40, SUB, 'mm')
    else:
        tx(im, (x0 + 30, y0 + 48), '콘텐츠 드로어 › ThirdPerson › Blueprints', 32, GOLD if j == 4 else SUB)
        tx(im, (x0 + 30, y0 + 104), 'BP_ThirdPersonCharacter를 더블 클릭해 연다', 36, ivory)
        if j == 4 and t > starts[4] + .2:
            base.marker(im, (x0 + 14, y0 + 16, x1 - 14, y0 + 138))
    if j >= 5:
        tx(im, (x0 + 30, y0 + 186), '컴포넌트  (Components)', 30, SUB)
        for k, name in enumerate(('BP_ThirdPersonCharacter (Self)', 'Capsule Component (CollisionCylinder)', 'Mesh (CharacterMesh0)')):
            y = y0 + 246 + 62 * k
            box(im, (x0 + 30 + 36 * k, y - 27, x1 - 30, y + 27), '#1F4E8C' if k == 1 else '#2A3136', 6, LINE, 2)
            tx(im, (x0 + 52 + 36 * k, y), name, 32, ivory if k == 1 else SUB)
    tx(im, (x0 + 30, y0 + 448), '디테일 (Details) › Collision', 30, SUB)
    row = (x0 + 30, y0 + 478, x1 - 30, y0 + 556)
    box(im, row, '#2A3136', 8, GOLD if j in (2, 5, 6) else LINE, 4 if j in (2, 5, 6) else 2)
    tx(im, (row[0] + 28, y0 + 517), 'Generate Overlap Events', 38, ivory)
    tick(im, row[2] - 60, y0 + 517, True, 24)
    words, color = {2: ('겹침 신호는  양쪽이 모두 켜져 있어야 온다', GOLD), 3: ('한쪽만 켜 두면  신호가 오지 않는다', '#FF8A7E'), 6: ('기본값이 켜짐  →  확인만 하면 된다', GREEN)}.get(j, (None, None))
    if words:
        tx(im, (960, 810), words, 50, color, 'mm')


SCENES, ZONE = table('7.3', {
'닿았을 때 생기는 일': B(stage('7.3-uses', {0: (0, 0), 1: (0, 239), 2: (240, 479), 3: (480, 719)}, {1: [follow((60., 0., 215.), '점수 +1', GOLD, when=taken)], 2: [follow((60., 0., 300.), '열린다', '#6FA8FF', 0, when=opened)], 3: [follow((170., 0., 205.), '체력 -1', PHYS, when=struck)]}, until=4), blank(4),
    tile(4, 0, 3, '동전', '지나가면서 겹친다'), tilefilm(4, 0, 3, '7.3-uses', {4: (20, 150)}, .52, 1.5), tile(4, 1, 3, '문', '지나가면서 겹친다'), tilefilm(4, 1, 3, '7.3-uses', {4: (250, 400)}, .52, 1.5),
    tile(5, 2, 3, '공', '부딪힌다'), tilefilm(5, 2, 3, '7.3-uses', {5: (520, 700)}, .58, 1.5), tag(4, 652, 730, '오버랩 (Overlap)', 'green', 44), tag(5, 1565, 730, '히트 (Hit)', 'red', 44), dart(4, (354, 640), (560, 690), 'green'), dart(4, (960, 640), (745, 690), 'green'), dart(5, (1565, 632), (1565, 684), 'red'))(
    S(0, '닿는 순간에 생기는 일'), S(1, '동전에 닿으면', '점수가 오른다'), S(2, '문 앞에 서면', '문이 열린다'), S(3, '날아온 공에 맞으면', '체력이 줄어든다'), S(4, '동전과 문', '지나가면서 겹친다'), S(5, '공', '부딪힌다'), S(6, '오늘은 둘 다')),
'이벤트 추가와 함수 호출': B(window(0, (90, 110, 930, 640), 'Sphere에 대한 이벤트 추가', ['On Actor Hit', 'On Actor Begin Overlap', 'On Actor End Overlap'], {5: 0}, until=8), window(0, (990, 110, 1830, 640), 'Sphere에서 함수 호출', ['Set Actor Hidden In Game', 'Set Actor Enable Collision', 'Get Actor Location'], until=8),
    mark(1, (84, 104, 936, 646), 3), mark(3, (984, 104, 1836, 646)), text(2, 510, 740, '일이 생기면 알려 달라', 46, GOLD, until=6), text(3, 1410, 740, '지금 이걸 하라', 46, GOLD, until=6),
    mark(6, (96, 114, 924, 188), 8), mark(6, (996, 114, 1824, 188), 8), text(6, 960, 722, '묶음 이름  =  선택한 액터의 이름', 46, GOLD, until=8),
    tag(7, 500, 826, 'UE 5.8 :  Sphere', 'green', 38, until=8), tag(7, 1250, 826, '버전에 따라 :  Static Mesh Actor UAID…', size=38, until=8), outliner)(
    S(0, '우클릭 메뉴의 두 묶음'), S(0, '이벤트 추가 (Add Event)', late=1.8), S(1, '무슨 일이 생기면 알려 달라'), S(2, '함수 호출 (Call Function)', '지금 이걸 하라'), S(3, '부딪힌 순간을 알고 싶다'), S(4, 'On Actor Hit', '이벤트 추가에서'),
    S(5, '묶음 이름', '선택한 액터의 이름'), S(6, 'UE 5.8에서는 Sphere', '버전에 따라 Static Mesh Actor UAID…'), S(7, '묶음이 아예 없다면'), S(8, '레벨에서 구를 먼저 선택')),
'나머지 두 핀': [S(0, '핀이 두 개 더', focus=(108, 164, 232, 222), pic='7.3-01'), S(1, 'Normal Impulse', focus=IMPULSE, pic='7.3-01'), S(2, 'Normal Impulse', '얼마나 세게', focus=IMPULSE, pic='7.3-01'), S(3, 'Hit', '어디에', focus=HIT, pic='7.3-01'), S(4, 'Normal Impulse', '세게 부딪힐 때만 소리 내기', focus=IMPULSE, pic='7.3-01'),
    S(5, 'Hit', '부딪힌 자리에 불꽃 놓기', focus=HIT, pic='7.3-01'), S(6, 'Other Actor', '오늘은 상대만,  두 핀은 비워 둔다', focus=(126, 137, 230, 164), pic='7.3-01')],
'작은 Sphere 노드': [S(0, '함께 따라 나온 노드', pic='7.3-06'), S(1, 'Sphere', '선택해 둔 구', focus=SPHERE, pic='7.3-06'), S(2, '구를 선택한 채로 만들었기 때문', focus=SPHERE, pic='7.3-06'), S(3, 'Self Actor', '이벤트가 알려 준 구', focus=SELF, pic='7.3-01'), S(4, 'Sphere 노드', '지워도 된다', focus=SPHERE, pic='7.3-06'),
    S(5, '나중에 다른 구에도', pic='7.3-20'), S(6, '같은 그래프를 그대로', pic='7.3-20')],
'노란 경고가 떠도': B(window(0, (300, 70, 1620, 330), '메시지 로그 (Message Log)', [('경고:   Add Force   →   Sphere', GOLD)], {0: 0}),
    graph({'tick': (1, 130, 480, 380, 'Event Tick', [], [('', EXEC)], 'event'), 'force': (1, 770, 480, 420, 'Add Force', [('', EXEC), ('Target', OBJECT)], [], 'call'), 'ball': (1, 130, 690, 380, 'Sphere', [], [('콜리전 꺼짐', OBJECT)], 'value')}, [(1, 'tick.', 'force.', EXEC), (1, 'ball.콜리전 꺼짐', 'force.Target', OBJECT)], [(2, 0, None, .8)]),
    text(3, 1550, 520, '멈추는 오류는 아니다', 46, GREEN), text(4, 1550, 600, '지금은 그대로', 46, GREEN), text(5, 1550, 730, '다음 시간:', 44, SUB), text(5, 1550, 800, '끝난 구는 밀지 않기', 48, GOLD))(
    S(0, '경고가 보이나요?'), S(1, '충돌을 끈 구'), S(2, '틱이 아직도 밀고 있다'), S(3, '게임이 멈추는 오류는 아니다'), S(4, '지금은 그대로 둔다'), S(5, '다음 시간에'), S(6, '끝난 구는 더 밀지 않기')),
'6장의 트리거와 같은 신호': B(film(0, (985, 120, 1865, 615), '7.3-17', {0: (0, 200), 3: (0, 405)}, (.08, .1, .92, .94), title='원뿔', below='눈에 보이는 물체'), film(1, (55, 120, 935, 615), '6.4-21', {1: (0, 479)}, (.08, .1, .92, .94), title='트리거 박스', below='보이지 않는 상자'),
    text(4, 960, 790, '겹침 신호는 트리거만의 것이 아니다', 50, GOLD, until=5), text(5, 960, 790, '콜리전 = 겹침   →   다른 물체도 똑같이 알린다', 50, GOLD))(
    S(0, '어디서 본 것 같지 않나요?'), S(1, '6장의 트리거 박스', '겹치면 신호'), S(2, '그때는', '보이지 않는 상자'), S(3, '이번에는', '눈에 보이는 원뿔'), S(4, '트리거만의 것이 아니다'), S(5, '콜리전을 겹침으로 바꾸면'), S(6, '다른 물체도 알려 준다')),
'양쪽의 이벤트 설정': B(shot(0, (40, 130), 2, '7.3-11', {0: (8, 228, 440, 252), (1, 2, 3): (8, 172, 340, 198)}, (0, 0, 466, 262)), capsule)(
    S(0, 'Collision Presets', 'OverlapAll'), S(1, 'Generate Overlap Events', '원뿔 쪽을 켠다'), S(2, '캐릭터의 캡슐에도', '같은 칸이 켜져 있어야 한다'), S(3, '한쪽만 켜 두면', '신호를 놓친다'),
    S(4, 'BP_ThirdPersonCharacter', '콘텐츠 드로어에서 연다'), S(5, 'Capsule Component', 'Collision › Generate Overlap Events'), S(6, '기본값이 켜짐', '확인만 하면 된다')),
'히트일까, 오버랩일까': B(*(p for i, (name, below, take, a, b, mid, zoom) in enumerate((('동전', '', '7.3-uses', 10, 11, .5, 2.6), ('벽', '', '7.2-two', 480, 481, .62, 2.2), ('문 앞의 구역', '', '7.3-uses', 260, 261, .5, 1.5), ('굴러오는 바위', '', '7.2-laws', 440, 441, .3, 2.2)))
    for p in (tile(1, i, 4, name, below, 150, lit_=((1, 2, 3) if i in (0, 2) else (1, 2, 4))), tilefilm(1, i, 4, take, {1: (a, b)}, mid, zoom, .6, 150))), text(0, 960, 80, '지나가야 할까,  막혀야 할까?', 56, GOLD),
    *(tag(3, x, 640, '오버랩', 'green', 44) for x in (278, 1187)), *(tag(4, x, 640, '히트', 'red', 44) for x in (733, 1642)), text(5, 960, 790, '지나가야 한다  →  오버랩        막혀야 한다  →  히트', 50))(
    S(0, '직접 골라 보기'), S(1, '동전 · 벽 · 문 앞 · 바위'), S(2, '지나가야 하는 것은?'), S(3, '오버랩 (Overlap)', '동전, 문 앞'), S(4, '히트 (Hit)', '벽, 바위'), S(5, '물어볼 것은 하나')),
'같은 신호로 자동문': B(stage('7.3-door', {0: (0, 0), 5: (0, 359)}), shot(4, (1010, 60), .98, '7.3-14', {4: (28, 38, 285, 160)}, until=5), tag(1, 1430, 560, 'Static Mesh   Cone  →  Cube', size=40, until=4))(
    S(0, '원뿔 대신 얇은 문'), S(1, '원뿔 선택', '디테일 패널'), S(2, '스태틱 메시만 큐브로'), S(3, '스케일로 얇게 세우기'), S(4, '그래프는 그대로'), S(5, '다가가면 사라지고', '지나가면 다시 나타난다'), S(6, '신호 두 개로 만든 자동문'), S(7, '모양을 바꾸면', '다른 물건이 된다')),
'복사본은 왜 가만히 있을까': B(stage('7.3-copies', {0: (0, 0), 1: (0, 329)}, {1: [follow('Sphere', 'Sphere', PHYS, when=lambda v: not v['Sphere'].get('gone'))], (2, 3): [follow('Copy1', 'Sphere2', NEW), follow('Copy2', 'Sphere3', NEW)]}, until=4), panel(3, (1150, 50, 1870, 240), GOLD, until=4), text(3, 1510, 108, '복사된 것', 40, GOLD, until=4), text(3, 1510, 180, '모양과 설정', 52, until=4), blank(4),
    during(4, 7, graph({'tick': (4, 120, 110, 420, 'Event Tick', [], [('', EXEC)], 'event'), 'force': (4, 1180, 110, 460, 'Add Force', [('', EXEC), ('Target', OBJECT)], [], 'call'), 'one': (4, 120, 360, 420, 'Sphere', [], [('처음 구', OBJECT)], 'value'),
            'two': (5, 120, 530, 420, 'Sphere2', [], [('새 구', OBJECT)], 'value'), 'three': (5, 120, 700, 420, 'Sphere3', [], [('새 구 ', OBJECT)], 'value')}, [(4, 'tick.', 'force.', EXEC), (4, 'one.처음 구', 'force.Target', OBJECT)], [(5, 1, None, 1.)]),
        text(4, 860, 60, '지난 시간에 만든 그래프', 40, SUB), text(5, 1060, 640, '힘을 주는 노드가 없다', 46, '#FF8A7E'), dart(5, (790, 630), (570, 620), 'red'), dart(5, (790, 660), (570, 780), 'red'), tag(6, 1210, 800, '굴리는 처리는 다음 시간에  ·  오늘은 가만히 있어도 정상', 'green', 40)),
    during(7, 9, graph({'hit': (7, 120, 110, 560, 'On Actor Hit (Sphere)', [], [('Self Actor', OBJECT)], 'event'), 'one': (7, 1200, 110, 460, 'Sphere', [('처음 구', OBJECT)], [], 'value'), 'two': (7, 1200, 350, 460, 'Sphere2', [('새 구', OBJECT)], [], 'value'), 'three': (7, 1200, 590, 460, 'Sphere3', [('새 구 ', OBJECT)], [], 'value'),
            'hit2': (8, 120, 350, 560, 'On Actor Hit (Sphere2)', [], [('Self Actor', OBJECT)], 'event'), 'hit3': (8, 120, 590, 560, 'On Actor Hit (Sphere3)', [], [('Self Actor', OBJECT)], 'event')},
        [(7, 'hit.Self Actor', 'one.처음 구', OBJECT), (8, 'hit2.Self Actor', 'two.새 구', OBJECT), (8, 'hit3.Self Actor', 'three.새 구 ', OBJECT)]), text(7, 940, 500, '이벤트가 없다', 40, SUB, until=8)))(
    S(0, '복사한 구를 놓고 플레이'), S(1, '처음 구만 쫓아온다'), S(2, '새 구는 가만히 있다', '고장이 아니다'), S(3, '복사된 것', '모양과 설정뿐'), S(4, '지난 시간의 그래프', 'Event Tick → Add Force'), S(5, 'Target은 여전히 처음 구', '새 구에는 힘을 주는 노드가 없다'),
    S(6, '새 구를 굴리는 처리', '다음 시간에 붙인다'), S(7, '이벤트도 처음 구의 것뿐'), S(8, '새로 놓은 것마다', '이벤트를 따로 만든다')),
'신호가 오지 않을 때': B(shot(0, (50, 100), 2.05, '7.3-11', {1: (20, 80, 466, 200), 2: (10, 232, 466, 252)}, (6, 62, 470, 390), until=3), graph({'e': (3, 50, 260, 430, 'On Actor Begin Overlap', [], [('', EXEC), ('Overlapped Actor', OBJECT)], 'event'), 'd': (3, 570, 260, 410, 'Set Actor Hidden', [('', EXEC), ('Target', OBJECT)], [], 'call')}, [(3, 'e.', 'd.', EXEC), (3, 'e.Overlapped Actor', 'd.Target', OBJECT)], [(3, 1, None, 1.4)]), tag(3, 525, 512, '원뿔', size=34),
    list_((1060, 110, 1880, 720), [(1, '첫째', '이벤트 칸이 켜졌나?'), (2, '둘째', '막기인가, 겹침인가?'), (3, '셋째', '파란 선이 그 물체인가?')], 44))(
    S(0, '세 가지를 차례로'), S(1, '첫째', '이벤트를 만드는 칸'), S(2, '둘째', '막기인지, 겹침인지'), S(3, '셋째', '파란 선이 그 물체를 가리키는지'), S(4, '앞에서부터 하나씩'), S(5, '빠진 곳이 보인다')),
})
