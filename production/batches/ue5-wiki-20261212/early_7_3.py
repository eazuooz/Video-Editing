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

SCENES, ZONE = table('7.3', {
'닿았을 때 생기는 일': B(stage('7.3-uses', {0: (0, 0), 1: (0, 239), 2: (240, 479), 3: (480, 719)}, {1: [follow((60., 0., 215.), '점수 +1', GOLD, when=taken)], 2: [follow((60., 0., 300.), '열린다', '#6FA8FF', 0, when=opened)], 3: [follow((170., 0., 205.), '체력 -1', PHYS, when=struck)]}, until=4), blank(4),
    tile(4, 0, 3, '동전', '지나가면서 겹친다'), tilefilm(4, 0, 3, '7.3-uses', {4: (20, 150)}, .52, 1.5), tile(4, 1, 3, '문', '지나가면서 겹친다'), tilefilm(4, 1, 3, '7.3-uses', {4: (250, 400)}, .52, 1.5),
    tile(5, 2, 3, '공', '부딪힌다'), tilefilm(5, 2, 3, '7.3-uses', {5: (520, 700)}, .58, 1.5), tag(4, 652, 730, '오버랩 (Overlap)', 'green', 44), tag(5, 1565, 730, '히트 (Hit)', 'red', 44), dart(4, (354, 640), (560, 690), 'green'), dart(4, (960, 640), (745, 690), 'green'), dart(5, (1565, 632), (1565, 684), 'red'))(
    S(0, '닿는 순간에 생기는 일'), S(1, '동전에 닿으면', '점수가 오른다'), S(2, '문 앞에 서면', '문이 열린다'), S(3, '날아온 공에 맞으면', '체력이 줄어든다'), S(4, '동전과 문', '지나가면서 겹친다'), S(5, '공', '부딪힌다'), S(6, '오늘은 둘 다')),
'이벤트 추가와 함수 호출': B(window(0, (90, 110, 930, 640), 'Sphere에 대한 이벤트 추가', ['On Actor Hit', 'On Actor Begin Overlap', 'On Actor End Overlap'], {5: 0}, until=6), window(0, (990, 110, 1830, 640), 'Sphere에 대한 함수 호출', ['Set Actor Hidden In Game', 'Set Actor Enable Collision', 'Get Actor Location'], until=6),
    mark(1, (84, 104, 936, 646), 3), mark(3, (984, 104, 1836, 646)), text(2, 510, 740, '일이 생기면 알려 달라', 46, GOLD, until=6), text(3, 1410, 740, '지금 이걸 하라', 46, GOLD, until=6),
    shot(6, (160, 60), 2.05, '7.3-10', {(6, 7): (22, 454, 288, 472)}, (0, 112, 300, 500)), text(6, 1330, 330, '메뉴에 Sphere가 없다면', 48), text(7, 1330, 430, '레벨에서 구를 먼저 선택', 52, GOLD))(
    S(0, '우클릭 메뉴의 두 묶음'), S(1, '이벤트 추가 (Add Event)'), S(2, '무슨 일이 생기면 알려 달라'), S(3, '함수 호출 (Call Function)', '지금 이걸 하라'), S(4, '부딪힌 순간을 알고 싶다'), S(5, 'On Actor Hit', '이벤트 추가에서'), S(6, '구의 이름이 안 보이면'), S(7, '레벨에서 구를 먼저 선택')),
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
'히트일까, 오버랩일까': B(*(p for i, (name, below, take, a, b, mid, zoom) in enumerate((('동전', '', '7.3-uses', 10, 11, .5, 2.6), ('벽', '', '7.2-two', 480, 481, .62, 2.2), ('문 앞의 구역', '', '7.3-uses', 260, 261, .5, 1.5), ('굴러오는 바위', '', '7.2-laws', 440, 441, .3, 2.2)))
    for p in (tile(1, i, 4, name, below, 150, lit_=((1, 2, 3) if i in (0, 2) else (1, 2, 4))), tilefilm(1, i, 4, take, {1: (a, b)}, mid, zoom, .6, 150))), text(0, 960, 80, '지나가야 할까,  막혀야 할까?', 56, GOLD),
    *(tag(3, x, 640, '오버랩', 'green', 44) for x in (278, 1187)), *(tag(4, x, 640, '히트', 'red', 44) for x in (733, 1642)), text(5, 960, 790, '지나가야 한다  →  오버랩        막혀야 한다  →  히트', 50))(
    S(0, '직접 골라 보기'), S(1, '동전 · 벽 · 문 앞 · 바위'), S(2, '지나가야 하는 것은?'), S(3, '오버랩 (Overlap)', '동전, 문 앞'), S(4, '히트 (Hit)', '벽, 바위'), S(5, '물어볼 것은 하나')),
'같은 신호로 자동문': B(stage('7.3-door', {0: (0, 0), 5: (0, 359)}), shot(4, (1010, 60), .98, '7.3-14', {4: (28, 38, 285, 160)}, until=5), tag(1, 1430, 560, 'Static Mesh   Cone  →  Cube', size=40, until=4))(
    S(0, '원뿔 대신 얇은 문'), S(1, '원뿔 선택', '디테일 패널'), S(2, '스태틱 메시만 큐브로'), S(3, '스케일로 얇게 세우기'), S(4, '그래프는 그대로'), S(5, '다가가면 사라지고', '지나가면 다시 나타난다'), S(6, '신호 두 개로 만든 자동문'), S(7, '모양을 바꾸면', '다른 물건이 된다')),
'복사본은 왜 가만히 있을까': B(stage('7.3-copies', {0: (0, 0), 1: (0, 329)}, {1: [follow('Sphere', 'Sphere', PHYS, when=lambda v: not v['Sphere'].get('gone'))], (2, 3): [follow('Copy1', 'Sphere2', NEW), follow('Copy2', 'Sphere3', NEW)]}, until=4), panel(3, (1150, 50, 1870, 240), GOLD, until=4), text(3, 1510, 108, '복사된 것', 40, GOLD, until=4), text(3, 1510, 180, '모양과 설정', 52, until=4), blank(4),
    graph({'hit': (4, 120, 110, 560, 'On Actor Hit (Sphere)', [], [('Self Actor', OBJECT)], 'event'), 'one': (5, 1200, 110, 460, 'Sphere', [('처음 구', OBJECT)], [], 'value'), 'two': (5, 1200, 350, 460, 'Sphere2', [('새 구', OBJECT)], [], 'value'), 'three': (5, 1200, 590, 460, 'Sphere3', [('새 구 ', OBJECT)], [], 'value'), 'hit2': (6, 120, 350, 560, 'On Actor Hit (Sphere2)', [], [('Self Actor', OBJECT)], 'event'), 'hit3': (6, 120, 590, 560, 'On Actor Hit (Sphere3)', [], [('Self Actor', OBJECT)], 'event')},
        [(5, 'hit.Self Actor', 'one.처음 구', OBJECT), (7, 'hit2.Self Actor', 'two.새 구', OBJECT), (7, 'hit3.Self Actor', 'three.새 구 ', OBJECT)]), text(5, 940, 500, '이벤트가 없다', 40, SUB, until=6))(
    S(0, '복사한 구를 놓고 플레이'), S(1, '처음 구만 쫓아온다'), S(2, '새 구는 가만히 있다', '고장이 아니다'), S(3, '복사된 것', '모양과 설정뿐'), S(4, '레벨 블루프린트의 이벤트'), S(5, '여전히 처음 구만 가리킨다'), S(6, '새로 놓은 것은'), S(7, '하나씩 따로 이어 준다')),
'신호가 오지 않을 때': B(shot(0, (50, 100), 2.05, '7.3-11', {1: (20, 80, 466, 200), 2: (10, 232, 466, 252)}, (6, 62, 470, 390), until=3), graph({'e': (3, 50, 260, 430, 'On Actor Begin Overlap', [], [('', EXEC), ('Overlapped Actor', OBJECT)], 'event'), 'd': (3, 570, 260, 410, 'Set Actor Hidden', [('', EXEC), ('Target', OBJECT)], [], 'call')}, [(3, 'e.', 'd.', EXEC), (3, 'e.Overlapped Actor', 'd.Target', OBJECT)], [(3, 1, '원뿔', 1.4)]),
    list_((1060, 110, 1880, 720), [(1, '첫째', '이벤트 칸이 켜졌나?'), (2, '둘째', '막기인가, 겹침인가?'), (3, '셋째', '파란 선이 그 물체인가?')], 44))(
    S(0, '세 가지를 차례로'), S(1, '첫째', '이벤트를 만드는 칸'), S(2, '둘째', '막기인지, 겹침인지'), S(3, '셋째', '파란 선이 그 물체를 가리키는지'), S(4, '앞에서부터 하나씩'), S(5, '빠진 곳이 보인다')),
})
