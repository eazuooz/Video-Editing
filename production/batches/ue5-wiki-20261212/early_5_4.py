"""Pictures of the scenes added to lesson 5.4: the same structure as a material, three places to look at, the bar of the player node,
a test by the box of the node, the hidden tab, the eye of a variable, the bright wire, a third state. Since the review also the timetable
of lesson 5.3, the Add menu, Loop Animation, the place of the Anim Preview Editor, and the blend time tried out.

Film: viewport/takes_5_4.py: standing 0-179, walking on the spot 180-359, a jump 360-539.
Two captures of the same window lie on each other to the pixel: 5.4-18 on 5.4-05 at (26, 125), 5.4-36 on 5.4-37 at (-9, -11).
The drawn figure takes its joints from the two animation files themselves (viewport/gait.py).
"""
import functools

import numpy as np

from late_kit import *
from early_4_1 import sketch
import gait

POSE, OFF = '#F3F5F4', '#5A666D'
BODY = '5.4-three'
STAND, WALK, JUMP = (0, 179), (180, 359), (360, 539)
RED = '#FF8A7E'


ROUND = gait.length('walk')
IDLE_BAR, WALK_BAR = '#5C4A78', '#8C4F8C'          # sections of the Sequencer, as in lesson 5.3


# --- the figure, and two poses mixed into one ---------------------------------------------------

def mixed(standing, walking, q):
    """The joints while q of the walk and 1 - q of the stand are shown; the two seconds are those of the files."""
    a, b = gait.pose('idle', standing % gait.length('idle')), gait.pose('walk', walking % ROUND)
    return {n: tuple(u + (v - u) * q for u, v in zip(a[n], b[n])) for n in a}


def figure(im, x, y, p, size, color=GOLD, dark='#8A7434', knee=None):
    """The body from its right side; (x, y) is the floor under the hip, size = pixels for a centimetre."""
    at = lambda n: (x + p[n][1] * size, y - p[n][2] * size)
    def limb(names, c, w):
        pts = [at(n) for n in names]
        sketch(im, [(pts, c, round(w * size))])
        for a, b in pts:
            circle(im, a, b, w * size / 2, c)
    for side, c in (('_l', dark), ('_r', color)):
        if side == '_r':
            limb(('pelvis', 'spine_02', 'neck_01'), color, 11)
            a, b = at('head')
            circle(im, a + 2 * size, b - 5 * size, 11 * size, color)
        limb(('thigh' + side, 'calf' + side, 'foot' + side, 'ball' + side), c, 7)
        limb(('upperarm' + side, 'lowerarm' + side, 'hand' + side), c, 4.5)
    if knee:
        a, b = at('calf' + knee)
        circle(im, a, b, 15 * size, None, '#FFFFFF', 6)


def weight(t, flips, now_=0.):
    """How much of the walk is shown at t; flips = [(second, walking?, blend time), ...] in order."""
    for k, (at, on, long) in enumerate(flips):
        if t < at:
            break
        end = min(t, flips[k + 1][0]) if k + 1 < len(flips) else t
        step = 1. if not long else (end - at) / long
        now_ = min(1., now_ + step) if on else max(0., now_ - step)
    return now_


def share(im, x, y, w, q):
    """Under a figure: how much of each pose is shown."""
    bar(im, x - w // 2, y, w, q, GOLD)
    for px, name, on in ((x - w // 2, '대기', q < .5), (x + w // 2, '걷기', q >= .5)):
        tx(im, (px, y + 46), name, 38, GOLD if on else SUB, 'mm')


# --- captures put together ------------------------------------------------------------------------

def desk(make, views, marks, steps, more=None, **k):
    """One picture, a camera that goes from view to view, one mark per step. make(j, seconds of the step) -> picture;
    a step without a view is drawn by more(im, t, starts, j, dt) alone."""
    def board(im, t, starts, j, dt):
        if views[j] is None:
            return more(im, t, starts, j, dt)
        pic = make(j, dt)
        cam = camera(pic, views[j], None)
        if j and views[j - 1] and dt < .62:
            cam = between(camera(pic, views[j - 1], None), cam, ramp(dt, 0, .6))
        im.paste(paint(pic, cam))
        return marks[j] and onto(marks[j], cam)
    return dict(board=board, steps=list(steps), **k)


def small(im, x, y, words, size=25, color='#C8C8C8'):
    """Text inside a capture that is larger than the screen."""
    ImageDraw.Draw(im).text((x, y), words, font=font(size), fill=color, anchor='lm')


@functools.cache
def player_window(selected, on):
    """The whole window with the walk in the preview and the settings of the chosen node on the right, twice the size of the capture."""
    im = pic_of('5.4-05').copy()
    im.paste(im.crop((1180, 384, 1412, 448)), (1180, 224))          # the hint of the empty graph
    im.paste(pic_of('5.4-18'), (26, 125))
    im = im.resize((im.width * 2, im.height * 2), LANCZOS)
    if not selected:
        return im
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1256, 958, 1680, 1198), 18, outline='#F5A200', width=7)
    d.rectangle((3176, 412, 3940, 1166), fill='#242424')
    d.rectangle((3176, 412, 3940, 474), fill='#2F2F2F')
    small(im, 3226, 443, 'Settings', 27)
    d.polygon([(3188, 434), (3210, 434), (3199, 450)], '#9A9A9A')
    for i, (name, value) in enumerate((('Sequence', 'Tutorial_Walk_Fwd'), ('Play Rate', '1.0'), ('PlayRateScaleBiasClamp', None), ('Start Position', '0.0'), ('Loop Animation', on))):
        y = 476 + 70 * i
        d.line([(3176, y + 69), (3940, y + 69)], '#1A1A1A', 2), d.line([(3560, y), (3560, y + 69)], '#1A1A1A', 2)
        small(im, 3226, y + 34, name)
        if isinstance(value, bool):
            box(im, (3592, y + 13, 3636, y + 57), '#0F0F0F', 6, '#4A4A4A', 2)
            if value:
                ln(im, [(3601, y + 36), (3611, y + 46), (3628, y + 25)], '#1A8CFF', 6)
        elif value:
            box(im, (3592, y + 9, 3900, y + 61), '#0F0F0F', 8, '#3C3C3C', 2)
            small(im, 3610, y + 35, value)
    return im


@functools.cache
def flag_window(on):
    """The window of 5.4-37 before and after Flag is checked; before it, preview and graph are those of 5.4-36."""
    im = pic_of('5.4-37').copy()
    if on:
        return im
    im.paste(pic_of('5.4-36'), (-9, -11))
    im.paste(im.crop((1953, 918, 1981, 947)), (1953, 756))
    d = ImageDraw.Draw(im)
    d.rectangle((2212, 758, 2237, 784), fill=(36, 36, 36))
    d.rectangle((1728, 1120, 2237, 1194), fill=(26, 26, 26))
    return im


def legs(im, t, starts, j, dt):
    """One second in which the stand becomes the walk."""
    q = max(0., min(1., dt - .2))
    box(im, (560, 24, 1360, 896), '#15191C', 14, LINE, 3)
    figure(im, 940, 742, mixed(t, .45 + dt, q), 3.75)
    share(im, 960, 808, 560, q)
    tx(im, (280, 400), 'Flag', 60, ivory, 'mm')
    tick(im, 420, 400, True, 34)
    tx(im, (1640, 380), f'{q:.1f}초', 110, GOLD, 'mm')
    tx(im, (1640, 480), '두 자세를 섞는 중' if q < 1 else '걷기만 남았다', 44, ivory, 'mm')


# --- the timetable of lesson 5.3 --------------------------------------------------------------------

def timetable(im, t, starts, j, dt):
    """MyLevelSequence2 stands for two seconds and walks for four; a player follows no such table."""
    f = t * 30 % 180
    asked = j >= 3
    play(im, (210, 34, 1710, 456), '5.3-walk', round(t * 60) % 100 if asked else round(f * 2), (0., .3, 1., .8001))
    x0, y0, x1, y1 = 60, 500, 1860, 782
    box(im, (x0, y0, x1, y1), '#15191C', 10, LINE, 3)
    at = lambda k: 560 + 1240 * k / 180
    tx(im, (90, 540), 'MyLevelSequence2', 34, GOLD)
    tx(im, (90, 628), 'Character', 42, ivory), tx(im, (130, 728), '애니메이션', 38, SUB)
    for y in (580, 678):
        ln(im, [(x0 + 2, y), (x1 - 2, y)], LINE, 2)
    ln(im, [(500, y0 + 2), (500, y1 - 2)], LINE, 2)
    for k in (0, 60, 120, 180):
        tx(im, (at(k), 540), f'{k // 30}초', 34, SUB, 'mm')
        ln(im, [(at(k), 580), (at(k), y1 - 4)], LINE, 2)
    for a, b, name, color in ((0, 60, 'Tutorial_Idle', IDLE_BAR), (60, 180, 'Tutorial_Walk_Fwd', WALK_BAR)):
        on = j == 1 and a == 60
        box(im, (at(a) + 2, 690, at(b) - 2, 768), '#2A2530' if asked else color, 8, GOLD if on else '#101820', 6 if on else 2)
        tx(im, (at(a) + 24, 729), name, 36, SUB if asked else ivory)
    if not asked:
        box(im, (at(f) - 4, 580, at(f) + 4, 780), '#FF5A4F', 2), circle(im, at(f), 580, 13, '#FF5A4F')
    if j == 2:
        base.shaft(im, (at(60), 872), (at(60), 786), COLORS['gold'], ramp(dt, .1, .5), 10)
        plate(im, at(60) + 300, 846, '첫발은 2초: 우리가 정했다', GOLD, 40)
    if asked:
        k = int((t - starts[3]) / .75)
        x = at((36, 112, 74, 150)[k % 4])
        down = (t - starts[3]) % .75 < .3
        press(0, x, 628, 'W', down=lambda _: down)(im, 9., [0.], 0)
        tx(im, (x + 70, 628), '?', 60, GOLD, 'mm')
        plate(im, 1180, 846, '이동 키는 언제 눌릴까?', GOLD, 40)


# --- the Add menu -----------------------------------------------------------------------------------

@functools.cache
def add_menu():
    """The menu of 5.4-02 without the row that was chosen there."""
    a = np.asarray(pic_of('5.4-02').crop((0, 185, 300, 460))).astype(float).copy()
    for x0, x1 in ((77, 91), (115, 300)):          # blue to the grey of the menu, white letters stay white
        part = a[28:56, x0:x1]
        a[28:56, x0:x1] = 56 + 199 * np.clip(part[..., :1] / 255, 0, 1)
    for x in (91, 115):          # the thin blue rim of the icon
        a[28:56, x - 1:x + 1] = (40, 40, 40)
    a[28:30, 91:115] = a[54:56, 91:115] = (56, 56, 56)
    return Image.fromarray(a.round().astype('uint8'))


def menu(im, t, starts, j, dt):
    """Folder, Add, the submenu Animation, and the neighbour with nearly the same name."""
    if j == 0:
        pic = pic_of('5.4-02').crop((300, 408, 994, 641))
        im.paste(pic.resize((1804, 606), LANCZOS), (58, 150))
        ImageDraw.Draw(im).rectangle((55, 147, 1864, 758), outline=LINE, width=3)
        return 58 + 112 * 2.6, 150 + 4 * 2.6, 58 + 446 * 2.6, 150 + 32 * 2.6
    if j == 5:
        pic = pic_of('5.4-03')
        im.paste(pic.resize((690, 880), LANCZOS), (615, 17))
        ImageDraw.Draw(im).rectangle((612, 14, 1307, 899), outline=LINE, width=3)
        return 615 + 15 * 1.65, 17 + 145 * 1.65, 615 + 390 * 1.65, 17 + 200 * 1.65
    k, x0, y0 = 3.1, 50, 30
    at = lambda x, y: (x0 + x * k, y0 + (y - 185) * k)
    pic = add_menu()
    im.paste(pic.resize((930, 852), LANCZOS), (x0, y0))
    ImageDraw.Draw(im).rectangle((x0 - 3, y0 - 3, x0 + 932, y0 + 854), outline=LINE, width=3)
    lit_ = at(82, 366) + at(296, 389)
    if j == 1:
        base.marker(im, at(8, 414) + at(77, 438))
        return lit_ if dt > .1 else None
    sub = (1010, 590, 1850, 850)          # the submenu that opens beside the row
    if j in (2, 4):
        ImageDraw.Draw(im).rectangle(at(82, 366) + at(296, 389), outline='#0070E0', width=5)
        box(im, sub, '#383838', 10, '#5A5A5A', 3)
        tx(im, (1050, 640), 'Animation', 40, SUB)
        box(im, (1014, 690, 1846, 790), '#0070E0', 0)
        im.paste(pic_of('5.4-02').crop((91, 187, 115, 212)).resize((77, 80), LANCZOS), (1044, 700))
        tx(im, (1146, 740), 'Animation Blueprint', 52, ivory)
        tx(im, (1050, 822), '·  ·  ·', 34, SUB)
    if j == 2:
        y = at(0, 199)[1]
        ImageDraw.Draw(im).rectangle(at(82, 187) + at(296, 212), outline=GREEN, width=6)
        base.shaft(im, (1110, y), (1000, y), GREEN, 1., 9)
        plate(im, 1120, y, '위 목록에 있는 것도 같다', GREEN, 42, 'lm')
        return sub[0] + 14, 696, sub[2] - 14, 784
    if j == 3:
        a, b, c, d = at(82, 214) + at(296, 240)
        ImageDraw.Draw(im).rectangle((a, b, c, d), outline='#FF5A4F', width=7)
        cross(0, c - 60, (b + d) / 2, 26)(im, 9., [0.], 0)
        plate(im, 1420, (b + d) / 2, '이름은 비슷하지만 다른 것', RED, 44)
    if j == 4:
        n = round(dt * 60)
        play(im, (1180, 40, 1680, 540), BODY, n % 179 if n < 90 else 180 + (n - 90) % 96, (.3, 0., .8625, 1.), GOLD)
        plate(im, 1430, 88, '지금 보일 자세: ' + ('대기' if n < 90 else '걷기'), GOLD, 38)


# --- the blend time tried out -------------------------------------------------------------------------

def trial(im, t, starts, j, dt):
    """Flag goes on and off; on the left the new blend time, on the right the one second of before."""
    s = list(starts) + [1e9] * (7 - len(starts))
    off = s[4] + .35
    first = [(-9., True, 0.), (.9, False, 1.)]
    later = [(s[3] + .3, True), (off, False), (s[4] + 1.9, True), (s[5] + .5, False), (s[6] + .3, True)]
    flips = [f for f in first if f[0] < s[3]] + [(a, on, 1. if a >= s[6] else .3 if a >= s[5] else 0.) for a, on in later]
    slow = [(a, on, 1. if long or a > 0 else long) for a, on, long in flips]
    walk = t - .9 + .87 if t < s[3] else t - off + .87          # at the moment Flag goes off the nearer knee is bent most
    on = [f for f in flips if f[0] <= t][-1][1]
    value = '1.0' if t < s[2] + .7 or t >= s[6] + .2 else '0.0' if t < s[5] + .1 else '0.3'
    p = g.node(im, 50, 60, 660, 'Blend Poses by Bool', [('True Pose', POSE), ('False Pose', POSE), ('True Blend Time', NUMBER), ('False Blend Time', NUMBER), ('Active Value', BOOL)], [('', POSE)], HEAD['pure'])
    for name in ('True Blend Time', 'False Blend Time'):
        x, y = p[name]
        box(im, (x + 370, y - 26, x + 490, y + 26), '#0D1114', 8, GOLD if j in (2, 5, 6) else '#9FB0B8', 5 if j in (2, 5, 6) else 2)
        tx(im, (x + 430, y), value, 38, GOLD if j in (2, 5, 6) else ivory, 'mm')
    box(im, (50, 500, 710, 600), '#22272C', 12, GOLD if j in (0, 3, 4) else '#56656E', 5 if j in (0, 3, 4) else 3)
    tx(im, (90, 550), 'Flag', 48, ivory), tick(im, 640, 550, on, 30)
    hit = j == 2 and dt > 1.9 and dt < 2.5
    box(im, (50, 640, 370, 730), '#4B7E4E' if hit else '#2C4A2E', 12, GREEN, 6 if hit or j == 2 else 3)
    tx(im, (210, 685), '컴파일', 46, ivory, 'mm')
    if j >= 1:
        plate(im, 50, 820, '직접 해 보기', GOLD, 48, 'lm')
    pair = j in (3, 4, 5)
    for x, what, q in (((1060, '0초' if j < 5 else '0.3초', weight(t, flips)), (1610, '1초', weight(t, slow))) if pair else ((1340, '1초' if j != 2 else '0초' if value == '0.0' else '1초', weight(t, flips)),)):
        w = 262 if pair else 320
        box(im, (x - w, 24, x + w, 896), '#15191C', 14, GOLD if what != '1초' else LINE, 4 if what != '1초' else 3)
        tx(im, (x, 76), '블렌드 시간  ' + what, 44, GOLD if what != '1초' else ivory, 'mm')
        figure(im, x - 20, 772, mixed(t, walk, q), 3.45, knee='_r' if j == 4 and off - .1 < t < off + 1.1 else None)
        share(im, x, 822, 2 * w - 130, q)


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
    play(im, (1130, 90, 1850, 780), BODY, 180 + round((s % 1.6) * 60), (.21, 0., .79, 1.), LINE)
    p = g.node(im, 130, 230, 800, 'Tutorial_Walk_Fwd', [], [('', POSE)], HEAD['value'], edge=LINE)
    tx(im, (160, 327), 'Sequence Player', 34, SUB)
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
    """The blend node tried out with its own box: a value written into the graph, which a running game does not change."""
    on = j == 2 or j == 1 and t > starts[1] + .9
    walk = j == 2 and t > starts[2] + .9 or j == 3 and t < starts[3] + 1.2
    a, b = WALK if walk else STAND
    play(im, (1190, 90, 1860, 730), BODY, a + round(t * 60) % ((b - a) if not walk else 96), (.21, 0., .79, 1.), GOLD if walk else LINE)
    tx(im, (1525, 784), '걷기' if walk else '대기', 50, GOLD if walk else ivory, 'mm')
    w = g.node(im, 60, 130, 360, 'Tutorial_Walk_Fwd', [], [('', POSE)], HEAD['value'], edge=GOLD if walk else LINE)
    i = g.node(im, 60, 400, 360, 'Tutorial_Idle', [], [('', POSE)], HEAD['value'], edge=LINE if walk else GOLD)
    m = g.node(im, 590, 190, 480, 'Blend Poses by Bool', [('True Pose', POSE), ('False Pose', POSE), ('Active Value', BOOL)], [('', POSE)], HEAD['pure'])
    g.wire(im, w[''], m['True Pose'], 1., POSE if walk else OFF, 9 if walk else 5)
    g.wire(im, i[''], m['False Pose'], 1., OFF if walk else POSE, 5 if walk else 9)
    x, y = m['Active Value']
    if j < 7 or t < starts[7] + .8:            # a pin with a wire has no box of its own
        tick(im, x + 290, y, on, 24)
    if j == 1:
        base.marker(im, (x - 16, y - 40, x + 340, y + 40))
    if j in (2, 3):
        hit = .5 < t - starts[j] < 1.2
        box(im, (650, 560, 1010, 660), '#2C4A2E' if not hit else '#4B7E4E', 12, GREEN, 6 if hit else 3)
        tx(im, (830, 610), '컴파일', 50, ivory, 'mm')
    if j in (5, 6):
        base.marker(im, (x - 16, y - 40, x + 340, y + 40))
        tx(im, (830, 540), '그래프에 적어 둔 값', 46, GOLD, 'mm')
    if j == 6:
        box(im, (600, 640, 1060, 760), '#22272C', 14, '#56656E', 3)
        tx(im, (830, 700), '실행 중인 게임', 48, ivory, 'mm')
        base.shaft(im, (830, 636), (830, 580), COLORS['red'], 1., 10)
        cross(0, 920, 600, 24)(im, 9., [0.], 0)
    if j >= 7:
        box(im, (180, 640, 480, 740), '#5A2620', 40, BOOL, 5)
        tx(im, (330, 690), 'Flag', 52, ivory, 'mm')
        g.wire(im, (480, 690), m['Active Value'], ramp(t, starts[7] + .2, starts[7] + .8), BOOL, 8)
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
        wide = j < 3                                        # 1, 2: the Details of one placed character; 3, 4: the preview
        box(im, (1010 if wide else 1230, 420, 1830, 760), '#15191C', 14, GOLD if j > 1 else LINE, 5 if j > 1 else 3)
        if wide:
            tx(im, (1040, 462), '레벨에 놓은 캐릭터의 디테일', 38, ivory)
            q = ramp(t, starts[2] + .2, starts[2] + .6) if j == 2 else 0.
            box(im, (1040, 520, 1800, 610), '#2A3136' if q else '#15191C', 8, GOLD if q else LINE, 4 if q else 2)
            if q:
                tx(im, (1070, 565), 'Flag', 44, ivory), tick(im, 1740, 565, t > starts[2] + 1.6, 32)
                tx(im, (1420, 690), '놓은 것마다 따로 준다', 42, GREEN, 'mm')
            else:
                tx(im, (1420, 565), 'Flag 칸이 없다', 42, '#FF7A6E', 'mm')
        else:
            tx(im, (1530, 470), '프리뷰', 46, GOLD, 'mm')
            play(im, (1330, 508, 1730, 733), BODY, 180 + round(t * 60) % 96, (0., 0., 1., 1.), LINE)
            base.shaft(im, (1210, 600), (690, 600), COLORS['green'], ramp(t, starts[3], starts[3] + .6), 10)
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
        arrow_((880, 470), (735, 235), 'sub', '걷다가 뛰려면 하나 더', (962, 180), ramp(t, starts[5] + .3, starts[5] + .9))
    n = 360 + round(s * 60) if j >= 3 else round(t * 60) % 179
    play(im, (1200, 90, 1860, 760), BODY, min(539, n), (.23, 0., .77, 1.), GOLD if air else LINE)


PEOPLE = [('Character', 'item'), ('DirectionalLight', 'item'), ('Landscape', 'item'), ('MyLevelSequence2', 'item'), ('PlayerStart', 'item')]
OUTLINER = '아웃라이너    MyMap3'
WHOLE, RIGHT = (0, 0, 2238, 1237), (1180, 300, 2238, 804)          # views of 5.4-37: the window, and where the Anim Preview Editor begins

SCENES, ZONE = table('5.4', {
'Sequencer (시퀀서)': dict(board=timetable, steps=[
    S(0, '지난 시간의 시간표', 'MyLevelSequence2'), S(1, '걷기 클립', 'Tutorial_Walk_Fwd'), S(2, '첫발을 뗄 시간', '2초'), S(3, '시간표는 플레이어를 모른다'), S(4, '이동 키를 누를 때는?')]),
'Animation Mode (애니메이션 모드)': [
    S(0, '지난 시간의 레벨', 'Outliner', pic=('5.3-walk', 0, 60), over=[dialog(1060, 90, 800, OUTLINER, PEOPLE)]),
    S(1, 'MyLevelSequence2', '아웃라이너', pic=('5.3-walk', 60, 110), over=[dialog(1060, 90, 800, OUTLINER, PEOPLE, mark=3)]),
    S(2, '자동 재생 끄기', 'Auto Play', focus=(18, 34, 240, 58), pic='5.3-16', over=[field((192, 41, 204, 52), '', at=.9), field((424, 36, 446, 56), '', bg='#242424', at=.9)], kind=REMADE),
    S(3, '시퀀서 미리 보기 멈추기', '재생 중이면 이 버튼', focus=(221, 243, 244, 265), pic='5.3-20', view=(0, 60, 440, 267)),
    S(4, '시퀀서가 정한 동작', pic=('5.3-walk', 130, 330), view=(0, 140, 1920, 1054), over=[chip(620, 120, '시퀀서가 정한 동작', 'red', size=46, screen=True)]),
    S(5, '블루프린트가 고를 동작', '둘이 겹치지 않게', pic=('5.3-walk', 0, 110), view=(0, 140, 1920, 1054), over=[chip(620, 120, '시퀀서가 정한 동작  ·  끔', 'sub', size=46, screen=True), chip(1380, 120, '블루프린트가 고를 동작', 'green', size=46, screen=True)]),
    S(6, 'Mesh의 애니메이션 모드', 'Animation Mode', focus=(4, 28, 356, 51), pic='5.4-01'),
    S(7, 'Use Animation Blueprint', '조금 뒤에 고른다', focus=(196, 51, 354, 69), pic='5.4-01')],
'애니메이션 블루프린트 만들기': dict(board=menu, steps=[
    S(0, '새 파일을 둘 폴더', '콘텐츠 브라우저', kind='에디터 안내'), S(2, '추가  →  애니메이션', 'Add  →  Animation', kind=REMADE), S(3, 'Animation Blueprint', '애니메이션 블루프린트', kind=REMADE),
    S(4, 'Blueprint Class가 아니다', kind=REMADE), S(5, '지금 보일 자세를 정하는 블루프린트', kind=REMADE), S(6, '뼈대를 묻는 창', 'Create Animation Blueprint', kind='에디터 안내')]),
'Loop Animation (반복 재생)': desk(lambda j, dt: player_window(j >= 3 or j == 2 and dt > .6, j == 4 and dt > 1.3),
    [(52, 250, 2372, 1354)] * 2 + [(1000, 700, 2560, 1443), (2540, 246, 3944, 914), (3020, 380, 3944, 820)],
    [(60, 332, 992, 1078), (430, 420, 620, 940), (1262, 964, 1674, 1192), (3180, 254, 3938, 830), (3184, 758, 3936, 824)], [
    S(0, '왼쪽 프리뷰', '한 발을 내디딘 자세', kind='에디터 안내'), S(1, '한 번 걷고 멈춘다면', kind='에디터 안내'), S(2, '걷기 노드 선택하기', 'Tutorial_Walk_Fwd', kind=REMADE), S(3, '오른쪽 디테일', 'Details', kind=REMADE), S(4, 'Loop Animation 켜기', '반복 재생', kind=REMADE)]),
'프리뷰에서 걷기': desk(lambda j, dt: flag_window(j > 3 or j == 3 and dt > .6),
    [WHOLE, RIGHT, RIGHT, RIGHT, None, WHOLE, (1180, 733, 2238, 1237)],
    [(1724, 574, 2232, 1192), (1728, 576, 1962, 612), (1730, 617, 1960, 648), (1730, 752, 2200, 790), None, (6, 6, 548, 512), (1728, 1140, 2130, 1188)], [
    S(0, '새로 쓸 칸', '애님 프리뷰 에디터', kind=REMADE, over=[chip(1080, 650, '애님 프리뷰 에디터', size=42, screen=True, at=.5), arrow((1290, 650), (1385, 650), screen=True, at=.5)]), S(1, '오른쪽 아래, 디테일 밑', 'Anim Preview Editor', kind=REMADE, over=[chip(680, 235, '디테일', 'green', size=42, screen=True, at=.6), arrow((780, 235), (965, 235), 'green', screen=True, at=.6), chip(600, 534, '애님 프리뷰 에디터', size=42, screen=True, at=1.2), arrow((812, 534), (965, 534), screen=True, at=1.2)]), S(2, '선택한 인스턴스 편집', 'Edit Selected Instance', kind=REMADE), S(3, 'Flag 켜기', kind=REMADE), S(3, '1초 동안 다리 보기', late=1.45),
    S(4, '지금 미리 보는 캐릭터에만', kind='에디터 안내'), S(5, '저장되는 값이 아니다', 'Changes will not be saved!', kind='에디터 안내')], legs),
'직접 해 보기: 블렌드 시간': dict(board=trial, steps=[
    S(0, 'Flag를 끄면 다시 선다'), S(1, '직접 해 볼 과제'), S(2, '두 블렌드 시간을 0초로', 'True / False Blend Time'), S(3, 'Flag를 켰다 끄기'), S(4, '무릎 보기', '갑자기 펴지는가'), S(5, '0.3초로도'), S(6, '다시 1초로')]),
'머티리얼과 같은 구조': B(two_graphs, text(5, 960, 836, '노드 다루는 법은 이미 배웠다', 44, SUB, until=6), text(6, 960, 836, '무엇을 잇는지만 보면 된다', 48, GOLD))(
    S(0, '3장의 머티리얼 에디터'), S(1, '노드를 만들고 선으로 잇기'), S(2, '맨 끝 노드에 넣기', '여기도 똑같다'), S(3, '끝 노드에 들어가는 것'), S(4, '색이 아니라 자세'), S(5, '이미 배운 것'), S(6, '무엇을 잇는지만')),
'지금은 몰라도 되는 칸': [S(0, '창이 많아 보여도', pic='5.4-05'), S(1, '오늘 쓰는 곳은 세 군데', pic='5.4-05'), S(2, '프리뷰 (Preview)', '결과 보기', focus=(10, 170, 496, 590), pic='5.4-05'), S(3, '애님 그래프 (AnimGraph)', '노드 잇기', focus=(505, 150, 1575, 1030), pic='5.4-05'), S(4, '내 블루프린트 (My Blueprint)', '변수 만들기', focus=(10, 600, 496, 1035), pic='5.4-05'),
    S(5, '나머지 칸은', '이름만 보고 지나가기', pic='5.4-05'), S(6, '필요할 때 하나씩', pic='5.4-05')],
'노드 아래의 작은 막대': B(player)(
    S(0, '재생 노드의 아래쪽'), S(1, '막대와 동그란 점'), S(2, '점의 위치', '동작의 어디쯤인지'), S(3, '끝에서 처음으로 돌아오면'), S(4, '반복하고 있다'), S(5, '끝에서 멈춰 있다면', '반복이 꺼졌다')),
'변수 없이 먼저 시험': B(boxed)(
    S(0, '노드만 시험하기'), S(1, 'Active Value', '옆의 네모를 체크'), S(2, '컴파일', '걷기가 나온다'), S(3, '체크를 풀고 컴파일', '대기로 돌아온다'), S(4, '노드는 잘 동작한다'), S(5, '그래프에 적어 둔 값'), S(6, '게임이 실행 중에는 못 바꾼다'), S(7, '그래서 변수', 'Flag')),
'내 블루프린트가 안 보이면': B(shot(0, (60, 150), 1.1, '5.4-05', {(1, 2): (6, 590, 498, 636)}, (0, 150, 800, 800), until=5), during(2, 5, tabs), window(5, (560, 120, 1360, 700), '창  (Window)', ['콘텐츠 브라우저', '디테일', '내 블루프린트', '컴파일러 결과'], {5: 2}))(
    S(0, '내 블루프린트가 안 보인다면'), S(1, '프리뷰 아래쪽'), S(2, '겹쳐 있는 탭 두 개'), S(3, '포즈 워치 (Pose Watch)', '앞에 나와 있다'), S(4, '내 블루프린트 누르기', 'My Blueprint'), S(5, '창 메뉴에서 다시 켜기', 'Window')),
'눈 모양은 왜 켤까': B(eyes)(
    S(0, '변수 옆의 눈 모양'), S(1, '감긴 눈', '따로 바꿀 칸이 없다'), S(3, '뜬 눈', '놓은 것마다 따로 바꾼다'), S(5, '우리는 프리뷰에서'), S(6, '그래서 떠 있어야 한다'), S(6, '인스턴스 편집 가능', 'Instance Editable', late=1.3), S(7, '눈도 함께 떠진다')),
'밝게 흐르는 선': B(bright)(
    S(0, '가운데 그래프 보기'), S(1, '밝은 선과 동그라미'), S(2, '지금 이 자세가', '이 길로 나간다'), S(3, 'Flag를 끄면', '1초 동안 두 선이'), S(4, '함께 빛나다가', '아래쪽만 남는다'), S(5, '어느 동작인지 헷갈리면'), S(6, '밝은 선을 따라가기')),
'점프를 더한다면': B(states)(
    S(0, '점프를 더하려면?'), S(1, '상태 하나 더'), S(2, '화살표 두 개'), S(3, '발이 떨어지면 점프', '닿으면 대기'), S(4, '대기와 걷기는 그대로'), S(5, '상태가 늘어나도'), S(6, '규칙은 화살표마다 하나')),
})
