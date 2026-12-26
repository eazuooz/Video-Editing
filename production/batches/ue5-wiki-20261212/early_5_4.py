"""Pictures of the scenes added to lesson 5.4: the same structure as a material, three places to look at, the bar of the player node,
a test by the box of the node, the hidden tab, the eye of a variable, the bright wire, a third state.

Film: viewport/takes_5_4.py: standing 0-179, walking on the spot 180-359, a jump 360-539.
"""
from late_kit import *

POSE, OFF = '#F3F5F4', '#5A666D'
BODY = '5.4-three'
STAND, WALK, JUMP = (0, 179), (180, 359), (360, 539)
RED = '#FF8A7E'


def two_graphs(im, t, starts, j):
    """Material and animation graph under each other: parts, wires, and one last node."""
    for k, (y, title, a, b, last, color) in enumerate(((120, '머티리얼 에디터', 'Constant3Vector', '색', '머티리얼 결과', '#F2C230'), (500, '애니메이션 블루프린트', 'Tutorial_Walk_Fwd', '자세', 'Output Pose', POSE))):
        if k and j < 2:
            continue
        tx(im, (110, y), title, 46, GOLD if k == (0 if j < 2 else 1) else SUB)
        p = g.node(im, 170, y + 60, 520, a, [], [(b, color)], HEAD['value'] if k else HEAD['pure'], edge=GOLD if j in (1, 2) else LINE)
        q = g.node(im, 1140, y + 60, 520, last, [('색 (Base Color)' if not k else '자세 (Result)', color)], [], HEAD['flow'], edge=GOLD if j in (2, 3, 4) else LINE)
        grown = ramp(t, starts[2 * k if k else 1], starts[2 * k if k else 1] + .7)
        g.wire(im, p[b], q['색 (Base Color)' if not k else '자세 (Result)'], grown, color, 8, dot=((t / 1.5) % 1) if j >= 3 else None)
        if j >= 3:
            box(im, (1140, y + 176, 1660, y + 258), '#15191C', 8, color, 4)
            tx(im, (1400, y + 217), '색이 들어간다' if not k else '자세가 들어간다', 42, ivory, 'mm')


def bar(im, x, y, w, q, color=ivory):
    box(im, (x, y - 5, x + w, y + 5), '#8B979D', 4)
    circle(im, x + w * q, y, 15, color, '#101820', 3)


def player(im, t, starts, j):
    """The player node with its bar; the dot and the body run on the same time."""
    n = {3: 'loop', 4: 'loop', 5: 'stop'}.get(j, 'loop')
    s = t if n == 'loop' else min(1.55, t - starts[5])
    q = (s % 1.6) / 1.6
    play(im, (1130, 90, 1850, 780), BODY, 180 + round((s % 1.6) * 60), (.2, .02, .8, .92), LINE)
    p = g.node(im, 130, 230, 800, 'Tutorial_Walk_Fwd', ['Sequence Player'], [('', POSE)], HEAD['value'], edge=LINE)
    x0, y0, x1, y1 = p['box']
    box(im, (x0, y1 - 6, x1, y1 + 70), '#1E2226', 8, LINE, 2)
    bar(im, x0 + 40, y1 + 34, x1 - x0 - 80, q, RED if n == 'stop' and s >= 1.5 else GOLD if j >= 1 else ivory)
    if j in (0, 1):
        base.marker(im, (x0 - 10, y1 - 10, x1 + 10, y1 + 78))
    if j == 2:
        for k, w in ((0, '처음'), (1, '끝')):
            tx(im, (x0 + 40 + (x1 - x0 - 80) * k, y1 + 110), w, 38, SUB, 'mm')
    if j in (3, 4):
        base.shaft(im, (x1 - 60, y1 + 130), (x0 + 60, y1 + 130), COLORS['green'], 1., 9)
        tx(im, ((x0 + x1) // 2, y1 + 190), '끝에서 처음으로  =  반복 중', 48, GREEN, 'mm')
    if j == 5:
        tx(im, ((x0 + x1) // 2, y1 + 190), '끝에서 멈춤  =  반복 꺼짐', 48, RED, 'mm')


def boxed(im, t, starts, j):
    """The blend node tried out with its own box: every change needs a compile."""
    on = j == 2 or j == 1 and t > starts[1] + .9
    walk = j == 2 and t > starts[2] + .9 or j == 3 and t < starts[3] + 1.2
    a, b = WALK if walk else STAND
    play(im, (1190, 90, 1860, 730), BODY, a + round(t * 60) % ((b - a) if not walk else 96), (.2, .02, .8, .92), GOLD if walk else LINE)
    tx(im, (1525, 784), '걷기' if walk else '대기', 50, GOLD if walk else ivory, 'mm')
    w = g.node(im, 60, 130, 360, 'Tutorial_Walk_Fwd', [], [('', POSE)], HEAD['value'], edge=GOLD if walk else LINE)
    i = g.node(im, 60, 400, 360, 'Tutorial_Idle', [], [('', POSE)], HEAD['value'], edge=LINE if walk else GOLD)
    m = g.node(im, 590, 190, 480, 'Blend Poses by Bool', [('True Pose', POSE), ('False Pose', POSE), ('Active Value', BOOL)], [('', POSE)], HEAD['pure'])
    g.wire(im, w[''], m['True Pose'], 1., POSE if walk else OFF, 9 if walk else 5)
    g.wire(im, i[''], m['False Pose'], 1., OFF if walk else POSE, 5 if walk else 9)
    x, y = m['Active Value']
    tick(im, x + 290, y, on, 24)
    if j == 1:
        base.marker(im, (x - 16, y - 40, x + 340, y + 40))
    if j in (2, 3) or j == 5:
        hit = j == 5 and (t - starts[5]) % 1. < .5 or j < 5 and .5 < t - starts[j] < 1.2
        box(im, (650, 560, 1010, 660), '#2C4A2E' if not hit else '#4B7E4E', 12, GREEN, 6 if hit else 3)
        tx(im, (830, 610), '컴파일', 50, ivory, 'mm')
    if j == 5:
        tx(im, (560, 760), '바꿀 때마다 컴파일', 50, RED, 'mm')
    if j >= 6:
        box(im, (180, 640, 480, 740), '#5A2620', 40, BOOL, 5)
        tx(im, (330, 690), 'Flag', 52, ivory, 'mm')
        g.wire(im, (480, 690), m['Active Value'], ramp(t, starts[6] + .2, starts[6] + 1.), BOOL, 8)
        tx(im, (830, 690), '실행 중에도 바뀐다', 48, GOLD, 'mm')


def tabs(im, t, starts, j):
    """Two tabs on top of each other: the one in front hides the other."""
    front = 1 if j >= 4 and t > starts[4] + .8 else 0
    x0, y0, x1, y1 = 1010, 150, 1830, 700
    names = ('포즈 워치 매니저', '내 블루프린트')
    for k, name in enumerate(names):
        x = x0 + 410 * k
        on = k == front
        box(im, (x, y0, x + 400, y0 + 84), '#2E353A' if on else '#15191C', 10, GOLD if (j == 4 and k == 1 or j == 3 and k == 0) else LINE, 5 if (j == 4 and k == 1 or j == 3 and k == 0) else 2)
        tx(im, (x + 200, y0 + 42), name, 40, ivory if on else SUB, 'mm')
    box(im, (x0, y0 + 84, x1, y1), '#2E353A', 6, LINE, 2)
    if front:
        for k, name in enumerate(('▼  그래프', '▼  애니메이션 그래프', '     함수', '▼  변수     +')):
            tx(im, (x0 + 40, y0 + 150 + 92 * k), name, 42, GREEN if '▼' in name else ivory)
    else:
        tx(im, ((x0 + x1) // 2, (y0 + 84 + y1) // 2), '지켜보는 포즈가 없다', 40, SUB, 'mm')
    if j == 4:
        base.pointer(im, (x0 + 610, y0 + 50))


def eyes(im, t, starts, j):
    opened = j >= 5 and t > starts[min(5, len(starts) - 1)] + .8 or j in (2, 3, 4)
    box(im, (90, 130, 900, 330), '#22272C', 14, '#56656E', 3)
    tx(im, (120, 172), '변수  (Variables)', 38, GOLD)
    box(im, (120, 220, 870, 300), '#2A3136', 8, GOLD if j == 0 else LINE, 4 if j == 0 else 2)
    box(im, (150, 252, 190, 268), BOOL, 6)
    tx(im, (220, 260), 'Flag', 44, ivory)
    eye(im, 800, 258, opened, 30, GOLD)
    if j == 0:
        base.marker(im, (736, 214, 864, 306))
    if 1 <= j <= 4:
        box(im, (90, 420, 900, 760), '#15191C', 14, LINE, 3)
        tx(im, (120, 462), '이 블루프린트', 38, SUB)
        box(im, (330, 540, 660, 660), '#5A2620', 40, BOOL, 5)
        tx(im, (495, 600), 'Flag', 52, ivory, 'mm')
        box(im, (1230, 420, 1830, 760), '#15191C', 14, GOLD if j == 3 else LINE, 5 if j == 3 else 3)
        tx(im, (1530, 470), '바깥' if j < 3 else '프리뷰', 46, GOLD if j == 3 else ivory, 'mm')
        if j >= 3:
            play(im, (1330, 510, 1730, 740), BODY, 180 + round(t * 60) % 96, (.2, .02, .8, .92), LINE)
        if j == 1:
            base.shaft(im, (1210, 600), (920, 600), COLORS['red'], 1., 10)
            ln(im, [(1040, 550), (1100, 650)], '#FF5A4F', 12), ln(im, [(1100, 550), (1040, 650)], '#FF5A4F', 12)
        else:
            base.shaft(im, (1210, 600), (690, 600), COLORS['green'], ramp(t, starts[2], starts[2] + .6), 10)
            tx(im, (1070, 540), '바꾼다', 42, GREEN, 'mm')
    if j >= 5:
        box(im, (1010, 130, 1830, 460), '#22272C', 14, '#56656E', 3)
        tx(im, (1040, 172), '디테일  (Details)', 38, GOLD)
        tx(im, (1050, 280), '인스턴스 편집 가능', 44, ivory), tx(im, (1050, 340), 'Instance Editable', 36, SUB)
        tick(im, 1720, 300, t > starts[5] + .4, 32)
        base.shaft(im, (1000, 300), (910, 270), COLORS['gold'], ramp(t, starts[5] + .8, starts[5] + 1.2), 9)


def bright(im, t, starts, j):
    """Which pose goes out: the weight of each way is the light of its wire. Flag is cleared at step 3 and blends for a second."""
    q = 1. if j < 3 else 1 - ramp(t, starts[3] + .6, starts[3] + 1.6)
    clip_ = WALK if q > .5 else STAND
    play(im, (1290, 120, 1860, 700), BODY, clip_[0] + round(t * 60) % (96 if q > .5 else 179), (.25, .02, .75, .92), LINE)
    w = g.node(im, 60, 150, 380, 'Tutorial_Walk_Fwd', [], [('', POSE)], HEAD['value'], edge=GOLD if q > .5 else LINE)
    i = g.node(im, 60, 470, 380, 'Tutorial_Idle', [], [('', POSE)], HEAD['value'], edge=GOLD if q <= .5 else LINE)
    m = g.node(im, 640, 230, 460, 'Blend Poses by Bool', [('True Pose', POSE), ('False Pose', POSE), ('Active Value', BOOL)], [('', POSE)], HEAD['pure'])
    for a, b, v in ((w[''], m['True Pose'], q), (i[''], m['False Pose'], 1 - q), (m[''], (1290, m[''][1]), 1.)):
        c = tuple(round(70 + (243 - 70) * v) for _ in range(3))
        g.wire(im, a, b, 1., '#%02X%02X%02X' % c, 4 + round(8 * v))
        if v > .05:
            for d in (0, .5):
                x, y = g.along(a, b, (t / 1.1 + d) % 1)
                circle(im, x, y, 8 + 10 * v, '#FFFFFF', '#101820', 3)
    box(im, (180, 690, 460, 780), '#5A2620', 40, BOOL, 5)
    tx(im, (320, 735), 'Flag', 48, ivory, 'mm')
    g.wire(im, (460, 735), m['Active Value'], 1., BOOL, 6)
    tick(im, 560, 790, j < 3 or t < starts[3] + .5, 26)
    if j == 2:
        tx(im, (870, 130), '이 길로 나가는 중', 48, GOLD, 'mm')
    if j in (3, 4) and .02 < q < .98:
        tx(im, (870, 130), '둘 다 빛난다', 48, GOLD, 'mm')
    if j == 4 and q <= .02:
        tx(im, (870, 130), '아래쪽만 남는다', 48, GOLD, 'mm')


def states(im, t, starts, j):
    """Idle, Walk, and Jump as a third box with two arrows; the body on the right goes through the same states."""
    s = (t % 3.) if j >= 3 else 0.
    air = 1.05 < s < 1.95
    where = {'Idle': (110, 480), 'Walk': (700, 480), 'Jump': (405, 130)}
    def state(name, on, color=LINE):
        x, y = where[name]
        box(im, (x, y, x + 320, y + 130), '#8A4B1E' if on else PANEL, 16, GOLD if on else color, 6 if on else 3)
        tx(im, (x + 160, y + 65), name, 56, ivory, 'mm')
    def arrow_(a, b, color, words=None, at=None, q=1.):
        base.shaft(im, a, b, COLORS[color], q, 9)
        if words and q >= 1:
            plate(im, at[0], at[1], words, COLORS[color], 36)
    arrow_((440, 525), (690, 525), 'line'), arrow_((690, 575), (440, 575), 'line')
    state('Idle', j >= 3 and not air, GOLD if j == 4 else LINE), state('Walk', False, GOLD if j == 4 else LINE)
    if j >= 1:
        state('Jump', air, GOLD)
    if j >= 2:
        q = ramp(t, starts[2], starts[2] + .6)
        arrow_((230, 470), (400, 270), 'gold', '발이 떨어지면' if j >= 3 else None, (190, 370), q)
        arrow_((560, 270), (330, 470), 'green', '다시 닿으면' if j >= 3 else None, (610, 385), q)
    if j == 4:
        tx(im, (565, 700), '이미 만든 상태는 그대로', 50, GOLD, 'mm')
    if j >= 5:
        tx(im, (565, 700), '화살표 하나에  규칙 하나', 52, GOLD, 'mm')
    n = 360 + round(s * 60) if j >= 3 else round(t * 60) % 179
    play(im, (1200, 90, 1860, 760), BODY, min(539, n), (.2, .0, .8, .94), GOLD if air else LINE)


SCENES, ZONE = table('5.4', {
'머티리얼과 같은 구조': B(two_graphs, text(5, 960, 836, '노드 다루는 법은 이미 배웠다', 44, SUB, until=6), text(6, 960, 836, '무엇을 잇는지만 보면 된다', 48, GOLD))(
    S(0, '3장의 머티리얼 에디터'), S(1, '노드를 만들고 선으로 잇기'), S(2, '맨 끝 노드에 넣기', '여기도 똑같다'), S(3, '끝 노드에 들어가는 것'), S(4, '색이 아니라 자세'), S(5, '이미 배운 것'), S(6, '무엇을 잇는지만')),
'지금은 몰라도 되는 칸': [S(0, '창이 많아 보여도', pic='5.4-05'), S(1, '오늘 쓰는 곳은 세 군데', pic='5.4-05'), S(2, '프리뷰 (Preview)', '결과 보기', focus=(10, 170, 496, 590), pic='5.4-05'), S(3, '애님 그래프 (AnimGraph)', '노드 잇기', focus=(505, 150, 1575, 1030), pic='5.4-05'), S(4, '내 블루프린트 (My Blueprint)', '변수 만들기', focus=(10, 600, 496, 1035), pic='5.4-05'),
    S(5, '나머지 칸은', '이름만 보고 지나가기', pic='5.4-05'), S(6, '필요할 때 하나씩', pic='5.4-05')],
'노드 아래의 작은 막대': B(player)(
    S(0, '재생 노드의 아래쪽'), S(1, '막대와 동그란 점'), S(2, '점의 위치', '동작의 어디쯤인지'), S(3, '끝에서 처음으로 돌아오면'), S(4, '반복하고 있다'), S(5, '끝에서 멈춰 있다면', '반복이 꺼졌다')),
'변수 없이 먼저 시험': B(boxed)(
    S(0, '노드만 시험하기'), S(1, 'Active Value', '옆의 네모를 체크'), S(2, '컴파일', '걷기가 나온다'), S(3, '체크를 풀고 컴파일', '대기로 돌아온다'), S(4, '노드는 잘 동작한다'), S(5, '바꿀 때마다 컴파일'), S(6, '실행 중에도 바꾸려면'), S(7, '변수가 필요하다')),
'내 블루프린트가 안 보이면': B(shot(0, (60, 150), 1.1, '5.4-05', {(1, 2): (6, 590, 498, 636)}, (0, 150, 800, 800), until=5), during(2, 5, tabs), window(5, (560, 120, 1360, 700), '창  (Window)', ['콘텐츠 브라우저', '디테일', '내 블루프린트', '컴파일러 결과'], {5: 2}))(
    S(0, '내 블루프린트가 안 보인다면'), S(1, '프리뷰 아래쪽'), S(2, '겹쳐 있는 탭 두 개'), S(3, '포즈 워치 (Pose Watch)', '앞에 나와 있다'), S(4, '내 블루프린트 누르기', 'My Blueprint'), S(5, '창 메뉴에서 다시 켜기', 'Window')),
'눈 모양은 왜 켤까': B(eyes)(
    S(0, '변수 옆의 눈 모양'), S(1, '감긴 눈', '이 블루프린트 안에서만'), S(2, '뜬 눈', '바깥에서도 바꾼다'), S(3, '우리는 프리뷰에서'), S(4, '그래서 떠 있어야 한다'), S(5, '인스턴스 편집 가능', 'Instance Editable'), S(6, '눈도 함께 떠진다')),
'밝게 흐르는 선': B(bright)(
    S(0, '가운데 그래프 보기'), S(1, '밝은 선과 동그라미'), S(2, '지금 이 자세가', '이 길로 나간다'), S(3, 'Flag를 끄면', '1초 동안 두 선이'), S(4, '함께 빛나다가', '아래쪽만 남는다'), S(5, '어느 동작인지 헷갈리면'), S(6, '밝은 선을 따라가기')),
'점프를 더한다면': B(states)(
    S(0, '점프를 더하려면?'), S(1, '상태 하나 더'), S(2, '화살표 두 개'), S(3, '발이 떨어지면 점프', '닿으면 대기'), S(4, '대기와 걷기는 그대로'), S(5, '상태가 늘어나도'), S(6, '규칙은 화살표마다 하나')),
})
