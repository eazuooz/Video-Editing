"""Pictures of the scenes added to lesson 7.4: the two rules, why one function, a check after tidying, time as a record, a test by default value,
anchor and alignment, names, conversion nodes, a missing setter, the four entrances, the way through the course. Also scenes of the first
version drawn anew, because their captures showed another level: the variables, the macro, the anchor menu, the Bind menu, the winning branch.

Films: the finished game of the lesson (captures 7.4-38, 7.4-48), 7.3-17, viewport/takes_7_4.py, and films of the earlier lessons.
"""
from late_kit import *

RED, BLUE_ = '#FF8A7E', '#7FD8FF'
LOSE, WIN = '7.4-38', '7.4-48'


def rules(im, t, starts, j):
    if j not in (3, 4, 5, 6):
        return
    for y, a, b, c in ((190, '구에 닿는다', '실패', RED), (370, '원뿔 네 개를 모두 줍는다', '성공', GREEN)):
        box(im, (200, y, 1130, y + 140), PANEL, 14, LINE, 3)
        tx(im, (665, y + 70), a, 56, ivory, 'mm')
        base.shaft(im, (1150, y + 70), (1280, y + 70), c, 1., 11)
        box(im, (1300, y, 1720, y + 140), PANEL, 14, c, 6 if j == 3 else 4)
        tx(im, (1510, y + 70), b, 64, c, 'mm')
    if j == 3:
        tx(im, (960, 640), '먼저 일어난 쪽이 결과', 58, GOLD, 'mm')
    elif j < 6:
        for k, name in enumerate(('구', '시간', '점수')):
            x = 420 + 540 * k
            box(im, (x - 200, 600, x + 200, 760), PANEL, 14, GOLD if j == 5 else LINE, 5 if j == 5 else 3)
            tx(im, (x - 40 if j == 5 else x, 680), name, 54, ivory, 'mm')
            if j == 5:
                for d in (0, 34):
                    box(im, (x + 80 + d, 645, x + 100 + d, 715), GOLD, 4)
    else:
        tx(im, (960, 680), '오늘의 노드  =  이 두 줄', 58, GOLD, 'mm')


def three_events(until=None):
    return {f'e{n}': (0, 110, 90 + 250 * n, 480, 'On Actor Hit (Sphere%s)' % ('' if not n else n + 1), [], [('', EXEC), ('Self Actor', OBJECT)], 'event') for n in range(3)}


def copies(im, t, starts, j):
    """The same nodes three times: every copy has to be changed, and one is forgotten."""
    for n in range(3):
        y = 180 + 250 * n
        words, color = None, None
        if j == 1:
            words, color = '규칙을 바꾼다', 'gold'
        elif j >= 2 and t > starts[2] + .35 * n:
            words, color = ('빠뜨렸다', 'red') if j >= 3 and n == 2 else ('고친다' if j == 2 else '고쳤다', 'green')
        if words:
            w = font(44).getlength(words) + 60
            box(im, (1560 - w / 2, y - 44, 1560 + w / 2, y + 44), INK, 10, COLORS[color], 4)
            tx(im, (1560, y), words, 44, ivory, 'mm')


def default(im, t, starts, j):
    """The variable and its default value, before and after the test."""
    if 3 <= j < 6:
        return
    on = 2 <= j < 6 and (j > 2 or t > starts[2] + .9)
    box(im, (130, 170, 830, 560), '#22272C', 14, '#56656E', 3)
    tx(im, (160, 212), '내 블루프린트  (My Blueprint)', 36, GOLD)
    tx(im, (170, 300), '▼  변수', 40, ivory)
    row = (160, 350, 800, 430)
    box(im, row, '#2A3136', 8, GOLD if j == 1 else LINE, 5 if j == 1 else 2)
    box(im, (190, 382, 226, 398), BOOL, 6)
    tx(im, (250, 390), 'KissOfDeath', 42, ivory)
    if j < 1:
        return
    box(im, (930, 170, 1790, 560), '#22272C', 14, '#56656E', 3)
    tx(im, (960, 212), '디테일  (Details)', 36, GOLD)
    tx(im, (970, 300), '▼  기본값  (Default Value)', 40, ivory)
    tx(im, (1010, 390), 'Kiss Of Death', 42, ivory)
    tick(im, 1560, 390, on, 32)
    if j in (2, 6):
        base.marker(im, (1500, 334, 1620, 446))
    if j == 2:
        tx(im, (960, 700), '참으로 두고  컴파일', 54, GOLD, 'mm')
    if j == 6:
        tx(im, (960, 700), '확인한 뒤에는  체크를 푼다', 54, GOLD, 'mm')
    if j == 7:
        tx(im, (960, 700), '남겨 두면  시작하자마자 끝난 게임', 54, RED, 'mm')


SCREEN = (330, 50, 1590, 758)


def aligned(im, t, starts, j):
    """A screen: the anchor is a point of the screen, the alignment a point of the words."""
    play(im, SCREEN, WIN, 60, (0., .0, 1., 1.))
    x0, y0, x1, y1 = SCREEN
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if j == 1:
        for a in (0, .5, 1):
            for b in (0, .5, 1):
                on = (a, b) == (.5, .5)
                circle(im, x0 + 40 + (x1 - x0 - 80) * a, y0 + 40 + (y1 - y0 - 80) * b, 22 if on else 14, GOLD if on else '#DDE4E6', '#101820', 4)
        plate(im, cx, cy + 90, '앵커: 화면의 기준점', GOLD, 48)
        return
    if j < 1:
        return
    words, how = 'FINISHED!!', 'middle'
    if j == 2:
        how = ('left', 'middle', 'right')[min(2, int((t - starts[2]) / .9))]
    if j >= 5:
        how = 'left'
        words = 'WIN' if j == 5 else ('WIN', 'FINISHED!!', 'FINISHED!!  WELL DONE')[min(2, int((t - starts[6]) / .8))]
    w = round(font(76).getlength(words)) + 50
    left = dict(left=0, middle=w // 2, right=w)[how]
    box(im, (cx - left, cy - 62, cx - left + w, cy + 62), '#1C2A33', 8, BLUE_, 4)
    tx(im, (cx - left + w // 2, cy), words, 76, ivory, 'mm')
    circle(im, cx, cy + 62, 18, GOLD, '#101820', 4)
    ln(im, [(cx, y0 + 20), (cx, cy - 80)], GOLD, 4), ln(im, [(cx, cy + 90), (cx, y1 - 20)], GOLD, 4)
    note = {2: '정렬: ' + dict(left='왼쪽', middle='가운데', right='오른쪽')[how] + ('를 기준점에' if how == 'middle' else ' 끝을 기준점에'), 3: '가운데 문구', 4: '앵커 = 가운데    정렬 = 가운데', 5: '앵커 = 가운데    정렬 = 왼쪽', 6: '길어질수록 오른쪽으로'}[j]
    tx(im, (960, 836), note, 50, RED if j >= 5 else GOLD, 'mm')


def named(im, t, starts, j):
    """The hierarchy: three blocks of the same name, then names that say what they are."""
    x0, y0, x1, y1 = rect = (60, 110, 1080, 684)
    play(im, rect, WIN, 330, (0., 0., 1., 1.))
    box(im, (1150, 110, 1860, 560), '#22272C', 14, '#56656E', 3)
    tx(im, (1180, 152), '계층구조  (Hierarchy)', 36, GOLD)
    tx(im, (1190, 236), '▼  [Canvas Panel]', 40, ivory)
    spots = ((64, 116, 170, 160), (950, 116, 1076, 160), (420, 350, 720, 440))
    for k, (name, color) in enumerate((('TimeText', BLUE_), ('ItemText', GREEN), ('MsgText', GOLD))):
        at = starts[3] + 1.5 if k == 1 and len(starts) > 3 else None      # the second name is said in the same breath as the first
        new = (j > 3 or j == 3 and t >= at) if k == 1 else j >= (3, 3, 4)[k]
        now = new and (j == 4 if k == 2 else j == 3 and (k == 1) == (t >= starts[3] + 1.5))
        y = 316 + 84 * k
        box(im, (1240, y - 36, 1830, y + 36), '#2A3136', 8, color if new else LINE, 5 if now else 2)
        tx(im, (1270, y), name if new else 'TextBlock' + ('' if not k else f'_{k}'), 42, ivory if new else SUB)
        if new:
            box(im, spots[k], None, 6, color, 5)
        if j == 0:
            box(im, spots[k], None, 6, SUB, 4)


def add_button(im, x, y):
    circle(im, x, y, 25, '#22272C', ivory, 4)
    ln(im, [(x - 12, y), (x + 12, y)], ivory, 5), ln(im, [(x, y - 12), (x, y + 12)], ivory, 5)


def mine(im, rect, owner, group, rows, on=None, plus=False):
    """The list My Blueprint of `owner`: one group and its entries (name, colour of the type or a letter, eye: open, closed or None)."""
    x0, y0, x1, y1 = rect
    box(im, rect, '#22272C', 14, '#56656E', 3)
    tx(im, (x0 + 30, y0 + 42), '내 블루프린트  (My Blueprint)', 36, GOLD)
    tx(im, (x0 + 30, y0 + 92), owner, 32, SUB)
    tx(im, (x0 + 40, y0 + 156), '▼  ' + group, 38, ivory)
    px, py = x1 - 70, y0 + 156
    add_button(im, px, py)
    if plus:
        base.marker(im, (px - 38, py - 38, px + 38, py + 38))
    for k, (name, sign, seen_) in enumerate(rows):
        y = y0 + 240 + 90 * k
        box(im, (x0 + 30, y - 38, x1 - 30, y + 38), '#2A3136', 8, GOLD if k == on else LINE, 5 if k == on else 2)
        if len(sign) == 1:
            tx(im, (x0 + 78, y), sign, 42, GREEN, 'mm')
        else:
            box(im, (x0 + 60, y - 8, x0 + 98, y + 8), sign, 6)
        tx(im, (x0 + 122, y), name, 42, ivory)
        if seen_ is not None:
            eye(im, x1 - 90, y, seen_, 24)


def detail(im, rect, owner, rows, on=None):
    """The panel Details: (name, value); a value True or False is a check box."""
    x0, y0, x1, y1 = rect
    box(im, rect, '#22272C', 14, '#56656E', 3)
    tx(im, (x0 + 30, y0 + 42), '디테일  (Details)', 36, GOLD)
    tx(im, (x0 + 30, y0 + 92), owner, 32, SUB)
    for k, (name, value) in enumerate(rows):
        y, middle = y0 + 166 + 84 * k, x0 + round((x1 - x0) * .46)
        tx(im, (x0 + 40, y), name, 38, ivory)
        if isinstance(value, bool):
            tick(im, middle + 30, y, value, 27)
        else:
            box(im, (middle, y - 34, x1 - 30, y + 34), '#0D1114', 8, LINE, 2)
            tx(im, (middle + 26, y), value, 38, ivory)
        if k == on:
            base.marker(im, (middle - 12, y - 42, middle + 76 if isinstance(value, bool) else x1 - 18, y + 42))


def letters(word, t, since, rate=14):
    """The part of a name typed so far."""
    return word[:max(0, round((t - since) * rate))]


def renamed(im, t, starts, j):
    """The collapsed function in the list gets its name; the node in the graph follows."""
    name = 'NewFunction' if j < 1 else letters('SphereHit', t, starts[1] + .4) if j == 1 else 'SphereHit'
    mine(im, (60, 190, 800, 520), '레벨 블루프린트', '함수  (FUNCTIONS)', [(name, 'ƒ', None)], 0 if j < 3 else None)
    s = 1.48
    at = g.paste_at(im, '7.4-02', 860, 190, s, (30, 25, 690, 250))
    if j >= 2:          # the new title, from the capture of the renamed node
        x, y = at(548, 49)
        im.paste(pic_of('7.4-03').crop((531, 49, 613, 71)).convert('RGB').resize((round(82 * s), round(22 * s)), LANCZOS), (round(x), round(y)))
        g.corners(im, at, (518, 47, 664, 73) if j == 2 else (512, 41, 670, 168))
    words = ('새 함수를 우클릭  →  Rename  (이름 바꾸기)', '이름은  SphereHit', '목록  SphereHit    =    그래프  Sphere Hit', '호출 노드를 더블 클릭  →  함수 안쪽')[j]
    tx(im, (960, 710), words, 52, GOLD, 'mm')


def flag(im, t, starts, j):
    """KissOfDeath: made, its type, its default value, and the node that turns it on."""
    there = j > 0 or t > starts[0] + 1.
    dy = round(150 * (1 - ramp(t, starts[2], starts[2] + .4)))          # the two values need the room below
    mine(im, (60, 80 + dy, 820, 400 + dy), '레벨 블루프린트', '변수  (VARIABLES)', [('KissOfDeath', BOOL, None)] if there else [], 0 if j < 2 else None, not there)
    if j >= 1:
        rows_now = [('Variable Name', 'KissOfDeath'), ('Variable Type', 'Boolean')] + ([('Default Value', False)] if j >= 3 else [])
        detail(im, (880, 80 + dy, 1860, 480 + dy), '변수 KissOfDeath', rows_now, {1: 1, 3: 2}.get(j))
    if j < 2:
        return
    for x, name, below, step in ((110, '거짓  (False)', '아직 플레이 중', 3), (720, '참  (True)', '결과가 정해졌다', 4)):
        box(im, (x, 560, x + 470, 680), PANEL, 14, GOLD if j == step else LINE, 6 if j == step else 3)
        tx(im, (x + 235, 620), name, 50, ivory, 'mm')
        if j >= step:
            tx(im, (x + 235, 730), below, 42, GOLD if j == step else SUB, 'mm')
    if j == 4:
        base.shaft(im, (594, 620), (706, 620), COLORS['gold'], ramp(t, starts[4], starts[4] + .5), 10)
        g.node(im, 1330, 540, 480, 'SET', [('', EXEC), ('Kiss Of Death', BOOL)], [('', EXEC), (' ', BOOL)], HEAD['value'], edge=GOLD)
        tick(im, 1640, 703, t > starts[4] + .8, 25)
        tx(im, (1570, 800), '이겨도  져도  체크', 42, GOLD, 'mm')


def forked(im, t, starts, j):
    """The macro: made in the list, several ways out, then its pins in Details."""
    word = letters('Is Finished?', t, starts[0] + 1.2) if j == 0 else 'Is Finished?'
    there = j > 0 or t > starts[0] + .9
    dy = round(150 * (1 - ramp(t, starts[4], starts[4] + .4)))
    mine(im, (60, 80 + dy, 780, 400 + dy), '레벨 블루프린트', '매크로  (MACROS)', [(word, 'M', None)] if there else [], 0 if j < 2 else None, not there)
    if j < 2:
        tx(im, (1340, 340), 'Is Finished?', 72, GOLD, 'mm'), tx(im, (1340, 432), '이미 끝났나요?', 48, ivory, 'mm')
    elif j < 4:
        g.node(im, 900, 280, 380, '함수', [('', EXEC)], [('', EXEC)], HEAD['call'], edge=GOLD if j == 2 else LINE)
        tx(im, (1090, 480), '나가는 실행선  하나', 38, SUB, 'mm')
        g.node(im, 1400, 280, 430, '매크로', [('', EXEC)], [('', EXEC), (' ', EXEC)], HEAD['flow'], edge=GOLD if j == 3 else LINE)
        if j == 3:
            tx(im, (1615, 542), '여러 개도 된다', 42, GOLD, 'mm')
    else:
        at = g.paste_at(im, '7.4-19', 840, 80, 1.24)
        g.corners(im, at, (30, 45, 152, 108) if j == 4 and t < starts[4] + 1.4 else (590, 45, 744, 141))
        x0, y0, x1, y1 = 260, 460, 1660, 880
        box(im, (x0, y0, x1, y1), '#22272C', 14, '#56656E', 3)
        tx(im, (x0 + 30, y0 + 42), '디테일  (Details)', 36, GOLD)
        for head, x, step_rows in (('입력  (Inputs)', x0 + 50, (('Exec', 4, 0.),)), ('출력  (Outputs)', x0 + 730, (('Playing', 4, 1.4), ('Finished', 5, 0.)))):
            tx(im, (x, y0 + 120), '▼  ' + head, 38, ivory)
            add_button(im, x + 560, y0 + 120)
            for k, (name, step, late) in enumerate(step_rows):
                if j > step or j == step and t >= starts[step] + late:
                    y = y0 + 210 + 100 * k
                    now = j == step and not (name == 'Exec' and t >= starts[4] + 1.4)
                    box(im, (x, y - 40, x + 600, y + 40), '#2A3136', 8, GOLD if now else LINE, 5 if now else 2)
                    tx(im, (x + 30, y), name, 42, ivory), tx(im, (x + 570, y), '타입  Exec', 38, SUB, 'rm')


CANVAS = (217, 200, 945, 610)          # the canvas of the widget designer in 7.4-26
POINTS = [(u, v) for v in (0, .5, 1, None) for u in (0, .5, 1, None)]          # None: stretched in this direction


def anchor_menu(im, t, starts, j):
    """Three texts on the canvas; then the menu behind Anchors, for the count and for the message."""
    s, x, y = (1.75, 323, 70) if j < 3 else (1.32, 50, 110)
    at = g.paste_at(im, '7.4-26', x, y, s, CANVAS)
    hole, px = (505, 382, 674, 428), 128          # the canvas without the words of the capture: the same piece one line of the grid higher
    a, b = at(hole[0], hole[1])
    im.paste(pic_of('7.4-26').crop((hole[0], hole[1] - px, hole[2], hole[3] - px)).convert('RGB').resize((round((hole[2] - hole[0]) * s), round((hole[3] - hole[1]) * s)), LANCZOS), (round(a), round(b)))
    def put(r, words=None, color=None):
        (a, b), (c, d) = at(r[0], r[1]), at(r[2], r[3])
        if words:
            tx(im, ((a + c) / 2, (b + d) / 2), words, round(25 * s), ivory, 'mm')
        if color:
            box(im, (a, b, c, d), None, 4, color, 5)
    message, count = (508, 384, 672, 426), (826, 241, 902, 268)
    put(message, 'Text Block' if j == 1 else '', None if j < 1 else GOLD if j in (1, 2, 5) else SUB)
    if j in (0, 4):
        put(count, None, GOLD)
    if j < 3:
        words = ('ITEM: 0      오른쪽 위', '텍스트 하나 더      가운데', 'Content의 Text를 지워서 빈칸으로')[j]
        tx(im, (960, 846), words, 48, GOLD, 'mm')
        return
    spot_ = {4: (1, 0), 5: (.5, .5)}.get(j)
    if spot_:
        px, py = at(270 + 639 * spot_[0], 231 + 359 * spot_[1])
        circle(im, px, py, 17 if j == 4 else 14, GREEN, '#101820', 4)
    tx(im, (530, 740), {3: '텍스트를 선택하고  디테일에서', 4: 'ITEM: 0 선택  →  오른쪽 위', 5: '가운데 텍스트 선택  →  가운데'}[j], 46, GOLD, 'mm')
    box(im, (1070, 60, 1870, 884), '#22272C', 14, '#56656E', 3)
    tx(im, (1100, 102), '디테일  (Details)', 36, GOLD)
    tx(im, (1110, 166), '▼  Slot  (Canvas Panel Slot)', 38, ivory)
    tx(im, (1150, 234), '앵커  (Anchors)', 38, ivory)
    box(im, (1500, 200, 1810, 268), '#0D1114', 8, GOLD if j == 3 else LINE, 5 if j == 3 else 2)
    tx(im, (1530, 234), 'Anchors', 38, ivory), tx(im, (1780, 234), '▼', 32, ivory, 'rm')
    if t < starts[3] + .8:
        return
    box(im, (1130, 292, 1810, 866), '#15191C', 10, '#56656E', 3)
    for k, (u, v) in enumerate(POINTS):
        a, b = 1154 + 156 * (k % 4) + (16 if u is None else 0), 312 + 132 * (k // 4) + (16 if v is None else 0)
        taken = spot_ == (u, v)
        box(im, (a, b, a + 140, b + 112), '#2F3A41', 6, GOLD if taken else '#6F7F88', 6 if taken else 2)
        cx = [a + 70] if u is None else [a + 22 + 96 * u]
        cy = b + 56 if v is None else b + 20 + 72 * v
        w, h = 52 if u is None else 13, 40 if v is None else 13
        box(im, (cx[0] - w, cy - h, cx[0] + w, cy + h), GREEN if taken else '#AFC0C8', 4)


def learned(im, t, starts, j):
    """UI: made in the level blueprint, its type a reference to the widget; then what it is good for."""
    made, chosen = j > 1 or j == 1 and t > starts[1] + .3, j == 2 and t > starts[2] + 1.9
    mine(im, (60, 110, 820, 530), '레벨 블루프린트', '변수  (VARIABLES)', [('KissOfDeath', BOOL, None)] + ([('UI', OBJECT if chosen else BOOL, None)] if made else []), 1 if made else None, j == 1 and not made)
    if j < 1 or not made:
        return
    detail(im, (880, 110, 1860, 430), '변수 UI', [('Variable Name', 'UI'), ('Variable Type', 'Mini Game UI' if chosen else 'Boolean')], 1 if j == 2 else None)
    if j == 2 and t > starts[2] + .4:
        box(im, (880, 460, 1340, 660), '#1E2226', 12, '#56656E', 3)
        box(im, (900, 480, 1320, 544), '#0D1114', 8, LINE, 2)
        tx(im, (924, 512), letters('MiniGameUI', t, starts[2] + .4, 20), 36, ivory)
        box(im, (900, 568, 1320, 640), '#2A3136', 8, GOLD, 4)
        tx(im, (924, 604), 'Mini Game UI', 38, ivory), tx(im, (1300, 604), '▶', 30, ivory, 'rm')
        if t > starts[2] + 1.1:
            box(im, (1360, 550, 1860, 740), '#1E2226', 12, '#56656E', 3)
            box(im, (1376, 564, 1844, 636), '#2A3136', 8, GOLD, 5)
            tx(im, (1400, 600), 'Object Reference', 38, ivory), tx(im, (1400, 690), 'Class Reference', 38, SUB)
            tx(im, (960, 830), '오브젝트 참조  (Object Reference)', 52, GOLD, 'mm')


def checked(x, y, step, until=None):
    """The check in the box beside Kiss Of Death."""
    def part(im, t, starts, j):
        if j >= step and t > starts[step] + .4 and (until is None or j < until):
            tick(im, x, y, True, 24)
    return part


def ending(step, x, y, words):
    """Boxes of SET Kiss Of Death and SET Msg Value as they follow each other in both endings."""
    return {'k': (step, x, y, 430, 'SET', [(' ', EXEC), ('Kiss Of Death', BOOL)], [('', EXEC), ('  ', BOOL)], 'value'),
            'm': (step, x + 560, y, 500, 'SET', [(' ', EXEC), ('Msg Value   ' + words, STRING), ('Target   UI', OBJECT)], [('', EXEC), ('  ', STRING)], 'value')}


def typed(im, t, starts, j):
    """The search list on an empty spot, and the one from the pin of UI; then the type of UI and the variables of the widget."""
    if j < 4:
        box(im, (90, 130, 830, 520), '#1E2226', 14, '#56656E', 3)
        tx(im, (120, 176), '빈 곳에서 우클릭', 38, GOLD if j == 0 else SUB)
        box(im, (120, 220, 800, 290), '#0D1114', 8, LINE, 2)
        tx(im, (150, 255), 'Set Time Value', 40, ivory)
        tx(im, (460, 400), '맞는 액션이 없다', 42, SUB, 'mm')
        if j >= 1:
            a = g.node(im, 940, 200, 210, 'UI', [], [('', OBJECT)], HEAD['value'], edge=GOLD if j == 1 else LINE)
            q = min(1., (t - starts[1]) / .8) if j == 1 else 1.
            start = a['']
            g.wire(im, start, (1290, 330), q, OBJECT, 7)
        if j >= 2:
            box(im, (1290, 300, 1850, 780), '#1E2226', 14, GOLD if j == 2 else '#56656E', 3)
            tx(im, (1320, 346), 'UI에서 끌어낸 목록', 36, GOLD)
            box(im, (1320, 386, 1820, 452), '#0D1114', 8, LINE, 2)
            tx(im, (1346, 419), 'Set' if j == 3 else 'Set Time Value', 38, ivory)
            for k, name in enumerate(('Set Time Value', 'Set Item Value', 'Set Msg Value')[:3 if j == 3 else 1]):
                y = 510 + 84 * k
                box(im, (1330, y - 34, 1820, y + 34), '#2A3136', 8, GOLD if j == 2 else LINE, 4 if j == 2 else 2)
                tx(im, (1360, y), 'ƒ  ' + name, 38, ivory)
        return
    detail(im, (70, 130, 930, 450), '레벨 블루프린트', [('Variable Name', 'UI'), ('Variable Type', 'Mini Game UI')], 1 if j == 5 else None)
    mine(im, (990, 130, 1850, 640), 'MiniGameUI', '변수  (VARIABLES)', [('TimeValue', NUMBER, True), ('ItemValue', NUMBER, True), ('MsgValue', STRING, True)], 0 if j == 6 else None)
    if j == 7:
        box(im, (780, 700, 1140, 800), '#2C4A2E', 12, GREEN, 5)
        tx(im, (960, 750), '컴파일', 52, ivory, 'mm')
    elif j > 4:
        tx(im, (960, 750), ('타입이 MiniGameUI인지', '이름이 TimeValue인지')[j - 5], 54, GOLD, 'mm')


def flow(im, t, starts, j):
    """Four signals, one question, the functions, and the screen."""
    if j < 1:
        return
    rows = (('시작할 때', 'BeginPlay', 2), ('매 프레임', 'Tick', 2), ('구에 부딪혔을 때', 'Hit', 2), ('원뿔에 겹쳤을 때', 'Begin Overlap', 3))
    ys = [140 + 190 * k for k in range(4)]
    for k, (name, sub, step) in enumerate(rows):
        y = ys[k]
        on = j == step and (step == 3 or t > starts[2] + .55 * k) or j == 3 and k == 0 and t > starts[3] + 1.8 or j == 4 and k
        box(im, (50, y - 72, 540, y + 72), '#4A2224' if on else PANEL, 14, GOLD if on else LINE, 5 if on else 3)
        tx(im, (295, y - 22), name, 46, ivory, 'mm')
        tx(im, (295, y + 36), sub, 34, SUB, 'mm')
    if j >= 3 and (j > 3 or t > starts[3] + 1.8):
        base.shaft(im, (556, ys[0]), (1400, ys[0]), COLORS['gold'], ramp(t, starts[3] + 1.8, starts[3] + 2.6), 9)
    if j >= 4:
        for k in (1, 2, 3):
            base.shaft(im, (556, ys[k]), (690, 520 + 60 * (k - 2)), COLORS['line'] if j > 4 else COLORS['gold'], ramp(t, starts[4], starts[4] + .5), 9)
        box(im, (704, 420, 960, 620), PANEL, 14, GOLD if j == 4 else LINE, 5 if j == 4 else 3)
        tx(im, (832, 490), '이미', 46, ivory, 'mm'), tx(im, (832, 552), '끝났나?', 46, ivory, 'mm')
    if j >= 5:
        base.shaft(im, (974, 520), (1050, 520), COLORS['gold'] if j == 5 else COLORS['line'], ramp(t, starts[5], starts[5] + .4), 9)
        tx(im, (1012, 474), '아니요', 32, SUB, 'mm')
        for k, name in enumerate(('Sphere Move', 'Sphere Hit', 'Get Game Item')):
            y = 400 + 120 * k
            box(im, (1066, y - 46, 1400, y + 46), '#233A4B', 10, GOLD if j == 5 else LINE, 4 if j == 5 else 2)
            tx(im, (1233, y), name, 38, ivory, 'mm')
    if j >= 3:
        r = (1420, 60, 1890, 324)
        if j >= 3 and (j > 3 or t > starts[3] + 2.4):
            play(im, r, WIN, 60 if j < 6 else min(300, 60 + round((t - starts[6]) * 60)), (0., 0., 1., 1.), GOLD if j in (3, 6) else LINE)
            tx(im, (1655, 366), '화면 (HUD)', 38, ivory, 'mm')
    if j >= 6:
        base.shaft(im, (1414, 520), (1655, 402), COLORS['gold'], ramp(t, starts[6], starts[6] + .4), 9)
    if j >= 7:
        tx(im, (960, 850), '신호 → 확인 → 함수 → 화면', 52, GOLD, 'mm')


def opened(im, t, starts, j):
    """TimeValue in the widget: a whole number, then its eye is opened."""
    there, now = j > 0 or t > starts[0] + .9, j == 1 and t > starts[1] + 1.
    mine(im, (60, 130, 880, 460), 'MiniGameUI  ·  위젯 블루프린트', '변수  (VARIABLES)', [('TimeValue', NUMBER, now)] if there else [], 0 if there and j == 0 else None, not there)
    if there:
        detail(im, (940, 130, 1860, 550), '변수 TimeValue', [('Variable Name', 'TimeValue'), ('Variable Type', 'Integer'), ('Instance Editable', now)], 2 if j else 1)
    if j == 1:
        base.marker(im, (740, 322, 840, 418))
        tx(im, (960, 720), '눈 아이콘을 눌러  공개', 54, GOLD, 'mm')


def touch(step, words, until=None):
    """After the collision of the take: the way to the next cone, which the viewer walks himself."""
    def part(im, t, starts, j):
        if j < step or until is not None and j >= until:
            return
        q = ramp(t, starts[step] + .2, starts[step] + .9)
        base.marker(im, (846, 350, 1036, 716))
        if q > 0:
            base.shaft(im, (1330, 690), (1330 - 270 * q, 690 - 70 * q), COLORS['gold'], 1., 11)
        plate(im, 1480, 700, words, GOLD, 46)
    return part


BIND = field((552, 71, 646, 97), 'Bind  ▼', '#3A3A3A', '#E6E6E6', pad=8, size=30)
PICK = field((534, 99, 674, 125), 'Create Binding', '#151515', '#F0F0F0', pad=8, size=30)

SCENES, ZONE = table('7.4', {
'규칙은 두 줄': B(clip(0, WIN, {0: (0, 0)}, until=1, top=True), clip(1, LOSE, {1: (60, 248)}, until=2, top=True), clip(2, WIN, {2: (150, 343)}, until=3, top=True), blank(3), rules)(
    S(0, '만들기 전에', '규칙부터 적기'), S(1, '구에 닿으면', '실패'), S(2, '원뿔 네 개를 모두 주우면', '성공'), S(3, '먼저 일어난 쪽이', '결과'), S(4, '구도 시간도 점수도'), S(5, '모두 멈춘다'), S(6, '오늘 만드는 노드', '이 두 줄을 옮긴 것')),
'왜 한곳에 모을까': B(during(0, 5, graph({**three_events(), **{f'c{n}': (0, 830, 90 + 250 * n, 460, '숨기고, 충돌 끄기', [('', EXEC), ('구', OBJECT)], [], 'call') for n in range(3)}}, [(0, f'e{n}.', f'c{n}.', EXEC) for n in range(3)] + [(0, f'e{n}.Self Actor', f'c{n}.구', OBJECT) for n in range(3)]), copies),
    during(5, 7, graph({**three_events(), 'f': (5, 1150, 330, 520, 'Sphere Hit', [('', EXEC), ('Actor', OBJECT)], [], 'flow')}, [(5, f'e{n}.', 'f.', EXEC) for n in range(3)] + [(5, f'e{n}.Self Actor', 'f.Actor', OBJECT) for n in range(3)]), tag(5, 1410, 260, '안쪽을 한 번만 고친다', 'green', 46), tag(6, 350, 836, '부르는 쪽은 그대로', size=44)))(
    S(0, '구마다 복사해 두면'), S(1, '규칙 하나를 바꿀 때마다'), S(2, '세 번씩 고친다'), S(3, '한 군데를 빠뜨리면', '그 구만 다르게'), S(4, '어디가 틀렸는지 찾기 어렵다'), S(5, '함수로 묶으면', '한 번만 고친다'), S(6, '부르는 쪽은 그대로')),
'정리한 뒤에는 바로 확인': B(during(0, 3, film(0, (55, 120, 935, 615), '7.3-17', {0: (0, 405)}, (0., 0., 1., 1.), title='접기 전'), film(1, (985, 120, 1865, 615), '7.3-17', {1: (100, 405)}, (0., 0., 1., 1.), title='접은 뒤'), text(2, 960, 790, '정리만 했다.  규칙은 그대로', 52, GOLD)),
    during(3, 6, graph({'e': (3, 260, 260, 540, 'On Actor Hit (Sphere2)', [], [('', EXEC), ('Self Actor', OBJECT), ('Other Actor', OBJECT)], 'event'), 'f': (3, 1130, 260, 480, 'Sphere Hit', [('', EXEC), ('Actor', OBJECT), ('Other', OBJECT)], [], 'flow')}, [(3, 'e.', 'f.', EXEC), (3, 'e.Self Actor', 'f.Actor', OBJECT)]), text(3, 960, 160, '달라진 것이 있다면', 50, GOLD, until=5), cross(4, 965, 424, 36), text(4, 965, 540, '빠진 선', 48, '#FF8A7E'), text(5, 960, 160, '새 규칙보다  먼저 고친다', 54, GOLD)))(
    S(0, '여기서 한 번 플레이'), S(1, '지난 시간과 똑같다면', '잘된 것'), S(2, '정리만 했다', '규칙은 그대로'), S(3, '달라진 것이 있다면'), S(4, '접으면서 빠진 선'), S(5, '새 규칙보다 먼저 고친다')),
'시간은 무엇을 잴까': B(clip(0, WIN, {0: (0, 200), 1: (0, 343)}, until=3, top=True), mark(0, (30, 14, 300, 92)), blank(3), film(3, (60, 130, 1010, 664), WIN, {3: (343, 343)}, (0., 0., 1., 1.)), mark(5, (58, 128, 226, 190), 7), *(p for k, (s, a, b, c) in enumerate(((3, '첫 번째 판', 'TIME: 4', ivory), (4, '다음 판', '더 빨리!', GOLD))) for p in (panel(s, (1090, 170 + 200 * k, 1840, 330 + 200 * k), COLORS['gold'] if k else LINE), text(s, 1130, 250 + 200 * k, a, 48, SUB, 'lm'), text(s, 1800, 250 + 200 * k, b, 56, c, 'rm'))), text(6, 1465, 640, '다시 할 이유', 60, GOLD))(
    S(0, '왜 시간을 보여 줄까?'), S(1, '원뿔을 모으기만 하면'), S(2, '한 번 이기면 끝'), S(3, '걸린 시간이 남으면', '다음 목표'), S(4, '이번에는 더 빨리'), S(5, '숫자 하나'), S(6, '다시 할 이유')),
'기본값으로 시험하는 방법': B(default, stage('7.4-still', {3: (0, 40), 4: (40, 299)}, {(4, 5): [follow('Ball0', '움직이지 않는다', '#FF8A7E', 60, 38), follow('Ball2', '움직이지 않는다', '#FF8A7E', 60, 38)]}, step=3, until=6), tag(3, 300, 850, '설명용으로 만든 다른 레벨', 'sub', 34, until=6), blank(6), during(6, 8, default))(
    S(0, '노드를 건드리지 않는 시험'), S(1, 'KissOfDeath'), S(2, '기본값 (Default Value)', '체크'), S(3, '컴파일하고 플레이'), S(4, '처음부터 끝난 상태'), S(5, '구가 쫓아오지 않으면', '맞다'), S(6, '확인한 뒤에는', '체크를 푼다'), S(7, '잊으면', '시작하자마자 끝난다')),
'앵커와 정렬': B(aligned)(
    S(0, '헷갈리기 쉬운 둘'), S(1, '앵커 (Anchor)', '화면의 어디를 기준으로'), S(2, '정렬 (Alignment)', '글자의 어느 쪽을'), S(3, '가운데 문구'), S(4, '앵커와 정렬 모두 가운데'), S(5, '정렬이 왼쪽이면'), S(6, '길어질수록', '오른쪽으로 치우친다')),
'글자마다 이름 붙이기': B(named, text(5, 960, 790, '이름만 보고 안다', 52, GOLD))(
    S(0, 'TextBlock이 세 개'), S(1, '나중에 구별하기 어렵다'), S(2, '계층구조에서 이름 바꾸기', 'Hierarchy'), S(3, 'TimeText · ItemText', '시간과 개수'), S(4, 'MsgText', '결과'), S(5, '이름만 봐도 알 수 있으면'), S(6, '엉뚱한 바인딩이 줄어든다')),
'저절로 끼어드는 노드': B(during(0, 5, graph({'v': (0, 130, 330, 380, 'Time Value', [], [('', NUMBER)], 'value'), 'a': (0, 1330, 250, 440, 'Append', [('A    TIME:', STRING), ('B', STRING)], [], 'pure'), 'c': (1, 760, 345, 330, '변환', [('정수', NUMBER)], [('문자열', STRING)], 'pure')}, [(1, 'v.', 'c.정수', NUMBER), (1, 'c.문자열', 'a.B', STRING)], [(2, 0, '32', 1.6), (2, 1, '32', 1.6)]),
    dart(0, (520, 400), (1290, 392), 'line', until=1), text(2, 925, 640, '정수 (Integer)   →   문자열 (String)', 52, GOLD), text(3, 925, 740, '언리얼이 넣어 준다', 48, SUB)), shot(5, (100, 190), 1.18, '7.4-28', {6: (284, 184, 420, 236)}))(
    S(0, '숫자 핀에서 글자 핀으로'), S(1, '작은 노드가 끼어든다'), S(2, '변환 노드', '정수를 글자로'), S(3, '우리가 부르지 않아도'), S(4, '알맞은 것을 넣어 준다'), S(5, '종류가 다른데도 이어졌다면'), S(6, '가운데의 변환 노드')),
'Set Time Value가 안 보이면': B(typed)(
    S(0, 'Set Time Value가 없다면'), S(1, '빈 곳이 아니라 UI에서'), S(2, '선을 끌어내고 검색'), S(3, '이 위젯이 가진 것만', '추려서 보여 준다'), S(4, '그래도 없다면', '두 가지 보기'), S(5, 'UI의 타입', 'MiniGameUI인지'), S(6, 'TimeValue', '위젯에 있는 이름인지'), S(7, '위젯을 컴파일하고', '다시 찾기')),
'신호가 들어오는 네 곳': B(clip(0, WIN, {0: (0, 200)}, until=1, top=True), flow)(
    S(0, '한 걸음 떨어져서 보기'), S(1, '신호가 들어오는 네 곳'), S(2, 'BeginPlay · Tick · Hit'), S(3, 'Begin Overlap', '시작 신호는 화면을 띄운다'), S(4, 'Is Finished?', '이미 끝났는지 확인'), S(5, '함수가 일을 한다'), S(6, '바뀐 숫자가 화면에'), S(7, '다른 게임을 만들 때도'), S(8, '신호 → 확인 → 함수 → 화면')),
'여기까지 온 길': B(clip(0, '2.1-castle', {0: (0, 20)}, until=1), clip(1, '2.2-lamps', {1: (60, 360)}, until=2), blank(2, until=4),
    *(p for k, (s, name, below, take, a, b, z) in enumerate(((2, '재질', '3장', '3.4-final', 0, 419, 1.3), (2, '불꽃', '4장', '4.1-hook', 60, 400, 1.2), (2, '땅', '4장', '4.3-end', 300, 599, 1.2))) for p in (tile(s, k, 3, name, below, until=3), tilefilm(s, k, 3, take, {s: (a, b)}, .5, z, until=3))),
    *(p for k, (name, below, take, a, b, m) in enumerate((('움직이는 물체', '5장', '5.1-elevator', 0, 400, .42), ('걷는 사람', '5장', '5.3-walk', 60, 500, .4))) for p in (tile(3, k, 2, name, below, until=4), tilefilm(3, k, 2, take, {3: (a, b)}, m, 1.1, until=4))),
    clip(4, WIN, {4: (0, 343), 5: (60, 343), 6: (150, 343)}, top=True), tag(6, 960, 800, '처음부터 끝까지 직접 만든 게임', size=54))(
    S(0, '1장', '빈 레벨'), S(1, '2장', '방과 빛'), S(2, '3장과 4장', '재질, 불꽃, 땅'), S(3, '5장', '움직임과 걷기'), S(4, '6장과 7장', '규칙이 있는 게임'), S(5, '작아도 괜찮다'), S(6, '처음부터 끝까지', '직접 만든 게임'), S(7, '수고하셨습니다')),
# --- scenes of the first version, drawn anew ---
'Sphere Hit · 충돌 처리': B(renamed)(
    S(0, '내 블루프린트 → 함수', 'NewFunction', kind=REMADE), S(1, '이름 바꾸기', 'SphereHit', kind=REMADE), S(2, '그래프에서는 Sphere Hit', '단어를 띄어서 표시', kind=REMADE), S(3, '호출 노드 더블 클릭', 'Sphere Hit 함수 그래프 열기', kind=REMADE)),
'KissOfDeath · 게임이 끝났나?': B(flag)(
    S(0, '내 블루프린트 → 변수 → +', 'KissOfDeath'), S(1, 'Boolean', '부울 변수'), S(2, '참과 거짓만 기억'), S(3, '시작은 거짓', '체크 해제'), S(4, '결과가 정해지면 참', '이기든 지든 같은 변수')),
'Is Finished? · 두 갈래로 나누기': B(forked)(
    S(0, '내 블루프린트 → 매크로 → +', '이름은 물음표까지  Is Finished?'), S(1, 'Is Finished?', '매크로'), S(2, '함수처럼 노드를 묶는다'), S(3, '나가는 실행선을 여러 개'), S(4, '디테일 → 입력 · 출력의 +', 'Exec  ·  Playing'), S(5, 'Finished', '세 핀 모두 타입은 Exec')),
'세 칸의 역할과 앵커': B(anchor_menu)(
    S(0, 'ITEM: 0', '오른쪽 위에 배치', kind=REMADE), S(1, '텍스트 하나 더', '가운데', kind=REMADE), S(2, '글자는 지워 두기', '결과 문구가 나올 자리', kind=REMADE), S(3, '디테일 → Slot → Anchors', '누르면 펼쳐지는 그림', kind=REMADE), S(4, '아이템 수', '오른쪽 위', kind=REMADE), S(5, '결과 문구', '가운데', kind=REMADE)),
'Binding · 글자의 출처': [
    S(0, 'TIME: 0 선택', '디자이너에서 글자 클릭', (280, 240, 354, 268), pic='7.4-26', view=(200, 110, 760, 370)),
    S(0, '디테일 → Content → Text 옆의 Bind', '오른쪽 디테일 패널', (552, 70, 646, 98), pic='7.4-25', over=[BIND], late=1., kind=REMADE),
    S(1, 'Bind → Create Binding', '바인딩 생성', (530, 98, 674, 126), pic='7.4-25', over=[BIND, PICK], kind=REMADE),
    S(2, 'Return Value', '화면에 보일 글자', (560, 104, 722, 140)),
    S(3, 'Return Value  →  화면의 글자', '무엇을 보내느냐에 따라 달라진다', (560, 104, 722, 140))],
'Time Value · 시간 표시': B(during(0, 2, lambda im, t, s, j: opened(im, t, s, j)), during(2, 4, shot(2, (37, 150), 1.42, '7.4-28', {2: (510, 148, 734, 242), 3: (853, 45, 1268, 245)}, (0, 0, 1300, 330)), text(2, 960, 740, 'TIME:  +  TimeValue', 54, GOLD, until=3), text(3, 960, 740, '텍스트로 바꿔서  Return Value로', 54, GOLD)))(
    S(0, 'MiniGameUI의 변수 → +', 'TimeValue  ·  Integer'), S(1, '눈 아이콘을 눌러 공개', 'Instance Editable'), S(2, 'Append', 'TIME 뒤에 숫자 붙이기'), S(3, 'To Text  →  Return', '변환한 텍스트 반환')),
'UI · 같은 위젯을 기억하기': B(during(0, 3, learned), during(3, 5, shot(3, (110, 60), 1.7, '7.4-31', {3: (846, 86, 906, 124)}, (0, 20, 1000, 210)), graph({'u': (4, 300, 560, 330, 'UI', [], [('', OBJECT)], 'value'), 'a': (4, 1060, 420, 520, 'Set Time Value', [('Target', OBJECT)], [], 'call'), 'b': (4, 1060, 620, 520, 'Set Item Value', [('Target', OBJECT)], [], 'call')}, [(4, 'u.', 'a.Target', OBJECT), (4, 'u.', 'b.Target', OBJECT)]), text(3, 960, 500, '처음 띄운 위젯을  UI에 기억', 52, GOLD, until=4), text(4, 960, 846, '같은 위젯의 숫자만 바꾼다', 50, GOLD)))(
    S(0, '레벨 블루프린트로 돌아오기'), S(1, '내 블루프린트 → 변수 → +', '이름은 UI'), S(2, 'Variable Type', 'Mini Game UI → Object Reference'), S(3, 'SET UI', '처음 띄운 위젯을 저장'), S(4, 'UI에서 꺼내 쓰기', '나중에 숫자만 바꾼다')),
'실패 후 기록 확인': B(clip(0, LOSE, {0: (110, 200), 1: (200, 248)}, top=True), mark(0, (30, 14, 300, 92), 2), touch(2, '직접 닿아 보기'), tag(3, 1330, 800, '사라지지 않아야 맞다', size=46))(
    S(0, 'TIME', '구에 닿은 뒤'), S(1, '마지막 시간이 남는다', '기다려도 그대로'), S(2, '실패한 뒤 원뿔에 닿기', '직접 해 볼 시험'), S(3, '원뿔이 사라지지 않으면', '원뿔 쪽 처리도 멈췄다')),
'같은 종료 상태, 다른 문구': B(
    during(0, 1, shot(0, (230, 130), 2., '7.4-40', {0: (1288, 45, 1472, 142)}, (800, 30, 1530, 340))),
    during(1, 3, lambda im, t, s, j: ln(im, [(0, 371), (388, 371)], EXEC, 7), graph({'q': (0, 30, 490, 290, '==  4', [('Item Value', NUMBER)], [('', BOOL)], 'pure'), 'b': (0, 360, 270, 350, 'Branch', [('', EXEC), ('Condition', BOOL)], [('True', EXEC), ('False', EXEC)], 'flow'), **ending(1, 790, 210, 'FINISHED!!')},
        [(0, 'q.', 'b.Condition', BOOL), (1, 'b.True', 'k. ', EXEC), (1, 'k.', 'm. ', EXEC)]), checked(1105, 373, 1), tag(2, 950, 660, 'False는 비워 둔다', size=44), dart(2, (820, 612), (702, 452))),
    during(3, 5, graph({n + c: v for n, y, w in (('l', 130, 'GAME OVER'), ('w', 520, 'FINISHED!!')) for c, v in ending(3, 480, y, w).items()}, [(3, 'lk.', 'lm. ', EXEC), (3, 'wk.', 'wm. ', EXEC)]), checked(795, 293, 3), checked(795, 683, 3),
        text(3, 240, 228, '실패', 64, RED), text(3, 240, 618, '성공', 64, GREEN), mark(3, (520, 260, 830, 326)), mark(3, (520, 650, 830, 716)), mark(4, (1046, 264, 1490, 322)), mark(4, (1046, 654, 1490, 712))))(
    S(0, 'Branch', '4와 같은지가 조건'), S(1, 'True  →  종료 변수 체크', 'FINISHED!! 표시'), S(2, 'False', '비워 두기'), S(3, '같은 변수로 멈춘다', 'Kiss Of Death = 참'), S(4, '문구로 구분', 'GAME OVER  ·  FINISHED!!')),
'실패한 뒤에는 세지 않기': B(clip(0, LOSE, {0: (0, 100), 1: (100, 248)}, until=4, top=True), touch(2, '그다음 원뿔', 4), mark(3, (1640, 14, 1892, 92), 4), blank(4, until=6),
    during(4, 6, shot(4, (100, 180), 1.7, '7.4-42', {5: (393, 48, 557, 140)}, (0, 20, 1010, 420)), text(4, 960, 90, '개수가 올라간다면', 52, GOLD)), clip(6, WIN, {6: (0, 190)}, top=True))(
    S(0, '시험 하나 더'), S(1, '일부러 구에 먼저 닿기', 'GAME OVER'), S(2, '그다음에 원뿔 밟기', '직접 해 볼 시험'), S(3, 'ITEM', '그대로여야 맞다'), S(4, '숫자가 올라간다면', 'Cone Begin Overlap'), S(5, 'Is Finished?', '원뿔 함수 입구의 매크로'), S(6, '다시 시작해서', '하나씩 모으기')),
}, labels={'KissOfDeath · 게임이 끝났나?': '끝나면 추적까지 멈추기'})
