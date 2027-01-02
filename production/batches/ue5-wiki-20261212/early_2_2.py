"""Pictures of lesson 2.2: lights, camera, where play begins, sky and fog. Format in early.py, takes in viewport/takes_2_2.py."""
from early import *

KIND = {f'2.2-{n:02d}': '5.4 화면' for n in (1, 2, 3, 4, 9, 10, 11, 12, 13, 16, 17, 18, 19, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34)}
SUN, SKY, FOG, AIR = 'DirectionalLight', 'SkyLight', 'ExponentialHeightFog', 'SkyAtmosphere'


def raw(take, index, low, high, pad=14):
    """around() in the frame's own pixels, for a take shown with pic=."""
    a, b, c, d = around(take, index, low, high, pad)
    return a, b + 83, c, d + 83


def got(name, prop, form='{:.0f}'):
    return lambda s: form.format(s['values'][name][prop])


def tilt(s):
    return f"{-s['values'][SUN]['rot'][0]:.0f}°"


def heading(s):
    return f"{s['values'][SUN]['rot'][1] % 360:.0f}°"


def panel(title, *rows, at=-1, x=1290, y=60, w=570):
    return values(x, y, title, list(rows), w, at)


# --- where a lamp reaches, drawn in the level the way the editor outlines a chosen light ---------------

def circle_on(center, radius, side, up, n=96):
    return [tuple(c + radius * (math.cos(k * 2 * math.pi / n) * a + math.sin(k * 2 * math.pi / n) * b) for c, a, b in zip(center, side, up)) for k in range(n + 1)]


def reach(color='gold', name='Lamp'):
    """The attenuation radius of a point light: where its sphere meets the floor, and the outline of the sphere."""
    def lines(s):
        at, far = s['values'][name]['loc'], s['values'][name]['AttenuationRadius']
        out = []
        away = [e - c for e, c in zip(s['eye'], at)]
        d = math.hypot(*away)
        if d > far * 1.08:          # the outline only from outside
            n = [v / d for v in away]
            flat = math.hypot(n[0], n[1])
            side = (-n[1] / flat, n[0] / flat, 0.)
            up = (-n[2] * side[1], n[2] * side[0], n[0] * side[1] - n[1] * side[0])
            out.append((circle_on([c + v * far * far / d for c, v in zip(at, n)], far * math.sqrt(1 - far * far / d / d), side, up), 'white', 2.2))
        if far > at[2]:
            out.append((circle_on((at[0], at[1], 1.), math.sqrt(far * far - at[2] * at[2]), (1, 0, 0), (0, 1, 0)), color, 5))
        return out
    return lines


def cones(**widths):
    """The two cones of the spot light down to the floor; inner= and outer= are the line widths."""
    def lines(s):
        v = s['values']['Spot']
        at, (pitch, yaw) = v['loc'], (math.radians(a) for a in v['rot'][:2])
        axis = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
        side = (-math.sin(yaw), math.cos(yaw), 0.)
        up = (axis[1] * side[2] - axis[2] * side[1], axis[2] * side[0] - axis[0] * side[2], axis[0] * side[1] - axis[1] * side[0])
        out = []
        for key, color in (('outer', 'gold'), ('inner', 'blue')):
            if not widths.get(key):
                continue
            open_ = math.radians(v['OuterConeAngle' if key == 'outer' else 'InnerConeAngle'])
            ring = []
            for k in range(97):
                a = k * 2 * math.pi / 96
                ray = [math.cos(open_) * n + math.sin(open_) * (math.cos(a) * p + math.sin(a) * q) for n, p, q in zip(axis, side, up)]
                ring.append(tuple(c + r * (at[2] - 1.) / -ray[2] for c, r in zip(at, ray)) if ray[2] < -.05 else None)
            shown = [(seen(s, p), p) for p in ring if p]
            shown = [(q[0], p) for q, p in shown if q]
            out.append((ring, color, widths[key]))
            if shown:
                out += [([at, end(shown, key=lambda e: e[0])[1]], color, widths[key] * .6) for end in (min, max)]
        return out
    return lines


def word(text, x=300, color='gold', at=-1, y=90):
    return chip(x, y, text, color, at, 42, True)


# --- boards -------------------------------------------------------------------------------------

FULL, WIDE = (0, 0, 1920, 914), (0., 83 / 1080, 1., 997 / 1080)
LEFT, RIGHT = (50, 100, 940, 700), (980, 100, 1870, 700)
TALL = (.0, .0, 1., 1.)


def under(im, rect, title, note='', lit=False):
    x = (rect[0] + rect[2]) / 2
    base.fit_text(im, x, rect[3] + 46, title, 40, rect[2] - rect[0], GOLD if lit else ivory, 'mm')
    if note:
        base.fit_text(im, x, rect[3] + 106, note, 32, rect[2] - rect[0], SUB, 'mm')


def gone(im, t, starts, j, dt):
    if j < 2:
        a, b = ((0, 149), (150, 329))[j]
        play(im, FULL, '2.2-wrong', min(b, a + round(dt * 60)), WIDE)
        return
    crop = (.083, 0., .917, 1.)
    for rect, at, title, on in ((LEFT, 149, '방금까지 보던 화면', False), (RIGHT, 329, '플레이했더니 나온 화면', True)):
        play(im, rect, '2.2-wrong', at, crop, GOLD if on else LINE)
        under(im, rect, title, lit=on)


def today(im, t, starts, j, dt):
    cards(im, t, starts, [(1, '빛', '햇빛, 하늘빛, 전구, 무대 조명', ('2.2-point', 340), (200, 60, 1720, 1020)), (2, '카메라와 시작하는 자리', '플레이할 때 보이는 화면', ('2.2-start', 60), None),
                          (3, '하늘과 안개', '시간과 거리', ('2.2-dusk', 460), None)], top=130)
    if j == 0:
        tx(im, (960, 420), '2.2  레벨을 구성하는 부품', 66, GOLD, 'mm')


def four(im, t, starts, j, dt):
    cards(im, t, starts, [(1, '디렉셔널', '햇빛', ('2.2-sunlow', 230), (300, 120, 1620, 960)), (1, '포인트', '전구', ('2.2-point', 340), (300, 120, 1620, 960)),
                          (2, '스포트', '무대 조명', ('2.2-cone', 100), (300, 120, 1620, 960)), (3, '스카이', '하늘에서 오는 빛', ('2.2-shade', 60), (300, 120, 1620, 960))], top=190, wait=True)
    tx(im, (960, 100), '빛은 퍼지는 모양을 보고 고른다', 50, GOLD, 'mm')


def lens(im, t, starts, j, dt, parts, rows, marks=()):
    """The camera actor from outside and what it sees, both at the same moment."""
    a, b = parts[j]
    at = min(b, a + round(dt * 60))
    crop = (.0, .0, 1., 600 / 890 * 1920 / 1080)
    play(im, LEFT, '2.2-outside', at, (.06, .02, .86, .02 + .8 * 600 / 890 * 1920 / 1080), LINE)
    play(im, (980, 100, 1870, 601), '2.2-inside', at, TALL, GOLD)
    under(im, LEFT, '레벨에 놓은 카메라', '밖에서 본 모습')
    draw_values(im, values(980, 640, '카메라 액터  디테일', rows, 890), states_of('2.2-inside')[at])
    base.fit_text(im, 1000, 66, '카메라가 보는 화면', 36, 860, GOLD)
    for step, text in marks:
        if step == j:
            box(im, (70, 118, 70 + round(font(40).getlength(text)) + 52, 190), INK, 10, GOLD, 3)
            tx(im, (96, 154), text, 40, ivory)


CAM = [('위치  X  Y  Z', place('Cam')), ('회전  Z', lambda s: f"{s['values']['Cam']['rot'][1]:.0f}°"), ('필드 오브 뷰', lambda s: f"{s['values']['Cam']['FieldOfView']:.0f}")]


def frame_it(im, t, starts, j, dt):
    lens(im, t, starts, j, dt, [(40, 155), (156, 323), (323, 323), (323, 323)], CAM[:2], [(0, 'W  ·  이동'), (1, 'E  ·  회전')])
    if j == 3:
        base.marker(im, (984, 712, 1866, 846))


def narrow(im, t, starts, j, dt):
    lens(im, t, starts, j, dt, [(300, 323), (324, 455), (456, 551), (551, 551)], CAM[:1] + CAM[2:])
    if j in (1, 3):
        base.marker(im, (984, 778, 1866, 846) if j == 1 else (984, 712, 1866, 780))


def checks(im, t, starts, j, dt):
    if j < 2:
        play(im, FULL, '2.2-wrong', 329, WIDE)
        r = 470, 330, 1450, 560
        box(im, r, INK, 16, RED if j == 0 else GOLD, 5)
        tx(im, (960, 404), '테이블이 안 보인다' if j == 0 else '테이블을 옮기지 않는다', 58, ivory, 'mm')
        tx(im, (960, 494), '물건이 사라졌을까?' if j == 0 else '바뀐 것은 보는 자리다', 40, SUB, 'mm')
        return
    tx(im, (960, 84), '이 순서로 확인하기', 50, GOLD, 'mm')
    cards(im, t, starts, [(2, '①  플레이 메뉴', '시작하는 곳', '2.2-26', (112, 340, 390, 420)), (2, '②  플레이어 스타트', '자리와 방향', ('2.2-start', 100), (500, 380, 1200, 860)),
                          (3, '③  카메라 액터', '플레이어 자동 활성화', '2.2-27', (0, 288, 330, 362))], top=170)


def scatter(im, t, starts, j, dt):
    """Sunlight through a thin and a thick piece of air."""
    d = ImageDraw.Draw(im)
    ground_y, top_y = 690, 330
    d.rectangle((0, top_y, 1100, ground_y), fill='#14304A')
    d.rectangle((0, ground_y, 1100, 890), fill='#3B4A3C')
    tx(im, (40, top_y + 34), '공기', 34, '#A9D4F5')
    tx(im, (40, ground_y + 44), '땅', 34, '#C9D8C4')
    eye_at = 560, ground_y - 4
    low = j == 2 or j == 3
    source = (560, 110) if not low else (70, 560)
    box(im, (eye_at[0] - 14, eye_at[1] - 56, eye_at[0] + 14, eye_at[1]), '#F3F5F4', 12)
    tx(im, (eye_at[0] + 34, eye_at[1] - 30), '보는 사람', 32, ivory)
    circle(im, *source, 46, '#FFE39A' if not low else '#FF9A5A', ivory, 3)
    tx(im, (source[0] + 64, source[1]) if not low else (source[0] + 100, source[1] - 134), '낮의 해' if not low else '낮아진 해', 36, ivory)
    q = ramp(dt, .1, 1.3)
    a = source[0] + (0 if not low else 48), source[1] + (48 if not low else 0)
    b = (560, ground_y - 66) if not low else (540, ground_y - 40)
    n = 60
    for i in range(int(n * q)):
        p, r = i / n, (i + 1) / n
        x0, y0 = a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p
        x1, y1 = a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r
        inside = y0 > top_y
        share = 0 if not inside else (p if low else .35 * p)
        color = tuple(round(u + (v - u) * min(1, share * 1.25)) for u, v in zip((255, 255, 255), (255, 118, 70)))
        d.line((x0, y0, x1, y1), fill=color, width=13)
        if inside and i % 4 == 0 and (not low or p < .75):
            for k, side in enumerate((-1, 1)):
                reach = 70 + 46 * ((i * 7 + k * 5) % 5) / 4
                ang = math.radians((i * 47 + k * 90) % 70 - 35)
                dx, dy = (side * math.cos(ang), math.sin(ang)) if not low else (math.sin(ang), side * math.cos(ang))
                g = ramp(dt, .3 + p, .8 + p)
                d.line((x0, y0, x0 + dx * reach * g, y0 + dy * reach * g), fill='#5DB2FF', width=5)
    if j == 0:
        base.fit_text(im, 1160, 250, '햇빛은 공기를 지나며 흩어진다', 42, 700, GOLD)
        base.fit_text(im, 1160, 330, '파란빛이 가장 잘 흩어진다', 36, 700, '#8FC9FF')
        return
    keep = (1150, 60, 1870, 520)
    if j < 3:
        play(im, keep, '2.2-dusk', 40 if j == 1 else 460, (.1, .02, .9, .02 + .8 * 460 / 720 * 1920 / 1080), GOLD)
        base.fit_text(im, 1510, 580, '낮  ·  흩어진 파란빛이 하늘을 채운다' if j == 1 else '해 질 무렵  ·  붉은빛이 남는다', 38, 730, GOLD if j == 1 else '#FFA070', 'mm')
        base.fit_text(im, 1510, 645, '공기를 짧게 지난다' if j == 1 else '공기를 길게 지나 파란빛이 먼저 사라진다', 33, 730, SUB, 'mm')
        return
    for k, (at, name) in enumerate(((40, '낮'), (460, '해 질 무렵'))):
        r = (1150, 60 + 330 * k, 1870, 340 + 330 * k)
        play(im, r, '2.2-dusk', at, (.1, .1, .9, .1 + .8 * 280 / 720 * 1920 / 1080), LINE)
        box(im, (1166, r[1] + 14, 1166 + round(font(34).getlength(name)) + 40, r[1] + 68), INK, 10)
        tx(im, (1186, r[1] + 41), name, 34, ivory)
    base.fit_text(im, 1510, 740, '스카이 애트머스피어 (Sky Atmosphere)', 38, 730, GOLD, 'mm')
    base.fit_text(im, 1510, 805, '흩어지는 정도를 계산하는 액터', 33, 730, SUB, 'mm')


def notes(im, t, starts, j, dt):
    many = j < 2
    tx(im, (960, 84), '한꺼번에 바꾸면' if many else '하나씩 바꾸면', 50, RED if many else GREEN, 'mm')
    names = (('Fog Density', '0.02', '0.10'), ('Fog Height Falloff', '0.2', '1.5'), ('Start Distance', '0', '1000'))
    for i, (name, was, now_is) in enumerate(names):
        y = 170 + 150 * i
        touched = many or (j == 3 and i == 0)
        box(im, (160, y, 1240, y + 126), PANEL, 14, (RED if many else GREEN) if touched else LINE, 4 if touched else 2)
        base.fit_text(im, 200, y + 63, name, 40, 460, ivory)
        tx(im, (780, y + 63), was, 42, GOLD if j == 2 else SUB, 'mm')
        if touched:
            tx(im, (900, y + 63), '→', 42, SUB, 'mm')
            tx(im, (1040, y + 63), now_is, 42, ivory, 'mm')
    box(im, (1300, 170, 1780, 596), INK, 16, RED if many else GREEN, 4)
    lines = ('무엇 때문에', '달라졌을까?') if many else ('처음 값을', '적어 두기') if j == 2 else ('하나만 바꾸고', '다시 돌려놓기')
    if j != 0:
        for k, s in enumerate(lines):
            tx(im, (1540, 340 + 84 * k), s, 50, ivory, 'mm')
    tx(im, (780, 660), '처음 값', 34, GOLD if j == 2 else SUB, 'mm')


def practice(im, t, starts, j, dt):
    big = (50, 60, 1070, 760)
    play(im, big, '2.2-plan', 20, (.12, .04, .88, .04 + .76 * 700 / 1020 * 1920 / 1080), LINE)
    under(im, big, '플레이어 스타트는 왼쪽, 카메라는 오른쪽')
    for k, (at, name, step) in enumerate(((10, '플레이어 스타트에서 본 화면', 0), (40, '카메라로 본 화면', 1))):
        if j < 2 and step != j and step > j:
            continue
        r = (1130, 60 + 415 * k, 1870, 410 + 415 * k)
        play(im, r, '2.2-sides', at, (.04, .06, .96, .06 + .92 * 350 / 740 * 1920 / 1080), GOLD if j == step or j == 2 else LINE)
        w = round(font(32).getlength(name)) + 40
        box(im, (r[0] + 12, r[1] + 12, r[0] + 12 + w, r[1] + 64), INK, 10)
        tx(im, (r[0] + 32, r[1] + 38), name, 32, ivory)
    if j == 3:
        r = 270, 510, 850, 730
        box(im, r, INK, 16, GOLD, 5)
        tx(im, (560, 580), '플레이어 자동 활성화', 42, ivory, 'mm')
        tx(im, (560, 660), 'Player 0   →   Disabled', 42, GOLD, 'mm')
    if j == 4:          # after the check it stays off, or every later play is locked to this camera
        r = 210, 470, 910, 740
        box(im, r, INK, 16, GREEN, 5)
        tx(im, (560, 530), '플레이어 자동 활성화', 40, SUB, 'mm')
        tx(im, (560, 605), '확인한 뒤에도  Disabled', 46, ivory, 'mm')
        tx(im, (560, 682), '다음에 다시 돌아다닐 수 있다', 36, GREEN, 'mm')


def recap(im, t, starts, j, dt):
    if j == 3:
        cards(im, t, starts, [(3, '2.3  퀵셀 브리지와 마켓플레이스, Fab과 게임 패키징', '남이 만든 물건으로 레벨 채우기', '2.3-11', None)], size=(1000, 560), top=80)
        return
    cards(im, t, starts, [((0, 2), '작업하던 시점', '마우스로 움직이며 보는 화면', ('2.2-working', 100), None), ((0, 2), '시작하는 자리', '플레이어 스타트', ('2.2-start', 60), None),
                          ((1, 2), '놓아둔 카메라', '카메라 액터  ·  Player 0', ('2.2-inside', 300), None)], top=150)
    if j == 2:
        tx(im, (960, 84), '플레이할 때 무엇으로 볼지는 우리가 정한다', 48, GOLD, 'mm')


# --- scenes -------------------------------------------------------------------------------------

PLACE = ('위치  X  Y  Z', place(SUN))
SHADOW = around('2.2-sunmove', 200, (-120, 20, 0), (60, 175, 2), 8)
LIST = (0, 150, 473, 375)
MENU = (0, 300, 525, 550)
WHERE = (0, 322, 390, 508)
PC = field((178, 259, 304, 281), '내 컴퓨터', '#383838', '#EDEDED', at=-1, pad=3, size=38)          # the wiki's capture shows a computer's name
AUTO = (0, 262, 449, 476)
PLAYED = (0, 40, 927, 481)
KEYS = [key(300, 110, 'W', .1), key(200, 210, 'A', .1), key(300, 210, 'S', .1), key(400, 210, 'D', .1)]
KEPT = [key(300, 110, 'W', -1), key(200, 210, 'A', -1), key(300, 210, 'S', -1), key(400, 210, 'D', -1)]


# --- boards of the longer lesson (2026-12-26) ---------------------------------------------------

def push(im, t, starts, j, dt):
    """The signpost in the level on the left, what play shows from it on the right, the same moment."""
    k = round(t * 60) if j == 0 else 0
    at = [0, 60 + min(119, round(dt * 60)), 131 + min(48, round(dt * 60)), 180 + min(60, round(dt * 60)), 240 + min(83, round(dt * 60))][j]
    play(im, LEFT, '2.2-pushed', at, (.1, .02, .9, .02 + .8 * 600 / 890 * 1920 / 1080), LINE)
    play(im, RIGHT, '2.2-pushed-in', at, (.1, .035, .9, .035 + .8 * 600 / 890 * 1920 / 1080), GOLD)
    under(im, LEFT, '플레이어 스타트', ('처음 자리', '뒤로 4미터', '뒤로 4미터', '옆으로 돌리기', '옆으로 돌리기')[j], j in (0, 1, 3))
    under(im, RIGHT, '플레이하면 처음 보이는 화면', ('', '', '테이블이 작아진다', '', '테이블이 화면 끝에')[j], j in (2, 4))


def shelf(im, t, starts, j, dt):
    """What to remember now, and what can wait."""
    if j in (0, 1, 2):
        names = ('강도', '라이트 컬러', '강도 스케일', '어테뉴에이션 반경', '내부 원뿔 각도', '외부 원뿔 각도', '필드 오브 뷰', '플레이어 자동 활성화', '레일리 스캐터링', '미에 스캐터링', 'Fog Density', 'Fog Height Falloff',
                 'Start Distance', 'Volumetric Fog', 'Real Time Capture', 'Fog Inscattering Color', '그림자 해상도', '볼류메트릭 그림자', '간접광 강도', '온도', '소스 반경', '소프트 소스 반경', '라이팅 채널', '최대 드로 거리')
        n = min(len(names), int(t / .12) + 1)
        for i, name in enumerate(names[:n]):
            x, y = 80 + (i % 4) * 445, 70 + (i // 4) * 134
            box(im, (x, y, x + 425, y + 112), PANEL, 12, LINE, 2)
            base.fit_text(im, x + 212, y + 56, name, 38, 390, ivory if j < 2 else SUB, 'mm')
        if j:
            r = (460, 340, 1460, 560)
            box(im, r, INK, 18, RED, 5)
            tx(im, (960, 450), '전부 익힌 다음에 시작하면?' if j == 1 else '시작도 하기 전에 지친다', 60, ivory, 'mm')
        return
    rows(im, t, starts, [(3, '지금은', '무엇이 어떤 느낌을 내는지'), (4, '만들 때는', '필요한 것 하나를 찾아서 바꿔 보기'), (5, '그러다 보면', '자연스럽게 손에 익는다')], title='이렇게 익히기', top=210, height=150)


def three(im, t, starts, j, dt):
    items = [(1, '낮', '햇빛', ('2.2-evening', 20), (300, 90, 1620, 900)), (1.4, '저녁', '낮은 해  ·  전구  ·  안개', ('2.2-evening', 400), (300, 90, 1620, 900)), (1.8, '밤', '푸른 달빛  ·  전구', ('2.2-evening', 480), (300, 90, 1620, 900))]
    if j == 0:
        tx(im, (960, 430), '같은 방을 세 가지로', 84, GOLD, 'mm')
        return
    lines = {3: '가구는 그대로  ·  햇빛, 전구, 안개만', 4: '카메라는 한 자리에', 5: '카메라는 한 자리에'}
    cards(im, t, starts, [((1, 2, 3, 4, 5), *item[1:]) for item in items], top=170)
    tx(im, (960, 96), lines.get(j, '낮, 저녁, 밤'), 48, GOLD, 'mm')


def rgb(name='Color'):
    return lambda s: '  '.join(str(v) for v in s['values'][name]['rgb'])


SUNLINE = lambda at=-1: panel('디렉셔널 라이트', (('라이트 컬러  R G B', 'gold'), rgb()), at=at)


# --- after the review of 2026-12-31: the names the Details panel uses, and where the fog begins ------

def angles(at=-1):
    """The two cone angles of the spot light under their names in Details, each in the colour of its cone on screen."""
    return panel('스포트 라이트', (('내부 원뿔 각도 (Inner Cone Angle)', 'blue'), got('Spot', 'InnerConeAngle', '{:.0f}°')),
                 (('외부 원뿔 각도 (Outer Cone Angle)', 'gold'), got('Spot', 'OuterConeAngle', '{:.0f}°')), at=at, x=1150, w=710)


FOGS = lambda lit, at=-1: panel('안개', *(((name, 'gold') if i == lit else name, got(FOG, prop, form)) for i, (name, prop, form) in enumerate(
    (('Fog Density', 'FogDensity', '{:.3f}'), ('Fog Height Falloff', 'FogHeightFalloff', '{:.2f}')))), at=at, w=600, x=1260)
PINK = lambda at=-1: panel('스카이 애트머스피어', (('Rayleigh Scattering', 'gold'), '분홍'), at=at)
MIE = lambda at=-1: panel('스카이 애트머스피어', (('Mie Scattering Scale', 'gold'), got(AIR, 'MieScatteringScale', '{:.3f}')), at=at)
LEAN = ('회전  Y  (해의 높이)', lambda s: f"{s['values'][SUN]['rot'][0]:.0f}°")          # the number the Details panel shows: Rotation Y is the pitch, with its sign
SKYROWS = (925, 330, 1376, 545)          # 2.2-32: Atmosphere - Rayleigh down to Mie Scattering
LOWFOG = (1525, 388, 1885, 462)          # 2.2-falloff from frame 359: the haze that is left along the horizon

# 2.2-clear never moves its camera: what stands in front of the floor, in the frame's own pixels
HIDES = [[(359, 12), (443, 12), (479, 50), (493, 758), (461, 793), (377, 793)], [(1401, 97), (1439, 43), (1513, 47), (1498, 776), (1423, 774), (1390, 744)],
         [(393, 1080), (407, 987), (420, 927), (437, 873), (453, 820), (470, 777), (487, 761), (607, 746), (634, 748), (651, 757), (673, 800), (693, 860), (710, 907), (727, 967), (743, 1020), (750, 1080)]]
SIDE = (980, 100, 1870, 580)
PER_M, EYE_X, FLOOR_Y = 46, 1100, 500


def tag(im, x, y, text, size=30, color=GOLD):
    w = round(font(size).getlength(text)) + 36
    x = min(SIDE[2] - 12 - w / 2, max(SIDE[0] + 12 + w / 2, x))
    box(im, (round(x - w / 2), y - size + 2, round(x + w / 2), y + size - 2), INK, 10, color, 3)
    tx(im, (x, y), text, size, ivory, 'mm')


def begins(im, t, starts, j, dt):
    """Start Distance at one moment, twice: the level with the place where the fog begins drawn on its floor, and the same seen from the side."""
    at = 0 if j == 0 else min(251, 96 + round((t - starts[1]) * 60))
    state = states_of('2.2-clear')[at]
    far, eye = state['values'][FOG]['StartDistance'], state['eye']
    done = j == 2 and at == 251
    # left: the take, 80 % of its width
    wide = round((LEFT[2] - LEFT[0]) / .8)
    tall = round(1080 * wide / 1920)
    play(im, LEFT, '2.2-clear', at, (.1, .02, .9, .02 + .8 * 600 / 890 * 1920 / 1080), LINE)
    if far > eye[2] + 20:
        reach_ = math.sqrt(far * far - eye[2] * eye[2])          # the fog begins on a ball around the camera; this is where the ball meets the floor
        mask = Image.new('L', (1920, 1080), 0)
        d, run = ImageDraw.Draw(mask), []
        for p in circle_on((eye[0], eye[1], 1.), reach_, (1, 0, 0), (0, 1, 0), 480) + [None]:
            xy = p and seen(state, p)
            if xy and abs(xy[0]) < 9000 and abs(xy[1]) < 9000:
                run.append(xy)
                continue
            if len(run) > 1:
                d.line(run, fill=255, width=10, joint='curve')
            run = []
        for shape in HIDES:
            d.polygon(shape, fill=0)
        mask = mask.resize((wide, tall), LANCZOS).crop((round(.1 * wide), round(.02 * tall), round(.1 * wide) + LEFT[2] - LEFT[0], round(.02 * tall) + LEFT[3] - LEFT[1]))
        im.paste(Image.new('RGB', mask.size, GOLD), LEFT[:2], mask)
    base.fit_text(im, LEFT[0] + 4, 62, '레벨에서 본 모습', 36, 860, ivory)
    under(im, LEFT, ('눈앞에서부터 안개', '금색 선부터 안개', '금색 선부터 안개')[j], ('Start Distance 0', '선이 카메라에서 멀어진다', '선 안쪽에는 안개가 없다' if done else '선이 카메라에서 멀어진다')[j], j > 0)
    # right: from the side, 46 pixels a metre
    a, b, c, e = SIDE
    d = ImageDraw.Draw(im)
    d.rectangle((a, b, c, FLOOR_Y), fill='#14304A')
    d.rectangle((a, FLOOR_Y, c, e), fill='#27323A')
    for metres in (6.7, 14.2):          # the first two pairs of pillars of the take, 5 m high
        x = EYE_X + round(metres * PER_M)
        d.rectangle((x, FLOOR_Y - 5 * PER_M, x + 23, FLOOR_Y), fill='#E8E3DD')
    x = EYE_X + round(2.6 * PER_M)          # the chair, its back towards the camera
    d.rounded_rectangle((x - 4, FLOOR_Y - 52, x + 8, FLOOR_Y - 6), 5, fill='#F0A83C', outline='#C9CED1', width=2)
    d.rounded_rectangle((x + 4, FLOOR_Y - 28, x + 40, FLOOR_Y - 16), 5, fill='#F0A83C', outline='#C9CED1', width=2)
    d.line((x + 8, FLOOR_Y - 16, x + 2, FLOOR_Y), fill='#C9CED1', width=4)
    d.line((x + 34, FLOOR_Y - 16, x + 40, FLOOR_Y), fill='#C9CED1', width=4)
    edge = EYE_X + round(far / 100 * PER_M)          # the fog: nothing before the edge, thicker the farther behind it
    if edge < c:
        row = Image.new('L', (c - edge, 1))
        row.putdata([round(215 * (1 - math.exp(-(i / PER_M + .35) / 5.5))) for i in range(c - edge)])
        im.paste(Image.new('RGB', (c - edge, FLOOR_Y - b), '#C6D4E6'), (edge, b), row.resize((c - edge, FLOOR_Y - b)))
    d = ImageDraw.Draw(im)
    d.rectangle((a - 3, b - 3, c + 2, e + 2), outline=GOLD if j else LINE, width=3)
    lens_y = FLOOR_Y - round(eye[2] / 100 * PER_M)
    d.rounded_rectangle((EYE_X - 52, lens_y - 17, EYE_X - 12, lens_y + 17), 5, fill='#F3F5F4', outline='#22313A', width=2)
    d.polygon([(EYE_X - 12, lens_y - 7), (EYE_X, lens_y - 15), (EYE_X, lens_y + 15), (EYE_X - 12, lens_y + 7)], fill='#F3F5F4', outline='#22313A')
    tx(im, (EYE_X - 10, lens_y - 44), '카메라', 28, ivory, 'rm')
    tx(im, (EYE_X + round(2.6 * PER_M) + 18, FLOOR_Y - 78), '의자', 28, ivory, 'mm')
    for k in range(FLOOR_Y, b + 60, -22):
        d.line((edge, k, edge, k - 12), fill=GOLD, width=4)
    tag(im, edge, b + 40, '여기부터 안개')
    if edge - EYE_X > 40:
        y = FLOOR_Y + 58
        base.shaft(im, (EYE_X, y), (edge, y), GOLD, 1, 5)
        d = ImageDraw.Draw(im)
        d.line((EYE_X, y - 12, EYE_X, y + 12), fill=GOLD, width=4)
    if done:
        tx(im, ((EYE_X + edge) / 2, FLOOR_Y + 26), '1000  =  10미터', 30, GOLD, 'mm')
    base.fit_text(im, a + 4, 62, '옆에서 본 그림', 36, 860, ivory)
    draw_values(im, values(a, 640, '익스포넨셜 하이트 포그  디테일', [(('Start Distance', 'gold') if j else 'Start Distance', got(FOG, 'StartDistance'))], c - a), state)


ORDER = [
('2.2 레벨을 구성하는 부품', [dict(board=gone, steps=[S(0, '테이블과 조명을 맞춘 뒤'), S(1, '플레이를 누르면'), S(2, '보던 화면은 어디로 갔을까')]), dict(board=today, steps=[S(0, '2.2 레벨을 구성하는 부품'), S(1, '빛'), S(2, '카메라와 시작하는 자리'), S(3, '하늘과 안개')])]),
('레벨에 이미 있는 빛', [dict(take='2.2-cube', track=[(0, 30), (30, 100), (100, 149), (150, 269)], steps=[
        S(0, '지난 시간의 큐브'), S(1, '밝은 쪽과 어두운 쪽', over=[chip(*spot('2.2-cube', 90, (-50, -10, 60)), '밝은 쪽', 'gold', .1, 38, True), chip(*spot('2.2-cube', 90, (0, -50, 40)), '어두운 쪽', 'blue', .9, 38, True)]),
        S(2, '전등을 단 적이 없는데'), S(3, '미리 놓여 있던 빛', over=[chip(*spot('2.2-cube', 200, (-30, 95, 262)), '햇빛', 'gold', .2, 36, True), chip(*spot('2.2-cube', 200, (150, 60, 262)), '하늘빛', 'blue', .6, 36, True)])]), [S(0, '아웃라이너에서 Light 검색', 'Lighting 폴더', (55, 160, 465, 186), view=LIST), S(1, '디렉셔널 라이트 (Directional Light)', '햇빛 역할', (78, 209, 465, 235), view=LIST),
        S(2, '스카이 라이트 (Sky Light)', '하늘에서 오는 빛', (78, 284, 465, 310), view=LIST)], dict(board=four, steps=[S(0, '빛의 네 종류'), S(1, '디렉셔널, 포인트', '햇빛, 전구'), S(2, '스포트', '무대 조명'), S(3, '스카이', '하늘에서 오는 빛')])]),
('햇빛', [dict(take='2.2-sunmove', track=[(0, 185), (186, 233), (234, 329), (329, 359)], steps=[
        S(0, '디렉셔널 라이트를 옮기면', over=[panel('디렉셔널 라이트', PLACE, at=.1)]), S(1, '그림자는 그대로', focus=SHADOW, over=[panel('디렉셔널 라이트', PLACE)]),
        S(2, '아주 멀리서 오는 빛', '해처럼', over=[panel('디렉셔널 라이트', PLACE)]), S(3, '어디에 놓든 상관없다', over=[panel('디렉셔널 라이트', PLACE)])]), dict(take='2.2-sunturn', track=[(0, 60), (60, 269), (270, 425)], steps=[
        S(0, '이번에는 돌리면', over=[panel('디렉셔널 라이트', PLACE, ('회전  Z', heading), at=.1)]), S(1, '그림자가 옮겨 간다', over=[panel('디렉셔널 라이트', PLACE, ('회전  Z', heading))]),
        S(2, '자리가 아니라 방향', over=[panel('디렉셔널 라이트', PLACE, (('회전  Z', 'gold'), heading))])]), dict(take='2.2-sunlow', track=[(62, 200), (262, 352), (353, 436), (438, 641)], steps=[
        S(0, '눕히면 긴 그림자', over=[panel('디렉셔널 라이트', LEAN, at=.1)]), S(1, '세우면 짧은 그림자', over=[panel('디렉셔널 라이트', LEAN)]),
        S(2, '해 질 무렵', over=[panel('디렉셔널 라이트', LEAN)]), S(3, '물건은 그대로, 빛만 눕히기', over=[panel('디렉셔널 라이트', LEAN)])]), [S(0, '강도 (Intensity)', '디테일  →  라이트', (232, 30, 392, 60)),
        S(1, '강도만 올리면', pic=('2.2-sunpower', 30, 200), over=[panel('디렉셔널 라이트', ('강도', got(SUN, 'Intensity', '{:.1f} lux')), at=.1)]),
        S(2, '빛을 받는 쪽만 밝아진다', pic=('2.2-sunpower', 201, 287), over=[panel('디렉셔널 라이트', ('강도', got(SUN, 'Intensity', '{:.1f} lux')))])],
    dict(take='2.2-suncolor', track=[(0, 40), (40, 59), (60, 200), (216, 360), (383, 491)], steps=[
        S(0, '빛에도 색이 있다', '', over=[SUNLINE(.1)]), S(1, '라이트 컬러 (Light Color)', '디테일  →  라이트', over=[SUNLINE()]), S(2, '주황을 고르면', '저녁', over=[SUNLINE()]), S(3, '파랑을 고르면', '달밤', over=[SUNLINE()]),
        S(4, '머티리얼은 그대로', '바꾼 것은 빛의 색뿐', over=[SUNLINE()])]),
]),
('하늘빛', [dict(take='2.2-shade', track=[(0, 60), (60, 120), (120, 179)], steps=[
        S(0, '그늘도 새까맣지 않다', focus=around('2.2-shade', 60, (-40, 75, 0), (45, 160, 112), 4)), S(1, '하늘에서 온 빛', '그늘까지 비춘다'), S(2, '스카이 라이트 (Sky Light)', '하늘에서 오는 빛')]), dict(take='2.2-shade', track=[(180, 263), (264, 335), (336, 440), (468, 700)], steps=[
        S(0, '강도 스케일 0', over=[panel('스카이 라이트', ('강도 스케일', got(SKY, 'Intensity', '{:.2f}')), at=.1)]), S(1, '의자 안쪽이 까맣다', focus=around('2.2-shade', 60, (-40, 75, 0), (45, 160, 112), 4), over=[panel('스카이 라이트', ('강도 스케일', got(SKY, 'Intensity', '{:.2f}')))]),
        S(2, '강도 스케일 1', over=[panel('스카이 라이트', ('강도 스케일', got(SKY, 'Intensity', '{:.2f}')))]), S(3, '자리와 방향은 상관없다', over=[panel('스카이 라이트', ('위치', place(SKY)), ('회전  Z', lambda s: f"{s['values'][SKY]['rot'][1]:.0f}°"), at=.1, x=40, w=520)])])]),
('전구', [dict(take='2.2-point', track=[(0, 23), (24, 107), (107, 107), (108, 347)], steps=[
        S(0, '포인트 라이트 (Point Light)', '전구처럼 사방으로'), S(1, '돌려도 그대로', over=[panel('포인트 라이트', ('회전  Z', lambda s: f"{s['values']['Lamp']['rot'][1]:.0f}°"), at=.1)]),
        S(2, '어디에 놓는지가 중요하다'), S(3, '테이블 위로 옮기면', over=[panel('포인트 라이트', ('위치  X  Y  Z', place('Lamp')), at=.1)])]), dict(take='2.2-radius', track=[(0, 50), (50, 83), (84, 215), (216, 371)], steps=[
        S(0, '빛이 닿는 거리', over=[trace(reach(), .1)]), S(1, '어테뉴에이션 반경 (Attenuation Radius)', over=[trace(reach(), -1), panel('포인트 라이트', ('어테뉴에이션 반경', got('Lamp', 'AttenuationRadius')), at=.1)]),
        S(2, '반경을 줄이면', '가까운 의자만', over=[trace(reach(), -1), panel('포인트 라이트', ('어테뉴에이션 반경', got('Lamp', 'AttenuationRadius')))]), S(3, '반경 안에서도 멀수록 어둡다', over=[trace(reach(), -1), panel('포인트 라이트', ('어테뉴에이션 반경', got('Lamp', 'AttenuationRadius')))])]), dict(take='2.2-power', track=[(0, 155), (156, 215), (216, 383)], steps=[
        S(0, '강도를 올리면', over=[trace(reach(), .1), panel('포인트 라이트', (('강도', 'gold'), got('Lamp', 'Intensity', '{:,.0f}')), ('어테뉴에이션 반경', got('Lamp', 'AttenuationRadius')), at=.1)]),
        S(1, '거리는 같고 더 밝다', over=[trace(reach(), -1), panel('포인트 라이트', (('강도', 'gold'), got('Lamp', 'Intensity', '{:,.0f}')), ('어테뉴에이션 반경', got('Lamp', 'AttenuationRadius')))]),
        S(2, '더 밝게는 강도, 더 멀리는 반경', over=[trace(reach(), -1), panel('포인트 라이트', ('강도', got('Lamp', 'Intensity', '{:,.0f}')), (('어테뉴에이션 반경', 'gold'), got('Lamp', 'AttenuationRadius')))])]),
    dict(take='2.2-lampcolor', track=[(0, 40), (40, 119), (120, 209), (210, 353)], steps=[S(0, '전구의 색', '포인트 라이트  →  라이트 컬러'), S(1, '노란빛', '아늑한 방'), S(2, '하얀빛', '사무실'), S(3, '보랏빛', '늦은 밤 오락실')]),
    dict(take='2.2-lamps', track=[(0, 130), (130, 179), (180, 230), (270, 419)], steps=[S(0, '빨간 전구와 파란 전구', ''), S(1, '두 빛이 겹치는 곳', '자홍색'), S(2, '빛은 섞일수록 더해진다', ''), S(3, '많이 놓을수록 밝다', '')]),
]),
('무대 조명', [dict(take='2.2-cone', track=[(0, 71), (72, 140), (141, 263), (264, 455)], steps=[
        S(0, '스포트 라이트 (Spot Light)', '한쪽으로만'), S(1, '원뿔 모양', over=[trace(cones(outer=5), .1)]), S(2, '자리와 방향이 모두 중요하다', over=[trace(cones(outer=5), -1)]), S(3, '멀수록 넓고 약하다', over=[trace(cones(outer=5), -1), panel('스포트 라이트', ('높이', lambda s: f"{s['values']['Spot']['loc'][2]:.0f}"), at=.1)])]), dict(take='2.2-inner', track=[(0, 50), (50, 100), (100, 143), (144, 395)], steps=[
        S(0, '원뿔은 두 겹', over=[trace(cones(outer=4, inner=4), .1)]), S(1, '안쪽 원뿔  =  내부 원뿔 각도 (Inner Cone Angle)', '고르게 밝다', over=[trace(cones(outer=2, inner=8), -1), angles(.1)]),
        S(2, '바깥 원뿔  =  외부 원뿔 각도 (Outer Cone Angle)', '끝으로 갈수록 어둡다', over=[trace(cones(outer=8, inner=2), -1), angles()]),
        S(3, '두 각도가 비슷하면', '가장자리가 또렷하다', over=[trace(cones(outer=4, inner=4), -1), angles()])]), dict(take='2.2-outer', track=[(0, 197), (198, 305), (306, 365)], steps=[
        S(0, '바깥 원뿔을 넓히면', '외부 원뿔 각도  ·  바닥까지', over=[trace(cones(outer=6, inner=3), .1), angles(.1)]),
        S(1, '좁히면', '테이블만', over=[trace(cones(outer=6, inner=3), -1), angles()]),
        S(2, '내부 원뿔 각도  <  외부 원뿔 각도', '안쪽은 언제나 바깥보다 작게', over=[trace(cones(outer=6, inner=3), -1), angles()])]),
    dict(take='2.2-stage', track=[(0, 59), (60, 160), (160, 215), (216, 280), (280, 347)], steps=[S(0, '연극 무대', ''), S(1, '한 명만 비추면', '불은 모두 끄고'), S(2, '모두 그 사람을 본다', '게임도 똑같다'), S(3, '꼭 봐야 할 물건', ''), S(4, '거기에만 스포트 라이트', '')]),
    dict(take='2.2-fourlights', track=[(0, 20), (20, 59), (60, 119), (120, 179), (180, 239), (239, 239)], steps=[
        S(0, '네 가지 빛', '같은 방, 하나씩만'), S(1, '디렉셔널 라이트', '방 전체', over=[word('햇빛', 960)]), S(2, '스카이 라이트', '그늘까지', over=[word('하늘빛', 960, 'blue')]), S(3, '포인트 라이트', '그 주변', over=[word('전구', 960)]), S(4, '스포트 라이트', '한 곳만', over=[word('무대 조명', 960)]),
        S(5, '이름보다 모양이 먼저', '')]),
]),
('카메라', [dict(take='2.2-working', track=[(0, 29), (30, 245), (246, 377), (378, 461)], steps=[
        S(0, '카메라 놓기'), S(1, '마우스로 움직인 것은', over=[mouse(150, 170, 'R')]), S(2, '작업할 때 보는 시점', over=[mouse(150, 170, 'R', -1)]),
        S(3, '게임에서 쓸 카메라', '레벨에 따로 놓는다', focus=around('2.2-working', 440, (-395, -190, 130), (-280, -110, 205), 16))]), [S(0, '추가  →  모든 클래스', 'All', (3, 382, 192, 404), view=MENU), S(1, '카메라 액터 (Camera Actor)', '뷰포트에 끌어다 놓기', (194, 513, 514, 537), view=MENU),
         S(2, '놓은 카메라 고르기', focus=(180, 175, 300, 320), pic='2.2-23', view=(0, 163, 913, 598)), S(3, '카메라가 보는 화면', '미리 보기 창', (545, 353, 896, 554), pic='2.2-23', view=(0, 163, 913, 598))], dict(board=frame_it, steps=[S(0, 'W  ·  뒤로 물러나기'), S(1, 'E  ·  테이블을 향해 돌리기'), S(2, '아주 조금만 고칠 때는'), S(3, '디테일에 숫자 넣기', '위치와 회전')]), dict(board=narrow, steps=[S(0, '필드 오브 뷰 (Field of View)', '한눈에 담는 넓이'), S(1, '90  →  40', '테이블이 커진다'), S(2, '옆의 의자는 화면 밖으로'), S(3, '카메라는 제자리')])]),
('플레이', [[S(0, '플레이 (Play)', '레벨을 게임으로 실행', (484, 62, 510, 90), pic='1.2-05', view=(303, 40, 930, 338)), S(1, '화면을 클릭하면', pic='2.2-28', view=PLAYED, over=[mouse(150, 170, 'L')]),
         S(2, '마우스 포인터가 사라진다', pic='2.2-28', view=PLAYED, over=[mouse(150, 170, '', -1)]), S(3, '정지 버튼을 누를 수 없다', focus=(80, 33, 100, 55), view=(0, 0, 208, 83))], [S(0, '포인터가 필요하면', pic='2.2-28', view=PLAYED), S(1, 'Shift  +  F1', '포인터 되찾기', pic='2.2-28', view=PLAYED, over=[key(820, 760, 'Shift', .05), chip(960, 760, '+', 'sub', .05, 36, True), key(1090, 760, 'F1', .05)]),
         S(2, 'Esc', '게임 끝내기', pic='2.2-28', view=PLAYED, over=[key(960, 760, 'Esc', .05)]), S(3, '일시 정지 (Pause)', '멈춰 놓고 보기', (24, 33, 44, 55), view=(0, 0, 208, 83))]]),
('시작하는 자리와 카메라', [[S(0, '카메라를 놓았는데도', pic=('2.2-wrong', 300)), S(1, '플레이어 스타트 (Player Start)', '시작하는 자리', raw('2.2-start', 60, (-405, -295, 0), (-300, -205, 192), 20), pic=('2.2-start', 0, 60)),
         S(2, '캡슐', '서 있을 자리', raw('2.2-start', 60, (-400, -290, 0), (-320, -210, 192), 2), pic=('2.2-start', 60, 100)),
         S(3, '화살표', '바라볼 쪽', raw('2.2-start', 60, (-350, -250, 76), (-250, -180, 116), 8), pic=('2.2-start', 100, 149))],
    dict(board=push, steps=[S(0, '플레이어 스타트를 뒤로', ''), S(1, '시작 화면도 뒤로', ''), S(2, '테이블이 작아진다', ''), S(3, '옆으로 돌리면', ''), S(4, '테이블이 화면 끝에', '')]),
    dict(take='2.2-start', track=[(150, 170), (170, 191), (192, 257), (257, 300), (300, 425)], steps=[
        S(0, '게임이 시작되면', '이 자리에'), S(1, '플레이어가 움직일 대상', focus=around('2.2-start', 170, (-398, -288, 58), (-322, -212, 134), 14)), S(2, '폰 (Pawn)', over=[word('공 모양  =  폰')]),
        S(3, '플레이어 스타트  =  표지판', focus=around('2.2-start', 170, (-405, -295, 0), (-315, -205, 192), 4), over=[word('공 모양  =  폰')]), S(4, '움직이는 것은 폰', over=[word('공 모양  =  폰')])]), dict(take='2.2-bad', track=[(0, 60), (60, 119), (120, 215), (216, 383)], steps=[
        S(0, '캡슐이 바닥에 겹치면'), S(1, 'BADsize', '시작할 수 없는 자리', focus=around('2.2-bad', 80, (-395, -285, 0), (-325, -215, 140), 10)), S(2, '조금 띄우기', over=[panel('플레이어 스타트', ('위치  Z', lambda s: f"{s['values']['PlayerStart']['loc'][2]:.0f}"), at=.1)]),
        S(3, '화살표는 테이블 쪽으로')]),
    dict(take='2.2-many', track=[(0, 30), (30, 89), (90, 149), (150, 260), (260, 329)], steps=[S(0, '친구 넷이 함께 하는 게임', ''), S(1, '한 자리에서 시작하면', '서로 겹친다'), S(2, '플레이어 스타트 네 개', ''), S(3, '누가 어디에서 시작할까', ''), S(4, '게임 모드 (Game Mode)', '게임의 규칙')]),
    [S(0, '플레이 버튼 옆 메뉴', focus=(117, 6, 137, 34), view=(0, 0, 390, 186), over=[PC]), S(1, '시작하는 곳', 'Spawn player at...', (118, 346, 386, 414), view=WHERE, over=[PC]), S(2, '현재 카메라 위치 (Current Camera Location)', '방금 보던 곳', (118, 368, 336, 391), view=WHERE, over=[PC]),
         S(3, '디폴트 플레이어 스타트 (Default Player Start)', focus=(118, 391, 336, 414), view=WHERE, over=[PC]), S(4, '표지판에서 시작', pic=('2.2-seen', 10))], [S(0, '플레이어 자동 활성화', 'Auto Activate for Player', (3, 295, 314, 321), view=AUTO), S(1, 'Player 0', '비활성화(Disabled)에서 바꾸기', (184, 338, 314, 358), view=AUTO), S(2, '0번  =  첫 번째 플레이어', focus=(184, 338, 314, 358), view=AUTO),
         S(3, '혼자 할 때는 나', focus=(184, 338, 314, 358), view=AUTO)], dict(take='2.2-fixed', track=[(0, 30), (30, 59), (60, 260), (261, 407)], steps=[
        S(0, '다시 플레이'), S(1, '카메라로 맞춘 구도'), S(2, '이동 키를 눌러도', '화면은 그대로', over=KEYS), S(3, '보는 것은 카메라, 움직이는 것은 폰', over=KEPT)]), dict(board=checks, steps=[S(0, '엉뚱한 곳이 나온다면'), S(1, '테이블은 그대로 두기'), S(2, '플레이 메뉴, 플레이어 스타트'), S(3, '카메라의 자동 활성화', 'Player 0')])]),
('하늘', [[S(0, '하늘을 올려다보면', pic=('2.2-up', 0, 200)), S(1, '하늘도 액터다', 'Lighting 폴더', (40, 0, 230, 22), view=(0, 0, 499, 164)),
         S(2, '하늘색, 구름, 안개', view=(0, 0, 499, 164), over=[frame((62, 83, 228, 103), 'gold', .1), chip(330, 93, '하늘색', 'gold', .1, 30), frame((62, 143, 228, 163), 'blue', .7), chip(330, 150, '구름', 'blue', .7, 30), frame((62, 23, 228, 43), 'green', 1.3), chip(330, 33, '안개', 'green', 1.3, 30)])], dict(board=scatter, steps=[S(0, '햇빛이 공기를 지나면'), S(1, '낮', '파란빛이 하늘을 채운다'), S(2, '해 질 무렵', '붉은빛이 남는다'), S(3, '스카이 애트머스피어 (Sky Atmosphere)')]), dict(take='2.2-dusk', track=[(30, 220), (220, 467), (467, 467), (467, 467)], steps=[
        S(0, '빛을 천천히 눕히면', over=[panel('디렉셔널 라이트', LEAN, at=.1)]), S(1, '그림자는 길게, 하늘은 붉게', over=[panel('디렉셔널 라이트', LEAN)]), S(2, '하늘이 그대로라면'),
        S(3, '애트머스피어 태양 라이트', 'Atmosphere Sun Light', over=[dialog(1060, 90, 780, '디렉셔널 라이트  디테일', [('애트머스피어 태양 라이트', 'check')], mark=0, at=.1)])]), [S(0, '스카이 애트머스피어 (Sky Atmosphere)', '아웃라이너에서 고른 뒤 디테일 패널', (931, 26, 1080, 52), view=(925, 0, 1376, 215)),
         S(1, '레일리 스캐터링 (Rayleigh Scattering)', 'Atmosphere - Rayleigh  ·  색 칸', (931, 437, 1242, 463), view=SKYROWS),
         S(1, '색을 분홍으로', '색 칸을 눌러 분홍을 고른다', (929, 439, 1240, 465), pic='2.2-31', view=(923, 332, 1371, 547), late=1.2),
         S(2, '하늘 전체가 분홍빛', pic=('2.2-rayleigh', 96, 287), over=[PINK(.1)]),
         S(3, '미에 스캐터링 (Mie Scattering)', '공기 속의 먼지', pic=('2.2-rayleigh', 336, 440), over=[MIE(.1)]), S(4, '해 둘레가 뿌옇게 번진다', 'Mie Scattering Scale을 키운 하늘', pic=('2.2-rayleigh', 440, 551), over=[MIE()])], dict(take='2.2-cloud', track=[(0, 71), (72, 180), (180, 300), (300, 479)], steps=[
        S(0, '두께가 있는 구름'), S(1, '볼류메트릭 클라우드 (Volumetric Cloud)'), S(2, '빛이 구름을 지나간다'), S(3, '해를 옮기면', '구름의 밝은 쪽도 바뀐다')]), dict(take='2.2-picture', track=[(0, 40), (40, 71), (72, 180), (180, 335)], steps=[
        S(0, '하늘 그림을 둘러놓기'), S(1, '스카이박스 (Skybox)'), S(2, '가볍지만 그림', over=[panel('디렉셔널 라이트', ('회전  Z', heading), at=.1)]), S(3, '해를 옮겨도 구름은 그대로', over=[panel('디렉셔널 라이트', ('회전  Z', heading))])]), dict(take='2.2-capture', track=[(0, 100), (100, 149), (150, 240), (240, 329)], steps=[
        S(0, '하늘은 붉은데 그늘은 파랗다', over=[word('Real Time Capture 끔', 380, 'sub', .1)]), S(1, '스카이 라이트', over=[word('Real Time Capture 끔', 380, 'sub')]),
        S(2, 'Real Time Capture', '하늘을 계속 다시 읽는다', over=[word('Real Time Capture 켬', 380, 'gold', .05)]), S(3, '그늘에도 바뀐 하늘색', over=[word('Real Time Capture 켬', 380)])])]),
('안개', [dict(take='2.2-fog', track=[(0, 59), (60, 239), (239, 300), (300, 359)], steps=[
        S(0, '멀리 있는 산'), S(1, '안개를 넣으면', over=[panel('안개', ('Fog Density', got(FOG, 'FogDensity', '{:.3f}')), at=.1)]), S(2, '가까운 것은 또렷, 먼 것은 흐릿', over=[panel('안개', ('Fog Density', got(FOG, 'FogDensity', '{:.3f}')))]),
        S(3, '거리가 느껴진다', over=[panel('안개', ('Fog Density', got(FOG, 'FogDensity', '{:.3f}')))])]), dict(take='2.2-hill', track=[(0, 90), (90, 191), (191, 300), (300, 371)], steps=[
        S(0, '익스포넨셜 하이트 포그', 'Exponential Height Fog'), S(1, '낮은 곳일수록 짙다'), S(2, '아래는 뿌옇고 꼭대기는 또렷하다'), S(3, '같은 높이에서는 멀수록 흐리다')]), dict(take='2.2-falloff', track=[(0, 180), (204, 300), (300, 359), (359, 455)], steps=[
        S(0, 'Fog Density', '안개의 진하기', over=[FOGS(0, .1)]), S(1, 'Fog Height Falloff', '올리면', over=[FOGS(1)]),
        S(2, '위쪽 안개가 먼저 걷힌다', '하늘과 산꼭대기부터', over=[FOGS(1), chip(190, 150, '위쪽부터 걷힌다', 'gold', .1, 36, True)]),
        S(2, '낮은 곳에만 남는다', '지평선과 산 아래쪽', LOWFOG, late=1.5, over=[FOGS(1), chip(1705, 524, '낮은 곳에 남은 안개', 'gold', .2, 36, True)])]),
    dict(board=begins, steps=[S(0, '눈앞에서부터 끼는 안개', 'Start Distance 0'), S(1, 'Start Distance', '늘리기'), S(2, '1000  =  카메라에서 10미터 뒤부터')]), dict(take='2.2-beam', track=[(0, 89), (90, 161), (162, 290), (290, 425)], steps=[
        S(0, '빛줄기는 안 보인다', over=[word('Volumetric Fog 끔', 340, 'sub', .1)]), S(1, 'Volumetric Fog', '켜기  ·  빛이 잘 보이게 산란 강도를 키움', over=[word('Volumetric Fog 켬', 340, 'gold', .05)]),
        S(2, '안개 속을 지나는 빛', over=[word('Volumetric Fog 켬', 340)]), S(3, '눈에 보이는 빛기둥', over=[word('Volumetric Fog 켬', 340)])]),
    dict(take='2.2-fogcolor', track=[(0, 30), (30, 59), (60, 215), (216, 340), (340, 395)], steps=[S(0, '안개의 색', ''), S(1, 'Fog Inscattering Color', '안개에 비치는 빛의 색'), S(2, '초록', '독이 퍼진 늪'), S(3, '주황', '모래바람 부는 사막'), S(4, '물건은 그대로', '')]),
    dict(take='2.2-evening', track=[(0, 30), (30, 59), (60, 262), (276, 400), (400, 419), (400, 419)], steps=[S(0, '배운 것을 이어서', ''), S(1, '낮의 방', ''), S(2, '햇빛을 눕히고, 전구 켜기', ''), S(3, '안개를 살짝', ''), S(4, '가구는 그대로', ''), S(5, '빛과 공기만 바꾼 저녁', '')]),
]),
('확인과 정리', [dict(board=notes, steps=[S(0, '여러 값을 한꺼번에 바꾸면'), S(1, '무엇 때문인지 알 수 없다'), S(2, '처음 값 적어 두기'), S(3, '하나만 바꾸고 돌려놓기')]),
    dict(board=shelf, steps=[S(0, '설정이 정말 많다', ''), S(1, '전부 익힌 다음에?', ''), S(2, '시작도 하기 전에', ''), S(3, '느낌만 알아 두기', ''), S(4, '필요할 때 하나씩', ''), S(5, '자연스럽게 손에 익는다', '')]),
    dict(board=practice, steps=[S(0, '플레이어 스타트는 왼쪽'), S(1, '카메라는 오른쪽'), S(2, '어느 쪽 의자가 더 클까'), S(3, '자동 활성화를 Disabled로 되돌리면?', '플레이어 자동 활성화'),
                                S(5, '확인한 뒤에도 Disabled로 두기', '다음에 다시 돌아다닐 수 있다')]),
    dict(board=three, steps=[S(0, '오늘의 과제', ''), S(1, '낮과 저녁, 밤', ''), S(2, '세 가지로 만들기', ''), S(3, '빛과 안개만 바꾸기', ''), S(4, '카메라는 한 자리에', ''), S(5, '무엇이 달라졌는지 비교', '')]),
    dict(board=recap, steps=[S(0, '작업하던 시점과 시작하는 자리'), S(1, '놓아둔 카메라'), S(2, '무엇으로 볼지는 우리가 정한다'), S(3, '다음 시간  2.3', '퀵셀 브리지와 마켓플레이스, Fab과 게임 패키징')])]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
