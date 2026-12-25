"""1.1 언리얼 엔진의 세계로: steps and boards. See early.py for the format."""
import functools
import math

from PIL import Image, ImageDraw

from opening import box, font, ivory, ln, ramp, tx
from early import (BLUE, GOLD, GREEN, INK, LINE, PANEL, RED, REMADE, SUB, S, arrow, cards, chip, dialog, field, key, pic_of, rows)
import walk_frames as base

ZONE = [(7, '게임 엔진이 하는 일'), (9, '설치하기 전에'), (14, '런처와 언리얼 엔진 설치'), (17, 'GitHub Desktop'),
        (22, '첫 프로젝트 MyProject'), (26, '작업 기록 남기기'), (31, '스타터 콘텐츠 가져오기'), (34, '열어 보고 정리하기')]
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


LIB, NEW, SET, LOW = (0, 0, 1514, 720), (560, 330, 1320, 692), (760, 460, 1260, 690), (0, 430, 798, 810)
MINE = field((316, 786, 512, 818), 'MyProject', bg='#121212', fg='#C8C8C8', pad=26)
GIT = dict(bg='#1D2125', fg='#C9D1D9')
NAMED, PLACED = field((718, 441, 1161, 470), 'UEClass', **GIT), field((718, 581, 1063, 610), 'D:\\', **GIT)
PUBLISH = dict(x=560, y=190, w=800, title='Publish repository', lines=[('Name     UEClass', 'text'), ('Keep this code private', 'check')], button='Publish repository')
CONTENT = dict(x=520, y=170, w=880, title='Add Content to the Project', tabs=(('Blueprint', 'C++', 'Content'), 'Content'), lines=[('Starter Content', 'item')], button='+  Add to Project')
SCENES = {
1: dict(take='7.1-07', track=[(20, 219), (45, 85), (120, 219)], steps=[
    S(0, '스페이스 바', '캐릭터가 뛰어오릅니다', over=[key(960, 800, 'Space')]),
    S(1, '바닥의 그림자', '캐릭터를 따라 움직입니다', focus=(800, 715, 1020, 850)),
    S(2, '전부 직접 만들어야 할까?', '')]),
2: [S(0, '게임 엔진이 하는 일', '', view=(302, 133, 931, 432)), S(2, '언리얼 엔진 설치', '에픽게임즈 런처부터', pic='1.1-20'),
    S(3, '첫 프로젝트', 'MyProject', pic='1.1-28')],
3: dict(board=engine, steps=[S(0, '게임 엔진  ·  Game Engine', '자주 쓰는 기능을 모아 둔 프로그램'), S(2, '화면 그리기', '카메라에 보이는 모습 계산'),
    S(2, '입력 받기', '키보드, 마우스, 패드', late=1.05), S(3, '충돌 계산', '물체끼리 부딪혔는지 확인')]),
4: dict(take='7.1-07', track=[(20, 46), (46, 48), (48, 121), (125, 152), (152, 152)], steps=[
    S(0, '점프 하나를 나눠 보기', ''),
    S(1, '키를 눌렀는지', '엔진이 알려 주는 것', over=[key(960, 800, 'Space'), chip(330, 120, '엔진이 알려 줍니다', 'green', size=40, screen=True)]),
    S(1, '발이 바닥에 닿았는지', '엔진이 알려 주는 것', late=1.35, focus=(690, 595, 900, 775),
      over=[chip(330, 120, '엔진이 알려 줍니다', 'green', size=40, screen=True)]),
    S(3, '얼마나 높이 뛸지', '우리가 정하는 것', over=[chip(1590, 120, '우리가 정합니다', 'gold', size=40, screen=True), arrow((1180, 790), (1180, 420), at=.3, screen=True)]),
    S(4, '한 번 더 뛸 수 있는지', '우리가 정하는 것', over=[chip(1590, 120, '우리가 정합니다', 'gold', size=40, screen=True), chip(1180, 330, '한 번 더?', 'gold', size=40, screen=True)])]),
5: [S(0, '카메라의 자리와 방향', '여기서 보이는 모습을 계산', pic='1.1-03', view=(302, 160, 931, 459)),
    S(3, '카메라가 가까이', '의자가 크게 보입니다', pic='1.1-04', view=(302, 205, 931, 504), focus=(535, 236, 762, 500)),
    S(4, '의자의 크기는 그대로', '보는 자리만 달라졌습니다', pic='1.1-04', view=(302, 205, 931, 504))],
6: dict(board=layouts, steps=[S(0, '두 에디터의 화면', '이름은 달라도 하는 일은 같습니다'), S(1, 'Scene  =  Viewport', '가운데의 장면', late=.7),
    S(2, 'Project  =  Content Browser', '아래쪽 재료'), S(2, 'Inspector  =  Details', '오른쪽에서 고칠 값', late=1.3), S(3, '하나를 익혀 두면', '다른 엔진도 금방 적응합니다')]),
7: dict(board=programs, steps=[S(0, '두 가지 프로그램', ''), S(1, 'Epic Games Launcher', '엔진 설치와 프로젝트 열기'), S(3, 'Unreal Editor', '레벨과 게임 규칙 만들기'),
    S(4, '런처부터 설치', '')]),
8: dict(board=royalty, steps=[S(0, '언리얼 엔진', '무료로 내려받아 사용'), S(1, '총매출 100만 달러', '여기까지는 낼 돈 없음'), S(2, '넘은 금액의 5%', '게임을 팔 때의 로열티'),
    S(3, '배우는 동안', '낼 돈 없음  ·  조건은 바뀔 수 있음')]),
9: dict(board=spec, steps=[S(0, '권장 사양', '윈도우 기준  ·  2026년 12월 확인'), S(1, '메모리', '32GB'), S(2, '그래픽 메모리', '8GB 이상'), S(3, '권장보다 낮다면', '레벨이 늦게 열릴 수 있음')]),
10: dict(board=twice, steps=[S(0, '에픽게임즈 런처', 'unrealengine.com에서 다운로드'), S(2, '설치는 두 번', '런처를 깔아도 엔진은 아직 없습니다'),
     S(3, '1  런처', '방금 설치한 프로그램'), S(4, '2  언리얼 엔진', '런처 안에서 한 번 더 설치')]),
11: dict(board=login, steps=[S(0, '로그인', '가입할 때 쓴 방법 고르기'), S(1, 'Google로 가입했다면', '다음에도 Google 선택'), S(3, '같은 계정', '받은 예제가 이 계정의 라이브러리에 모임')]),
12: [S(0, '게임 상점', '언리얼 엔진 화면이 아닙니다', focus=(32, 135, 200, 185), view=(0, 0, 1525, 726)), S(1, '언리얼 엔진', '왼쪽 메뉴', focus=(32, 285, 200, 337), view=(0, 0, 1525, 726)),
     S(2, '라이브러리', '위쪽 탭', focus=(694, 34, 824, 88), view=(0, 0, 1525, 726)), S(3, '게임 라이브러리', '이름은 같지만 다른 곳', focus=(32, 215, 200, 262), view=(0, 0, 1525, 726))],
13: [S(0, '엔진 버전  +', '설치할 버전 추가', focus=(306, 125, 465, 185), view=LIB), S(1, '5.8  →  설치', '화면은 5.4를 설치한 모습', focus=(306, 210, 612, 356), view=LIB),
     S(2, '남은 공간', '설치 창의 필요 용량과 비교', view=LIB), S(3, '실행', '설치가 끝나면 바뀌는 버튼', focus=(446, 286, 592, 332), view=LIB)],
14: [S(0, '라이브러리의 세 칸', ''), S(1, '엔진 버전', '설치한 엔진', focus=(296, 120, 640, 390)), S(2, '내 프로젝트', '내가 만든 프로젝트', focus=(296, 445, 760, 830)),
     S(3, '보관함', '받아 둔 자료  ·  Fab 라이브러리로 보일 수 있음', focus=(296, 940, 2960, 1660)), S(4, '내 프로젝트', '처음에는 비어 있어도 괜찮음', focus=(296, 445, 760, 830))],
15: dict(board=history, steps=[S(0, '프로젝트보다 먼저', '작업 기록을 준비합니다'), S(2, '오늘 안 열리는 레벨', '어제는 잘 열렸습니다'), S(3, '어제 상태로 되돌리기', '남겨 둔 상태가 있어야 합니다'),
     S(4, 'GitHub Desktop', 'desktop.github.com에서 설치')]),
16: [S(0, 'File  →  New repository', '', focus=(46, 1, 84, 26), view=(0, 0, 936, 445)), S(1, 'Name', 'UEClass', focus=(715, 437, 1164, 474), view=NEW, over=[NAMED], kind=REMADE),
     S(2, 'Local path', 'D:\\', focus=(715, 577, 1066, 614), view=NEW, over=[NAMED, PLACED], kind=REMADE), S(3, '저장소  ·  Repository', '바뀐 기록을 모아 두는 폴더', view=NEW, over=[NAMED, PLACED], kind=REMADE)],
17: [S(0, 'Git ignore', '기록에서 뺄 파일 목록', focus=(711, 676, 1174, 731), view=(560, 540, 1320, 902), over=[PLACED], kind=REMADE), S(1, 'Unreal Engine  →  Create repository', '', focus=(857, 835, 1008, 873), view=(560, 540, 1320, 902), over=[PLACED], kind=REMADE),
     S(2, '임시 파일', '지워도 언리얼이 다시 만드는 파일', view=(560, 540, 1320, 902), over=[PLACED], kind=REMADE), S(3, '.gitignore', '이 설정이 적히는 파일', focus=(711, 676, 1174, 731), view=(560, 540, 1320, 902), over=[PLACED], kind=REMADE)],
18: [S(0, '런처의 실행', '', pic='1.1-20', focus=(446, 286, 592, 332), view=LIB), S(1, 'Games', '게임용 템플릿', focus=(18, 7, 322, 109)), S(1, 'Blank', '아무것도 꾸미지 않은 시작 상태', focus=(445, 7, 551, 164), late=1.5),
     S(2, '템플릿  ·  Template', '미리 꾸며 둔 시작 화면', focus=(336, 7, 776, 326)), S(4, 'Blank', '빈 템플릿으로 시작', focus=(445, 7, 551, 164))],
19: [S(0, '블루프린트', 'C++ 대신 선택', focus=(983, 531, 1109, 563), view=SET), S(1, '블루프린트  ·  Blueprint', '기능 상자를 선으로 이어 게임을 움직이는 방식', pic='6.1-19'),
     S(3, 'Target Platform', 'Desktop', focus=(938, 574, 1250, 602), view=SET), S(4, 'Quality Preset', 'Maximum', focus=(938, 605, 1250, 633), view=SET)],
20: [S(0, 'Project Location', 'D:\\UEClass', focus=(36, 688, 772, 721), view=LOW, over=[field((146, 692, 732, 718), 'D:\\UEClass')], kind=REMADE),
     S(1, 'Project Name', 'MyProject  →  Create', focus=(880, 688, 1246, 721), view=(462, 430, 1260, 810)), S(2, '이름은 영문으로', '폴더 이름도 함께', view=(0, 420, 1260, 810), over=[field((146, 692, 732, 718), 'D:\\UEClass')], kind=REMADE)],
21: [S(0, '첫 실행', '준비할 것이 많아 오래 걸립니다'), S(1, '셰이더  ·  Shader', '색과 빛을 화면에 그리는 작은 프로그램', focus=(6, 318, 200, 346)), S(4, '기다리기', '퍼센트가 올라가면 정상')],
22: [S(0, '뷰포트', '넓은 땅이 보이면 성공', focus=(35, 125, 1281, 852)), S(1, '화면은 5.4', '프로젝트 이름은 NeonCity', focus=(1300, 1, 1392, 27)),
     S(3, '제목 표시줄', 'MyProject인지 확인', focus=(1300, 1, 1392, 27), view=(796, 0, 1592, 379))],
23: dict(board=tree_before, steps=[S(0, '옮길 파일 하나', ''), S(1, '.gitignore', 'UEClass 폴더에 있음'), S(2, 'MyProject', '한 칸 더 안쪽', late=1.0), S(4, '그대로 두면', '임시 파일까지 기록됨')]),
24: dict(board=tree_after, steps=[S(0, '.gitignore 잘라 내기', '탐색기에서 Ctrl + X'), S(1, 'MyProject에 붙여 넣기', 'Ctrl + V'), S(2, 'MyProject.uproject', '옆에 보이면 맞는 자리')]),
25: [S(0, 'Changes', '바뀐 파일 목록', focus=(2, 130, 280, 164), view=(0, 0, 575, 274)), S(1, 'Config, Content', '실제 목록에는 앞에 MyProject가 붙음', focus=(2, 200, 557, 344), view=(0, 150, 575, 424)),
     S(2, 'Saved, Intermediate', '보이면 .gitignore 위치 다시 확인', view=(0, 560, 575, 834))],
26: [S(0, '커밋 메시지  →  Commit', '예: 기본 게임 프로젝트 생성', focus=(38, 984, 557, 1019), view=(0, 937, 575, 1211)), S(1, 'Commit', '내 컴퓨터에 기록', focus=(2, 1174, 557, 1209), view=(0, 937, 575, 1211)),
     S(3, 'Publish repository', '위쪽 줄의 버튼', pic='1.1-23', focus=(872, 40, 1078, 90), view=(560, 0, 1320, 362), over=[field((874, 42, 1076, 88), 'Publish repository', size=42, bg='#24292E', fg='#FFFFFF')], kind=REMADE),
     S(4, 'Keep this code private', '체크하면 비공개', pic='1.1-23', view=(560, 0, 1320, 362), over=[dialog(**PUBLISH, mark=1)], kind=REMADE)],
27: [S(0, '의자와 테이블', '', pic='1.1-30', focus=(440, 245, 770, 415), view=(302, 133, 931, 432)), S(1, '벽돌 무늬', '', pic='1.1-11', focus=(250, 44, 1130, 160)),
     S(2, '스타터 콘텐츠  ·  Starter Content', '에픽게임즈가 만든 연습용 자료', focus=(28, 100, 146, 130)),
     S(3, '5.8에는 없음', '5.7부터 빠졌습니다', over=[chip(690, 660, '언리얼 5.6   있음', 'green', size=48, screen=True), chip(1260, 660, '언리얼 5.8   없음', 'red', at=.9, size=48, screen=True)]),
     S(4, '5.6에서 가져오기', '', over=[chip(690, 660, '언리얼 5.6', 'green', size=48, screen=True), chip(1260, 660, '언리얼 5.8', 'gold', size=48, screen=True), arrow((850, 660), (1100, 660), 'gold', at=.2, screen=True)])],
28: [S(0, '엔진 버전  +  →  5.6', '5.8은 그대로 두고 하나 더', focus=(306, 125, 465, 185), view=LIB),
     S(2, 'StarterBox', 'Blank로 만든 빈 프로젝트', pic='1.1-22', focus=(880, 688, 1246, 721), view=(462, 430, 1260, 810), over=[field((974, 692, 1238, 718), 'StarterBox')], kind=REMADE),
     S(3, '저장소 밖의 폴더', '다 옮기면 지워도 됨', pic='1.1-22', focus=(36, 688, 772, 721), view=LOW, over=[field((146, 692, 732, 718), 'D:\\')], kind=REMADE)],
29: [S(0, '콘텐츠 드로어  →  추가', '드로어 단축키 Ctrl + Space', pic='5.4-02', focus=(18, 412, 78, 444)), S(2, '피처 또는 콘텐츠 팩 추가', 'Add Feature or Content Pack', pic='5.4-02', focus=(84, 58, 306, 86)),
     S(3, 'Content 탭', 'Starter Content', pic='5.4-02', over=[dialog(**CONTENT, mark='tab')], kind=REMADE), S(4, 'Add to Project', '프로젝트에 추가', pic='5.4-02', over=[dialog(**CONTENT, mark='button')], kind=REMADE),
     S(4, 'StarterContent', '새로 생긴 폴더', focus=(244, 44, 340, 168), late=1.4)],
30: dict(board=migrate, steps=[S(0, 'StarterContent 우클릭  →  이주', 'Migrate'), S(1, '함께 복사할 파일', '모양과 재질, 재질이 쓰는 그림까지'), S(2, '한꺼번에 복사', '빠지는 파일이 없습니다', late=.9), S(3, 'MyProject  →  Content', '받을 폴더로 지정')]),
31: [S(0, 'MyProject를 5.8로 열기', ''), S(1, 'StarterContent', '이 폴더가 보이면 성공', focus=(28, 100, 146, 130)), S(2, '5.6을 설치하기 어렵다면', '의자 대신 큐브로 연습', pic='2.1-06', view=(302, 133, 931, 432))],
32: [S(0, '버튼이 많아 보여도', ''), S(2, '외우지 않아도 됩니다', ''), S(3, '지금 쓸 버튼 하나', '', pic='1.1-30', focus=(478, 52, 512, 86)), S(4, '무엇이 달라졌는지 확인', '', pic='1.1-30', focus=(302, 133, 931, 507))],
33: [S(0, '에디터 닫기', '', pic='1.1-28', focus=(1560, 1, 1590, 24)), S(1, '내 프로젝트', '', focus=(296, 445, 760, 830), view=LIB[:3] + (840,), over=[MINE], kind=REMADE), S(2, 'MyProject 더블 클릭', '', focus=(316, 606, 512, 824), view=LIB[:3] + (840,), over=[MINE], kind=REMADE),
     S(3, '바로 열리는 에디터', '템플릿을 다시 고르지 않음', pic='1.1-28')],
34: dict(board=recap, steps=[S(0, '엔진이 맡는 일', '그리기, 입력, 충돌'), S(1, '우리가 정하는 일', '게임의 규칙'), S(2, '오늘 만든 것', 'MyProject'), S(3, '다음 시간', '의자를 놓고 움직이기')]),
}
