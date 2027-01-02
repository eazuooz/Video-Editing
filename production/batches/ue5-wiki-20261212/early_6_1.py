"""Pictures of the scenes added to lesson 6.1: signals, why rules now, blocks and wires, the four areas, pins, compile marks, stopping."""
from late_kit import *

PHYS = '#E86A5E'
GRAPH, MINE, DETAILS, TOP = (200, 165, 952, 690), (4, 132, 196, 410), (960, 150, 1276, 690), (90, 60, 950, 96)
COMMENT, ALL, IN, OUT = (45, 18, 668, 56), (42, 18, 672, 302), (24, 92, 184, 194), (1016, 92, 1192, 194)
BODY = '#191B1D'                    # nodes.node fills a node with this; a pin given this colour is not seen
EDITOR = '에디터 안내'               # the label early.py gives an unchanged capture
HALT = '#FF4040'                    # the editor's accent red: the arrow over the node a breakpoint stopped at
NODE, FOLDED = (572, 110, 834, 272), (62, 56, 192, 142)                # Print String in 6.1-31, the collapsed node in 6.1-30
CLOSE = (250, 14, 910, 328)         # the comment box of 6.1-31 with its two nodes, as large as the screen
PLAY, STOP, BAR = (818, 62, 846, 90), (874, 62, 902, 90), (686, 36, 1206, 284)    # in 6.1-21: the toolbar and two of its buttons


def tip(im, x, y, full, r=12):
    """An execution pin as the editor draws it: a white arrowhead that points right, hollow until a wire is on it."""
    pts = [(x - r, y - r), (x + 2, y - r), (x + r + 3, y), (x + 2, y + r), (x - r, y + r)]
    ImageDraw.Draw(im).polygon(pts, fill=ivory if full else BODY)
    ln(im, pts + pts[:2], ivory, 4)


def unseen(names):
    return [(p[0], BODY) if isinstance(p, tuple) and p[1] == EXEC else p for p in names]


def flow(boxes, wires=(), dots=()):
    """late_kit.graph with the execution pins as arrowheads; nodes.node draws every pin round."""
    inner = graph({k: (s, x, y, w, title, unseen(left), unseen(right), kind) for k, (s, x, y, w, title, left, right, kind) in boxes.items()}, wires, dots)

    def part(im, t, starts, j):
        inner(im, t, starts, j)
        for name, (step, x, y, w, title, left, right, kind) in boxes.items():
            q = ramp(t, starts[step], starts[step] + .35)          # a box comes in as late_kit shows it
            if q <= 0:
                continue
            layer = im if q >= 1 else im.copy()
            for side, names in ((0, left), (1, right)):
                for i, p in enumerate(names):
                    if isinstance(p, tuple) and p[1] == EXEC:
                        end = name + '.' + p[0]
                        full = any(t >= starts[s] + (.55 if b == end else 0.) for s, a, b, c in wires if end in (a, b))
                        tip(layer, x + 28 if side == 0 else x + w - 28, y + 101 + g.ROW * i, full)
            if q < 1:
                im.paste(Image.blend(im, layer, q))
    return part


def chevron(im, x, y, w=128., h=96., color=HALT):
    """The arrow the editor puts over the node it stopped at (Starship/Blueprints/IP_Breakpoint.svg, 20 x 20 units); x, y = its point."""
    shape = ((10, 8), (2, 0), (0, 0), (0, 7), (10, 17), (20, 7), (20, 0), (18, 0))
    at = lambda low: [(x + (px - 10) * w / 20, y + (py - 17 + low) * h / 20) for px, py in shape]
    ImageDraw.Draw(im).polygon(at(2), fill='#5A1A1A')
    ImageDraw.Draw(im).polygon(at(0), fill=color)


def octagon(im, x, y, r, color='#EE3B3C'):
    """The breakpoint mark: a filled red octagon with a black rim, r = half its width."""
    for size, fill in ((r, '#000000'), (r * .84, color)):
        far = size / math.cos(math.pi / 8)
        ImageDraw.Draw(im).polygon([(x + far * math.cos(math.pi / 8 + k * math.pi / 4), y + far * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], fill=fill)


def crumbs(im, inside, x=60, y=44, s=2.4):
    """The row over a graph, from 6.1-21 (back, forward, MyMap4 > EventGraph); inside the collapsed graph its name follows.
    Returns the rectangle of the back arrow."""
    at = g.paste_at(im, '6.1-21', x, y, s, (198, 128, 860, 162), '#2A2F33')
    if inside:
        ln(im, [(at(586, 139)[0], at(0, 139)[1]), (at(592, 145)[0], at(0, 145)[1]), (at(586, 151)[0], at(0, 151)[1])], '#C8C8C8', 5)
        tx(im, (at(604, 0)[0], at(0, 145)[1] - 2), '시작 시 처리', round(15.5 * s), '#8C8C8C', 'lm', False)
    return tuple(round(v) for v in (*at(248, 131), *at(282, 159)))


@functools.lru_cache(None)
def bare():
    """6.1-31, the inside of the collapsed graph, without the two red frames the wiki picture carries (each stroke is
    covered with the strip of grid beside it) and with the icons of the two nodes."""
    im = pic_of('6.1-31').copy()
    for a, b, c, d in ((23, 89, 189, 204), (1011, 89, 1194, 204)):
        for y, take in ((b, b - 9), (d - 9, d + 1)):
            im.paste(im.crop((a, take, c, take + 9)), (a, y))
        for x, take in ((a, a - 9), (c - 9, c + 1)):
            im.paste(im.crop((take, b, take + 9, d)), (x, b))
    for x, back in ((302, 253), (586, 207)):          # the icons of the two nodes, squares in this capture, from 6.1-23 where they are whole
        im.paste(pic_of('6.1-23').crop((x - back, 49, x - back + 18, 67)), (x, 119))
    return im


def capture(name):
    return bare() if name == 'inside' else pic_of(name)


def still(im, name, cam, breakpoint_=False, halt=None):
    """A capture as early.py shows a still, for a board that also draws on it; halt = seconds, for the arrow that bobs."""
    im.paste(paint(capture(name), cam).crop((0, 0, W, EDGE)), (0, 0))
    s = cam[0]
    if breakpoint_:
        octagon(im, *onto((576.5, 114.5) * 2, cam)[:2], 14 * s)
    if halt is not None:
        x, y = onto((702, 126) * 2, cam)[:2]
        chevron(im, x, y - (5 + 5 * math.sin(halt * 5)) * s, 128 * s, 96 * s)


def countdown(im, t, starts, j):
    if j < 2:
        return
    left = max(0, 3 - int((t - starts[2]) * 1.6))
    a, b, c, d = slot(2, 3)
    base.fit_text(im, (a + c) / 2, (b + d) / 2, f'0:0{left}', 150, c - a - 60, GOLD if left else '#FF5A4F', 'mm')


def buttons(im, t, starts, j):
    """The compile button in its three states and what a node with an error looks like."""
    for i, (step, sign, color, word, below) in enumerate(((1, '?', '#E2A33B', '고친 뒤 아직', '컴파일하지 않았다'), (3, '✓', '#5BBF5A', '준비 끝', '플레이해도 된다'), (4, '!', '#E0534A', '문제가 있다', '노드에 ERROR!'))):
        if j < step:
            continue
        a, b, c, d = slot(i, 3)
        x, y = (a + c) // 2, (b + d) // 2
        box(im, (a, b, c, d), '#1B2024', 8)
        box(im, (x - 200, y - 70, x + 200, y + 70), '#2C343A', 14, '#6B7A83', 3)
        circle(im, x - 130, y, 40, color, ivory, 3)
        if sign == '✓':
            ln(im, [(x - 150, y + 2), (x - 136, y + 18), (x - 110, y - 16)], ivory, 9)
        else:
            tx(im, (x - 130, y - 1), sign, 50, ivory, 'mm')
        tx(im, (x + 40, y), '컴파일', 46, ivory, 'mm')
    if j >= 5:
        q = ramp(t, starts[5], starts[5] + .35)
        layer = im.copy()
        p = g.node(layer, 660, 660, 600, 'Print String', unseen([('', EXEC)]), unseen([(' ', EXEC)]), HEAD['call'], edge='#E0534A')
        tip(layer, *p[''], False), tip(layer, *p[' '], False)
        x0, y0, x1, y1 = p['box']
        box(layer, (x0 + 4, y1 - 6, x1 - 4, y1 + 54), '#C4302B', 8)
        tx(layer, (960, y1 + 24), 'ERROR!', 40, ivory, 'mm')
        im.paste(Image.blend(im, layer, q))


def halted(im, t, starts, j):
    """A stopped graph: the arrow over the node that is about to run, the way of the signal in gold; at step 6 it goes on."""
    a = g.node(im, 130, 340, 470, 'Event BeginPlay', [], unseen([('', EXEC)]), HEAD['event'])
    b = g.node(im, 800, 340, 460, 'Print String', unseen([('', EXEC)]), unseen([(' ', EXEC)]), HEAD['call'], edge=GOLD if j in (1, 2) else LINE)
    c = g.node(im, 1430, 340, 400, '다음 노드', unseen([('', EXEC)]), [], HEAD['call'])
    way = j in (3, 4, 5)
    g.wire(im, a[''], b[''], 1, GOLD if way else EXEC, 12 if way else 7, dot=((t - starts[3]) / 1.2) % 1 if j == 3 else None)
    on = ramp(t, starts[6] + .5, starts[6] + 1.3) if j >= 6 else 0.
    g.wire(im, b[' '], c[''], 1, EXEC, 7, dot=on if 0 < on < 1 else None)
    for pin in (a[''], b[''], b[' '], c['']):
        tip(im, *pin, True)
    if j == 5:
        base.shaft(im, (b[''][0] - 60, 580), (a[''][0] + 60, 580), GOLD, ramp(t, starts[5], starts[5] + .9), 12)
    if on < .1:
        chevron(im, 1030, 346 - round(8 + 8 * math.sin(t * 5)), 200, 150)
    if j >= 6:          # the button of the toolbar that is in the place of Play while the game is stopped: the same triangle, named Resume
        box(im, (1400, 70, 1850, 170), '#2C343A', 14, GOLD, 3)
        ImageDraw.Draw(im).polygon([(1434, 92), (1434, 148), (1482, 120)], fill=ivory)
        tx(im, (1662, 120), 'Resume (재개)', 42, ivory, 'mm')
        tx(im, (1625, 206), '툴바에서 플레이 버튼이 있던 자리', 30, SUB, 'mm')
    else:
        box(im, (1620, 70, 1850, 170), '#2C343A', 14, '#6B7A83', 3)
        box(im, (1650, 92, 1666, 148), ivory, 3), box(im, (1680, 92, 1696, 148), ivory, 3)
        tx(im, (1772, 120), '멈춤', 42, ivory, 'mm')


def blend(im, dt, before, now, seconds=.22):
    """Draw step `now`; in its first moments the picture of the step before fades into it, as early.py does between two captures."""
    if before is None or dt >= seconds:
        return now(im)
    old = im.copy()
    before(old)
    rect = now(im)
    im.paste(Image.blend(old, im, ramp(dt, 0, seconds)))
    return rect


def cam_of(name, view=None):
    return camera(capture(name), view, None)


def label(im, x, y, words, color=GOLD, size=34):
    """A name plate; a board has no chip() of its own."""
    w, h = font(size).getlength(words) + 44, round(size * .95)
    box(im, (round(x - w / 2), y - h, round(x + w / 2), y + h), INK, 10, color, 3)
    tx(im, (x, y), words, size, ivory, 'mm')


def folded(im, t, starts, j, dt):
    """Scene 36: the captures as early.py shows stills. For the last sentence the row above the graph, in which only the
    back arrow is marked; then the graph outside, with the one collapsed node."""
    looks = (('6.1-28', COMMENT), ('6.1-28', COMMENT), ('6.1-28', ALL), ('6.1-28', ALL), ('6.1-30', FOLDED), ('6.1-31', IN), ('6.1-31', OUT), ('inside', None))

    def look(k):
        def draw(to):
            name, focus = looks[k]
            cam = cam_of(name)
            still(to, name, cam)
            if k < 7:
                return onto(focus, cam)
            back = crumbs(to, True)
            label(to, (back[0] + back[2]) // 2 + 70, back[3] + 88, '뒤로 가기')
            return back
        return draw

    def outside(to):
        still(to, '6.1-30', cam_of('6.1-30'))
        label(to, 960, 862, '바깥 그래프  ·  접어 둔 노드 하나', LINE)

    if j == 7 and dt > 1.6:
        return blend(im, dt - 1.6, look(7), outside, .3)
    return blend(im, dt, look(j - 1) if j and looks[j - 1][0] != looks[j][0] else None, look(j))


def armed(im, t, starts, j, dt):
    """Scene 38: the collapsed node is opened again, then the breakpoint is put on Print String inside it."""
    wide, near = cam_of('inside'), cam_of('inside', CLOSE)

    def outside(to):
        cam = cam_of('6.1-30')
        still(to, '6.1-30', cam)
        return onto(FOLDED, cam) if j == 1 else None

    def inside(to):
        still(to, 'inside', wide)
        crumbs(to, True)
        label(to, 960, 822, 'Print String  오른쪽 클릭   →   Add Breakpoint')
        return onto(NODE, wide)

    def marked(to):
        cam = between(wide, near, ramp(dt, 0, .6)) if j == 3 else near
        still(to, 'inside', cam, j > 3 or dt > .7)
        if j == 3:
            return onto((558, 96, 596, 134), cam) if dt > .7 else None
        label(to, 1420, 800, '여기서 멈춘다  ·  아직 출력하기 전')
        return onto((552, 94, 842, 272), cam)

    if j < 2:
        return outside(im)
    if j == 2:
        return blend(im, dt, outside, inside)
    return marked(im)


def arrived(im, t, starts, j, dt):
    """Scene 39: the graph as it stands when the breakpoint has stopped it (drawn on 6.1-31: the editor's arrow and the
    breakpoint mark), where Resume and Stop are on the toolbar, the two settings to check, the breakpoint taken off again."""
    near, tool, whole = cam_of('inside', CLOSE), cam_of('6.1-21', BAR), camera(pic_of('6.1-23'), None, (0, 158, 1, 285))

    def stopped(k):
        def draw(to):
            still(to, 'inside', near, True, t)
            if k == 0:
                label(to, 520, 800, 'BeginPlay의 신호가 여기까지 왔다')
                return onto((414, 142, 614, 174), near)
            label(to, 1330, 800, '무엇을 띄울지 여기서 읽는다')
            return onto((586, 176, 776, 220), near)
        return draw

    def toolbar(k):
        def draw(to):
            still(to, '6.1-21', tool)
            spot = onto(PLAY if k == 2 else STOP, tool)
            if k == 2:
                label(to, 650, 330, '멈춘 동안에는 이 자리가  Resume (재개)')
                label(to, 650, 420, '그림은 멈추기 전의 툴바', LINE, 30)
            else:
                label(to, (spot[0] + spot[2]) // 2, 330, 'Stop (정지)')
            return spot
        return draw

    def settings(k):
        def draw(to):
            still(to, '6.1-23', whole)
            return onto((380, 156, 524, 184) if k == 3 else (380, 258, 500, 288), whole)
        return draw

    def cleared(to):
        gone = j == 6 and dt > 1.5
        still(to, 'inside', near, not gone)
        label(to, 1300, 800, '빨간 팔각형이 사라졌다' if gone else 'Print String  오른쪽 클릭   →   Remove Breakpoint')
        return None if gone else onto((558, 96, 596, 134), near)

    looks = [stopped(0), stopped(1), toolbar(2), settings(3), settings(4), toolbar(5), cleared]
    return blend(im, dt, looks[j - 1] if j in (2, 3, 5, 6) else None, looks[j])


def messages(im, t, starts, j):
    """The game picture of the assignment: the later message comes in above the first."""
    if j < 4:
        return
    at = g.paste_at(im, '6.1-11', 1060, 120, .42)
    shown = t - starts[4]
    lines = [w for k, w in enumerate(('첫 번째 문장', '두 번째 문장')) if shown > .8 + .9 * k][::-1]
    for k, w in enumerate(lines):
        base.fit_text(im, 1090, 160 + 50 * k, w, 36, 500, '#38D6F5')


SCENES, ZONE = table('6.1', {
'이벤트 (Event)': B(text(0, 960, 60, '게임을 움직이는 신호', 50, GOLD), tile(0, 0, 3, '키를 눌렀다', lit_=(0, 1)), press(0, 354, 296, 'Space', down=lambda s: s % 1.6 > .8), tile(1, 1, 3, '공이 벽에 닿았다'), tilefilm(1, 1, 3, '7.2-two', {1: (240, 420)}, .5, 1.05), tile(2, 2, 3, '시간이 다 됐다'), countdown,
    text(3, 960, 700, '무슨 일이 생겼다고 알려 주는 신호', 46, until=4), flow({'e': (4, 330, 690, 500, '이벤트 (Event)', [], [('', EXEC)], 'event'), 'd': (5, 1090, 690, 500, '이어 둔 일', [('', EXEC)], [], 'call')}, [(5, 'e.', 'd.', EXEC)], [(5, 0, None, .9)]), tag(6, 580, 872, '언제?', size=40))(
    S(0, '게임을 움직이는 신호'), S(1, '키를 눌렀다', '공이 벽에 닿았다'), S(2, '시간이 다 됐다'), S(3, '무슨 일이 생겼다는 신호'), S(4, '이벤트 (Event)'), S(5, '이벤트가 오면 이어 둔 일이 시작된다'), S(6, '가장 먼저 정할 것', '언제')),
'왜 지금 블루프린트일까': B(cards_([(0, '방', '2장', ('2.2-lamps', 200), None), (1, '재질', '3장', ('3.4-final', 60), None), (1, '땅', '4장', ('4.3-rich', 60), None)]), film(2, FULL['rect'], '5.3-home', {2: (0, 600)}, FULL['crop'], INK), tag(3, 960, 90, '아무 일도 일어나지 않는다', 'line', 46, until=4),
    stage('7.3-uses', {4: (0, 88), 5: (89, 239)}, {4: [follow((60., 0., 215.), '점수는 그대로', LINE)], 5: [follow((60., 0., 150.), '점수 +1', GOLD, 38.)]}, step=4), panel(5, (380, 40, 1540, 250), INK, '#101418'), flow({'e': (5, 420, 70, 460, '동전에 닿으면', [], [('', EXEC)], 'event'), 'd': (5, 1040, 70, 460, '점수 +1', [('', EXEC)], [], 'call')}, [(5, 'e.', 'd.', EXEC)], [(5, 0, None, 1.)]))(
    S(0, '지금까지 만든 것'), S(1, '방, 재질, 땅', '보이는 것'), S(2, '그런데 걸어 들어가도'), S(3, '아무 일도 일어나지 않는다'), S(4, '규칙이 없다', '동전에 닿아도 점수는 그대로'), S(5, '블루프린트 (Blueprint)', '규칙을 적는 곳')),
'글 대신 그림으로': B(sheet(0, (330, 90, 1590, 800), [('void AMyLevel::BeginPlay()', '#8CC7FF'), '{', '    Super::BeginPlay();', ('    // 시작하면 문장을 띄운다', '#7FA58A'), ('    GEngine->AddOnScreenDebugMessage(', '#E8D08A'), '        -1, 2.f, FColor::Cyan,', ('        TEXT("This is Sample Message!"));', '#E6A07C'), '}'], until=2, size=40, title='글로 쓰는 프로그래밍'),
    shot(2, (150, 170), 2.3, '6.1-19', {3: (160, 60, 372, 100)}, (0, 25, 690, 215), until=4), shot(4, (168, 95), 1.85, '3.1-29', until=6), panel(6, (60, 120, 930, 790)), panel(6, (990, 120, 1860, 790)), text(6, 495, 190, '3장: 색을 잇는다', 46, GOLD), text(6, 1425, 190, '6장: 행동을 잇는다', 46, GOLD),
    flow({'c': (6, 100, 330, 300, '색', [], [('', VECTOR)], 'flow'), 'm': (6, 520, 330, 370, '머티리얼', [('Base Color', VECTOR)], [], 'pure'), 'e': (6, 1030, 330, 300, '이벤트', [], [('', EXEC)], 'event'), 'd': (6, 1450, 330, 370, '할 일', [('', EXEC)], [], 'call')}, [(6, 'c.', 'm.Base Color', VECTOR), (6, 'e.', 'd.', EXEC)], [(6, 0, None, 1.), (6, 1, None, 1.)]))(
    S(0, '프로그래밍이라고 하면'), S(1, '글로 빽빽한 화면'), S(2, '글을 쓰는 대신'), S(3, '블록을 선으로 잇는다'), S(4, '낯선 화면이 아니다'), S(5, '3장의 머티리얼', '노드를 이어서 만들었다'), S(6, '이번에는 행동을 잇는다')),
'보는 자리부터 묶어 두기': B(stage('6.1-view', {0: (0, 0), 1: (0, 209), 5: (210, 419)}, {(3, 4): [follow('Sphere', '공이 움직였나?  내가 움직였나?', GOLD)], 6: [follow('Sphere', '공이 움직인다', PHYS)]}, until=7), tag(1, 960, 90, '보는 자리가 움직인다', 'line', 44, until=5), tag(5, 960, 90, '보는 자리를 묶었다', 'line', 44, until=7),
    shot(7, (60, 230), 1.12, '6.1-03', {7: (320, 65, 485, 92)}, (0, 30, 788, 280)), shot(7, (985, 260), 1.12, '6.1-05'), text(7, 500, 160, '게임 모드', 48, GOLD), text(7, 1425, 160, '카메라', 48, GOLD))(
    S(0, '공보다 카메라 먼저'), S(1, '캐릭터가 있으면'), S(2, '보는 자리가 매번 달라진다'), S(3, '공이 움직였을까?'), S(4, '내가 움직였을까?'), S(5, '보는 자리를 묶어 두면'), S(6, '달라지는 것은 공뿐'), S(7, '게임 모드와 카메라를 차례로')),
'머티리얼은 어디에 있을까': B(shot(0, (60, 40), 1.12, '6.1-07', until=5), press(1, 330, 780, 'Ctrl', 3, down=lambda s: True), text(1, 460, 775, '+', 54, until=3), press(1, 640, 780, 'Space', 3, down=lambda s: True),
    window(2, (900, 380, 1870, 870), '콘텐츠 드로어', ['StarterContent', '      Materials', '            M_Metal_Copper', '            M_Metal_Gold'], {3: 1, 4: 2}, until=5), dart(4, (1010, 700), (600, 300), until=5), clip(5, '6.2-47', {5: (0, 200)}))(
    S(0, '머티리얼을 찾는 곳', '콘텐츠 드로어'), S(1, 'Ctrl + Space'), S(2, '아래에서 올라온다'), S(3, 'StarterContent', 'Materials 폴더'), S(4, '마음에 드는 것을 끌어서'), S(5, '공 위에 놓으면 끝')),
'네 군데만 알아 두기': [S(0, '네 군데만 알면 된다', pic='6.1-21'), S(1, '그래프', '노드를 놓는 곳', focus=GRAPH, pic='6.1-21'), S(2, '내 블루프린트 (My Blueprint)', focus=MINE, pic='6.1-21'), S(3, '내 블루프린트', '이벤트와 변수가 모인다', focus=MINE, pic='6.1-21'), S(4, '디테일 (Details)', '고른 노드의 설정', focus=DETAILS, pic='6.1-21'),
    S(5, '아무것도 고르지 않으면', focus=DETAILS, pic='6.1-21'), S(6, '비어 있는 게 정상', focus=DETAILS, pic='6.1-21'), S(7, '컴파일, 플레이', '맨 위의 버튼', focus=TOP, pic='6.1-21')],
'흰 핀은 흰 핀끼리': B(flow({'e': (0, 200, 200, 520, 'Event BeginPlay', [], [('', EXEC)], 'event'), 'v': (0, 200, 520, 520, '글자', [], [('This is Sample Message!', STRING)], 'value'), 'p': (0, 1160, 260, 560, 'Print String', [('', EXEC), ('In String', STRING)], [], 'call')}, [(1, 'e.', 'p.', EXEC), (3, 'v.This is Sample Message!', 'p.In String', STRING)], [(1, 0, None, 1.), (3, 1, '글자', 1.4)]),
    text(1, 940, 170, '순서', 44, until=5), text(2, 940, 235, '값은 지나가지 않는다', 34, SUB, until=5), text(3, 940, 640, '값', 44, STRING, until=5), text(3, 460, 712, '설명용 노드  ·  실습에서는 In String 칸에 직접 적는다', 30, SUB, until=5), text(4, 960, 790, '흰 핀은 흰 핀하고만', 52, GOLD, until=5), dart(5, (700, 292), (1172, 408), 'red'), cross(6, 960, 350), text(6, 960, 790, '이을 수 없다고 알려 준다', 48, '#FF8A7E'))(
    S(0, '핀 (Pin)', '두 종류'), S(1, '흰 화살촉', '순서만 전한다'), S(2, '값은 지나가지 않는다'), S(3, '동그란 색깔 핀', '값을 전한다'), S(4, '흰 핀은 흰 핀하고만'), S(5, '색깔 핀에 끌어다 놓으면'), S(6, '이을 수 없다')),
'개발할 때만 보이는 글자': B(shot(0, (360, 60), 2.75, '6.1-17', {(0, 1): (42, 139, 220, 163)}, (20, 30, 433, 200), until=2), shot(2, (60, 190), 1.13, '6.1-22', {2: (14, 38, 170, 60)}), text(2, 494, 130, '에디터에서 플레이', 46), film(2, (992, 190, 1860, 678), '6.1-24', {2: (300, 301)}, title=None), text(2, 1426, 130, '출시용으로 내보낸 게임', 46), text(3, 1426, 745, '글자가 나오지 않는다', 44, GOLD),
    text(4, 960, 830, 'Print String  =  우리가 확인하려고 찍어 보는 메모', 46, GOLD))(
    S(0, '노드 아래쪽 줄무늬'), S(1, 'Development Only', '개발할 때만'), S(2, '출시용으로 내보내면'), S(3, '글자가 나오지 않는다'), S(4, 'Print String은'), S(5, '플레이어에게 보여 주는 글이 아니다'), S(6, '확인하려고 찍는 메모')),
'컴파일 버튼 읽기': B(text(0, 960, 60, '컴파일 버튼 (Compile)', 50, GOLD), tile(1, 0, 3, '고친 뒤 아직', '컴파일하지 않았다', lit_=(1, 2)), tile(3, 1, 3, '준비 끝', '플레이해도 된다'), tile(4, 2, 3, '문제가 있다', '노드에 ERROR!', lit_=(4, 5, 6)), buttons, dart(6, (520, 760), (640, 740)), text(6, 330, 780, '이 노드부터', 46, GOLD))(
    S(0, '컴파일 버튼의 그림'), S(1, '물음표'), S(2, '아직 컴파일하지 않았다'), S(3, '초록 체크', '준비가 끝났다'), S(4, '빨간 표시'), S(5, 'ERROR!', '문제가 있는 노드에 붙는다'), S(6, '그 노드부터 보기')),
'접은 상자 열어 보기': dict(board=folded, steps=[S(0, '접히지 않는다면', kind=EDITOR), S(1, '주석만 고른 것은 아닐까?', kind=EDITOR), S(2, '주석과 노드 두 개를', kind=EDITOR), S(3, '한 번에 드래그해서 고르기', kind=EDITOR), S(4, '더블 클릭', '안으로 들어간다', kind=EDITOR),
    S(5, 'Inputs, Outputs', '처음 보는 노드', kind=EDITOR), S(6, '바깥과 이어지는 문', '지우지 말고 두기', kind=EDITOR), S(7, '뒤로 가기 화살표', '바깥 그래프로 돌아오기', kind=REMADE)]),
'버그와 디버그': B(film(0, FULL['rect'], '7.2-shell', {0: (0, 50), 1: (50, 330)}, FULL['crop'], INK, until=3), tag(1, 420, 100, '버그 (Bug)', 'red', 52, until=3), text(1, 420, 190, '공이 바닥을 뚫는다', 42, until=3), tag(2, 1420, 100, '디버그 (Debug)', 'green', 52, until=3), text(2, 1420, 190, '찾아서 고치는 일', 42, until=3),
    strip(3, (60, 250, 1860, 640), '7.2-shell', [60, 74, 84, 94, 104, 114, 124], {3: 9, 4: 9}, {5: 4}, middle=.29), text(3, 960, 150, '1초에 수십 장', 54, GOLD, until=5), text(4, 960, 740, '눈으로는 따라갈 수 없다', 46, until=5), text(5, 960, 150, '보고 싶은 자리에서 멈춘다', 54, GOLD))(
    S(0, '생각대로 움직이지 않을 때'), S(1, '버그 (Bug)'), S(2, '디버그 (Debug)', '찾아서 고치는 일'), S(3, '1초에 수십 번씩 지나간다'), S(4, '눈으로는 따라갈 수 없다'), S(5, '그래서 잠깐 멈춰 세운다')),
'Breakpoint (중단점)': dict(board=armed, steps=[S(0, '글자가 뜨기 직전에 멈추기', kind=EDITOR), S(1, '시작 시 처리', '더블 클릭해서 다시 열기', kind=EDITOR), S(2, 'Print String 오른쪽 클릭', '중단점 추가', kind=REMADE), S(4, '빨간 팔각형', '보이면 플레이', kind=REMADE), S(5, '아직 출력하기 전', '여기서 멈춘다', kind=REMADE)]),
'신호가 도착했는지 확인': dict(board=arrived, steps=[S(0, '멈췄다면', '신호가 도착했다', kind=REMADE), S(1, '입력 문장 읽기', 'In String', kind=REMADE), S(2, '재개 (Resume)', '플레이 버튼이 있던 자리', kind=EDITOR), S(3, '문구가 안 보이면', 'Print to Screen', kind=EDITOR), S(4, '표시 시간', 'Duration', late=.9, kind=EDITOR), S(5, '플레이 멈추기', 'Stop', kind=EDITOR), S(6, '중단점 제거', '빨간 팔각형이 사라진다', kind=REMADE)]),
'멈춘 자리 읽기': B(halted, text(1, 1030, 640, '이제 막 실행하려는 자리', 46, GOLD, until=3), text(3, 700, 640, '신호가 지나온 길', 46, GOLD, until=5), text(5, 700, 660, '앞의 선부터 따라가기', 46, GOLD, until=6))(
    S(0, '두 가지를 본다'), S(1, '빨간 화살표'), S(2, '이제 막 실행하려는 자리'), S(3, '이어진 선', '신호가 지나온 길'), S(4, '엉뚱한 곳에 있다면'), S(5, '그 앞의 선부터'), S(6, '재개 (Resume)', '멈춘 자리에서 다시')),
'오늘의 과제': B(text(0, 960, 60, '오늘의 과제', 60, GOLD), flow({'e': (0, 70, 200, 380, 'Event BeginPlay', [], [('', EXEC)], 'event'), 'a': (0, 540, 200, 400, 'Print String', [('', EXEC), ('첫 번째 문장', STRING)], [(' ', EXEC)], 'call'), 'b': (2, 540, 600, 400, 'Print String', [('', EXEC), ('두 번째 문장', STRING)], [(' ', EXEC)], 'call')}, [(0, 'e.', 'a.', EXEC), (3, 'a. ', 'b.', EXEC)], [(3, 1, None, 1.2)]),
    messages, text(1, 1460, 330, '문구 두 개 띄우기', 50, until=4), text(5, 1460, 690, '나중에 찍은 문장이 위', 46, GOLD), text(6, 1460, 770, '실행한 순서가 보인다', 46))(
    S(0, '오늘의 과제'), S(1, '문구 두 개 띄우기'), S(2, 'Print String을 하나 더'), S(3, '첫 번째 노드의 오른쪽 흰 핀에'), S(4, '두 문장을 다르게 적고 플레이'), S(5, '나중에 찍은 문장이 위쪽에'), S(6, '실행한 순서가 보인다')),
})
