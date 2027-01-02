"""1.1 언리얼 엔진의 세계로: steps and boards. See early.py for the format."""
import functools
import math

from PIL import Image, ImageDraw

from opening import box, font, ivory, ln, ramp, tx
from early import (BLUE, GOLD, GREEN, INK, LANCZOS, LINE, PANEL, RED, REMADE, SUB, S, arrow, cards, chip, dialog, field, key, pic_of, rows)
import walk_frames as base

KIND = {k: '5.4 화면' for k in ('1.1-19', '1.1-20', '1.1-24', '1.1-27', '1.1-28', '1.1-29')}


@functools.lru_cache(None)
def keyboard():
    im = Image.new('RGB', (900, 740), '#18222A')
    for x, y, w, name in ((390, 150, 120, 'W'), (240, 300, 120, 'A'), (390, 300, 120, 'S'), (540, 300, 120, 'D'), (240, 450, 420, 'Space')):
        box(im, (x, y + 10, x + w, y + 130), '#090C0F', 16)
        box(im, (x, y, x + w, y + 116), '#F3F5F4', 16, '#9FB0B8', 4)
        tx(im, (x + w / 2, y + 56), name, 54, '#12181C', 'mm')
    return im


def engine(im, t, starts, j, dt):
    tx(im, (960, 76), '게임 엔진  =  자주 쓰는 기능 모음', 48, GOLD, 'mm')
    cards(im, t, starts, [(1, '화면 그리기', '카메라에 보이는 모습', ('7.1-07', 85), (500, 150, 1460, 900)),
                          (2, '입력 받기', '키보드, 마우스, 패드', keyboard(), None),
                          (3, '충돌 계산', '부딪혔는지 확인', ('7.2-18', 225), (450, 130, 1450, 1000))],
          size=(569, 500), top=150, wait=True)


def layouts(im, t, starts, j, dt):
    """The same four areas in both editors. Unity is a drawing, Unreal is the real window."""
    names = [((1,), GOLD, '장면'), ((2,), GREEN, '재료'), ((3,), BLUE, '고칠 값')]
    left = [(250, 256, 700, 566), (50, 566, 700, 728), (700, 256, 950, 728)]
    tx(im, (500, 150), '유니티', 48, ivory, 'mm')
    tx(im, (1420, 150), '언리얼', 48, ivory, 'mm')
    box(im, (50, 222, 950, 728), PANEL, 6, LINE, 3)
    d = ImageDraw.Draw(im)
    for r in [(50, 256, 250, 566), *left]:
        d.rectangle(r, outline=LINE, width=3)
    tx(im, (150, 411), '목록', 30, SUB, 'mm')
    shot = pic_of('1.1-30').crop((0, 0, 1280, 720)).resize((900, 506), Image.Resampling.LANCZOS)
    im.paste(shot, (970, 222))
    right = [(302, 133, 931, 507), (0, 513, 931, 700), (935, 133, 1278, 700)]
    right = [tuple(round(v * 900 / 1280) + (970 if i % 2 == 0 else 222) for i, v in enumerate(r)) for r in right]
    for (steps, color, word), a, b, sub in zip(names, left, right, (('Scene', 'Viewport'), ('Project', 'Content Browser'), ('Inspector', 'Details'))):
        q = ramp(t, starts[steps[0]], starts[steps[0]] + .3)
        if q <= 0:
            tx(im, ((a[0] + a[2]) // 2, (a[1] + a[3]) // 2), word, 30, SUB, 'mm')
            continue
        layer = im.copy()
        dd = ImageDraw.Draw(layer)
        dd.rectangle(a, fill='#26343B', outline=color, width=7)
        dd.rectangle(b, outline=color, width=7)
        mid = (a[0] + a[2]) // 2, (a[1] + a[3]) // 2
        tx(layer, (mid[0], mid[1] - 24), word, 40, color, 'mm')
        tx(layer, (mid[0], mid[1] + 28), sub[0], 28, ivory, 'mm')
        w = font(30).getlength(sub[1]) + 40
        cx = (b[0] + b[2]) / 2
        cx = min(1900 - w / 2, max(980 + w / 2, cx))
        box(layer, (round(cx - w / 2), b[3] - 62, round(cx + w / 2), b[3] - 12), INK, 8, color, 3)
        tx(layer, (cx, b[3] - 38), sub[1], 30, ivory, 'mm')
        im.paste(Image.blend(im, layer, q))


def programs(im, t, starts, j, dt):
    r = cards(im, t, starts, [((1, 3), '에픽게임즈 런처', '엔진 설치  ·  프로젝트 열기', '1.1-20', (0, 0, 1900, 1050)),
                              (2, '언리얼 에디터', '게임을 직접 만드는 곳', '1.1-30', None)], size=(760, 470), top=100, wait=True)
    q = ramp(t, starts[2] - .3, starts[2] + .3)
    if q > 0:
        base.shaft(im, (r[0][2] - 6, 400), (r[1][0] + 10, 400), GOLD, q, 12)


def twice(im, t, starts, j, dt):
    """The launcher and the engine are two installations."""
    r = cards(im, t, starts, [((0, 1, 2), '1  에픽게임즈 런처', 'unrealengine.com에서 다운로드', '1.1-19', (0, 0, 1900, 1080)),
                              ((1, 3), '2  언리얼 엔진', '런처 안에서 한 번 더 설치', '1.1-20', (286, 100, 1036, 594))], size=(760, 500), top=110)
    if j >= 3:
        base.shaft(im, (r[0][2] - 6, 360), (r[1][0] + 10, 360), GOLD, ramp(dt, 0, .5), 12)


def login(im, t, starts, j, dt):
    """The same way in leads to the same account."""
    x0, x1 = 170, 800
    box(im, (x0, 90, x1, 830), PANEL, 14, LINE, 3)
    tx(im, ((x0 + x1) / 2, 150), '로그인 방법', 42, GOLD, 'mm')
    for i, name in enumerate(('Epic Games', 'Google', 'Apple', 'Steam', 'Xbox')):
        y = 210 + i * 118
        on = name == 'Google' and j >= 1
        box(im, (x0 + 40, y, x1 - 40, y + 96), '#26343B' if on else '#202A31', 10, GOLD if on else LINE, 5 if on else 2)
        tx(im, ((x0 + x1) / 2, y + 48), name, 42, ivory if on or not j else SUB, 'mm')
    if j >= 1:
        for text, y, late in (('가입할 때', 300, 0.), ('다음에도', 400, 1.)):
            q = ramp(t, starts[1] + late, starts[1] + late + .3)
            if q > 0:
                layer = im.copy()
                box(layer, (870, y, 1110, y + 74), INK, 10, GOLD, 3)
                tx(layer, (990, y + 37), text, 38, ivory, 'mm')
                im.paste(Image.blend(im, layer, q))
    if j >= 2:
        q = ramp(dt, 0, .4)
        layer = im.copy()
        box(layer, (1190, 170, 1760, 730), PANEL, 14, GREEN, 4)
        tx(layer, (1475, 236), '내 계정의 라이브러리', 42, GREEN, 'mm')
        for i in range(3):
            folder(layer, 1290, 326 + i * 126, SOIL, 1.3)
            tx(layer, (1400, 356 + i * 126), f'받은 예제 {i + 1}', 42, ivory)
        im.paste(Image.blend(im, layer, q))
        base.shaft(im, (1116, 386), (1184, 386), GREEN, q, 11)


@functools.lru_cache(None)
def broken():
    """A level that does not open: the same view, dark, with a cross."""
    im = pic_of('1.1-30').crop((302, 133, 931, 507))
    im = Image.blend(Image.new('RGB', im.size, '#0B0E11'), im, .22)
    ln(im, [(254, 127), (374, 247)], RED, 16)
    ln(im, [(374, 127), (254, 247)], RED, 16)
    return im


def history(im, t, starts, j, dt):
    """Yesterday's state is the way back."""
    r = cards(im, t, starts, [((1, 2), '어제', '레벨이 잘 열립니다', '1.1-30', (302, 133, 931, 507)),
                              (1, '오늘', '레벨이 열리지 않습니다', broken(), None)], size=(680, 420), top=80, wait=True)
    if j >= 2:
        q = ramp(t, starts[2], starts[2] + .6)
        base.shaft(im, (r[1][0] + 40, 560), (r[0][2] - 40, 560), GREEN, q, 14)
        if q > .6:
            box(im, (850, 470, 1070, 532), INK, 10, GREEN, 3)
            tx(im, (960, 501), '되돌리기', 38, ivory, 'mm')
    if j >= 3:
        layer = im.copy()
        box(layer, (400, 710, 1520, 830), PANEL, 14, GOLD, 5)
        tx(layer, (960, 770), 'GitHub Desktop  :  상태를 남기고 되돌리는 프로그램', 44, GOLD, 'mm')
        im.paste(Image.blend(im, layer, ramp(dt, 0, .3)))


def royalty(im, t, starts, j, dt):
    """Total revenue grows; only the part above the line is counted."""
    tx(im, (960, 110), '게임 하나의 총매출', 46, ivory, 'mm')
    x0, x1, y0, y1 = 200, 1720, 330, 470
    limit = x0 + (x1 - x0) * .62
    box(im, (x0, y0, x1, y1), PANEL, 8, LINE, 3)
    full = .30 + .32 * ramp(t, starts[0] + .3, starts[1]) + .30 * ramp(t, starts[1] + .4, starts[2])
    edge = x0 + (x1 - x0) * full
    d = ImageDraw.Draw(im)
    d.rectangle((x0 + 4, y0 + 4, min(edge, limit), y1 - 4), fill='#2F6F5C')
    if edge > limit:
        d.rectangle((limit, y0 + 4, edge, y1 - 4), fill='#C79A2E')
    ln(im, [(limit, y0 - 70), (limit, y1 + 60)], ivory, 5)
    tx(im, (limit, y0 - 104), '100만 달러', 42, ivory, 'mm')
    tx(im, ((x0 + limit) / 2, (y0 + y1) / 2), '낼 돈 없음', 46, ivory, 'mm')
    if j >= 2:
        q = ramp(t, starts[2], starts[2] + .3)
        layer = im.copy()
        tx(layer, ((limit + edge) / 2, (y0 + y1) / 2), '5%', 60, '#15110A', 'mm')
        tx(layer, ((limit + edge) / 2 + 40, y1 + 62), '넘은 금액에만', 38, GOLD, 'mm')
        im.paste(Image.blend(im, layer, q))
    if j >= 3:
        q = ramp(t, starts[3], starts[3] + .3)
        layer = im.copy()
        box(layer, (520, 640, 1400, 770), PANEL, 14, GREEN, 5)
        tx(layer, (960, 705), '배우는 동안  =  0원', 54, GREEN, 'mm')
        im.paste(Image.blend(im, layer, q))


def spec(im, t, starts, j, dt):
    rows(im, t, starts, [(0, '운영 체제', '윈도우 11'), (0, '프로세서', '쿼드 코어 2.5GHz 이상'), (1, '메모리', '32GB'),
                         (2, '그래픽 메모리', '8GB 이상  ·  DirectX 12')], title='에픽게임즈가 권장하는 윈도우 컴퓨터')


def folder(im, x, y, color, s=1.):
    d = ImageDraw.Draw(im)
    d.polygon([(x, y), (x + 22 * s, y), (x + 28 * s, y + 8 * s), (x + 62 * s, y + 8 * s), (x + 62 * s, y + 46 * s), (x, y + 46 * s)], fill=color)
    d.line([(x, y + 15 * s), (x + 62 * s, y + 15 * s)], fill='#1A1F22', width=2)


def paper(im, x, y, color, s=1.):
    d = ImageDraw.Draw(im)
    d.polygon([(x + 8 * s, y - 2), (x + 38 * s, y - 2), (x + 52 * s, y + 12 * s), (x + 52 * s, y + 50 * s), (x + 8 * s, y + 50 * s)], fill=color)


SOIL = '#C9A24B'


def tree(im, t, starts, moved, warn):
    """D:\\UEClass and what is inside. moved: 0 beside the project folder ... 1 next to MyProject.uproject."""
    lines = [(0, 'UEClass', '저장소 폴더', True), (1, None, '', False), (1, 'MyProject', '프로젝트 폴더', True), (2, None, '', False),
             (2, 'MyProject.uproject', '프로젝트를 여는 파일', False), (2, 'Config  ·  Content', '기록할 폴더', True),
             (2, 'Saved  ·  Intermediate', '다시 만들어지는 임시 파일', True)]
    y0, dy, x0, dx = 90, 112, 330, 96
    at = lambda i: (x0 + lines[i][0] * dx, y0 + i * dy)
    for i, (depth, name, note, is_folder) in enumerate(lines):
        x, y = at(i)
        if depth and (name or i == (1 if moved < .5 else 3)):
            top = at(0 if depth == 1 else 2)
            ln(im, [(top[0] + 28, y + 24), (x - 14, y + 24)], LINE, 3)
        if name is None:
            continue
        temp = name.startswith('Saved')
        color = RED if temp and warn == 1 else SUB if temp and warn == 2 else ivory
        (folder if is_folder else paper)(im, x, y, SOIL if is_folder else '#DDE6E3')
        tx(im, (x + 84, y + 24), name, 42, color)
        tx(im, (x + 112 + font(42).getlength(name), y + 26), note, 30, SUB)
    for a, b in ((0, 2), (2, 6)):
        ln(im, [(at(a)[0] + 28, at(a)[1] + 54), (at(a)[0] + 28, at(b)[1] + 24)], LINE, 3)
    a, b = at(1), at(3)
    lift = 150 * math.sin(math.pi * moved)
    x, y = a[0] + (b[0] - a[0]) * moved + lift, a[1] + (b[1] - a[1]) * moved
    w = font(42).getlength('.gitignore')
    box(im, (round(x - 16), round(y - 16), round(x + 108 + w), round(y + 66)), '#22343A', 10, GOLD, 4)
    paper(im, x, y, GOLD)
    tx(im, (x + 84, y + 24), '.gitignore', 42, GOLD)
    return round(x - 16), round(y - 16), round(x + 108 + w), round(y + 66)


def tree_before(im, t, starts, j, dt):
    r = tree(im, t, starts, 0., 1 if j >= 3 else 0)
    if j >= 3:
        layer = im.copy()
        tx(layer, (1650, 90 + 6 * 112 + 24), '기록에 들어감', 38, RED, 'mm')
        im.paste(Image.blend(im, layer, ramp(dt, 0, .3)))
    return {1: r, 2: (414, 304, 1010, 372)}.get(j)


def tree_after(im, t, starts, j, dt):
    q = ramp(t, starts[1], starts[1] + 1.1)
    r = tree(im, t, starts, q, 2 if q >= 1 else 1)
    if q >= 1:
        tx(im, (1650, 90 + 6 * 112 + 24), '기록에서 빠짐', 38, GREEN, 'mm')
    return {0: r, 2: (512, 90 + 4 * 112 - 10, 1010, 90 + 4 * 112 + 60)}.get(j)


def migrate(im, t, starts, j, dt):
    """The folder and the files it needs are copied together."""
    for x, title, sub in ((150, 'StarterBox', '언리얼 5.6'), (1070, 'MyProject', '언리얼 5.8')):
        box(im, (x, 130, x + 700, 800), PANEL, 14, LINE, 3)
        tx(im, (x + 40, 184), title, 44, ivory)
        tx(im, (x + 660, 186), sub, 30, SUB, 'rm')
        folder(im, x + 44, 246, SOIL)
        tx(im, (x + 128, 270), 'Content', 40, ivory)
    items = [('StarterContent', True, 0.), ('의자 모양', False, .35), ('의자에 입힌 재질', False, .6), ('재질이 쓰는 그림', False, .85)]
    for i, (name, is_folder, late) in enumerate(items):
        x, y = 210 + (60 if i else 0), 350 + i * 104
        shown = 1. if not i else ramp(t, starts[1] + late, starts[1] + late + .3)
        if shown > 0:
            layer = im.copy()
            (folder if is_folder else paper)(layer, x, y, SOIL if is_folder else '#DDE6E3')
            tx(layer, (x + 84, y + 24), name, 40, GOLD if not i else ivory)
            im.paste(Image.blend(im, layer, shown))
        q = ramp(t, starts[2] + late * .7, starts[2] + late * .7 + .9)
        if q > 0:
            xx = x + 920 * q
            yy = y - 70 * math.sin(math.pi * q)
            layer = im.copy()
            (folder if is_folder else paper)(layer, xx, yy, SOIL if is_folder else '#DDE6E3')
            tx(layer, (xx + 84, yy + 24), name, 40, GREEN)
            im.paste(Image.blend(im, layer, min(1., q * 3)))
    if j >= 3:
        return 1070 + 30, 232, 1070 + 330, 306
    return 196, 338, 620, 410


def recap(im, t, starts, j, dt):
    cards(im, t, starts, [(0, '엔진이 맡는 일', '그리기  ·  입력  ·  충돌', ('7.1-07', 85), (500, 150, 1460, 800)),
                          (1, '우리가 정하는 일', '게임의 규칙', ('7.4-48', 206), (800, 20, 1900, 760)),
                          (2, '오늘 만든 것', '첫 프로젝트 MyProject', '1.1-28', (240, 100, 1400, 855))], size=(569, 500), top=120)


# --- boards of the longer lesson (2026-12-26) ---------------------------------------------------

def block(im, r, text, color=LINE, size=38, sub=None, ink=None, fill=PANEL):
    box(im, r, fill, 12, color, 4)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    tx(im, (cx, cy - (20 if sub else 0)), text, size, ink or ivory, 'mm')
    if sub:
        tx(im, (cx, cy + 34), sub, 30, SUB, 'mm')


def fade(im, q, draw):
    """Draw on a copy and blend it in."""
    if q > 0:
        layer = im.copy()
        draw(layer)
        im.paste(Image.blend(im, layer, min(1., q)))


def scratch(im, t, starts, j, dt):
    """The game sits on the engine. Without an engine every block is ours to write."""
    block(im, (360, 96, 1560, 236), '내 게임', GOLD, 50, '규칙  ·  레벨  ·  캐릭터')
    own = j in (1, 2)
    color = RED if own else GREEN
    box(im, (300, 330, 1620, 690), '#161C21', 14, color, 4)
    tx(im, (960, 378), '엔진 없이 만든다면  :  전부 직접 작성' if own else '게임 엔진', 42, color, 'mm')
    for i, name in enumerate(('화면 그리기', '입력', '충돌', '소리', '애니메이션')):
        x = 340 + i * 250
        block(im, (x, 440, x + 230, 640), name, GOLD if j == 2 and not i else LINE, 34)
    base.shaft(im, (960, 326), (960, 242), color, 1., 12)
    if j == 2:
        def clock(layer):
            box(layer, (300, 730, 960, 830), INK, 10, GOLD, 3)
            tx(layer, (630, 780), '이 부분만 해도 시간이 아주 오래', 38, ivory, 'mm')
        fade(im, ramp(dt, 0, .3), clock)
        return 330, 430, 580, 650
    if j >= 3:
        def call(layer):
            box(layer, (560, 730, 1360, 830), INK, 10, GREEN, 3)
            tx(layer, (960, 780), '준비된 기능을 불러 쓰기', 40, ivory, 'mm')
        fade(im, ramp(dt, 0, .3), call)


def loop(im, t, starts, j, dt):
    """One picture at a time: input, move, draw, and again."""
    w, h = 330, 186
    turn = int(max(0., t - starts[4]) * 10) % 5 if j >= 4 else -1
    for i, f in enumerate((30, 50, 70, 90, 110)):
        x = 60 + i * (w + 37)
        q = ramp(t, starts[0] + i * .4, starts[0] + i * .4 + .25)
        if q <= 0:
            continue
        layer = im.copy()
        layer.paste(pic_of(('7.1-07', f)).resize((w, h), LANCZOS), (x, 90))
        on = turn == i
        ImageDraw.Draw(layer).rectangle((x - 3, 87, x + w + 2, 92 + h), outline=GOLD if on else LINE, width=6 if on else 2)
        tx(layer, (x + w / 2, 90 + h + 36), f'{i + 1}번째 장', 30, GOLD if on else SUB, 'mm')
        im.paste(Image.blend(im, layer, q))
    names = [('입력 확인', '키보드  ·  마우스  ·  패드'), ('물체 옮기기', '지난 시간만큼 조금씩'), ('화면 그리기', '카메라에 보이는 모습')]
    for i, (name, sub) in enumerate(names):
        x = 150 + i * 600
        q = ramp(t, starts[i + 1], starts[i + 1] + .3) if j >= i + 1 else 0
        fade(im, q, lambda layer, x=x, name=name, sub=sub, i=i: block(layer, (x, 420, x + 420, 580), name, GOLD if j == i + 1 else LINE, 44, sub))
        if i and j >= i + 1:
            base.shaft(im, (x - 172, 500), (x - 8, 500), GOLD, ramp(t, starts[i + 1], starts[i + 1] + .4), 11)
    if j >= 4:
        q = ramp(dt if j == 4 else 1., 0, .8)
        ln(im, [(1560, 584), (1560, 700)], GOLD, 9)
        ln(im, [(1560, 700), (1560 - 1200 * q, 700)], GOLD, 9)
        if q >= 1:
            base.shaft(im, (360, 700), (360, 590), GOLD, 1., 9)

            def again(layer):
                box(layer, (700, 656, 1220, 746), INK, 10, GOLD, 3)
                tx(layer, (960, 701), '1초에 수십 번 반복', 40, ivory, 'mm')
            fade(im, 1., again)


def versus(im, t, starts, j, dt):
    for x, name, sub in ((300, '유니티', 'Unity'), (1140, '언리얼', 'Unreal')):
        block(im, (x, 130, x + 480, 390), name, LINE, 66, sub)
    tx(im, (960, 258), '?', 120, GOLD, 'mm')
    if j >= 1:
        fade(im, ramp(t, starts[1], starts[1] + .3), lambda layer: block(layer, (460, 460, 1460, 570), '정답은 만들려는 게임에 따라 다릅니다', GOLD, 42))
    for k, x, name, sub in ((2, 300, '어떤 게임을 만들까?', '크기와 종류'), (3, 1040, '어떤 기기에서 실행할까?', 'PC  ·  콘솔  ·  모바일')):
        if j >= k:
            fade(im, ramp(t, starts[k], starts[k] + .3), lambda layer, x=x, name=name, sub=sub, k=k: block(layer, (x, 640, x + 580, 810), name, GOLD if j == k else LINE, 40, sub))


def column(im, x, title, items, shown, lit, on):
    """One engine's side. shown: how visible each line is; lit: the line being said."""
    box(im, (x, 80, x + 820, 740), PANEL, 14, GOLD if on else LINE, 5 if on else 2)
    tx(im, (x + 410, 142), title, 52, GOLD if on else SUB, 'mm')
    ln(im, [(x + 30, 196), (x + 790, 196)], LINE, 2)
    for i, (q, text) in enumerate(zip(shown, items)):
        if q <= 0:
            continue
        layer = im.copy()
        y = 272 + i * 122
        ImageDraw.Draw(layer).ellipse((x + 46, y - 11, x + 68, y + 11), fill=GOLD if lit == i else SUB)
        base.fit_text(layer, x + 96, y, text, 42, 690, ivory if on else SUB)
        im.paste(Image.blend(im, layer, q))


UNREAL = ['정교한 그래픽을 만드는 기능', '규모가 큰 3D 게임', '영화  ·  건축 장면', '기능이 많아 익히는 데 시간']
UNITY = ['단순한 화면 구성', 'C# 언어로 동작 작성', '작은 게임  ·  모바일 게임을 빠르게']


def unreal_side(im, t, starts, j, dt):
    column(im, 110, '유니티  ·  Unity', UNITY, [0, 0, 0], None, False)
    column(im, 990, '언리얼  ·  Unreal', UNREAL, [ramp(t, starts[i], starts[i] + .3) if j >= i else 0 for i in range(4)], j, True)


def unity_side(im, t, starts, j, dt):
    column(im, 990, '언리얼  ·  Unreal', UNREAL, [1, 1, 1, 1], None, j >= 3)
    column(im, 110, '유니티  ·  Unity', UNITY, [ramp(t, starts[i], starts[i] + .3) if j >= i else 0 for i in range(3)], j if j < 3 else None, True)
    if j >= 3:
        fade(im, ramp(dt, 0, .3), lambda layer: block(layer, (360, 770, 1560, 870), '할 수 있는 일은 같고, 도구와 작업 순서가 다릅니다', GOLD, 40))


def purpose(im, t, starts, j, dt):
    rows(im, t, starts, [(1, '그래픽스 프로그래머', '엔진 없이 그리는 코드를 직접 작성'), (2, '게임을 만드는 사람', '엔진을 써서 시간과 비용 절약')],
         title='목적에 따라 달라지는 공부', top=270, height=170)


def finish(im, t, starts, j, dt):
    """A long project that may never ship, and a small game that gets finished."""
    x0, x1 = 480, 1740
    d = ImageDraw.Draw(im)
    for y, name in ((220, '큰 프로젝트'), (440, '작은 게임')):
        tx(im, (130, y + 46), name, 44, ivory)
        box(im, (x0, y, x1, y + 92), '#161C21', 8, LINE, 2)
    if j >= 1:
        q = ramp(t, starts[1], starts[1] + 2.4)
        edge = x0 + 4 + (x1 - x0 - 8) * q
        d.rectangle((x0 + 4, 224, edge, 308), fill='#7A4A3A')
        for k, label in enumerate(('1년', '3년', '5년')):
            xx = x0 + (x1 - x0) * (k + 1) / 3.6
            if edge > xx:
                ln(im, [(xx, 206), (xx, 326)], ivory, 3)
                tx(im, (xx, 176), label, 36, ivory, 'mm')
    if j >= 2:
        fade(im, ramp(t, starts[2], starts[2] + .3), lambda layer: tx(layer, (x1 - 120, 266), '출시?', 46, '#FFD9D0', 'mm'))
    if j >= 3:
        q = ramp(t, starts[3], starts[3] + 1.)
        d.rectangle((x0 + 4, 444, x0 + 4 + (x1 - x0) * .2 * q, 528), fill='#2F6F5C')
        if q >= 1:
            block(im, (x0 + round((x1 - x0) * .2) + 24, 446, x0 + round((x1 - x0) * .2) + 204, 526), '완성', GREEN, 40)
        fade(im, ramp(t, starts[3] + .8, starts[3] + 1.1), lambda layer: block(layer, (420, 610, 1500, 716), '첫 목표  =  게임 하나를 끝까지 완성하기', GOLD, 42))
    if j >= 4:
        fade(im, ramp(dt, 0, .3), lambda layer: block(layer, (420, 750, 1500, 856), '게임의 크기  +  내놓을 플랫폼  →  맞는 엔진', GREEN, 40))


def prepared(im, t, starts, j, dt):
    """Four pages of Project Settings, one for each ready-made part of the engine."""
    if not j:
        tx(im, (960, 420), '언리얼에는 무엇이 준비돼 있을까?', 60, ivory, 'mm')
        return
    tx(im, (960, 92), '프로젝트 세팅  ·  Project Settings', 48, GOLD if j == 1 else ivory, 'mm')
    crop = (290, 100, 900, 478)
    cards(im, t, starts, [(2, 'Input', '입력', '1.1-06', crop), (3, 'Collision', '충돌', '1.1-07', crop), (4, 'Physics', '물리', '1.1-08', crop),
                          (5, 'Rendering', '렌더링', '1.1-09', crop)], top=170)
    if j >= 6:
        fade(im, ramp(dt, 0, .3), lambda layer: block(layer, (460, 650, 1460, 770), '지금은 바꾸지 않아도 됩니다', GOLD, 44))


def door(im, t, starts, j, dt):
    rows(im, t, starts, [(1, '입력', 'E 키를 눌렀는지'), (2, '충돌', '문 앞에 서 있는지'), (3, '움직임', '문을 돌려서 열기'), (4, '렌더링', '달라진 그림자 다시 그리기')],
         title='E 키로 문 하나를 여는 데 쓰이는 기능')


@functools.lru_cache(None)
def cockpit(big):
    """A drawn instrument panel: a few dials, or rows and rows of switches."""
    im = Image.new('RGB', (760, 470), '#10161B')
    d = ImageDraw.Draw(im)
    d.polygon([(50, 16), (710, 16), (660, 140), (100, 140)], fill='#2B4558')
    d.polygon([(380, 16), (396, 16), (388, 140), (372, 140)], fill='#10161B')
    if not big:
        d.rounded_rectangle((90, 170, 670, 446), 26, fill='#2A3138', outline='#4B5963', width=4)
        for i in range(6):
            cx, cy = 200 + (i % 3) * 180, 246 + (i // 3) * 116
            d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill='#0C1013', outline='#C9D3D6', width=4)
            a = 1.1 + i * .9
            d.line([(cx, cy), (cx + 32 * math.cos(a), cy - 32 * math.sin(a))], fill='#F2C14E', width=5)
        for i in range(5):
            d.rounded_rectangle((250 + i * 56, 404, 284 + i * 56, 432), 6, fill='#59666E')
        return im
    d.rounded_rectangle((24, 156, 736, 458), 18, fill='#2A3138', outline='#4B5963', width=4)
    for i in range(5):
        d.rounded_rectangle((44 + i * 138, 174, 164 + i * 138, 250), 6, fill='#12303A', outline='#5C7C88', width=3)
        d.line([(60 + i * 138, 228), (100 + i * 138, 200), (148 + i * 138, 216)], fill='#5FD0C0', width=3)
    for r in range(6):
        for c in range(22):
            x, y = 46 + c * 31, 266 + r * 31
            d.rounded_rectangle((x, y, x + 20, y + 21), 4, fill='#59666E')
    for c in range(18):
        d.rounded_rectangle((110 + c * 30, 28 + (c % 2) * 6, 128 + c * 30, 46 + (c % 2) * 6), 4, fill='#46535B')
    return im


def switch(r, c, x0, y0, s):
    """Rectangle of one switch of the big panel pasted at x0, y0 with scale s."""
    return (round(x0 + (46 + c * 31 - 5) * s), round(y0 + (266 + r * 31 - 5) * s), round(x0 + (46 + c * 31 + 25) * s), round(y0 + (266 + r * 31 + 26) * s))


def cockpits(im, t, starts, j, dt):
    cards(im, t, starts, [((1, 3), '경비행기', '스위치 몇 개로도 납니다', cockpit(False), None),
                          ((2, 3, 4), '여객기', '스위치가 훨씬 많습니다', cockpit(True), None)], size=(776, 480), top=96, wait=True)


def need(im, t, starts, j, dt):
    """Not every switch at once: the few that flying needs, then one more when it is needed."""
    s, x0, y0 = 1.25, 80, 130
    panel = cockpit(True).resize((950, 588), LANCZOS)
    im.paste(panel, (x0, y0))
    ImageDraw.Draw(im).rectangle((x0 - 3, y0 - 3, x0 + 952, y0 + 590), outline=LINE, width=3)
    first, later = [(1, 3), (1, 4), (2, 10), (4, 16)], [(0, 8), (3, 19), (5, 1)]
    d = ImageDraw.Draw(im)
    if j >= 1:
        for r, c in first:
            d.rounded_rectangle(switch(r, c, x0, y0, s), 6, fill=GOLD)
    if j >= 2:
        for k, (r, c) in enumerate(later):
            if t >= starts[2] + .5 * k:
                d.rounded_rectangle(switch(r, c, x0, y0, s), 6, fill=GREEN)
    for k, (text, color) in enumerate((('꼭 필요한 것부터', GOLD), ('나머지는 필요할 때 하나씩', GREEN), ('엔진도 똑같이', ivory))):
        if j >= k + 1:
            fade(im, ramp(t, starts[k + 1], starts[k + 1] + .3),
                 lambda layer, k=k, text=text, color=color: block(layer, (1110, 190 + k * 190, 1840, 330 + k * 190), text, color if j == k + 1 else LINE, 42,
                                                                  '지금 할 일에 필요한 기능부터' if k == 2 else None))


def goal(im, t, starts, j, dt):
    """All of the engine on the left, the game we want on the right."""
    tx(im, (560, 96), '엔진의 기능', 46, ivory, 'mm')
    picked = [(1, 2), (3, 7), (5, 4), (6, 11), (2, 9)]
    d = ImageDraw.Draw(im)
    for r in range(8):
        for c in range(14):
            x, y = 140 + c * 60, 150 + r * 60
            on = j >= 4 and (r, c) in picked and t >= starts[4] + .25 * picked.index((r, c))
            d.rounded_rectangle((x, y, x + 46, y + 46), 8, fill=GREEN if on else '#3A474F')
    if j >= 1:
        fade(im, ramp(t, starts[1], starts[1] + .3), lambda layer: tx(layer, (560, 690), '전부 공부하려면 끝이 없습니다', 42, '#FFD9D0', 'mm'))
    if j >= 2:
        fade(im, ramp(t, starts[2], starts[2] + .3), lambda layer: block(layer, (1180, 240, 1800, 520), '게임 만들기', GOLD, 60, '우리의 목표'))
    if j >= 4:
        base.shaft(im, (990, 380), (1170, 380), GREEN, ramp(dt, 0, .6), 12)
        fade(im, ramp(dt, .4, .7), lambda layer: tx(layer, (1490, 610), '만들면서 필요한 만큼씩', 42, GREEN, 'mm'))


def practice(im, t, starts, j, dt):
    rows(im, t, starts, [(1, '1  따라 하기', '설명을 보면서 한 번'), (2, '2  되돌리기', '실행 취소  Ctrl + Z'), (3, '3  혼자 다시', '설명 없이 같은 작업'),
                         (4, '4  확인하기', '값을 바꾸면 화면에서 무엇이 달라지는지')], title='연습하는 방법')


def myspec(im, t, starts, j, dt):
    rows(im, t, starts, [(0, '시작 버튼 우클릭', '시스템'), (1, '확인할 것', '프로세서  ·  설치된 RAM'), (2, '맥  ·  macOS', '언리얼 엔진 사용 가능'),
                         (3, '필요한 macOS 버전', '엔진 버전마다 다름  ·  설치 전에 확인')], title='내 컴퓨터 사양 보기')


def signup(im, t, starts, j, dt):
    rows(im, t, starts, [(0, '로그인 화면', '계정이 없다면 가입부터'), (1, '이메일로 가입', '인증 메일  →  안내대로 인증'), (2, '다른 계정으로 가입', 'Google 등')],
         title='에픽게임즈 계정 만들기', top=230, height=140)


def account(im, t, starts, j, dt):
    """Uploading needs a GitHub account and a sign-in. Names as GitHub Desktop 4.0 writes them."""
    rows(im, t, starts, [(0, 'GitHub 계정', '인터넷 저장소에 올릴 때 필요'), (1, '계정이 없다면', 'github.com에서 가입'),
                         (2, '처음 여는 화면', 'Sign in to GitHub.com'), (3, '건너뛰었다면', 'File  →  Options  →  Accounts')],
         title='GitHub 계정과 로그인')


def vcs(im, t, starts, j, dt):
    """What changed, in order. The tool keeps the notes we would forget."""
    tx(im, (960, 84), '버전 관리 도구가 남긴 기록' if j else '무엇을 바꿨더라?', 48, GOLD if j else ivory, 'mm')
    ln(im, [(240, 200), (1680, 200)], LINE, 6)
    d = ImageDraw.Draw(im)
    for i, note in enumerate(('프로젝트 생성', '의자 배치', '조명 수정', '바닥 교체')):
        x = 330 + i * 420
        d.ellipse((x - 24, 176, x + 24, 224), fill=GOLD if j else '#56656E')
        if j:
            fade(im, ramp(t, starts[1] + i * .25, starts[1] + i * .25 + .25), lambda layer, x=x, note=note: tx(layer, (x, 268), note, 36, ivory, 'mm'))
        else:
            tx(im, (x, 268), '?', 46, SUB, 'mm')
    rows(im, t, starts, [(2, 'Git', '기록을 남기는 도구'), (3, 'GitHub', '기록을 인터넷에 올려 두는 곳'), (4, 'GitHub Desktop', '이 일을 버튼으로')], top=360, height=120)


def repo_files(im, t, starts, j, dt):
    items = [(0, 'UEClass', '저장소 폴더', True, 0), (1, '.git', '숨김 폴더  ·  기록이 쌓이는 곳', True, 2), (1, '.gitattributes', '파일을 다루는 방식', False, 0),
             (1, '.gitignore', '기록에서 뺄 목록', False, 1)]
    ln(im, [(452, 190), (452, 150 + 3 * 160 + 30)], LINE, 3)
    found = None
    for i, (depth, name, note, is_folder, step) in enumerate(items):
        x, y = 420 + depth * 120, 130 + i * 160
        lit = bool(step) and j in (step, 3)
        if depth:
            ln(im, [(452, y + 30), (x - 16, y + 30)], LINE, 3)
        (folder if is_folder else paper)(im, x, y, SOIL if is_folder else '#DDE6E3', 1.3)
        tx(im, (x + 104, y + 30), name, 50, GOLD if lit else ivory)
        if j >= step:
            tx(im, (x + 134 + font(50).getlength(name), y + 34), note, 34, SUB)
        if step and j == step:
            found = x - 20, y - 22, 1560, y + 84
    return (520, 268, 1560, 694) if j == 3 else found


def inside(im, t, starts, j, dt):
    rows(im, t, starts, [(1, 'MyProject.uproject', '프로젝트를 여는 파일'), (2, 'Content', '레벨과 재료'), (3, 'Config', '설정'),
                         (4, 'Saved  ·  Intermediate', '지워도 다시 만들어지는 임시 파일')], title='MyProject 폴더 안')


def push(im, t, starts, j, dt):
    """A commit stays on this computer until it is pushed."""
    d = ImageDraw.Draw(im)
    for x, title, sub in ((140, '내 컴퓨터', 'UEClass 폴더'), (1080, 'GitHub', '인터넷 저장소')):
        box(im, (x, 100, x + 700, 620), PANEL, 14, LINE, 3)
        tx(im, (x + 350, 160), title, 48, ivory, 'mm')
        tx(im, (x + 350, 214), sub, 30, SUB, 'mm')
        ln(im, [(x + 130, 300), (x + 130, 540)], LINE, 5)
        d.ellipse((x + 106, 306, x + 154, 354), fill='#8FA3AD')
        tx(im, (x + 190, 330), '기본 게임 프로젝트 생성', 36, ivory)
    if j >= 1:
        def new(layer):
            ImageDraw.Draw(layer).ellipse((246, 456, 294, 504), fill=GOLD)
            tx(layer, (330, 480), '새 커밋  ·  내 컴퓨터에만', 36, GOLD)
        fade(im, ramp(t, starts[1], starts[1] + .3), new)
    if j >= 2:
        q = ramp(t, starts[2], starts[2] + .8)
        base.shaft(im, (850, 480), (1070, 480), GOLD, q, 12)
        fade(im, q, lambda layer: tx(layer, (960, 420), 'Push origin', 40, GOLD, 'mm'))
        if q >= 1:
            d.ellipse((1186, 456, 1234, 504), fill=GREEN)
            tx(im, (1270, 480), '새 커밋', 36, GREEN)
    if j >= 3:
        fade(im, ramp(dt, 0, .3), lambda layer: block(layer, (420, 700, 1500, 810), '작업을 마칠 때마다   Commit  →  Push', GOLD, 44))


def big(im, t, starts, j, dt):
    """GitHub refuses a file above 100 MB. Git LFS is the way for such a file."""
    tx(im, (960, 76), '파일 하나의 크기', 46, ivory, 'mm')
    x0, x1, y = 200, 1720, 330
    limit = x0 + (x1 - x0) * .56
    ln(im, [(x0, y), (x1, y)], LINE, 6)
    if j >= 1:
        ln(im, [(limit, y - 150), (limit, y + 130)], RED, 6)
        tx(im, (limit, y - 184), '100MB', 48, '#FFD9D0', 'mm')
    for pos, name, ok in ((.14, '레벨', True), (.34, '작은 텍스처', True), (.8, '큰 모델  ·  큰 텍스처', False)):
        x = x0 + (x1 - x0) * pos
        paper(im, x - 36, y - 120, '#DDE6E3', 1.6 if not ok else 1.1)
        tx(im, (x, y + 44), name, 34, ivory, 'mm')
        if j >= 1:
            tx(im, (x, y + 94), '올라감' if ok else '받지 않음', 36, GREEN if ok else '#FFD9D0', 'mm')
    if j >= 3:
        q = ramp(t, starts[3], starts[3] + .4)
        base.shaft(im, (x0 + (x1 - x0) * .8, y + 126), (x0 + (x1 - x0) * .8, 556), GOLD, q, 11)
        fade(im, q, lambda layer: block(layer, (1050, 564, 1760, 714), 'Git LFS', GOLD, 52, '큰 파일을 따로 보관하는 기능'))
    if j >= 4:
        fade(im, ramp(t, starts[4], starts[4] + .3), lambda layer: block(layer, (180, 564, 890, 714), '지금 프로젝트', GREEN if j == 4 else LINE, 44, '큰 파일 없음  ·  나중에 설정'))
    if j >= 5:
        fade(im, ramp(dt, 0, .3), lambda layer: tx(layer, (960, 806), '설정 방법  :  위키 글 아래의 링크', 40, ivory, 'mm'))


def homework(im, t, starts, j, dt):
    rows(im, t, starts, [(1, '프로젝트', '내 저장소 안에 만들기'), (2, '첫 커밋', 'GitHub에 올리기'), (3, '만들 게임', '한 줄로 적어 두기')],
         title='오늘의 과제', top=230, height=140)


LIB, NEW, SET, LOW = (0, 0, 1514, 720), (560, 330, 1320, 692), (760, 460, 1260, 690), (0, 430, 798, 810)
MINE = field((316, 786, 512, 818), 'MyProject', bg='#121212', fg='#C8C8C8', pad=26)
GIT = dict(bg='#1D2125', fg='#C9D1D9')
NAMED, PLACED = field((718, 444, 1161, 467), 'UEClass', **GIT), field((718, 584, 1061, 607), 'D:\\', **GIT)          # lower than the boxes (441 to 469, 581 to 610): the text tile is a quarter taller


def kept(o):
    """The same repaint without its fade, for the steps after the one that brought it in (a fade would show the capture's own text again)."""
    return dict(o, at=-1.)


# License of the same window: None, the first choice and the one a new window starts with (GitHub Desktop 4.0), in place of MIT License
UNLICENSED = field((718, 760, 1100, 783), 'None', pad=5, size=30, at=-1., **GIT)
# On 1.1-29: the message of the first commit as the lesson's boards write it. On 1.1-23: the branch a new repository gets, as on the Commit button
SAID = field((43, 992, 551, 1015), '기본 게임 프로젝트 생성', bg='#1D2125', fg='#E1E4E8', pad=5, size=42, at=-1.)
MAIN = field((617, 61, 690, 81), 'main', bg='#111416', fg='#FFFFFF', pad=2, at=-1.)
PUSHED = field((874, 42, 1076, 88), 'Publish repository', size=42, bg='#24292E', fg='#FFFFFF')
MOVED = '예전 Bridge 창  ·  지금은 Fab에서 받습니다'
PUBLISH = dict(x=560, y=190, w=800, title='Publish repository', lines=[('Name     UEClass', 'text'), ('Keep this code private', 'check')], button='Publish repository')
CONTENT = dict(x=520, y=170, w=880, title='Add Content to the Project', tabs=(('Blueprint', 'C++', 'Content'), 'Content'), lines=[('Starter Content', 'item')], button='+  Add to Project')
LOCATE = dict(x=520, y=200, w=880, title='설치 위치 선택', lines=[('설치할 폴더와 필요한 용량', 'text'), ('옵션', 'item')], button='설치')
OPTIONS = dict(x=520, y=150, w=880, title='설치 옵션', lines=[('핵심 컴포넌트', 'check'), ('디버깅을 위한 편집기 기호', 'text'), ('타깃 플랫폼  :  Android  ·  iOS  ·  Linux', 'text')], button='적용')
SLOT = dict(x=840, y=250, w=480, title='새로 생긴 칸', lines=[('5.8.4   ▼', 'item')], button='설치')


def chosen(at=-1.):
    """On 1.1-22: Blank chosen instead of Intro To Unreal. The two name plates swap the colours the capture gives a chosen and a plain card.

    The first three take away the blue line around Intro To Unreal's picture: above and at the left with the colour of the panel,
    at the right with the colour of the card's shadow. Each is a little wider than the line, because the line spreads when the picture
    is enlarged, and none reaches left of 336 or above 8, where the corner of a mark around the templates is drawn (a field is painted
    over a mark). A field also paints a small tile 28 high: pad puts that of the line above at the right end, where the third covers it.
    """
    plain, lit, ground, shade = '#2F2F2F', '#0070E0', '#242424', '#131313'
    return [field((336, 8, 440, 11), '', bg=ground, pad=102.3, at=at, size=14), field((336, 9, 338, 112), '', bg=ground, pad=0, at=at, size=14),
            field((438, 11, 440, 112), '', bg=shade, pad=0, at=at, size=14),
            field((337, 110, 439, 163), '', bg=plain, at=at, size=14), field((340, 112, 438, 130), 'Intro To Unreal', bg=plain, fg='#BBBBBB', pad=0, at=at),
            field((448, 110, 550, 163), '', bg=lit, at=at, size=14), field((451, 112, 548, 130), 'Blank', bg=lit, fg='#FFFFFF', pad=0, at=at)]


def both(at=-1.):
    """On 1.1-22: Project Defaults as Blank shows it, BLUEPRINT and C++ side by side with BLUEPRINT chosen (the capture has Intro To Unreal, which has no C++)."""
    return [field((948, 534, 1141, 559), '', bg='#0F0F0F', at=at, size=14), field((949, 535, 1068, 558), '', bg='#383838', at=at, size=14),
            field((980, 538, 1040, 555), 'BLUEPRINT', bg='#383838', fg='#FFFFFF', pad=0, at=at), field((1093, 538, 1130, 555), 'C++', bg='#0F0F0F', fg='#C0C0C0', pad=0, at=at)]


def blank_side(at=-1.):
    """On 1.1-22: name and description of Blank at the right (TP_BlankBP/Config/TemplateDefs.ini) in place of Intro To Unreal's."""
    return [field((840, 212, 1256, 426), '', bg='#242424', at=at, size=14), field((844, 220, 1100, 248), 'Blank', bg='#242424', fg='#FFFFFF', pad=0, at=at),
            field((844, 256, 1244, 277), 'A clean empty project with no code.', bg='#242424', fg='#C0C0C0', pad=0, at=at)]


def located(at=-1.):
    return field((146, 696, 732, 712), 'D:\\UEClass', at=at)          # the text tile is a quarter taller than this and must stay inside the box (694 to 714)


BROWSE = (0, 0, 836, 398)
SEEN, SHOT, PAGE, HEADING = (302, 160, 931, 459), (302, 133, 931, 432), (220, 60, 1280, 565), (296, 100, 524, 142)
KIND['2.3-05'] = '예전 Bridge 화면'
TEMPLATES = (136, 0, 836, 333)
LOWER = (302, 170, 931, 469)
WEB = (300, 40, 2047, 872)
ORDER = [
('게임 엔진이 하는 일', [
    dict(take='7.1-07', track=[(20, 219), (45, 85), (120, 219)], steps=[
    S(0, '스페이스 바', '캐릭터가 뛰어오릅니다', over=[key(960, 800, 'Space')]),
    S(1, '바닥의 그림자', '캐릭터를 따라 움직입니다', focus=(800, 715, 1020, 850)),
    S(2, '전부 직접 만들어야 할까?', '')]),
    [S(0, '게임 엔진이 하는 일', '', view=(302, 133, 931, 432)), S(2, '언리얼 엔진 설치', '에픽게임즈 런처부터', pic='1.1-20'),
    S(3, '첫 프로젝트', 'MyProject', pic='1.1-28')],
    dict(board=engine, steps=[S(0, '게임 엔진  ·  Game Engine', '자주 쓰는 기능을 모아 둔 프로그램'), S(2, '화면 그리기', '카메라에 보이는 모습 계산'),
    S(2, '입력 받기', '키보드, 마우스, 패드', late=1.05), S(3, '충돌 계산', '물체끼리 부딪혔는지 확인')]),
    dict(board=scratch, steps=[S(0, '엔진이 게임을 움직입니다', '자동차의 엔진처럼'), S(2, '엔진 없이 만든다면', '이 기능을 모두 직접 작성'),
        S(3, '화면을 그리는 부분만 해도', '시간이 아주 오래 걸립니다'), S(5, '그래서 엔진 위에서', '준비된 기능을 불러 씁니다')]),
    dict(take='7.1-07', track=[(20, 46), (46, 48), (48, 121), (125, 152), (152, 152)], steps=[
    S(0, '점프 하나를 나눠 보기', ''),
    S(1, '키를 눌렀는지', '엔진이 알려 주는 것', over=[key(960, 800, 'Space'), chip(330, 120, '엔진이 알려 줍니다', 'green', size=40, screen=True)]),
    S(1, '발이 바닥에 닿았는지', '엔진이 알려 주는 것', late=1.35, focus=(690, 595, 900, 775),
      over=[chip(330, 120, '엔진이 알려 줍니다', 'green', size=40, screen=True)]),
    S(3, '얼마나 높이 뛸지', '우리가 정하는 것', over=[chip(1590, 120, '우리가 정합니다', 'gold', size=40, screen=True), arrow((1180, 790), (1180, 420), at=.3, screen=True)]),
    S(4, '한 번 더 뛸 수 있는지', '우리가 정하는 것', over=[chip(1590, 120, '우리가 정합니다', 'gold', size=40, screen=True), chip(1180, 330, '한 번 더?', 'gold', size=40, screen=True)])]),
    dict(board=loop, steps=[S(0, '한 장씩 빠르게 넘기는 그림', ''), S(2, '입력 확인', '한 장을 그릴 때마다'), S(3, '물체 옮기기', ''), S(3, '화면 그리기', '', late=1.5),
        S(4, '1초에 수십 번', '그래서 움직이는 것처럼 보입니다')]),
    [S(0, '카메라의 자리와 방향', '여기서 보이는 모습을 계산', pic='1.1-03', view=(302, 160, 931, 459)),
    S(3, '카메라가 가까이', '의자가 크게 보입니다', pic='1.1-04', view=(302, 205, 931, 504), focus=(535, 236, 762, 500)),
    S(4, '의자의 크기는 그대로', '보는 자리만 달라졌습니다', pic='1.1-04', view=(302, 205, 931, 504))],
    [S(0, '화면에 보이는 모양', '', view=LOWER), S(1, '그려져 있는 의자', '', focus=(470, 280, 735, 452), view=LOWER), S(2, '막는 범위가 없으면', '캐릭터가 통과합니다', view=LOWER),
     S(4, '보이는 모양  ·  막는 모양', '따로 정합니다', view=LOWER), S(5, '막는 모양만 그린 화면', '뷰 모드  Player Collision', pic=('1.2-modes', 510))],
]),
('유니티와 언리얼', [
    dict(board=versus, steps=[S(0, '어떤 엔진이 더 좋을까?', ''), S(2, '만들려는 게임에 따라', ''), S(3, '어떤 게임을 만들지', ''), S(4, '어떤 기기에서 실행할지', '')]),
    dict(board=unreal_side, steps=[S(0, '언리얼  ·  Unreal', '정교한 그래픽을 만드는 기능'), S(2, '규모가 큰 3D 게임', ''), S(3, '영화와 건축 장면', ''),
        S(4, '기능이 많은 만큼', '처음에는 설정할 곳을 찾는 데 시간')]),
    dict(board=unity_side, steps=[S(0, '유니티  ·  Unity', '단순한 화면 구성'), S(1, 'C#', '동작을 만드는 언어'), S(2, '작은 게임, 모바일 게임', '빠르게 만들어 결과 확인'),
        S(4, '두 엔진 모두 같은 일', '쓰는 도구와 작업 순서가 다릅니다')]),
    dict(board=purpose, steps=[S(0, '목적도 함께 생각하기', ''), S(1, '그래픽스 프로그래머가 목표라면', '그리는 코드를 직접 짜 보기'), S(4, '게임을 만드는 것이 목표라면', '엔진을 쓰는 편이 유리')]),
    dict(board=finish, steps=[S(0, '엔진이 게임을 완성해 주지는 않습니다', ''), S(2, '큰 프로젝트', '몇 년씩 걸리기도 합니다'), S(3, '출시하지 못하는 경우도', ''),
        S(4, '첫 목표', '게임 하나를 끝까지 완성하기'), S(6, '좋은 엔진', '게임의 크기와 플랫폼에 맞는 엔진')]),
    dict(board=layouts, steps=[S(0, '두 에디터의 화면', '이름은 달라도 하는 일은 같습니다'), S(1, 'Scene  =  Viewport', '가운데의 장면', late=.7),
    S(2, 'Project  =  Content Browser', '아래쪽 재료'), S(2, 'Inspector  =  Details', '오른쪽에서 고칠 값', late=1.3), S(3, '하나를 익혀 두면', '다른 엔진도 금방 적응합니다')]),
]),
('언리얼에 준비된 것', [
    dict(board=prepared, steps=[S(0, '언리얼에 준비된 것', ''), S(1, '프로젝트 세팅  ·  Project Settings', '기능별로 모여 있는 설정'), S(1, 'Input', '입력', late=.8),
        S(1, 'Collision', '충돌', late=1.3), S(1, 'Physics', '물리', late=1.8), S(2, 'Rendering', '렌더링'), S(3, '지금은 그대로', '이미 준비된 기능')]),
    dict(board=door, steps=[S(0, '문 하나를 여는 장면', 'E 키를 누르면 열리는 문'), S(2, '입력', '키를 눌렀는지'), S(3, '충돌', '문 앞에 서 있는지'), S(3, '움직임', '문을 움직이기', late=1.6),
        S(4, '렌더링', '달라진 그림자 다시 그리기'), S(5, '짧은 장면 하나에도', '여러 기능이 함께 쓰입니다')]),
    [S(0, '모델을 만들 줄 몰라도', ''), S(2, '기본 도형', 'Shape_Cube, Shape_Cylinder', focus=(448, 40, 656, 172)), S(4, '의자 대신 큐브', '높이만 맞춰서 시작', pic='2.1-06', view=SHOT),
     S(5, '모양은 나중에', '준비되면 바꾸기', pic='1.1-30', focus=(440, 245, 770, 415), view=SHOT)],
    [S(0, '재료의 이름', '', pic='1.1-26'), S(1, '텍스처  ·  Texture', '나무, 벽돌 같은 평평한 그림'), S(2, '머티리얼  ·  Material', '빛을 받는 방식까지 정한 표면', pic='1.1-12'),
     S(4, '소리', '', pic='1.1-15'), S(4, '불꽃 효과', '', pic='1.1-17', view=(150, 0, 1010, 410), late=1.1), S(5, '에셋  ·  Asset', '게임에 쓰는 재료 하나하나', pic='1.1-26')],
    [S(0, '직접 만들기 어렵다면', '', pic='1.1-12'), S(1, 'Fab', '에픽게임즈의 에셋 상점  ·  fab.com', pic='2.3-05', focus=(1030, 144, 1206, 196), view=WEB, over=[chip(700, 250, MOVED, screen=True)]),
     S(2, '무료 자료', '익숙해질 때까지 활용', pic='2.3-05', view=WEB, over=[chip(700, 250, MOVED, at=-1., screen=True)]),
     S(4, '받는 방법', '2장에서 가구를 가져올 때', pic='2.3-05', focus=(1650, 1040, 1880, 1104), view=(300, 290, 2047, 1122), over=[chip(1610, 783, '예전 Bridge 창  ·  지금은 Fab', screen=True)])],
]),
('필요한 기능부터', [
    dict(board=cockpits, steps=[S(0, '조종석 두 개', ''), S(1, '경비행기', '왼쪽'), S(1, '여객기', '오른쪽', late=1.4), S(2, '둘 다 하늘을 납니다', '여객기에는 스위치가 훨씬 많습니다'),
        S(4, '언리얼 에디터를 처음 열면', '오른쪽 조종석에 앉은 기분')]),
    dict(board=need, steps=[S(0, '모든 스위치를 한꺼번에?', ''), S(2, '꼭 필요한 것부터', '비행에 필요한 것 먼저'), S(3, '나머지는 하나씩', '필요할 때 배우기'), S(4, '엔진도 똑같이', '지금 할 일에 필요한 기능부터')]),
    dict(board=goal, steps=[S(0, '엔진은 아주 큰 프로그램', '오랜 시간에 걸쳐 만들어졌습니다'), S(1, '전부 공부하려면', '끝이 없습니다'), S(2, '우리의 목표', '게임을 만드는 것'),
        S(4, '공부에만 빠지지 않기', ''), S(5, '만들면서 필요한 만큼씩', '')]),
    dict(board=practice, steps=[S(0, '연습하는 방법', ''), S(1, '따라 하기', '설명을 보면서'), S(2, '되돌리기', '실행 취소'), S(3, '혼자 다시', '설명 없이'), S(5, '확인하기', '메뉴 이름보다 화면의 변화'),
        S(7, '이제 실습 환경 만들기', '')]),
]),
('설치하기 전에', [
    dict(board=programs, steps=[S(0, '두 가지 프로그램', ''), S(1, 'Epic Games Launcher', '엔진 설치와 프로젝트 열기'), S(3, 'Unreal Editor', '레벨과 게임 규칙 만들기'),
    S(4, '런처부터 설치', '')]),
    dict(board=royalty, steps=[S(0, '언리얼 엔진', '무료로 내려받아 사용'), S(1, '총매출 100만 달러', '여기까지는 낼 돈 없음'), S(2, '넘은 금액의 5%', '게임을 팔 때의 로열티'),
    S(3, '배우는 동안', '낼 돈 없음  ·  조건은 바뀔 수 있음')]),
    dict(board=spec, steps=[S(0, '권장 사양', '윈도우 기준  ·  2026년 12월 확인'), S(1, '메모리', '32GB'), S(2, '그래픽 메모리', '8GB 이상'), S(3, '권장보다 낮다면', '레벨이 늦게 열릴 수 있음')]),
    dict(board=myspec, steps=[S(0, '시작 버튼 우클릭  →  시스템', ''), S(2, '프로세서와 메모리', '권장 사양과 비교'), S(3, '맥에서도 사용 가능', ''), S(4, 'macOS 버전', '엔진 버전마다 다름  ·  설치 전에 확인')]),
]),
('런처와 언리얼 엔진 설치', [
    dict(board=twice, steps=[S(0, '에픽게임즈 런처', 'unrealengine.com에서 다운로드'), S(2, '설치는 두 번', '런처를 깔아도 엔진은 아직 없습니다'),
     S(3, '1  런처', '방금 설치한 프로그램'), S(4, '2  언리얼 엔진', '런처 안에서 한 번 더 설치')]),
    dict(board=signup, steps=[S(0, '계정이 없다면', '로그인 화면에서 가입'), S(2, '이메일로 가입', '인증 메일의 안내대로 인증'), S(4, '다른 계정으로 가입', 'Google 등')]),
    dict(board=login, steps=[S(0, '로그인', '가입할 때 쓴 방법 고르기'), S(1, 'Google로 가입했다면', '다음에도 Google 선택'), S(3, '같은 계정', '받은 예제가 이 계정의 라이브러리에 모임')]),
    [S(0, '게임 상점', '언리얼 엔진 화면이 아닙니다', focus=(32, 135, 200, 185), view=(0, 0, 1525, 726)), S(1, '언리얼 엔진', '왼쪽 메뉴', focus=(32, 285, 200, 337), view=(0, 0, 1525, 726)),
     S(2, '라이브러리', '위쪽 탭', focus=(694, 34, 824, 88), view=(0, 0, 1525, 726)), S(3, '게임 라이브러리', '이름은 같지만 다른 곳', focus=(32, 215, 200, 262), view=(0, 0, 1525, 726))],
    [S(0, '엔진 버전  +', '누르면 칸이 하나 생깁니다', focus=(306, 125, 465, 185), view=LIB), S(1, '새로 생긴 칸', '버전 숫자와 설치 버튼', view=LIB, over=[dialog(**SLOT)], kind=REMADE),
     S(2, '버전 숫자 옆 화살표', '5.8이 아니면 눌러서 바꾸기', view=LIB, over=[dialog(**SLOT, mark=0, at=-1)], kind=REMADE),
     S(3, '설치', '칸 안의 버튼', view=LIB, over=[dialog(**SLOT, mark='button', at=-1)], late=1.9, kind=REMADE),
     S(4, '남은 공간', '설치 창의 필요 용량과 비교', view=LIB), S(5, '실행', '설치가 끝나면 바뀌는 버튼  ·  화면은 5.4를 설치한 모습', focus=(446, 286, 592, 332), view=LIB)],
    [S(0, '설치 위치를 묻는 창', '', view=LIB, over=[dialog(**LOCATE)], kind=REMADE), S(1, '옵션', '설치할 항목 고르기', view=LIB, over=[dialog(**LOCATE, mark=1)], kind=REMADE),
     S(2, '타깃 플랫폼', 'Android, iOS 같은 다른 기기용 파일', view=LIB, over=[dialog(**OPTIONS, mark=2)], kind=REMADE),
     S(4, '디버깅을 위한 편집기 기호', '오류를 추적할 때 쓰는 파일', view=LIB, over=[dialog(**OPTIONS, mark=1)], kind=REMADE),
     S(5, '그대로 두기', '컴퓨터용 게임만 만들 때', view=LIB, over=[dialog(**OPTIONS)], kind=REMADE), S(7, '나중에 추가', '설치한 엔진의 옵션에서', focus=(306, 210, 612, 356), view=LIB)],
    [S(0, '강의 화면', '대부분 5.8에서 촬영', pic='1.1-30'), S(1, '버전이 다르면', '메뉴의 위치나 이름이 조금 다를 수 있음', focus=(306, 210, 612, 356), view=LIB),
     S(3, '같은 이름의 메뉴 찾기', '', pic='1.1-30', focus=(56, 2, 566, 26), view=(0, 0, 640, 305)),
     S(4, '프로젝트는 처음 만든 버전으로', '', focus=(296, 445, 760, 830), view=(0, 300, 1500, 1014))],
    [S(0, '라이브러리의 세 칸', ''), S(1, '엔진 버전', '설치한 엔진', focus=(296, 120, 640, 390)), S(2, '내 프로젝트', '내가 만든 프로젝트', focus=(296, 445, 760, 830)),
     S(3, '보관함', '받아 둔 자료  ·  Fab 라이브러리로 보일 수 있음', focus=(296, 940, 2960, 1660)), S(4, '내 프로젝트', '처음에는 비어 있어도 괜찮음', focus=(296, 445, 760, 830))],
]),
('GitHub Desktop', [
    dict(board=history, steps=[S(0, '프로젝트보다 먼저', '작업 기록을 준비합니다'), S(2, '오늘 안 열리는 레벨', '어제는 잘 열렸습니다'), S(3, '어제 상태로 되돌리기', '남겨 둔 상태가 있어야 합니다'),
     S(4, 'GitHub Desktop', 'desktop.github.com에서 설치')]),
    dict(board=vcs, steps=[S(0, '무엇을 바꿨더라?', '적어 두지 않으면 기억하기 어렵습니다'), S(2, '버전 관리 도구  ·  Version Control', '바뀐 기록을 대신 남겨 줍니다'), S(4, 'Git', '가장 널리 쓰이는 버전 관리 도구'),
        S(5, 'GitHub', '기록을 인터넷에 올려 두는 곳'), S(6, 'GitHub Desktop', '버튼으로 쓰는 프로그램')]),
    dict(board=account, steps=[S(0, 'GitHub 계정', '인터넷 저장소에 올릴 때 필요'), S(2, '계정이 없다면', 'github.com에서 가입'),
        S(3, 'GitHub Desktop을 처음 열면', 'Sign in to GitHub.com  →  브라우저에서 로그인'), S(5, '건너뛰었다면', 'File  →  Options  →  Accounts')]),
    [S(0, 'File  →  New repository', '화면은 다른 저장소를 쓰던 모습', focus=(46, 1, 84, 26), view=(0, 0, 936, 445)), S(1, 'Name', 'UEClass', focus=(715, 437, 1164, 474), view=NEW, over=[NAMED], kind=REMADE),
     S(2, 'Local path', 'D:\\', focus=(715, 577, 1066, 614), view=NEW, over=[kept(NAMED), PLACED], kind=REMADE),
     S(3, '저장소  ·  Repository', '바뀐 기록을 모아 두는 폴더', view=NEW, over=[kept(NAMED), kept(PLACED)], kind=REMADE)],
    [S(0, 'Git ignore', '기록에서 뺄 파일 목록', focus=(711, 676, 1174, 731), view=(560, 540, 1320, 902), over=[kept(PLACED), UNLICENSED], kind=REMADE), S(1, 'Unreal Engine  →  Create repository', '', focus=(857, 835, 1008, 873), view=(560, 540, 1320, 902), over=[kept(PLACED), UNLICENSED], kind=REMADE),
     S(2, '임시 파일', '지워도 언리얼이 다시 만드는 파일', view=(560, 540, 1320, 902), over=[kept(PLACED), UNLICENSED], kind=REMADE), S(3, '.gitignore', '이 설정이 적히는 파일', focus=(711, 676, 1174, 731), view=(560, 540, 1320, 902), over=[kept(PLACED), UNLICENSED], kind=REMADE)],
    dict(board=repo_files, steps=[S(0, 'UEClass 폴더 안', '저장소를 만들면 생기는 것'), S(1, '.gitignore', '기록에서 뺄 목록'), S(3, '.git', '숨김 폴더  ·  기록이 쌓이는 곳'), S(4, '지우지 않기', '')]),
]),
('첫 프로젝트 MyProject', [
    [S(0, '런처의 실행', '', pic='1.1-20', focus=(446, 286, 592, 332), view=LIB), S(1, 'Games', '게임용 템플릿', focus=(18, 7, 322, 109), view=BROWSE),
     S(1, 'Blank', '아무것도 꾸미지 않은 시작 상태', focus=(445, 7, 551, 164), view=BROWSE, over=chosen(.7), late=1.5, kind=REMADE),
     S(2, '템플릿  ·  Template', '미리 꾸며 둔 시작 화면', focus=(336, 7, 776, 326), view=BROWSE, over=chosen(), kind=REMADE),
     S(4, 'Blank', '빈 템플릿으로 시작', focus=(445, 7, 551, 164), view=BROWSE, over=chosen(), kind=REMADE)],
    [S(0, '다른 템플릿', '', focus=(336, 7, 776, 326), view=TEMPLATES, over=chosen(), kind=REMADE), S(1, 'First Person', '인물의 눈으로 보는 시점', focus=(556, 7, 664, 166), view=TEMPLATES, over=chosen(), kind=REMADE),
     S(2, 'Third Person', '캐릭터를 뒤에서 따라가는 시점', focus=(667, 7, 775, 166), view=TEMPLATES, over=chosen(), kind=REMADE),
     S(4, '만들 게임이 정해져 있다면', '템플릿으로 시작하면 빠릅니다', focus=(336, 7, 776, 326), view=TEMPLATES, over=chosen(), kind=REMADE),
     S(6, 'Blank', '넣을 때마다 달라지는 화면을 보려고', focus=(445, 7, 551, 164), view=TEMPLATES, over=chosen(), kind=REMADE)],
    [S(0, '블루프린트', 'C++ 대신 선택', focus=(946, 531, 1071, 562), view=SET, over=both(), kind=REMADE), S(1, '블루프린트  ·  Blueprint', '기능 상자를 선으로 이어 게임을 움직이는 방식', pic='6.1-19'),
     S(3, 'Target Platform', 'Desktop', focus=(938, 574, 1250, 602), view=SET, over=both(), kind=REMADE), S(4, 'Quality Preset', 'Maximum', focus=(938, 605, 1250, 633), view=SET, over=both(), kind=REMADE)],
    [S(0, 'C++로도 만들 수 있지만', '', focus=(1066, 531, 1143, 562), view=SET, over=both(), kind=REMADE), S(1, '블루프린트로 시작', '', focus=(946, 531, 1071, 562), view=SET, over=both(), kind=REMADE),
     S(2, '화면과 버튼이 많은 에디터', '처음에는 익숙해지는 것이 먼저', pic='1.1-30'), S(5, '코드는 나중에', '', pic='1.1-30'), S(6, '블루프린트', '에디터부터 손에 익히기', pic='6.1-19')],
    [S(0, 'Project Location', 'D:\\UEClass', focus=(36, 688, 772, 721), view=LOW, over=[located(0.)], kind=REMADE),
     S(1, 'Project Name', 'MyProject  →  Create', focus=(880, 688, 1246, 721), view=(462, 430, 1260, 810), over=[located(), *both()], kind=REMADE),
     S(2, '이름은 영문으로', '폴더 이름도 함께', view=(0, 420, 1260, 810), over=[located(), *both(), *blank_side()], kind=REMADE)],
    [S(0, '첫 실행', '준비할 것이 많아 오래 걸립니다'), S(1, '셰이더  ·  Shader', '색과 빛을 화면에 그리는 작은 프로그램', focus=(6, 318, 200, 346)), S(4, '기다리기', '퍼센트가 올라가면 정상')],
    [S(0, '뷰포트', '넓은 땅이 보이면 성공', focus=(35, 125, 1281, 852)), S(1, '화면은 5.4', '프로젝트 이름은 NeonCity', focus=(1300, 1, 1392, 27)),
     S(3, '제목 표시줄', 'MyProject인지 확인', focus=(1300, 1, 1392, 27), view=(796, 0, 1592, 379))],
    dict(board=inside, steps=[S(0, 'MyProject 폴더', '탐색기에서 열기'), S(1, 'MyProject.uproject', '프로젝트를 여는 파일'), S(3, 'Content', '레벨과 재료'), S(4, 'Config', '설정'),
        S(5, 'Saved, Intermediate', '지워도 엔진이 다시 만드는 임시 파일')]),
]),
('작업 기록 남기기', [
    dict(board=tree_before, steps=[S(0, '옮길 파일 하나', ''), S(1, '.gitignore', 'UEClass 폴더에 있음'), S(2, 'MyProject', '한 칸 더 안쪽', late=1.0), S(4, '그대로 두면', '임시 파일까지 기록됨')]),
    dict(board=tree_after, steps=[S(0, '.gitignore 잘라 내기', '탐색기에서 Ctrl + X'), S(1, 'MyProject에 붙여 넣기', 'Ctrl + V'), S(2, 'MyProject.uproject', '옆에 보이면 맞는 자리')]),
    [S(0, 'Changes', '바뀐 파일 목록', focus=(2, 130, 280, 164), view=(0, 0, 575, 274)), S(1, 'Config, MyProject.uproject', '화면은 스타터 콘텐츠가 든 다른 프로젝트의 예', focus=(2, 200, 557, 344), view=(0, 150, 575, 424)),
     S(3, 'Saved, Intermediate', '보이면 .gitignore 위치 다시 확인', view=(0, 560, 575, 834)),
     S(5, 'Content', '비어 있는 동안은 목록에 없음  ·  화면은 다른 프로젝트', focus=(2, 345, 557, 418), view=(0, 150, 575, 424))],
    [S(0, '커밋 메시지  →  Commit', '예: 기본 게임 프로젝트 생성', focus=(38, 984, 557, 1019), view=(0, 937, 575, 1211), over=[SAID], kind=REMADE),
     S(1, 'Commit', '내 컴퓨터에 기록', focus=(2, 1174, 557, 1209), view=(0, 937, 575, 1211), over=[SAID], kind=REMADE),
     S(3, 'Publish repository', '위쪽 줄의 버튼  ·  로그인한 계정으로 올라갑니다', pic='1.1-23', focus=(872, 40, 1078, 90), view=(560, 0, 1320, 362), over=[PUSHED, MAIN], kind=REMADE),
     S(4, 'Keep this code private', '체크하면 비공개', pic='1.1-23', view=(560, 0, 1320, 362), over=[kept(PUSHED), MAIN, dialog(**PUBLISH, mark=1)], kind=REMADE)],
    dict(board=push, steps=[S(0, 'Commit', '내 컴퓨터에만 남는 기록'), S(1, '작업을 계속하면', '새 커밋이 내 컴퓨터에만 쌓입니다'), S(2, 'Push origin', '인터넷 저장소에 반영'), S(4, '작업을 마칠 때마다', 'Commit  →  Push')]),
    dict(board=big, steps=[S(0, '하나 알아 둘 것', ''), S(1, '100MB가 넘는 파일', 'GitHub가 받지 않습니다'), S(3, '큰 모델, 큰 텍스처', ''), S(4, 'Git LFS', '큰 파일을 따로 보관하는 기능  ·  Large File Storage'),
        S(5, '지금은 필요 없음', '큰 파일을 넣게 될 때 설정'), S(7, '설정 방법', '위키 글 아래의 링크')]),
    [S(0, '산 에셋, 받아 온 자료', '', pic='1.1-26'), S(2, '공개 저장소', '누구나 그대로 가져갈 수 있습니다', view=(560, 0, 1320, 362), over=[kept(PUSHED), MAIN, dialog(**PUBLISH)], kind=REMADE),
     S(4, 'Keep this code private', '체크해서 비공개로', view=(560, 0, 1320, 362), over=[kept(PUSHED), MAIN, dialog(**PUBLISH, mark=1, at=-1.)], kind=REMADE)],
]),
('스타터 콘텐츠 가져오기', [
    [S(0, '의자와 테이블', '', pic='1.1-30', focus=(440, 245, 770, 415), view=(302, 133, 931, 432)), S(1, '벽돌 무늬', '', pic='1.1-11', focus=(250, 44, 1130, 160)),
     S(2, '스타터 콘텐츠  ·  Starter Content', '에픽게임즈가 만든 연습용 자료', focus=(28, 100, 146, 130)),
     S(3, '5.8에는 없음', '5.7부터 빠졌습니다', over=[chip(690, 660, '언리얼 5.6   있음', 'green', size=48, screen=True), chip(1260, 660, '언리얼 5.8   없음', 'red', at=.9, size=48, screen=True)]),
     S(4, '5.6에서 가져오기', '', over=[chip(690, 660, '언리얼 5.6', 'green', size=48, screen=True), chip(1260, 660, '언리얼 5.8', 'gold', size=48, screen=True), arrow((850, 660), (1100, 660), 'gold', at=.2, screen=True)])],
    [S(0, '엔진 버전  +  →  5.6', '5.8은 그대로 두고 하나 더', focus=(306, 125, 465, 185), view=LIB),
     S(2, 'StarterBox', 'Blank로 만든 빈 프로젝트', pic='1.1-22', focus=(880, 688, 1246, 721), view=(462, 430, 1260, 810), over=[field((974, 696, 1238, 712), 'StarterBox'), *both()], kind=REMADE),
     S(3, '저장소 밖의 폴더', '다 옮기면 지워도 됨', pic='1.1-22', focus=(36, 688, 772, 721), view=LOW, over=[field((146, 696, 732, 712), 'D:\\')], kind=REMADE)],
    [S(0, '콘텐츠 드로어  →  추가', '드로어 단축키 Ctrl + Space', pic='5.4-02', focus=(18, 412, 78, 444)), S(2, '피처 또는 콘텐츠 팩 추가', 'Add Feature or Content Pack', pic='5.4-02', focus=(84, 58, 306, 86)),
     S(3, 'Content 탭', 'Starter Content', pic='5.4-02', over=[dialog(**CONTENT, mark='tab')], kind=REMADE), S(4, 'Add to Project', '프로젝트에 추가', pic='5.4-02', over=[dialog(**CONTENT, mark='button')], kind=REMADE),
     S(4, 'StarterContent', '새로 생긴 폴더', focus=(244, 44, 340, 168), late=1.4)],
    dict(board=migrate, steps=[S(0, 'StarterContent 우클릭  →  이주', 'Migrate'), S(1, '함께 복사할 파일', '모양과 재질, 재질이 쓰는 그림까지'), S(2, '한꺼번에 복사', '빠지는 파일이 없습니다', late=.9), S(3, 'MyProject  →  Content', '받을 폴더로 지정')]),
    [S(0, 'MyProject를 5.8로 열기', ''), S(1, 'StarterContent', '이 폴더가 보이면 성공', focus=(28, 100, 146, 130)), S(2, '5.6을 설치하기 어렵다면', '의자 대신 큐브로 연습', pic='2.1-06', view=(302, 133, 931, 432)),
     S(4, '파일  →  새 레벨  →  Basic', '스타터 콘텐츠 없이 시작할 때', focus=(282, 50, 408, 242), pic='4.3-02')],
]),
('열어 보고 정리하기', [
    [S(0, '에디터 닫기', '', pic='1.1-28', focus=(1560, 1, 1590, 24)), S(1, '내 프로젝트', '', focus=(296, 445, 760, 830), view=LIB[:3] + (840,), over=[MINE], kind=REMADE), S(2, 'MyProject 더블 클릭', '', focus=(316, 606, 512, 824), view=LIB[:3] + (840,), over=[MINE], kind=REMADE),
     S(3, '바로 열리는 에디터', '템플릿을 다시 고르지 않음', pic='1.1-28')],
    dict(board=homework, steps=[S(0, '오늘의 과제', ''), S(1, '프로젝트', '내 저장소 안에 만들기'), S(2, '첫 커밋', 'GitHub에 올리기'), S(3, '만들 게임', '한 줄로 적어 두기'),
        S(4, '게임을 정해 두면', '필요한 기능을 고르기 쉽습니다')]),
    dict(board=recap, steps=[S(0, '엔진이 맡는 일', '그리기, 입력, 충돌'), S(1, '우리가 정하는 일', '게임의 규칙'), S(2, '오늘 만든 것', 'MyProject'), S(3, '다음 시간', '의자를 놓고 움직이기')]),
]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
