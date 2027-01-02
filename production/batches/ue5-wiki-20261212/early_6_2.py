"""Pictures of the scenes added to lesson 6.2: rolls of film, two computers, pins, the controller, the box with a name, the fork, practice.

Films: viewport/takes_6_2.py; the ball of the lesson is the capture 6.2-47.
"""
from late_kit import *
from late_kit import _show

FASTC, SLOWC = '#6FA8FF', '#E86A5E'
ROLL = [272, 285, 298, 311, 324, 337, 350]
EDITOR = '에디터 안내'               # the label early.py gives an unchanged capture
PIN, DROP = (760, 175), (556, 331)                # in loose(): the Delta Location pin and where its wire is let go (the later Return Value pin)
VECTOR_NODE, VX, VYZ = (366, 286, 580, 428), (378, 318, 448, 348), (378, 353, 448, 418)            # in wired()
CLASS, OVERRIDE = (34, 197, 450, 223), (18, 88, 450, 116)                # rows of 6.1-03, the World Settings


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


def finger(im, x, y, size=2.3, press=0., held=False):
    """The Hand cursor; x, y = the tip of the finger. press 0..1 = the ring of a click, held = the button stays down."""
    d = ImageDraw.Draw(im)
    if 0 < press < 1:
        r = 12 + round(press * 42)
        d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD, width=max(1, round((1 - press) * 8)))
    if held:
        d.ellipse((x - 26, y - 26, x + 26, y + 26), outline=GOLD, width=5)
    shape = ((4, 2), (5, .6), (6, 0), (7, .6), (8, 2), (8, 10), (9, 9), (11, 9), (12, 10.4), (13, 9.9), (15, 9.9), (16, 11.6), (17, 11.1), (19, 11.5), (20, 13.4),
             (20, 20), (18, 25), (18, 29), (7, 29), (6, 25), (1.2, 18), (0, 15.6), (1.2, 14.4), (2.8, 15), (4, 16.6))
    big = 4
    w, h = round(26 * size), round(34 * size)
    fill, rim = Image.new('L', (w * big, h * big), 0), Image.new('L', (w * big, h * big), 0)
    pts = [((px + 2) * size * big, (py + 2) * size * big) for px, py in shape]
    ImageDraw.Draw(fill).polygon(pts, fill=255)
    ImageDraw.Draw(rim).polygon(pts, fill=255)
    ImageDraw.Draw(rim).line(pts + pts[:2], fill=255, width=round(2.2 * size * big), joint='curve')
    at = round(x - 8 * size), round(y - 2 * size)
    for color, mask in (('#101214', rim), ('#FFFFFF', fill)):
        im.paste(Image.new('RGB', (w, h), color), at, mask.resize((w, h), LANCZOS))
    for px, a, b in ((12, 10.4, 15), (16, 11.6, 15.5), (8, 10, 15)):
        ln(im, [(x + (px - 6) * size, y + a * size), (x + (px - 6) * size, y + b * size)], '#101214', max(2, round(.9 * size)))


@functools.lru_cache(None)
def loose():
    """6.2-12 before the wire is drawn: without the Make Vector that lies there unconnected, and without the red frames."""
    im = pic_of('6.2-12').copy()
    im.paste(im.crop((90, 268, 338, 430)), (346, 268))                 # the grid repeats every 128 pixels
    for box_, at in (((716, 142, 977, 147), (716, 147)), ((716, 142, 977, 147), (716, 150)), ((716, 195, 977, 204), (716, 205)), ((960, 147, 967, 214), (970, 147)), ((704, 147, 714, 214), (716, 147))):
        im.paste(im.crop(box_), at)
    return im


@functools.lru_cache(None)
def wired():
    """6.2-14 before Multiply is there: Make Vector already connected to Delta Location; the left part is the one of 6.2-12."""
    im = pic_of('6.2-14').crop((0, 0, 1090, 435))
    for part in ((0, 0, 320, 435), (985, 0, 1090, 34)):
        im.paste(pic_of('6.2-12').crop(part), part[:2])
    return im


@functools.lru_cache(None)
def turning():
    """6.2-28 without the red frame over its values, which 6.2-29 shows in the same place."""
    im = pic_of('6.2-28').copy()
    im.paste(pic_of('6.2-29').crop((476, 166, 562, 218)), (476, 166))
    return im


def plaque(im, x, y, words, color=GOLD, size=34):
    w, h = font(size).getlength(words) + 44, round(size * .95)
    box(im, (round(x - w / 2), y - h, round(x + w / 2), y + h), INK, 10, color, 3)
    tx(im, (x, y), words, size, ivory, 'mm')


def dragged(im, t, starts, j, dt):
    """Scene 15: a wire is pulled out of the Delta Location pin, Make Vector is chosen, and the node is there already connected."""
    cam = camera(wired(), None, None)
    done = j > 1 or j == 1 and dt > 2.1
    im.paste(paint(wired() if done else loose(), cam).crop((0, 0, W, EDGE)), (0, 0))
    if j == 0:
        return onto((744, 158, 916, 196), cam)
    if not done:
        pin, drop = onto(PIN * 2, cam)[:2], onto(DROP * 2, cam)[:2]
        q = ramp(dt, .1, 1.)
        end = pin[0] + (drop[0] - pin[0]) * q, pin[1] + (drop[1] - pin[1]) * q
        if q > 0:
            g.wire(im, end, pin, 1, VECTOR, 5)
        if dt > 1.05:
            window(1, (drop[0] + 14, drop[1] - 30, drop[0] + 640, drop[1] + 200), '검색:  make vector', [('▼  Math  →  Vector', GREEN), '      Make Vector'], {1: 1})(im, t, [starts[0], starts[1] + 1.05], 1)
        base.pointer(im, end)
        return None
    if j == 1:
        plaque(im, 1330, 690, '처음부터 이어진 채로 나온다')
        return onto(VECTOR_NODE, cam)
    if j == 3:
        plaque(im, 1330, 690, 'X, Y, Z를 한 묶음으로 넘긴다')
    return onto(VX if j == 2 else VYZ, cam)


def handed(im, t, starts, j, dt):
    """Scene 25: the class in the World Settings, then the play picture with the pointer before and after the click."""
    if j in (3, 4):
        play(im, FULL['rect'], '6.2-47', 0, FULL['crop'], INK)
        x, y = 1180, 420
        if j == 3:
            q = ramp(dt, .2, 1.)
            base.pointer(im, (1500 + (x - 1500) * q, 640 + (y - 640) * q), (dt - 1.1) / .5)
            return None
        finger(im, x, y, 3.4)
        plaque(im, 1230, 300, '손 모양 포인터 (Hand)', size=40)
        return None
    cam = camera(pic_of('6.1-03'), None, None)
    im.paste(paint(pic_of('6.1-03'), cam).crop((0, 0, W, EDGE)), (0, 0))
    if j == 5:
        plaque(im, 1580, 533, '이 칸이  MyController1  인지')
    return onto(OVERRIDE if j == 0 else CLASS, cam)


def pressed(im, t, starts, j, dt):
    """Scene 28: the nodes; for the last sentence they make room for the play picture, where one press turns the ball once."""
    pic, part = turning(), (24, 30, 712, 304)
    q = ramp(dt, 0, .5) if j == 4 else 0.
    s, x, y = 2.7 + (1.72 - 2.7) * q, 31 + (40 - 31) * q, 87 + (200 - 87) * q
    im.paste(pic.resize((round(688 * s), round(274 * s)), LANCZOS, box=part), (round(x), round(y)))
    cam = s, x - part[0] * s, y - part[1] * s
    if j < 4:
        return onto(((140, 72, 216, 96), (448, 44, 696, 92), (470, 122, 528, 148), (494, 174, 540, 192))[j], cam)
    if dt > .5:
        rect = (1262, 200, 1872, 600)
        on = dt > 1.5
        play(im, rect, '6.2-47', 12 if on else 11, (.34375, .5, .65625, .8646), GREEN)
        cx, cy, a = 1567, 200 + round((.6796 - .5) * 1952 * 9 / 16), math.radians(10 * on)
        for color, w in (('#192426', 10), (GOLD, 4)):
            ImageDraw.Draw(im).ellipse((cx - 120, cy - 120, cx + 120, cy + 120), outline=color, width=w)
            ln(im, [(cx + r * math.sin(a), cy - r * math.cos(a)) for r in (76, 138)], color, w + 2)
        finger(im, cx + 40, cy + 34, 2.3, (dt - 1.4) / .45, on)
        tx(im, (1567, 650), '꾹 누르고 있어도', 42, ivory, 'mm')
        if on:
            tx(im, (1567, 712), '10도, 한 번만', 46, GOLD, 'mm')
    return None


def card(step, rect, name, below, color=ivory):
    """A term of the formula."""
    def paint_(to):
        box(to, rect, PANEL, 16, color, 4)
        m = (rect[0] + rect[2]) / 2
        base.fit_text(to, m, rect[1] + 90, name, 56, rect[2] - rect[0] - 40, color, 'mm')
        base.fit_text(to, m, rect[1] + 172, below, 36, rect[2] - rect[0] - 40, SUB, 'mm')
    return lambda im, t, starts, j: _show(im, t, starts, step, paint_)


SCENES, ZONE = table('6.2', {
'속도에서 이동 거리 구하기': B(stage('6.2-lanes', {0: (200, 269)}, {0: [follow('Fast', '틱이 자주 온다', FASTC, 80), follow('Slow', '틱이 드물게 온다', SLOWC, 80)]}, until=1), tag(0, 1500, 90, '틱마다 똑같은 거리', 'line', 44, until=1),
    card(1, (70, 130, 590, 360), '이번 틱에 갈 거리', '한 걸음', GREEN), text(2, 655, 245, '=', 80), card(2, (720, 130, 1180, 360), '초당 속도', '1초 동안 갈 거리', GOLD), text(3, 1245, 245, '×', 80), card(3, (1310, 130, 1850, 360), 'Delta Seconds', '지난 틱부터 흐른 시간', NUMBER),
    shot(4, (960, 470), 2.6, '6.2-12', {4: (54, 108, 164, 130)}, (30, 36, 180, 146)), dart(4, (1378, 690), (1560, 384), 'green', late=.3), text(4, 1640, 760, 'Event Tick에서 나온다', 42))(
    S(0, '똑같은 거리를 더하면', '틱이 두 배면 거리도 두 배'), S(1, '이번 틱에 갈 거리'), S(2, '초당 속도에'), S(2, '지난 틱부터 흐른 시간을', late=1.), S(3, 'Delta Seconds', '곱하기')),
'이동량을 묶는 벡터': dict(board=dragged, steps=[S(0, 'Delta Location', '노란 핀에서 시작', kind=REMADE), S(1, '빈 곳으로 끌어서', 'Make Vector', kind=REMADE), S(2, 'X', '계산한 거리를 넣을 칸', kind=REMADE), S(3, 'Y, Z', '나머지 두 축까지 한데', kind=REMADE)]),
'레벨에 컨트롤러 적용하기': dict(board=handed, steps=[S(0, '월드 세팅 (World Settings)', 'MyGameMode1', kind=EDITOR), S(1, 'Player Controller Class', kind=EDITOR), S(2, 'MyController1', '여기서 고르기', kind=EDITOR), S(3, '플레이하고', '화면을 클릭', kind=REMADE), S(4, '손 모양 포인터', 'Hand', kind=REMADE), S(5, '안 보인다면', 'Player Controller Class부터 확인', kind=EDITOR)]),
'클릭 한 번에 10도': dict(board=pressed, steps=[S(0, 'Pressed', '누른 순간', kind=REMADE), S(1, 'Add Actor Local Rotation', kind=REMADE), S(2, 'Target', 'Sphere', kind=REMADE), S(3, 'X = 10', 'Y와 Z는 0', kind=REMADE), S(4, '꾹 눌러도 한 번', 'Pressed는 누른 순간에만 실행', kind=REMADE)]),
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
    text(1, 495, 640, '노드만 놓인다', 42), text(3, 1425, 580, '이미 이어져 있다', 42), text(4, 1425, 645, '맞는 노드만 보여 준다', 42), text(4, 1425, 692, 'Context Sensitive가 켜져 있을 때', 30, SUB), text(5, 960, 800, '핀에서 끌어내는 버릇', 54, GOLD))(
    S(0, '노드를 만드는 방법 두 가지'), S(1, '빈 곳을 우클릭', '노드만 놓인다'), S(2, '핀에서 끌어내기'), S(3, '이미 이어진 채로 나온다'), S(4, '맞는 노드만 추려 준다'), S(5, '핀에서 끌어내는 버릇')),
'이번에는 나란히': B(stage('6.2-lanes', {0: (270, 270), 1: (270, 599), 3: (330, 599), 4: (420, 599)}, {(0, 2, 4, 5): [follow('Slow', '드물게, 크게', SLOWC, 80)], (0, 3, 4, 5): [follow('Fast', '자주, 조금씩', FASTC, 80)]}), tag(1, 1480, 90, '거리  =  속도 × Delta Seconds', 'line', 42))(
    S(0, '두 컴퓨터를 다시'), S(1, '지난 시간을 곱해서 옮긴다'), S(2, '느린 쪽', '드물게, 대신 크게'), S(3, '빠른 쪽', '자주, 대신 조금씩'), S(4, '1초가 지나면'), S(5, '같은 자리에 와 있다')),
'컨트롤러가 하는 일': B(hand)(S(0, 'Player Controller'), S(1, '게임 안에 있는 우리의 손'), S(2, '키보드와 마우스의 신호를 받아'), S(3, '게임에 전해 준다'), S(4, '마우스 포인터도 여기서'), S(5, '그래서 컨트롤러부터')),
'선을 끊는 두 가지 방법': B(shot(0, (60, 60), 2.2, '6.2-28', {(1, 3): (132, 76, 206, 101)}, (30, 34, 520, 164), until=5), cross(2, 720, 196, 34, until=3), cross(4, 720, 196, 34, until=5), window(1, (1180, 80, 1870, 250), '핀을 우클릭', ['Break All Pin Links   (모든 핀 링크 끊기)'], {2: 0}, until=5), press(3, 480, 640, 'Alt', 5, down=lambda s: True), text(3, 610, 636, '+   핀 클릭', 54, anchor='lm', until=5), text(4, 1200, 636, '더 빠르다', 50, GOLD, until=5),
    press(5, 700, 430, 'Ctrl', down=lambda s: True), text(5, 850, 426, '+', 60), press(5, 990, 430, 'Z', down=lambda s: s % 1.4 > .7), text(5, 1130, 426, '되돌리기', 60, GOLD, 'lm'))(
    S(0, '이어진 선을 끊는 방법'), S(1, '핀을 우클릭'), S(2, '모든 핀 링크 끊기', 'Break All Pin Links'), S(3, 'Alt + 클릭'), S(4, '더 빠르게 끊긴다'), S(5, 'Ctrl + Z', '잘못 끊었다면')),
'변수 (Variable)': B(chest)(S(0, '변수 (Variable)', '이름표를 붙인 상자'), S(1, '값을 하나 넣어 두면'), S(2, '나중에 다시 꺼내 본다'), S(3, '왜 필요할까?'), S(4, '버튼과 틱은 서로 다른 이벤트'), S(5, '틱은 버튼을 모른다'), S(6, '누른 쪽이 적어 두고'), S(7, '틱이 들여다본다')),
'Get과 Set': [S(0, '변수를 그래프로 끌어다 놓으면', pic='6.2-30'), S(1, '둘 중에 고르기', pic='6.2-30'), S(2, 'Get', '상자 안을 본다', focus=(40, 74, 176, 114), pic='6.2-30'), S(3, 'Set', '새 값을 넣는다', focus=(340, 46, 492, 124), pic='6.2-30'), S(4, 'Get에는 흰 핀이 없다', focus=(40, 74, 176, 114), pic='6.2-30'), S(5, '들여다보기만 하니까', focus=(40, 74, 176, 114), pic='6.2-30'), S(6, 'Set에는 흰 핀이 있다', '언제 바꿀지가 중요', focus=(340, 58, 492, 84), pic='6.2-30')],
'Branch는 갈림길': B(fork)(S(0, 'Branch', '갈림길'), S(1, '참이면', '위쪽으로'), S(2, '거짓이면', '아래쪽으로'), S(3, '글로 쓰면', 'if'), S(4, '점수가 차면 끝난다'), S(5, '이런 규칙이 모두 이 모양'), S(6, '거짓 쪽을 비워 두면'), S(7, '아무 일도 하지 않고 끝난다')),
'방향키 이벤트 찾기': B(window(0, (120, 90, 930, 800), '검색:  Right', [('▼  Input  →  Keyboard Events', GREEN), '      Right', ('▼  Input  →  Mouse Events', GREEN), '      Right Mouse Button', ('▼  Input  →  Gamepad Events', GREEN), '      Gamepad Right Shoulder'], {2: 1}), shot(3, (1080, 100), 5., '6.2-42', {3: (60, 74, 130, 162), 4: (64, 74, 130, 98), 5: (60, 106, 130, 130), 6: (94, 138, 130, 162)}, (24, 36, 160, 176)))(
    S(0, '이름으로 검색'), S(1, 'Right', '여러 개가 나온다'), S(2, 'Right', '키보드 이벤트 묶음에서'), S(3, '핀이 셋'), S(4, 'Pressed', '누른 순간'), S(5, 'Released', '뗀 순간'), S(6, 'Key', '어떤 키였는지')),
'하나를 끝내고 복사하기': [S(0, '네 번 만들 필요는 없다', pic='6.2-44'), S(1, '오른쪽 하나를 먼저', pic='6.2-43'), S(2, '플레이해서 확인', pic='6.2-45'), S(3, '이동 노드를 세 번 복사', pic='6.2-44'), S(4, '바꿀 것은 키와 숫자뿐', focus=(365, 145, 610, 200), pic='6.2-44'), S(5, '확인하기 전에 복사하면', pic='6.2-44'), S(6, '같은 실수를 네 번 고친다', pic='6.2-44')],
'오늘의 과제': B(clip(0, '6.2-47', {0: (210, 210), 1: (210, 419)}, until=4), tag(0, 960, 90, '오늘의 과제', size=52, until=4), press(1, 960, 800, '→', 4, down=lambda s: True), text(4, 1560, 60, '누르는 동안 계속', 42, GOLD), film(4, (1250, 110, 1870, 460), '6.2-47', {4: (210, 419), 6: (210, 419)}, (.1, .14, .9, .86)),
    graph({'k': (4, 60, 110, 340, 'Right', [], [('Pressed', EXEC), ('Released', EXEC)], 'event'), 's': (4, 640, 90, 460, 'Set Speed', [('', EXEC), ('100', NUMBER)], [], 'value'), 'z': (4, 640, 320, 460, 'Set Speed', [('', EXEC), ('0', NUMBER)], [], 'value'),
        't': (5, 60, 560, 400, 'Event Tick', [], [('', EXEC), ('Delta Seconds', NUMBER)], 'event'), 'm': (5, 640, 690, 380, 'Speed  ×', [('Delta Seconds', NUMBER)], [('', NUMBER)], 'pure'), 'o': (6, 1250, 570, 600, 'Add Actor Local Offset', [('', EXEC), ('Delta Location Y', NUMBER)], [], 'call')},
        [(4, 'k.Pressed', 's.', EXEC), (4, 'k.Released', 'z.', EXEC), (5, 't.Delta Seconds', 'm.Delta Seconds', NUMBER), (6, 't.', 'o.', EXEC), (6, 'm.', 'o.Delta Location Y', NUMBER)], [(6, 4, None, 1.)]), text(6, 1490, 838, '간단히 그린 그림', 30, SUB), text(6, 1490, 880, '실제로는 Make Vector의 Y에 넣고, Target은 CameraActor', 30, SUB, width=710))(
    S(0, '오늘의 과제'), S(1, '방향키를 누르고 있는 동안'), S(2, '카메라가 계속 미끄러지게'), S(3, '필요한 것은 다 배웠다'), S(4, '누르면 속도를, 떼면 0을'), S(5, '틱에서 Delta Seconds를 곱해'), S(6, '카메라를 옮긴다'), S(7, '공을 돌릴 때와 같은 구조')),
}, {'속도에서 이동 거리 구하기': '같은 시간에 같은 거리만큼 옮기기'})
