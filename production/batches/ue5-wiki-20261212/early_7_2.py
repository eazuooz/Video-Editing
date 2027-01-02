"""Pictures of the scenes added to lesson 7.2: written motion and physics, the shell, pushing, the number, three wires, practice.

Films: viewport/takes_7_2.py, where the motions are worked out from the mass and the forces of the lesson.
Colours: red = the ball with physics, blue = the one that is only put somewhere.
"""
from late_kit import *

MASS, GRAVITY, DAMPING, LINEAR, SIMULATE = (20, 117, 440, 142), (20, 198, 440, 223), (20, 144, 440, 196), (20, 144, 440, 169), (20, 90, 440, 115)
ROWS = (0, 20, 749, 376)
MINUS, TEN, PRODUCT = (700, 100, 828, 160), (948, 133, 1146, 170), (330, 22, 1268, 402)      # capture 7.2-13: the subtraction, the three tens, the part shown
PHYS, HAND = '#E86A5E', '#6FA8FF'
alive = lambda who: lambda v: v[who]['loc'][2] > -40


def menu(im, t, starts, j):
    """The search list of the graph, before and after the check is cleared."""
    rect = (330, 60, 1590, 850)
    x0, y0, x1, y1 = rect
    clear = j >= 2 and t > starts[2] + .5
    box(im, rect, '#1E2226', 14, '#56656E', 3)
    tx(im, (x0 + 40, y0 + 52), '이 블루프린트의 모든 액션' if clear else '맞는 액션만', 38, ivory)
    mark_ = (x1 - 420, y0 + 28, x1 - 372, y0 + 76)
    box(im, mark_, '#0D1114', 6, '#9FB0B8', 3)
    if not clear:
        ln(im, [(mark_[0] + 9, y0 + 53), (mark_[0] + 20, y0 + 65), (mark_[0] + 40, y0 + 38)], '#4AA8F0', 7)
    tx(im, (x1 - 354, y0 + 52), 'Context Sensitive', 38, GOLD if j in (1, 2) else ivory)
    box(im, (x0 + 34, y0 + 104, x1 - 34, y0 + 174), '#0D1114', 8, LINE, 2)
    tx(im, (x0 + 64, y0 + 139), 'add force', 40, ivory)
    if not clear:
        tx(im, ((x0 + x1) // 2, 500), 'Add Force가 나오지 않는다', 44, SUB, 'mm')
    else:
        for k, (y, group, what, step, color) in enumerate(((290, '캐릭터 무브먼트  (Character Movement)', '캐릭터를 민다', 4, SUB), (560, '피직스  (Physics)', '물리를 켠 물체를 민다', 6, GOLD))):
            tx(im, (x0 + 60, y), '▼  ' + group, 38, GREEN)
            row = (x0 + 100, y + 44, x1 - 60, y + 124)
            box(im, row, '#2A3136', 8, color if j >= step and (k or j < 6) else LINE, 5 if j >= step else 2)
            tx(im, (row[0] + 34, y + 84), 'ƒ   Add Force', 42, ivory)
            if j >= step:
                tx(im, (row[2] - 30, y + 84), what, 38, color if k else ivory, 'rm')
    if j in (1, 2):
        base.marker(im, (mark_[0] - 18, y0 + 12, x1 - 24, y0 + 92))
    if j == 6:
        base.marker(im, (x0 + 88, 592, x1 - 48, 696))


def swapped(im, t, starts, j):
    """The two inputs of the subtraction change places at step 3."""
    q = ramp(t, starts[3] + .5, starts[3] + 1.4) if j >= 3 else 0.
    if j != 3:
        return
    a = g.node(im, 260, 170, 520, '플레이어 위치', [], [('Return Value', VECTOR)], HEAD['pure'])
    b = g.node(im, 260, 520, 520, '구의 위치', [], [('Return Value', VECTOR)], HEAD['pure'])
    m = g.node(im, 1160, 330, 420, '빼기  ( – )', [('위', VECTOR), ('아래', VECTOR)], [('', VECTOR)], HEAD['pure'], edge=GOLD)
    up, down = m['위'], m['아래']
    mixed = lambda p, r: (p[0] + (r[0] - p[0]) * q, p[1] + (r[1] - p[1]) * q)
    g.wire(im, a['Return Value'], mixed(up, down), 1, VECTOR, 7)
    g.wire(im, b['Return Value'], mixed(down, up), 1, VECTOR, 7)
    tx(im, (960, 800), '선 두 개를 바꿔 잇는다' if q > .5 else '지금: 플레이어 – 구', 46, GOLD, 'mm')


both = {0: (0, 0), 1: (0, 239), 3: (240, 479), 6: (480, 779)}
SCENES, ZONE = table('7.2', {
'적어 둔 움직임과 물리': B(stage('7.2-two', both, {(0, 1, 2, 6): [follow('Anim', '애니메이션', HAND)], (0, 3, 4, 5, 6): [follow('Phys', '물리', PHYS)]}))(
    S(0, '물체를 움직이는 두 가지 방법'), S(1, '애니메이션', '적어 둔 대로 움직인다'), S(2, '벽이 있어도 그대로 지나간다'), S(3, '물리 (Physics)', '적어 둔 것이 없다'), S(4, '매 순간 다시 계산한다'), S(5, '벽에 부딪히면 튕겨 나온다'), S(6, '오늘은 물리로')),
'매일 보는 세 가지': B(stage('7.2-laws', {0: (0, 0), 1: (0, 179), 2: (180, 419), 4: (420, 779)}, {1: [follow('One', '중력', PHYS)], 2: [follow('One', '튕긴다', PHYS), follow('Two', '튕긴다', HAND)], 3: [follow('One', '작용', PHYS), follow('Two', '반작용', HAND)], 5: [follow('One', '관성', PHYS)]}),
    blank(6), cards_([(6, '중력', '놓으면 떨어진다', ('7.2-laws', 66), (.25, .15, .8, .92)), (6, '작용과 반작용', '부딪히면 둘 다 튕긴다', ('7.2-laws', 262), (.25, .15, .8, .92)), (6, '관성', '손을 떼도 굴러간다', ('7.2-laws', 520), (.25, .15, .8, .92))]))(
    S(0, '매일 보는 움직임'), S(1, '중력 (Gravity)', '놓으면 떨어진다'), S(2, '부딪히면 둘 다 튕긴다'), S(3, '작용과 반작용'), S(4, '손을 떼도 계속 굴러간다'), S(5, '관성 (Inertia)'), S(6, '물리 엔진이 대신 계산한다')),
'처음에는 두 칸만': [S(0, '칸이 많아 보이지만', pic='7.2-03'), S(1, '처음에는 두 칸만', pic='7.2-03'), S(2, 'Simulate Physics', '물리로 움직이기', focus=SIMULATE, pic='7.2-03', view=ROWS), S(3, 'Enable Gravity', '중력 받기', focus=GRAVITY, pic='7.2-03', view=ROWS),
    S(4, 'Mass (kg)', '회색으로 적힌 무게', focus=MASS, pic='7.2-03', view=ROWS), S(5, 'Mass (kg)', '언리얼이 크기를 보고 계산한 값', focus=MASS, pic='7.2-03', view=ROWS), S(6, 'Damping', '기본값 그대로', focus=DAMPING, pic='7.2-03', view=ROWS), S(7, 'Linear Damping', '너무 멀리 굴러가면 그때', focus=LINEAR, pic='7.2-03', view=ROWS)],
'보이지 않는 막': B(stage('7.2-shell', {0: (0, 0), 3: (0, 359)}, {(0, 1, 2, 3, 4, 5): [ring('Shell')], (2, 3, 4): [follow('Bare', '막을 껐다', HAND, -105, when=alive('Bare'))], (2, 3): [follow('Shell', '막을 켰다', PHYS, -105)], (4, 5): [follow('Shell', '막을 켰다', PHYS, 105)]}))(
    S(0, '콜리전 (Collision)', '보이지 않는 막'), S(1, '눈에 보이는 모양과 따로 있다'), S(2, '왼쪽은 끄고, 오른쪽은 켰다'), S(3, '떨어뜨리면?'), S(4, '막이 없는 공은 바닥을 뚫는다'), S(5, '막이 있는 공만 멈춘다')),
'막이 하는 두 가지 일': B(panel(0, (70, 90, 930, 830)), panel(0, (990, 90, 1850, 830)), text(0, 500, 400, '첫째', 60, SUB, until=1), text(0, 1420, 400, '둘째', 60, SUB, until=2), text(1, 500, 150, '막기', 54, GOLD), film(1, (100, 215, 900, 675), '7.2-shell', {1: (60, 359)}, (.36, .3167, .82, .94)), text(1, 500, 740, '서로 지나가지 못한다', 40),
    text(2, 1420, 150, '알리기', 54, GOLD), text(2, 1420, 740, '닿았다는 신호로 실행한다', 40),
    graph({'hit': (2, 1020, 300, 340, 'On Hit', [], [('', EXEC)], 'event'), 'do': (3, 1480, 300, 340, '블루프린트', [('', EXEC)], [], 'call')}, [(3, 'hit.', 'do.', EXEC)], [(3, 0, None, 1.)]),
    tag(4, 500, 870, '오늘', size=38), tag(5, 1420, 870, '다음 시간', size=38))(
    S(0, '막이 하는 일 두 가지'), S(1, '막기', '서로 지나가지 못한다'), S(2, '알리기', '닿았다고 알려 준다'), S(3, '신호로 블루프린트를 실행'), S(4, '오늘은 막기'), S(5, '다음 시간은 알리기')),
'몸으로 밀어 보기': B(stage('7.2-bump', {0: (0, 0), 1: (0, 479)}, {(0, 2, 3): [follow('Sphere', 'Sphere', PHYS)]}), panel(4, (1180, 40, 1870, 340), GOLD), text(4, 1525, 90, '공이 움직이지 않으면', 42, GOLD), text(5, 1220, 185, '1.  Simulate Physics', 42, anchor='lm'), text(6, 1220, 275, '2.  콜리전 프리셋', 42, anchor='lm'))(
    S(0, '노드를 만들기 전에'), S(1, '캐릭터를 공 쪽으로'), S(2, '몸에 닿은 공이 굴러간다'), S(3, '아직 노드는 하나도 없다'), S(4, '공이 꿈쩍도 하지 않으면'), S(5, 'Simulate Physics', '켜져 있는지'), S(6, '콜리전 프리셋', 'PhysicsActor')),
'옮기기와 밀기': B(stage('7.2-push', {0: (0, 0), 1: (0, 239), 4: (240, 719)}, {(0, 1, 2): [follow('Moved', '옮긴다', HAND)], (3, 4, 5, 6, 7): [follow('Pushed', '민다', PHYS), force('Pushed', when=lambda v: v['Pushed'].get('on'))]}))(
    S(0, '6장: 위치를 바꾼다'), S(1, '집어서 옆에 내려놓기'), S(2, '그 사이는 지나가지 않는다'), S(3, '물리를 켠 공은 다르게'), S(4, '위치를 정하지 않고 민다'), S(5, '천천히 빨라진다'), S(6, '멈춰도 계속 굴러간다', '관성'), S(7, '멈출 곳은 물리 엔진이 계산')),
'위치 차로 힘 정하기': [S(0, '두 위치의 차', '그대로 힘으로 쓰면', focus=MINUS, view=PRODUCT), S(1, '멀수록 긴 벡터', '멀수록 세게 민다', focus=MINUS, view=PRODUCT, over=[chip(905, 262, '멀리 있을수록 길다  →  세게 민다', at=.3)]),
    S(2, '이 값만으로는', '힘이 약하다', focus=MINUS, view=PRODUCT, over=[chip(905, 262, '이 값만으로는 약하다', 'red')]), S(3, '곱하기 노드', '빼기의 결과를 받는다', focus=(944, 100, 1226, 172), view=PRODUCT, over=[chip(1085, 62, '×  곱하기 노드')]),
    S(4, 'X · Y · Z 모두 10.0', '세 축에 똑같이 × 10', focus=TEN, view=PRODUCT, over=[chip(1085, 62, '×  곱하기 노드')]), S(5, '방향은 그대로', '세기만 10배', focus=TEN, view=PRODUCT, over=[chip(1085, 62, '×  곱하기 노드'), chip(1046, 232, '방향 그대로  ·  세기만 × 10', 'green', at=.3)])],
'왜 열 배일까': B(stage('7.2-times', {0: (0, 0), 2: (0, 179), 3: (0, 179), 4: (0, 179), 5: (180, 449)}, {(0, 1, 2, 5, 6): [follow('One', '× 1', HAND)], (0, 1, 3, 5, 6): [follow('Ten', '× 10', GOLD)], (0, 1, 4, 5, 6): [follow('Hundred', '× 100', PHYS)]}), shot(1, (60, 60), 2, '7.2-03', {1: (20, 117, 440, 142)}, (4, 90, 445, 142), until=2))(
    S(0, '왜 하필 열 배일까?'), S(1, 'Mass', '100킬로그램이 넘는 공'), S(2, '× 1', '거의 움직이지 않는다'), S(3, '× 10', '천천히 굴러온다'), S(4, '× 100', '순식간에 달려든다'), S(5, '정답은 없다', '직접 플레이해 보기'), S(6, '피하는 재미가 있는 숫자')),
'Add Force가 안 보이면': B(menu)(
    S(0, 'Add Force가 나오지 않으면'), S(1, 'Context Sensitive', '컨텍스트에 따라'), S(2, '체크를 풀면 모든 노드가 나온다'), S(3, '이름이 같은 노드가 둘'), S(4, '캐릭터 무브먼트'), S(5, '캐릭터를 미는 노드'), S(6, '피직스 아래의 Add Force')),
'실행 전에 선 세 개': [S(0, '선 세 개를 따라가 보기', pic='7.2-16'), S(1, '흰 선', 'Event Tick → Add Force', focus=(125, 72, 1285, 118), pic='7.2-16'), S(3, '노란 선', '빼기 → 곱하기 → Force', focus=(665, 140, 1285, 360), pic='7.2-16'),
    S(5, '파란 선', 'Sphere → Target', focus=(390, 112, 1285, 200), pic='7.2-16'), S(6, '하나라도 빠지면', '떨어지기만 한다', pic='7.2-16')],
'오늘 배운 것': B(film(0, (60, 150, 960, 656), '7.2-18', {0: (0, 232), 2: (0, 232), 4: (0, 232)}, (.06, .12, .94, 1.)), list_((1010, 90, 1870, 800), [(1, '중력', '아래로 당긴다'), (2, '콜리전', '바닥에서 막는다'), (3, 'Add Force', '옆으로 민다'), (4, '두 위치의 차', '어느 쪽으로'), (5, '거리 × 곱하는 수', '얼마나 세게')], 40))(
    S(0, '오늘 배운 것'), S(0, '중력', '아래로 당긴다', late=1.3), S(1, '콜리전', '바닥에서 막는다'), S(2, 'Add Force', '옆으로 민다'), S(3, '두 위치의 차', '미는 방향'), S(5, '거리와 곱하는 수', '미는 세기')),
'오늘의 과제': B(text(0, 960, 120, '오늘의 과제', 72, GOLD, until=3), shot(1, (330, 230), 3, '7.2-13', crop=(780, 95, 1200, 180), until=3), tag(1, 760, 620, '× 20', size=60, until=3), tag(1, 1160, 620, '× 50', size=60, until=3), text(2, 960, 790, '언제부터 피하기 어려울까?', 48, until=3), swapped,
    stage('7.2-flee', {4: (0, 329), 6: (60, 281)}, {4: [follow('Sphere', '달아난다', PHYS)]}, step=4), tag(5, 960, 90, '쫓기는 게임', 'line', 52, until=6), tag(6, 960, 90, '쫓기는 게임   →   쫓는 게임', size=52))(
    S(0, '오늘의 과제'), S(1, '곱하는 수를 20, 50으로'), S(2, '언제부터 피하기 어려울까?'), S(3, '빼기의 위아래 바꾸기'), S(4, '공이 우리를 피해 달아난다'), S(5, '바꾼 것은 선 두 개'), S(6, '쫓는 게임이 됐다')),
'부딪힘과 겹침': [S(0, '콜리전을 한 번 더', pic='7.2-06'), S(1, '이벤트를 만드는 칸 두 개', focus=(10, 172, 330, 223), pic='7.2-06'), S(2, '히트 (Hit)', '부딪혔을 때 알린다', focus=(10, 172, 330, 196), pic='7.2-06'), S(3, '오버랩 (Overlap)', '겹쳤을 때 알린다', focus=(10, 198, 330, 223), pic='7.2-06'),
    S(4, '6장의 트리거', '지나갈 수 있는 상자', pic=('6.4-21', 0, 400), view=(0, 0, 1920, 914)), S(5, '그래서 오버랩', pic=('6.4-21', 0, 400), view=(0, 0, 1920, 914)), S(6, '몸에 막히는 공은 히트', pic=('7.2-bump', 100, 330))],
})
