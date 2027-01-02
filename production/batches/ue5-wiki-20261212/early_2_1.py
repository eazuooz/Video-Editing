"""Pictures of lesson 2.1: one mesh, many actors; parts attached to one actor. Takes in viewport/takes_2_1.py."""
import numpy as np

from early import *

KIND = {f'2.1-{n:02d}': '5.4 화면' for n in (3, 4, 11, 12, 13, 14, 20, 21, 23, 24, 29, 30, 31, 32, 33, 34)}
ADD, SHAPE, CUBE_ROW, PLANE_ROW = (18, 8, 72, 44), (15, 306, 270, 335), (270, 317, 430, 347), (270, 439, 430, 467)
MENU = (0, 0, 438, 480)
PARTS = [('Cube (인스턴스)', 'item'), ('Cube1', 'item')]
NEW_PART = [('Cube (인스턴스)', 'item'), ('Cube', 'item')]          # what the list says before the lesson gives the part its own name


def deg(name, axis=1):
    return lambda s: f"{s['values'][name]['rot'][axis]:.0f}°"


def one(name, word, axis, digits=0, unit=''):
    return lambda s: f"{round(s['values'][name][word][axis], digits) + 0.:.{digits}f}{unit}"


# --- the panel follows the film: another name and another small picture in the box ------------------------

TEXTURES = 'D:/YamyamProduction/ue5-wiki/v1/work/textures/'


@functools.lru_cache(16)
def thumb(kind, color=(.62, .62, .62), shine=0., size=58):
    """A shaded cone or ball in front of black, the way the editor shows an asset. color may be the name of a texture."""
    n = size * 4
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1
    if kind == 'cone':
        wide = np.clip(.78 * (y + .84) / 1.4, 1e-3, .78)
        inside = (y > -.84) & (np.abs(x) <= wide) & ((y <= .56) | (x ** 2 / .61 + (y - .56) ** 2 / .05 <= 1))
        nx, ny = x / wide, np.full_like(x, -.35)
    else:
        x, y = x / .94, y / .94
        inside, nx, ny = x * x + y * y <= 1, x, y
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    light = np.clip(-.5 * nx - .55 * ny + .67 * nz, 0, 1)[..., None]
    if isinstance(color, str):
        skin = np.asarray(Image.open(TEXTURES + color + '.png').convert('RGB').resize((n, n)), float) / 255
        u, v = np.arctan2(nx, np.maximum(nz, 1e-3)) / math.pi + .5, np.arcsin(np.clip(ny, -1, 1)) / math.pi + .5
        color = skin[(v * n * 2).astype(int) % n, (u * n * 2).astype(int) % n]
    out = np.where(inside[..., None], np.clip(np.asarray(color) * (.16 + 1.05 * light) + shine * light ** 14, 0, 1), .05)
    return Image.fromarray((out * 255).astype('uint8')).resize((size, size), Image.LANCZOS)


def boxed(name_at, picture_at, entries):
    """beside(change=...): entries[step] = None or (name, small picture); name_at = the box, picture_at = its small picture."""
    def change(pic, j):
        if entries[j]:
            name, small = entries[j]
            d = ImageDraw.Draw(pic)
            d.rectangle(name_at, fill='#0F0F0F')
            d.text((name_at[0] + 1, (name_at[1] + name_at[3]) / 2), name, font=font(14), fill='#C4C4C4', anchor='lm')
            pic.paste(small.resize((picture_at[2] - picture_at[0], picture_at[3] - picture_at[1])), picture_at[:2])
    return change


MESHES = boxed((319, 45, 480, 64), (240, 42, 297, 98), [None, ('Cone', thumb('cone')), ('Sphere', thumb('ball')), None])
SKINS = boxed((322, 40, 480, 59), (243, 38, 299, 94), [None, None, None, ('M_Brick_Clay_New', thumb('ball', 'Brick_Clay_New_D')), ('M_Metal_Gold', thumb('ball', (.95, .68, .25), .7)), ('M_Wood_Pine', thumb('ball', (.86, .68, .44)))])


def answers(im, t, starts, j, dt):
    cards(im, t, starts, [((0, 1), '스태틱 메시', '어떤 모양인가', ('2.1-mesh', 110), (480, 60, 1440, 900)), (2, '트랜스폼', '자리, 방향, 크기', ('2.1-handles', 20), (480, 100, 1440, 940)),
                          (3, '머티리얼', '겉모습', ('2.1-dress', 100), (480, 100, 1440, 940))], top=120)


def recap(im, t, starts, j, dt):
    if j == 3:
        cards(im, t, starts, [(3, '2.2 레벨을 구성하는 부품', '방에 조명과 카메라 놓기', ('2.1-actors', 230), None)], size=(1100, 560), top=70)
        return
    cards(im, t, starts, [(0, '모양', '스태틱 메시', ('2.1-mesh', 110), (480, 60, 1440, 900)), (1, '자리와 방향과 크기', '트랜스폼', ('2.1-handles', 20), (480, 100, 1440, 940)),
                          (1, '겉모습', '머티리얼', ('2.1-dress', 100), (480, 100, 1440, 940))], top=120)


def tools(im, t, starts, j, dt):
    r = cards(im, t, starts, [((0, 1), '이동', '끝이 뾰족하다', ('2.1-handles', 20), (560, 200, 1360, 880)), ((0, 1), '회전', '둥근 선이다', ('2.1-handles', 65), (560, 200, 1360, 880)),
                              ((0, 2), '크기', '네모가 붙어 있다', ('2.1-handles', 110), (560, 200, 1360, 880))], top=90, wait=True)
    if j == 3:
        draw_over(im, [key(a[0] + 70, a[1] + 74, name, .1 + .2 * i) for i, (a, name) in enumerate(zip(r, 'WER'))], dt, None)


FLOOR_LINE = [chip(330, 470, '바닥  Z 0', 'blue', -1, 34, True)]
Z = ('위치  Z', 'blue')
def beneath(take, index, point, dx=-190, dy=46):
    """Place for a chip under a point of the level."""
    x, y = spot(take, index, point)
    return x + dx, y + dy


# --- boards of the longer lesson (2026-12-26) ---------------------------------------------------

def fade(im, q, draw):
    """Draw on a copy and blend it in."""
    if q > 0:
        layer = im.copy()
        draw(layer)
        im.paste(Image.blend(im, layer, min(1., q)))


KINDS = [('기본 레벨  ·  베이직 (Basic)', 'item'), ('빈 레벨 (Empty Level)', 'item')]
FILES = [('새 레벨', 'item'), ('레벨 열기', 'item'), ('현재 레벨 저장', 'item'), ('모두 저장', 'item')]


def new_level(im, t, starts, j, dt):
    """File > New Level asks for the kind: a floor with light, or nothing at all."""
    if j <= 2:
        draw_over(im, [dialog(560, 120, 800, '파일', FILES, mark=0 if j >= 1 else None, at=-1)], dt, None) if j < 2 else draw_over(im, [dialog(460, 180, 1000, '새 레벨', KINDS, '생성', at=-1)], dt, None)
        return
    if j == 5:
        draw_over(im, [dialog(460, 180, 1000, '레벨 저장', [('이름을 적고, 저장할 폴더를 고릅니다', 'text'), ('MyLevel', 'item')], '저장', 'button', at=-1)], dt, None)
        return
    black = Image.new('RGB', (1920, 1080), '#000000')
    cards(im, t, starts, [(3, '기본 레벨 (Basic)', '바닥  ·  조명  ·  하늘', ('5.3-walk', 14), (700, 60, 1900, 860)), (4, '빈 레벨 (Empty Level)', '아무것도 없음', black, None)], size=(780, 520), top=110)


@functools.lru_cache(None)
def solid(n=2):
    """Corners and triangles of a cube seen from above its corner, in a unit square."""
    a, b = math.cos(math.radians(30)), .5
    P = lambda x, y, z: ((x - y) * a, (x + y) * b - z)
    top = [P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)]
    left, right = [P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)], [P(1, 0, 1), P(1, 1, 1), P(1, 1, 0), P(1, 0, 0)]
    return top, left, right


@functools.lru_cache(None)
def cube_picture():
    """The cube of the step before, with the lines of its triangles."""
    im = Image.new('RGB', (900, 600), '#0B0F14')
    d = ImageDraw.Draw(im)
    for k, (face, fill) in enumerate(zip(solid(), ('#7FB3CC', '#2F6F8C', '#22506A'))):
        pts = [(450 + x * 250, 300 + y * 250) for x, y in face]
        d.polygon(pts, fill=fill)
        d.line(pts + pts[:1], fill=ivory, width=6)
        d.line([pts[0], pts[2]] if k == 0 else [pts[1], pts[3]], fill=GOLD, width=5)
    return im


def points(im, t, starts, j, dt):
    """Three points, a triangle, a square of two, a cube of six squares; a chair has thousands."""
    d = ImageDraw.Draw(im)
    if j >= 4:
        q = ramp(t, starts[4], starts[4] + .3)
        fade(im, q, lambda layer: cards(layer, t, [0., 0.], [((0, 1), '큐브', '삼각형 12개', cube_picture(), None), ((0, 1), '의자', '삼각형이 훨씬 많다', ('2.1-mesh', 7), (270, 150, 1310, 870))], size=(776, 500), top=100))
        return
    cx, cy, s = (960, 470, 250) if j >= 3 else (960, 440, 300)
    if j < 3:
        square = [(cx - s, cy + s), (cx + s, cy + s), (cx + s, cy - s), (cx - s, cy - s)]
        if j >= 1:
            fade(im, ramp(t, starts[1] + .5, starts[1] + 1.), lambda layer: ImageDraw.Draw(layer).polygon(square[:3], fill='#22506A'))
        if j >= 2:
            fade(im, ramp(t, starts[2] + .2, starts[2] + .7), lambda layer: ImageDraw.Draw(layer).polygon([square[0], square[2], square[3]], fill='#2F6F5C'))
        shown = 1 if t < .5 else 2 if t < .9 else 3
        if j >= 1:
            for k in range(3):
                q = ramp(t, starts[1] + .15 * k, starts[1] + .15 * k + .3)
                a, b = square[k], square[(k + 1) % 3]
                if q > 0:
                    ln(im, [a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], GOLD, 7)
        if j >= 2:
            for a, b in ((square[2], square[3]), (square[3], square[0])):
                q = ramp(t, starts[2], starts[2] + .4)
                ln(im, [a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], GREEN, 7)
        for k in range(4 if j >= 2 else shown):
            x, y = square[k]
            d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=ivory if k < 3 else GREEN, outline=INK, width=3)
        name = ('점', '점 세 개  =  삼각형', '삼각형 두 개  =  네모난 면')[j]
        tx(im, (960, 836), name, 50, GOLD, 'mm')
        return
    faces = solid()
    for k, (face, fill) in enumerate(zip(faces, ('#7FB3CC', '#2F6F8C', '#22506A'))):
        q = ramp(t, starts[3] + .35 * k, starts[3] + .35 * k + .35)
        pts = [(cx + x * s * 1.2, cy + (y - .1) * s * 1.2) for x, y in face]

        def draw(layer, pts=pts, fill=fill):
            e = ImageDraw.Draw(layer)
            e.polygon(pts, fill=fill)
            e.line(pts + pts[:1], fill=ivory, width=6)
            e.line([pts[0], pts[2]] if k == 0 else [pts[1], pts[3]], fill=GOLD, width=4)
        fade(im, q, draw)
    tx(im, (960, 836), '네모난 면 여섯 개  =  큐브', 50, GOLD, 'mm')


def homework(im, t, starts, j, dt):
    rows(im, t, starts, [(0, '새 레벨', '기본 레벨로 시작하기'), (1, '건물', '도형 다섯 개로 세우기'), (2, '합치기', '두 개를 하나로  →  Meshes 폴더'), (3, '세 번 놓기', '저장한 모델'), (4, '하나만', '머티리얼 바꾸기')], title='오늘의 과제', top=160, height=120)


def hands(im, t, starts, j, dt):
    """Four things to do again and again."""
    k = round(t * 60)
    boxes = [(110, 60, 940, 440), (980, 60, 1810, 440), (110, 480, 940, 860), (980, 480, 1810, 860)]
    for n, (r, (take, a, b, name)) in enumerate(zip(boxes, (('2.1-six', 0, 395, '옮기기'), ('2.1-ninety', 40, 250, '돌리기'), ('2.1-shapes', 48, 383, '크기 바꾸기'), ('2.1-dress', 0, 245, '머티리얼 바꾸기')))):
        span = b - a
        at = a + (k % (2 * span) if k % (2 * span) < span else 2 * span - k % (2 * span))
        play(im, r, take, at, (.08, .1, .92, .784))
        w = font(38).getlength(name) + 44
        box(im, (r[0] + 14, r[3] - 74, round(r[0] + 14 + w), r[3] - 14), INK, 10, GOLD if j < 4 and n == int(t * .8) % 4 else LINE, 3)
        tx(im, (r[0] + 14 + w / 2, r[3] - 44), name, 38, ivory, 'mm')


FOLDERS = [('All', 0), ('콘텐츠', 1), ('Meshes', 2), ('StarterContent', 2)]
MATERIALS = (8, 160, 212, 366)          # 2.1-31: the folder tree of the Content Drawer, All ... Particles
EDITOR = (1540, 114, 2082, 416)         # 2.1-32: Details of the mesh editor, two slots with the plain material
SLOTS = (1520, 84, 2081, 382)           # 2.1-33: the same panel with two different materials
RIGHT_PAIR = (1100, 262, 1900, 790)     # 2.1-slots: the pair on the right only
LOCK = (144, 102, 174, 132)             # 2.1-14: the padlock beside Scale
AS_FILMED = [field((x, 44, x + 83, 60), text, at=-1, pad=3) for x, text in ((247, '0.0'), (341, '0.0'), (435, '50.0'))]          # lower than the boxes (42 to 62): the text tile is a quarter taller
HEIGHT = lambda at=-1: values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2)), (('스케일  Z', 'blue'), one('Cube', 'scale', 2, 1))], 570, at)


@functools.lru_cache(None)
def joined():
    """The two joined cubes as the filmed take shows them, for the small picture of the saved model."""
    return pic_of(('2.1-slots', 0)).crop((235, 245, 815, 825)).resize((380, 380), LANCZOS)


def drawer(im, folder, tile):
    """A drawn Content Drawer: Content > Meshes with SampleCubeMesh in it. folder, tile: 0 ... 1, how far each has appeared."""
    x0, y0, x1, y1 = 150, 60, 1770, 860
    box(im, (x0 + 10, y0 + 12, x1 + 10, y1 + 12), '#07090B', 14)
    box(im, (x0, y0, x1, y1), '#22272C', 14, '#56656E', 3)
    tx(im, (x0 + 36, y0 + 44), '콘텐츠 드로어', 38, ivory)
    ln(im, [(x0 + 2, y0 + 86), (x1 - 2, y0 + 86)], '#3E4F59', 2)
    ln(im, [(x0 + 580, y0 + 88), (x0 + 580, y1 - 2)], '#3E4F59', 2)
    row = None
    for k, (name, depth) in enumerate(FOLDERS):
        cy, left = y0 + 160 + 92 * k, x0 + 44 + 60 * depth
        if name == 'Meshes':
            row = (x0 + 16, cy - 40, x0 + 564, cy + 40)
            fade(im, folder, lambda layer: box(layer, row, '#3A5370', 8))
        box(im, (left, cy - 26, left + 52, cy + 26), '#C9A24B', 8)
        tx(im, (left + 72, cy), name, 38, ivory)
    tx(im, (x0 + 620, y0 + 136), '콘텐츠', 32, SUB)
    fade(im, folder, lambda layer: tx(layer, (x0 + 620 + round(font(32).getlength('콘텐츠')), y0 + 136), '  >  Meshes', 32, SUB))
    card = (x0 + 640, y0 + 190, x0 + 640 + 404, y0 + 190 + 540)

    def asset(layer):
        box(layer, card, '#2C3238', 10, '#56656E', 2)
        layer.paste(joined(), (card[0] + 12, card[1] + 12))
        ln(layer, [(card[0] + 12, card[1] + 396), (card[2] - 12, card[1] + 396)], '#3CC8D8', 5)
        base.fit_text(layer, card[0] + 20, card[1] + 444, 'SampleCubeMesh', 38, 364, ivory)
        tx(layer, (card[0] + 20, card[1] + 500), '스태틱 메시', 30, SUB)
    fade(im, tile, asset)
    return row, card


def saved(im, t, starts, j, dt):
    """Scene: open the drawer, click Content > Meshes, the saved model is there."""
    row, card = drawer(im, ramp(t, starts[1], starts[1] + .3) if j >= 1 else 0., ramp(t, starts[2], starts[2] + .35) if j >= 2 else 0.)
    return (None, row, card)[j]


def opened(im, t, starts, j, dt):
    """Scene: a double click in the drawer, then the Details of the mesh editor with its two slots (2.1-32)."""
    if j == 0:
        return drawer(im, 1., 1.)[1]
    pic = pic_of('2.1-32')
    cam = camera(pic, EDITOR, None)
    im.paste(paint(pic, cam).crop((0, 0, W, EDGE)), (0, 0))
    mark = (None, None, (1545, 203, 2062, 414), (1762, 270, 2040, 340), (1762, 240, 1920, 263), (1545, 266, 2062, 414))[j]
    return mark and onto(mark, cam)


GAME = '2.1-game'
BUTTONS = lambda at, hot=None: [chip(500, 400 + 120 * i, name, 'gold' if hot == i else 'sub', at + .2 * i if at >= 0 else -1, 52, True) for i, name in enumerate(('게임 시작', '옵션', '종료'))]
TITLE = lambda at=-1: chip(500, 210, '몬스터 사냥', 'gold', at, 84, True)
GONE = lambda at: [frame(around('2.1-light', 100, *CHAIRS[k]), 'gold', at, True) for k in 'AB']
CHAIRS = dict(A=((-38, -157, 0), (38, -77, 112)), B=((-38, 77, 0), (38, 157, 112)))
HERO, BOSS, SHOT = (lambda i: spot(GAME, i, (0, 0, 215))), (lambda i: spot(GAME, i, (560, 0, 285))), (lambda i: spot(GAME, i, (270, 0, 185)))
SIXVAL = lambda at=-1: values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, at)
CTRL = lambda name, at=.1: [key(180, 120, 'Ctrl', at), chip(300, 120, '+', 'sub', at, 36, True), key(400, 120, name, at)]
ORDER = [
('2.1 레벨과 액터', [
    dict(take='2.1-ten', track=[(0, 80), (80, 95), (96, 230), (230, 335)], steps=[
        S(0, '의자 열 개'), S(1, '모델도 열 개가 필요할까?', over=[chip(960, 80, '의자 모델  1개?  10개?', 'gold', .1, 42, True)]), S(2, '하나만 뒤로 빼면'), S(3, '나머지 아홉 개는?')]),
    [S(0, '2.1 레벨과 액터 만들기', pic=('2.1-shapes', 380)), S(1, '큐브와 공 놓기', pic=('2.1-ball', 30, 137)), S(2, '붙여서 하나의 모양으로', pic=('2.1-copies', 0, 200))],
]),
('게임 화면과 레벨', [
    dict(take=GAME, track=[(0, 60), (60, 110), (110, 150), (90, 179)], steps=[
        S(0, '시작 화면', '게임을 켜면 처음 나오는 곳', over=[TITLE(.2)]), S(1, '주인공과 버튼', '', over=[TITLE(), *BUTTONS(.3)[:2]]), S(2, '종료 버튼', '', over=[TITLE(), *BUTTONS(-1)[:2], BUTTONS(.05)[2]]),
        S(3, '시작 화면  =  레벨 하나', '', over=[TITLE(), *BUTTONS(-1), chip(960, 820, '타이틀 레벨', 'green', .2, 46, True)])]),
    dict(take=GAME, track=[(180, 240), (240, 560), (632, 780), (0, 120)], steps=[
        S(0, '시작을 누르면', '플레이 레벨로', over=[chip(960, 90, '플레이 레벨', 'green', .2, 46, True)]), S(1, '보스를 잡고 나면', '', over=[chip(960, 90, '플레이 레벨', 'green', -1, 46, True)]),
        S(2, '엔딩 레벨', '', over=[chip(500, 330, '축하합니다!', 'gold', .3, 84, True), chip(960, 820, '엔딩 레벨', 'green', .2, 46, True)]), S(3, '다시 시작 화면으로', '', over=[TITLE(), *BUTTONS(-1), chip(960, 820, '타이틀 레벨', 'green', .2, 46, True)])]),
    dict(take='2.1-actors', track=[(0, 35), (36, 113), (114, 191), (192, 269)], steps=[
        S(0, '액터 (Actor)', '레벨에 놓는 모든 것'), S(1, '의자와 테이블', '눈에 보이는 물건'), S(2, '라이트', '빛을 비춘다'), S(3, '카메라', '찍을 자리를 정한다')]),
    dict(take=GAME, track=[(200, 260), (262, 262), (281, 281), (281, 281), (281, 281)], steps=[
        S(0, '플레이 레벨 속 액터', ''), S(1, '주인공과 보스', '', over=[chip(*HERO(262), '주인공', 'green', .1, 40, True), chip(*BOSS(262), '보스', 'red', .6, 40, True)]),
        S(2, '총알 하나하나도 액터', '', over=[chip(*HERO(281), '주인공', 'green', -1, 40, True), chip(*BOSS(281), '보스', 'red', -1, 40, True), chip(*SHOT(281), '총알', 'gold', .1, 40, True)]),
        S(3, '화면에 붙어 있는 글자', '점수, 버튼', over=[chip(260, 80, '점수  1200', 'blue', .1, 46, True), chip(1660, 80, '일시 정지', 'blue', .4, 46, True)]),
        S(4, '위젯 (Widget)', '액터와 따로 만듭니다', over=[chip(260, 80, '점수  1200', 'blue', -1, 46, True), chip(1660, 80, '일시 정지', 'blue', -1, 46, True), chip(960, 200, '화면 위에 붙이는 것  =  위젯', 'gold', .1, 42, True)])]),
    dict(board=new_level, steps=[S(0, '새 레벨 만들기', '파일 메뉴'), S(1, '파일  →  새 레벨', ''), S(2, '종류를 고르는 창', ''), S(3, '기본 레벨 (Basic)', '바닥과 조명, 하늘'), S(5, '빈 레벨 (Empty Level)', '새까만 화면'), S(6, '이름을 붙여 저장', 'Ctrl + S')]),
]),
('빛과 카메라', [
    [S(0, '의자가 있어도', '', pic=('2.1-light', 0, 59)), S(1, '눈 아이콘으로 숨기기', 'DirectionalLight', (6, 230, 298, 252), pic='1.2-32', view=(0, 190, 330, 347)), S(3, '새까매진 화면', '', pic=('2.1-light', 60, 179)),
     S(4, '의자는 그대로 있다', '비춰 주는 빛이 없을 뿐', pic=('2.1-light', 179), over=GONE(.1))],
    [S(0, '포인트 라이트 (Point Light)', '전구 주변이 밝아진다', pic=('2.1-light', 160, 329)), S(2, '스포트라이트 (Spot Light)', '한쪽만 비춘다', pic=('2.1-light', 330, 479)), S(3, '물건만 놓는다고 끝이 아니다', '', pic=('2.1-light', 479)),
     S(4, '빛이 비치는 곳까지 계산', '', pic=('2.1-light', 0, 59))],
    [S(0, '카메라가 찍은 화면', '우리가 보는 전부', pic=('2.1-actors', 192, 269)), S(2, '다가가면', '크게 보인다', pic=('1.2-wheel', 20, 190)), S(3, '옆으로 돌아가면', '옆모습이 보인다', pic=('1.2-angles', 40, 200)), S(4, '레벨은 그대로', '보는 자리만 달라진다', pic=('1.2-angles', 234, 418))],
    [S(0, '플레이 (Play)', '', (484, 62, 510, 90), pic='1.2-05', view=(303, 40, 930, 338)), S(1, '엔진이 준비해 둔 카메라', '', pic=('1.2-walk', 0, 160)), S(2, '내가 정한 자리에서', '카메라 액터', pic=('2.2-working', 340, 461)),
     S(3, '그 카메라로 본 화면', '', pic=('2.2-seen', 10)), S(4, '방법은 다음 시간에', '2.2', pic=('2.2-seen', 10))],
    [S(0, '스카이 애트머스피어 (Sky Atmosphere)', '하늘을 그린다', pic=('2.1-sky', 0, 59)), S(2, '포그 (Fog)', '먼 곳을 뿌옇게', pic=('2.1-sky', 0, 59)), S(3, '포그를 숨기면', '', pic=('2.1-sky', 50, 179), over=[chip(960, 90, '포그  숨김', 'gold', .4, 42, True)]),
     S(4, '스카이 애트머스피어를 숨기면', '', pic=('2.1-sky', 230, 389), over=[chip(960, 90, '스카이 애트머스피어  숨김', 'gold', .4, 42, True)]), S(5, '사라지는 것이 맡은 일', '', pic=('2.1-sky', 380, 449))],
    dict(take='2.1-empty', track=[(0, 71), (72, 143), (144, 287), (288, 383)], steps=[
        S(0, '가구가 없는 빈방'), S(1, '아무것도 안 놓아도 될까?'), S(2, '바닥과 벽, 빛'), S(3, '플레이어 스타트', '처음 설 자리')]),
]),
('액터가 가진 정보', [
    dict(take='2.1-three', track=[(0, 60), (60, 110), (110, 170), (170, 239)], steps=[
        S(0, '정육면체 하나를 부탁하면'), S(1, '모두 같을까?'), S(2, '크기와 자리가 다르다'), S(3, '재료도 다르다', '나무, 금속, 벽돌')]),
    dict(board=answers, steps=[S(0, '세 가지로 나눠서 정한다'), S(1, '스태틱 메시', '모양'), S(2, '트랜스폼', '자리, 방향, 크기'), S(3, '머티리얼', '겉모습')]),
    dict(board=points, steps=[S(0, '점', '3D 모델의 시작'), S(1, '점 세 개', '삼각형'), S(2, '삼각형 두 개', '네모난 면'), S(3, '면 여섯 개', '큐브'), S(4, '복잡한 모델도 같은 원리', '삼각형이 많을 뿐')]),
    dict(take='2.1-mesh', track=[(0, 95), (96, 143), (144, 215), (216, 365)], steps=[
        S(0, '메시 (Mesh)', '점과 면으로 만든 모양'), S(1, '스태틱 메시 (Static Mesh)', '모양이 변하지 않는다'), S(2, '옮겨도'), S(3, '돌려도', '모양은 그대로')]),
]),
('놓기와 돌리기', [
    beside('2.1-04', MENU, [None, SHAPE, CUBE_ROW, None], '2.1-drop', [(0, 10), (0, 10), (18, 150), (150, 227)], middle=.55, steps=[
        S(0, '큐브 놓기'), S(1, '추가  →  셰이프'), S(2, '큐브를 뷰포트로 끌기'), S(3, '아웃라이너에 Cube', over=[dialog(70, 560, 430, '아웃라이너', [('Cube', 'item')], mark=0)])]),
    dict(take='2.1-depth', track=[(0, 107), (108, 300), (300, 323), (324, 503)], steps=[
        S(0, '테이블 바로 옆?'), S(1, '위에서 보면', '한참 뒤에 있다'), S(2, '위에서 한 번'), S(3, '옆에서 한 번')]),
    dict(board=tools, steps=[S(0, '기즈모의 모양'), S(1, '이동과 회전'), S(2, '크기'), S(3, 'W 이동   E 회전   R 크기')]),
    dict(take='2.1-only', track=[(0, 50), (55, 110), (110, 149), (150, 209)], steps=[
        S(0, 'Q  W  E  R', '나란히 있는 네 키', over=[key(180 + 110 * i, 120, name, .1 + .1 * i) for i, name in enumerate('QWER')]), S(1, 'Q  ·  고르기만', '손잡이가 사라진다', over=[key(180, 120, 'Q', .05), frame((955, 280, 1200, 565), at=.5)]),
        S(2, '물건을 고르기만 할 수 있다', '', over=[key(180, 120, 'Q', -1), frame((955, 280, 1200, 565), at=-1)]), S(3, '자꾸 끌게 된다면 Q', '실수로 옮기지 않기', over=[key(180, 120, 'Q', -1), frame((680, 372, 970, 575), at=.1)])]),
    dict(take='2.1-six', track=[(0, 30), (30, 60), (60, 140), (140, 260), (260, 395)], steps=[
        S(0, '위를 향한 화살표', '', over=[SIXVAL(.05)]), S(1, '위로도', '', over=[SIXVAL()]), S(2, '아래로도', '반대로 끌기', over=[SIXVAL()]), S(3, '양옆', '초록 화살표', over=[SIXVAL()]), S(4, '화살표 셋, 방향 여섯', '', over=[SIXVAL()])]),
    dict(take='2.1-ninety', track=[(0, 168), (168, 200), (200, 230), (230, 251)], steps=[
        S(0, '90도 돌리기', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, .05)]), S(1, '처음과 똑같아 보인다', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1)]),
        S(2, '정말 안 돌아갔을까?', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1)]),
        S(3, '회전 값은 90', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1), frame((1276, 118, 1874, 212), 'gold', .1, True)])]),
    dict(take='2.1-ninety', track=[(240, 371), (372, 492), (492, 530), (530, 575)], steps=[
        S(0, '한쪽으로 늘리기', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, .05)]),
        S(1, '다시 90도', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, -1)]),
        S(2, '긴 쪽이 어디로 갔는지 보인다', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, -1)]),
        S(3, '처음으로 돌려놓기', '회전 0,  스케일 1')]),
    [S(0, '디테일 위쪽의 목록', focus=(6, 80, 366, 145)), S(1, '컴포넌트 (Component)', '액터를 이루는 부품', (40, 111, 366, 142)), S(2, '큐브 액터', focus=(6, 80, 366, 110)),
         S(3, '스태틱 메시 컴포넌트', '모양을 보여 준다', (40, 111, 366, 142))],
    dict(take='2.1-car', track=[(0, 35), (36, 191), (192, 389)], steps=[
        S(0, '자동차 액터', '부품을 붙여 만들었다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')])]),
        S(1, '자동차를 고르면', '전부 함께 움직인다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')], mark=0, at=-1)]),
        S(2, '앞바퀴를 고르면', '그 바퀴만 돌아간다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')], mark=1, at=-1)])]),
    [S(0, '설정을 종류별로 보기', focus=(9, 44, 370, 105)), S(1, '안 보이면 전체', focus=(184, 78, 250, 105)), S(2, '검색 칸 비우기', '남은 글자가 있으면 가려진다', (9, 10, 275, 38))],
    [S(0, '버튼에 적힌 이름', '', (9, 44, 370, 105)), S(1, '일반 (General)', '위치, 크기, 모양', (12, 48, 76, 73)), S(2, '피직스 (Physics)', '떨어지고 부딪히는 설정', (289, 48, 365, 73)), S(3, '렌더링 (Rendering)', '화면에 그리는 설정', (12, 78, 88, 103)),
     S(4, '지금은 일반만', '', (12, 48, 76, 73))],
]),
('위치와 크기', [
    dict(take='2.1-trs', track=[(0, 20), (20, 41), (42, 198), (198, 347)], steps=[
        S(0, '위치, 회전, 스케일'), S(1, '트랜스폼 (Transform)', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, .05)]),
        S(2, '위치는 센티미터, 회전은 각도', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, -1)]),
        S(3, '스케일은 몇 배', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, -1)])]),
    dict(take='2.1-xyz', track=[(20, 200), (200, 221), (222, 318), (318, 413)], steps=[
        S(0, 'X 빨강,  Y 초록,  Z 파랑', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, .05)]),
        S(1, '화살표와 같은 색', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)]),
        S(2, 'Z를 100만큼', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)]),
        S(3, '1미터 위로', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)])]),
    [S(0, '끌어서 옮기기', '어울리는 자리를 찾을 때', pic=('2.1-trs', 42, 119)), S(1, '숫자 입력', '정확히 맞출 때', (236, 35, 522, 67), pic='2.1-14'), S(2, '숫자 칸을 누른 채 옆으로', focus=(236, 35, 334, 67), pic='2.1-14', over=[arrow((250, 84), (330, 84), 'gold', .2)]),
         S(3, '값이 조금씩 바뀐다', focus=(236, 35, 334, 67), pic='2.1-14', over=[arrow((250, 84), (330, 84), 'gold', -1)])],
    dict(take='2.1-floor', track=[(0, 29), (30, 170), (170, 200), (200, 233)], steps=[
        S(0, '바닥에 딱 붙이려면'), S(1, 'Z에 0을 넣으면', '반쯤 파묻힌다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, .05)]),
        S(2, '밑면이 아니다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1)]),
        S(3, '한가운데가 기준', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1), chip(470, 300, '큐브의 위치 = 한가운데', 'gold', .1, 38, True), arrow((700, 330), (930, 446), 'gold', .3, True)])]),
    dict(take='2.1-floor', track=[(200, 233), (200, 233), (234, 400)], steps=[
        S(0, '한 변은 1미터'), S(1, '가운데에서 밑면까지 절반', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, .05)]),
        S(2, 'Z를 50으로', '바닥에 딱 맞는다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1)])]),
    [S(0, '높이만 두 배', pic=('2.1-floor', 400, 425)),
     S(1, '스케일 옆 자물쇠', '잠겨 있으면 눌러서 풀기', LOCK, pic='2.1-14', kind=REMADE, over=AS_FILMED + [chip(960, 842, '잠긴 모양이면 한 번 눌러서 풉니다', 'gold', .3, 38, True)]),
     S(2, '열린 모양이면 그대로', '누르면 오히려 잠긴다', LOCK, pic='2.1-14', kind=REMADE, over=AS_FILMED + [chip(960, 842, '이 화면처럼 열린 모양이면 누르지 않습니다', 'gold', .1, 38, True)]),
     S(3, 'Z만 2로', '위아래로 똑같이 늘어난다', pic=('2.1-floor', 426, 617), over=[HEIGHT(.05)]),
     S(5, '늘어난 만큼 올리기', pic=('2.1-floor', 618, 761), over=[HEIGHT()])],
    dict(take='2.1-feet', track=[(0, 20), (20, 47), (48, 179), (180, 359)], steps=[
        S(0, '의자의 기준점'), S(1, '발밑에 있다'), S(2, '키워도 발은 바닥에'), S(3, '화살표가 나오는 곳 확인', '큐브는 가운데')]),
]),
('모양과 겉모습', [
    beside('2.1-20', (0, 0, 549, 109), [(234, 37, 524, 103)] * 4, '2.1-swap', [(0, 59), (60, 119), (120, 179), (180, 239)], split=1000, change=MESHES, steps=[
        S(0, '스태틱 메시 칸', '어떤 모양을 보여 줄지'), S(1, '원뿔이나 공으로'), S(2, '모양만 바뀐다', '자리와 크기는 그대로'), S(3, '다시 큐브로')]),
    beside(['2.1-21', '2.1-31', '2.1-31', '2.1-21', '2.1-21', '2.1-21'], [(0, 0, 553, 100), MATERIALS, MATERIALS] + [(0, 0, 553, 100)] * 3,
           [(236, 32, 524, 99), (58, 325, 168, 347), (58, 325, 168, 347)] + [(236, 32, 524, 99)] * 3, '2.1-dress', [(0, 47), (47, 47), (47, 47), (48, 113), (114, 179), (180, 245)],
           split=1000, change=SKINS, steps=[
        S(0, '머티리얼 (Material)', '겉모습을 정한다'), S(1, '콘텐츠 드로어', 'StarterContent  →  Materials'),
        S(3, '큐브 위로 끌어다 놓기', 'StarterContent  →  Materials', over=[arrow((770, 708), (1390, 540), 'gold', .2, True)]),
        S(4, '벽돌 상자'), S(5, '금속 상자'), S(6, '모양은 그대로', '표면만 달라진다')]),
    dict(take='2.1-pair', track=[(0, 60), (60, 110), (110, 160), (160, 203)], steps=[
        S(0, '나무 상자와 금속 상자'), S(1, '모양은 하나', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', .1, 42, True)]), S(2, '같은 스태틱 메시', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', -1, 42, True)]),
        S(3, '다른 머티리얼', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', -1, 42, True), chip(560, 800, '나무 머티리얼', 'green', .1, 38, True), chip(1360, 800, '금속 머티리얼', 'blue', .3, 38, True)])]),
    dict(take='2.1-same', track=[(0, 20), (20, 47), (48, 160), (160, 167), (168, 230), (230, 377)], steps=[
        S(0, '반대로 해 보기', ''), S(1, '공과 큐브', ''), S(2, '같은 금속 입히기', '', over=[chip(960, 90, '머티리얼  금속', 'gold', .1, 42, True)]), S(3, '모양은 다르고, 겉모습은 같다', '', over=[chip(960, 90, '머티리얼  금속', 'gold', -1, 42, True)]),
        S(4, '모양과 재료를 따로 준비하면', ''), S(5, '여러 가지로 조합', '도형 4개  ·  머티리얼 4개')]),
]),
('부품 붙이기', [
    [S(0, '액터 하나에 도형 더하기', pic=('2.1-ball', 120)), S(1, '툴바의 추가', '레벨에 새 액터', ADD, pic='2.1-04', view=(0, 0, 438, 208)), S(2, '디테일의 추가', focus=(156, 40, 248, 72), pic='2.1-12'),
         S(3, '고른 액터 안에 부품', focus=(156, 40, 248, 72), pic='2.1-12')],
    beside('2.1-23', (0, 40, 668, 430), [(345, 393, 640, 417), (0, 91, 345, 119), (40, 150, 345, 180), (40, 150, 345, 180)], '2.1-ball', [(0, 137), (138, 269), (240, 269), (270, 413)], steps=[
        S(0, '추가  →  스피어'), S(1, 'Cube를 고르고 옮기면', '공도 따라온다'), S(2, '목록에서 Sphere만 고르면'), S(3, '공만 움직인다')]),
    dict(take='2.1-two', track=[(0, 20), (20, 40), (40, 60), (60, 75), (75, 89), (89, 89)], steps=[
        S(0, '새 큐브 하나 놓기', '아웃라이너 이름은 Cube2처럼 번호가 붙을 수 있다'), S(1, '큐브에 큐브 붙이기', '디테일의 추가  →  큐브'), S(2, '하나밖에 안 보인다?'),
        S(3, '같은 자리에 겹쳐 있다', over=[dialog(70, 90, 470, '디테일 위쪽 목록', NEW_PART)]),
        S(4, '목록에 Cube가 하나 더', over=[dialog(70, 90, 470, '디테일 위쪽 목록', NEW_PART, mark=1, at=-1)]),
        S(6, '새로 붙인 쪽  =  Cube1', '이 강의에서 부르는 이름', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1), chip(305, 410, '아래쪽 Cube를 Cube1이라고 부릅니다', 'gold', .2, 32, True)])]),
    dict(take='2.1-two', track=[(75, 89), (90, 312), (312, 350), (350, 392)], steps=[
        S(0, 'Cube1 고르기', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]), S(1, '위치를 하나씩 50으로', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, .05)]),
        S(2, '절반씩 밀려난다', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, -1)]),
        S(3, '모서리만 겹친다', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, -1)])]),
    dict(take='2.1-origin', track=[(0, 59), (60, 119), (120, 251), (252, 461)], steps=[
        S(0, 'Cube1에 0을 넣으면', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, .05)]),
        S(1, '방 한가운데로?', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1), chip(*beneath('2.1-origin', 60, (0, 0, 0)), '방 한가운데  0, 0, 0', 'blue', .1, 36, True)]),
        S(2, '원래 큐브의 자리로', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1), chip(*beneath('2.1-origin', 60, (0, 0, 0)), '방 한가운데  0, 0, 0', 'blue', -1, 36, True)]),
        S(3, '원래 큐브에서 잰 거리', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1)])]),
    dict(take='2.1-two', track=[(610, 644), (645, 776), (777, 891), (891, 920), (920, 962)], steps=[
        S(0, '맨 위의 Cube를 고르면', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0)]), S(1, '둘이 함께 돌아간다', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0, at=-1)]),
        S(2, 'Cube1만 고르면', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]), S(3, '원래 큐브는 그대로', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]),
        S(4, '무엇을 골랐는지 확인', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)])]),
]),
('모델로 저장하기', [
    [S(0, '여러 군데에 쓰고 싶다면', pic=('2.1-two', 380)), S(1, '하나로 저장하기', pic=('2.1-two', 380)), S(2, 'Cube 고르기  →  액터 메뉴', focus=(406, 18, 478, 56), view=(0, 0, 1307, 622)),
         S(3, '스태틱 메시로 변환', focus=(406, 202, 734, 237), view=(380, 100, 980, 386))],
    [S(0, '저장 창', '폴더부터 정한다', view=(0, 0, 561, 327)),
     S(1, '콘텐츠 오른쪽 클릭', '새 폴더', (18, 162, 552, 186), view=(0, 0, 561, 327), over=[mouse(590, 706, 'R', .3), dialog(700, 618, 520, '오른쪽 클릭 메뉴', [('새 폴더', 'item')], mark=0, at=.6)]),
     S(2, '폴더 이름  Meshes', 'Meshes 폴더가 이미 있으면 고르기만', view=(0, 0, 561, 327), over=[dialog(700, 600, 600, '콘텐츠 폴더 안', [('Meshes', 'item'), ('StarterContent', 'item')], mark=0, at=.1)]),
     S(3, 'Meshes 폴더 고르기', '', view=(0, 0, 561, 327), over=[dialog(700, 600, 600, '콘텐츠 폴더 안', [('Meshes', 'item'), ('StarterContent', 'item')], mark=0, at=-1)]),
     S(4, '이름  SampleCubeMesh', '저장', (356, 555, 454, 588), view=(0, 330, 561, 596), kind=REMADE,
       over=[field((54, 503, 552, 523), 'SampleCubeMesh', at=.1), chip(960, 250, '저장 위치   콘텐츠  →  Meshes', 'gold', .2, 40, True)])],
    dict(board=saved, steps=[S(0, '콘텐츠 드로어 열기'), S(1, '콘텐츠  →  Meshes', '폴더 누르기'), S(2, 'SampleCubeMesh', '방금 저장한 모델')]),
    [S(0, '한 덩어리가 된 모델', pic=('2.1-copies', 0, 40)), S(1, '위쪽 큐브만 움직일 수 없다', pic=('2.1-copies', 0, 40)), S(2, '뚜껑을 열어야 한다면', pic=('2.1-lid', 40, 221)), S(3, '뚜껑은 따로 둔다', pic=('2.1-lid', 222, 329))],
    [S(0, '조립할 때 쓴 원래 액터', '지우지 말고 남겨 두기', pic=('2.1-two', 380), over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS)]), S(1, '위쪽 큐브를 옮기고 싶으면', '', pic=('2.1-two', 230, 380), over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]),
     S(2, '원래 액터에서 고치고', '다시 변환하기', pic=('2.1-two', 380), over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0, at=-1)]), S(3, '합친 모델만 남으면', '', pic=('2.1-copies', 20)), S(4, '처음부터 다시 조립', '', pic=('2.1-copies', 20))],
    dict(take='2.1-copies', track=[(0, 20), (20, 47), (48, 210), (210, 281)], steps=[
        S(0, 'SampleCubeMesh'), S(1, '두 번 끌어다 놓기'), S(2, '하나만 돌리고 줄이면', over=[values(1290, 60, '스케일', [('왼쪽', size('Left')), ('오른쪽', size('Right'))], 570, .05)]),
        S(3, '자리와 크기는 액터마다', over=[values(1290, 60, '스케일', [('왼쪽', size('Left')), ('오른쪽', size('Right'))], 570, -1)])]),
    dict(board=opened, steps=[S(0, 'SampleCubeMesh 더블 클릭', '콘텐츠 드로어에서', over=[mouse(1450, 560, 'L', .3), chip(1450, 700, '더블 클릭', 'gold', .5, 36, True)]),
                              S(1, '새 창이 열린다', '스태틱 메시 에디터', kind='5.4 화면'), S(2, '오른쪽 디테일', '머티리얼 슬롯', kind='5.4 화면'), S(3, '재료를 넣는 자리', kind='5.4 화면'),
                              S(4, '큐브 두 개  →  슬롯 두 개', kind='5.4 화면'), S(5, '큐브마다 하나씩', '엘리먼트 0,  엘리먼트 1', kind='5.4 화면')]),
    [S(0, '머티리얼을 슬롯에 끌어다 놓기', 'StarterContent  →  Materials', (1748, 236, 2024, 306), view=SLOTS, over=[chip(1560, 50, '다른 모델에 머티리얼 두 가지를 넣은 화면입니다', 'gold', .2, 28, True)]),
     S(1, '슬롯마다 하나씩', '', (1748, 309, 2024, 381), view=SLOTS, over=[chip(1560, 50, '다른 모델에 머티리얼 두 가지를 넣은 화면입니다', 'gold', -1, 28, True)]),
     S(2, '한쪽은 금속, 한쪽은 나무', '', pic=('2.1-slots', 130, 251), view=RIGHT_PAIR, over=[chip(400, 90, '슬롯 2개  ·  큐브마다 하나씩', 'gold', .1, 42, True)]),
     S(3, '슬롯이 하나만 보인다면', '', pic=('2.1-two', 380), over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS)]),
     S(4, '큐브 두 개가 붙은 액터', '맨 위의 Cube를 고르고 변환했는지 확인', pic=('2.1-two', 380), over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0, at=-1)])],
    dict(take='2.1-copies', track=[(250, 281), (282, 389), (390, 419), (420, 527)], steps=[
        S(0, '모델의 머티리얼을 바꾸면'), S(1, '놓은 것이 모두 바뀐다', over=[chip(960, 90, '같은 원본을 쓰니까', 'gold', .3, 40, True)]), S(2, '하나만 다르게'), S(3, '레벨에서 그 액터만')]),
]),
('바닥과 도형', [
    [S(0, '바닥 깔기', pic=('2.1-plane', 10)), S(1, '셰이프  →  평면', focus=PLANE_ROW, pic='2.1-04', view=(0, 230, 438, 440 + 28)),
         S(2, 'X와 Y를 10으로', pic=('2.1-plane', 40, 200), over=[values(1290, 60, 'Plane  디테일', [('스케일', size('Plane'))], 570, .05)]),
         S(3, '가로세로 10미터', pic=('2.1-plane', 200, 251), over=[values(1290, 60, 'Plane  디테일', [('스케일', size('Plane'))], 570, -1)])],
    dict(take='2.1-plane', track=[(230, 251), (252, 359), (340, 359), (360, 575)], steps=[
        S(0, '잔디 머티리얼', 'StarterContent  →  Materials  ·  M_Ground_Grass'), S(1, '평면 위에 끌어다 놓기'), S(2, '두께가 없는 판'), S(3, '아래에서 올려다보면', '안 보일 수 있다')]),
    dict(take='2.1-shapes', track=[(0, 47), (48, 143), (144, 239), (240, 383)], steps=[
        S(0, '공, 원기둥, 원뿔', over=[chip(*spot('2.1-shapes', 10, (0, -190, 150)), '스피어', 'gold', .1, 36, True), chip(*spot('2.1-shapes', 10, (0, 0, 150)), '실린더', 'gold', .3, 36, True), chip(*spot('2.1-shapes', 10, (0, 190, 150)), '원뿔', 'gold', .5, 36, True)]),
        S(1, '공의 Z를 줄이면'), S(2, '원기둥의 Z를 늘리면'), S(3, '원뿔을 높이면')]),
    [S(0, '공을 옮겨도', '원뿔은 그대로', pic=('2.1-shapes', 384, 540)), S(1, '서로 다른 액터', pic=('2.1-shapes', 540, 599)), S(2, '한 액터에 붙인 부품', '함께 움직였다', pic=('2.1-two', 630, 776))],
    dict(take='2.1-undo', track=[(20, 161), (162, 270), (276, 299), (300, 380), (390, 449), (449, 449)], steps=[
        S(0, 'Ctrl + Z', '되돌리기', over=CTRL('Z', 1.6)), S(1, '한 단계씩 돌아간다', '', over=CTRL('Z', -1)), S(2, '하나 더 필요하면', ''), S(3, 'Ctrl + D', '복사', over=CTRL('D', -1)),
        S(4, 'Delete', '지우기', over=[key(220, 120, 'Delete', -1)]), S(5, '마음껏 만져 보기', '언제든 되돌릴 수 있으니까')]),
    dict(take='2.1-castle', track=[(0, 29), (30, 227), (228, 330), (330, 540), (540, 599)], steps=[
        S(0, '도형만으로 만드는 장면', ''), S(1, '큐브로 성벽, 원기둥으로 기둥', ''), S(2, '원뿔로 지붕', ''), S(3, '처음부터 예쁘지 않아도', ''), S(4, '크기와 자리부터', '')]),
    [S(0, '실제 게임을 만드는 순서', '', pic=('2.1-castle', 440, 599)), S(1, '도형으로 길과 벽', '', pic=('2.1-block', 0, 90)), S(2, '걸어 보면서 크기 고치기', '', pic=('2.1-block', 90, 269)), S(3, '진짜 모델 넣기', '재미있겠다 싶으면', pic=('2.1-block', 270, 491)),
     S(4, '블록아웃 (Blockout)', '형태부터 잡아 보기', pic=('2.1-block', 200))],
]),
('확인과 정리', [
    dict(board=homework, steps=[S(0, '오늘의 과제', '기본 레벨 만들기'), S(1, '작은 건물 세우기', '도형 다섯 개'), S(2, '두 개를 하나로 합치기', 'Meshes 폴더'), S(4, '세 번 놓기', ''), S(5, '하나만 머티리얼 바꾸기', '')]),
    dict(board=hands, steps=[S(0, '어렵지는 않지만', ''), S(1, '손에 익을 시간이 필요하다', ''), S(2, '이렇게도, 저렇게도', ''), S(3, '설명을 안 봐도 될 때까지', ''), S(4, '뒤의 작업이 편해진다', '')]),
    dict(take='2.1-ten', track=[(0, 40), (40, 80), (80, 95), (96, 335)], steps=[
        S(0, '처음 질문'), S(1, '모델은 하나면 된다', over=[chip(960, 80, '의자 모델 1개  →  의자 액터 10개', 'gold', .1, 42, True)]), S(2, '모양은 함께, 자리는 따로', over=[chip(960, 80, '의자 모델 1개  →  의자 액터 10개', 'gold', -1, 42, True)]),
        S(3, '그래서 하나만 뒤로')]),
    dict(board=recap, steps=[S(0, '모양은 스태틱 메시'), S(1, '자리는 트랜스폼, 겉모습은 머티리얼'), S(2, '셋을 나눠서 생각하기'), S(3, '다음 시간', '조명과 카메라')]),
]),
]
SCENES, ZONE = {}, []
for _label, _entries in ORDER:
    for _entry in _entries:
        SCENES[len(SCENES) + 1] = _entry
    ZONE.append((len(SCENES), _label))
