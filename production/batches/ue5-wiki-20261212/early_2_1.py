"""Pictures of lesson 2.1: one mesh, many actors; parts attached to one actor. Takes in viewport/takes_2_1.py."""
import numpy as np

from early import *

ZONE = [(4, '2.1 레벨과 액터'), (7, '액터가 가진 정보'), (15, '놓기와 돌리기'), (22, '위치와 크기'), (25, '모양과 겉모습'), (31, '부품 붙이기'),
        (38, '모델로 저장하기'), (42, '바닥과 도형'), (44, '확인과 정리')]
KIND = {f'2.1-{n:02d}': '5.4 화면' for n in (3, 4, 11, 12, 13, 14, 20, 21, 23, 24, 29, 30, 31, 32, 33, 34)}
ADD, SHAPE, CUBE_ROW, PLANE_ROW = (18, 8, 72, 44), (15, 306, 270, 335), (270, 317, 430, 347), (270, 439, 430, 467)
MENU = (0, 0, 438, 480)
PARTS = [('Cube (인스턴스)', 'item'), ('Cube1', 'item')]


def deg(name, axis=1):
    return lambda s: f"{s['values'][name]['rot'][axis]:.0f}°"


def one(name, word, axis, digits=0, unit=''):
    return lambda s: f"{s['values'][name][word][axis]:.{digits}f}{unit}"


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
SKINS = boxed((322, 40, 480, 59), (243, 38, 299, 94), [None, ('M_Brick_Clay_New', thumb('ball', 'Brick_Clay_New_D')), ('M_Metal_Gold', thumb('ball', (.95, .68, .25), .7)), ('M_Wood_Pine', thumb('ball', (.86, .68, .44)))])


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


SCENES = {
    1: dict(take='2.1-ten', track=[(0, 80), (80, 95), (96, 230), (230, 335)], steps=[
        S(0, '의자 열 개'), S(1, '모델도 열 개가 필요할까?', over=[chip(960, 80, '의자 모델  1개?  10개?', 'gold', .1, 42, True)]), S(2, '하나만 뒤로 빼면'), S(3, '나머지 아홉 개는?')]),
    2: [S(0, '2.1 레벨과 액터 만들기', pic=('2.1-shapes', 380)), S(1, '큐브와 공 놓기', pic=('2.1-ball', 30, 137)), S(2, '붙여서 하나의 모양으로', pic=('2.1-copies', 0, 200))],
    3: dict(take='2.1-actors', track=[(0, 35), (36, 113), (114, 191), (192, 269)], steps=[
        S(0, '액터 (Actor)', '레벨에 놓는 모든 것'), S(1, '의자와 테이블', '눈에 보이는 물건'), S(2, '라이트', '빛을 비춘다'), S(3, '카메라', '찍을 자리를 정한다')]),
    4: dict(take='2.1-empty', track=[(0, 71), (72, 143), (144, 287), (288, 383)], steps=[
        S(0, '가구가 없는 빈방'), S(1, '아무것도 안 놓아도 될까?'), S(2, '바닥과 벽, 빛'), S(3, '플레이어 스타트', '처음 설 자리')]),
    5: dict(take='2.1-three', track=[(0, 60), (60, 110), (110, 170), (170, 239)], steps=[
        S(0, '정육면체 하나를 부탁하면'), S(1, '모두 같을까?'), S(2, '크기와 자리가 다르다'), S(3, '재료도 다르다', '나무, 금속, 벽돌')]),
    6: dict(board=answers, steps=[S(0, '세 가지로 나눠서 정한다'), S(1, '스태틱 메시', '모양'), S(2, '트랜스폼', '자리, 방향, 크기'), S(3, '머티리얼', '겉모습')]),
    7: dict(take='2.1-mesh', track=[(0, 95), (96, 143), (144, 215), (216, 365)], steps=[
        S(0, '메시 (Mesh)', '점과 면으로 만든 모양'), S(1, '스태틱 메시 (Static Mesh)', '모양이 변하지 않는다'), S(2, '옮겨도'), S(3, '돌려도', '모양은 그대로')]),
    8: beside('2.1-04', MENU, [None, SHAPE, CUBE_ROW, None], '2.1-drop', [(0, 10), (0, 10), (18, 150), (150, 227)], middle=.55, steps=[
        S(0, '큐브 놓기'), S(1, '추가  →  셰이프'), S(2, '큐브를 뷰포트로 끌기'), S(3, '아웃라이너에 Cube', over=[dialog(70, 560, 430, '아웃라이너', [('Cube', 'item')], mark=0)])]),
    9: dict(take='2.1-depth', track=[(0, 107), (108, 300), (300, 323), (324, 503)], steps=[
        S(0, '테이블 바로 옆?'), S(1, '위에서 보면', '한참 뒤에 있다'), S(2, '위에서 한 번'), S(3, '옆에서 한 번')]),
    10: dict(board=tools, steps=[S(0, '기즈모의 모양'), S(1, '이동과 회전'), S(2, '크기'), S(3, 'W 이동   E 회전   R 크기')]),
    11: dict(take='2.1-ninety', track=[(0, 168), (168, 200), (200, 230), (230, 251)], steps=[
        S(0, '90도 돌리기', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, .05)]), S(1, '처음과 똑같아 보인다', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1)]),
        S(2, '정말 안 돌아갔을까?', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1)]),
        S(3, '회전 값은 90', over=[values(1290, 60, 'Cube  디테일', [('회전  Z', deg('Cube'))], 570, -1), frame((1276, 118, 1874, 212), 'gold', .1, True)])]),
    12: dict(take='2.1-ninety', track=[(240, 371), (372, 492), (492, 530), (530, 575)], steps=[
        S(0, '한쪽으로 늘리기', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, .05)]),
        S(1, '다시 90도', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, -1)]),
        S(2, '긴 쪽이 어디로 갔는지 보인다', over=[values(1290, 60, 'Cube  디테일', [('스케일  X', one('Cube', 'scale', 0, 1)), ('회전  Z', deg('Cube'))], 570, -1)]),
        S(3, '처음으로 돌려놓기', '회전 0,  스케일 1')]),
    13: [S(0, '디테일 위쪽의 목록', focus=(6, 80, 366, 145)), S(1, '컴포넌트 (Component)', '액터를 이루는 부품', (40, 111, 366, 142)), S(2, '큐브 액터', focus=(6, 80, 366, 110)),
         S(3, '스태틱 메시 컴포넌트', '모양을 보여 준다', (40, 111, 366, 142))],
    14: dict(take='2.1-car', track=[(0, 35), (36, 191), (192, 389)], steps=[
        S(0, '자동차 액터', '부품을 붙여 만들었다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')])]),
        S(1, '자동차를 고르면', '전부 함께 움직인다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')], mark=0, at=-1)]),
        S(2, '앞바퀴를 고르면', '그 바퀴만 돌아간다', over=[dialog(70, 90, 430, '목록', [('자동차', 'item'), ('왼쪽 앞바퀴', 'item')], mark=1, at=-1)])]),
    15: [S(0, '설정을 종류별로 보기', focus=(9, 44, 370, 105)), S(1, '안 보이면 전체', focus=(184, 78, 250, 105)), S(2, '검색 칸 비우기', '남은 글자가 있으면 가려진다', (9, 10, 275, 38))],
    16: dict(take='2.1-trs', track=[(0, 20), (20, 41), (42, 198), (198, 347)], steps=[
        S(0, '위치, 회전, 스케일'), S(1, '트랜스폼 (Transform)', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, .05)]),
        S(2, '위치는 센티미터, 회전은 각도', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, -1)]),
        S(3, '스케일은 몇 배', over=[values(1290, 60, '트랜스폼', [('위치', place('Cube')), ('회전', deg('Cube')), ('스케일', size('Cube'))], 570, -1)])]),
    17: dict(take='2.1-xyz', track=[(20, 200), (200, 221), (222, 318), (318, 413)], steps=[
        S(0, 'X 빨강,  Y 초록,  Z 파랑', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, .05)]),
        S(1, '화살표와 같은 색', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)]),
        S(2, 'Z를 100만큼', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)]),
        S(3, '1미터 위로', over=[values(1290, 60, 'Cube  위치', [(('X', 'red'), one('Cube', 'loc', 0)), (('Y', 'green'), one('Cube', 'loc', 1)), (('Z', 'blue'), one('Cube', 'loc', 2))], 570, -1)])]),
    18: [S(0, '끌어서 옮기기', '어울리는 자리를 찾을 때', pic=('2.1-trs', 42, 119)), S(1, '숫자 입력', '정확히 맞출 때', (236, 35, 522, 67), pic='2.1-14'), S(2, '숫자 칸을 누른 채 옆으로', focus=(236, 35, 334, 67), pic='2.1-14', over=[arrow((250, 84), (330, 84), 'gold', .2)]),
         S(3, '값이 조금씩 바뀐다', focus=(236, 35, 334, 67), pic='2.1-14', over=[arrow((250, 84), (330, 84), 'gold', -1)])],
    19: dict(take='2.1-floor', track=[(0, 29), (30, 170), (170, 200), (200, 233)], steps=[
        S(0, '바닥에 딱 붙이려면'), S(1, 'Z에 0을 넣으면', '반쯤 파묻힌다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, .05)]),
        S(2, '밑면이 아니다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1)]),
        S(3, '한가운데가 기준', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1), chip(470, 300, '큐브의 위치 = 한가운데', 'gold', .1, 38, True), arrow((700, 330), (930, 446), 'gold', .3, True)])]),
    20: dict(take='2.1-floor', track=[(200, 233), (200, 233), (234, 400)], steps=[
        S(0, '한 변은 1미터'), S(1, '가운데에서 밑면까지 절반', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, .05)]),
        S(2, 'Z를 50으로', '바닥에 딱 맞는다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2))], 570, -1)])]),
    21: dict(take='2.1-floor', track=[(400, 425), (426, 522), (522, 617), (618, 761)], steps=[
        S(0, '높이만 두 배'), S(1, '자물쇠를 풀고 Z만 2', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2)), (('스케일  Z', 'blue'), one('Cube', 'scale', 2, 1))], 570, .05)]),
        S(2, '위아래로 똑같이 늘어난다', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2)), (('스케일  Z', 'blue'), one('Cube', 'scale', 2, 1))], 570, -1)]),
        S(3, '늘어난 만큼 올리기', over=[values(1290, 60, 'Cube  디테일', [(Z, one('Cube', 'loc', 2)), (('스케일  Z', 'blue'), one('Cube', 'scale', 2, 1))], 570, -1)])]),
    22: dict(take='2.1-feet', track=[(0, 20), (20, 47), (48, 179), (180, 359)], steps=[
        S(0, '의자의 기준점'), S(1, '발밑에 있다'), S(2, '키워도 발은 바닥에'), S(3, '화살표가 나오는 곳 확인', '큐브는 가운데')]),
    23: beside('2.1-20', (0, 0, 549, 109), [(234, 37, 524, 103)] * 4, '2.1-swap', [(0, 59), (60, 119), (120, 179), (180, 239)], split=1000, change=MESHES, steps=[
        S(0, '스태틱 메시 칸', '어떤 모양을 보여 줄지'), S(1, '원뿔이나 공으로'), S(2, '모양만 바뀐다', '자리와 크기는 그대로'), S(3, '다시 큐브로')]),
    24: beside('2.1-21', (0, 0, 553, 100), [(236, 32, 524, 99)] * 4, '2.1-dress', [(0, 47), (48, 113), (114, 179), (180, 245)], split=1000, change=SKINS, steps=[
        S(0, '머티리얼 (Material)', '겉모습을 정한다'), S(1, '벽돌 상자'), S(2, '금속 상자'), S(3, '모양은 그대로', '표면만 달라진다')]),
    25: dict(take='2.1-pair', track=[(0, 60), (60, 110), (110, 160), (160, 203)], steps=[
        S(0, '나무 상자와 금속 상자'), S(1, '모양은 하나', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', .1, 42, True)]), S(2, '같은 스태틱 메시', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', -1, 42, True)]),
        S(3, '다른 머티리얼', over=[chip(960, 90, '스태틱 메시  Cube', 'gold', -1, 42, True), chip(560, 800, '나무 머티리얼', 'green', .1, 38, True), chip(1360, 800, '금속 머티리얼', 'blue', .3, 38, True)])]),
    26: [S(0, '액터 하나에 도형 더하기', pic=('2.1-ball', 120)), S(1, '툴바의 추가', '레벨에 새 액터', ADD, pic='2.1-04', view=(0, 0, 438, 208)), S(2, '디테일의 추가', focus=(156, 40, 248, 72), pic='2.1-12'),
         S(3, '고른 액터 안에 부품', focus=(156, 40, 248, 72), pic='2.1-12')],
    27: beside('2.1-23', (0, 40, 668, 430), [(345, 393, 640, 417), (0, 91, 345, 119), (40, 150, 345, 180), (40, 150, 345, 180)], '2.1-ball', [(0, 137), (138, 269), (240, 269), (270, 413)], steps=[
        S(0, '추가  →  스피어'), S(1, 'Cube를 고르고 옮기면', '공도 따라온다'), S(2, '목록에서 Sphere만 고르면'), S(3, '공만 움직인다')]),
    28: dict(take='2.1-two', track=[(0, 40), (40, 60), (60, 75), (75, 89)], steps=[
        S(0, '큐브에 큐브 붙이기'), S(1, '하나밖에 안 보인다?'), S(2, '같은 자리에 겹쳐 있다', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS)]),
        S(3, '목록에는 Cube1', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)])]),
    29: dict(take='2.1-two', track=[(75, 89), (90, 312), (312, 350), (350, 392)], steps=[
        S(0, 'Cube1 고르기', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]), S(1, '위치를 하나씩 50으로', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, .05)]),
        S(2, '절반씩 밀려난다', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, -1)]),
        S(3, '모서리만 겹친다', over=[values(1290, 60, 'Cube1  위치', [(('X', 'red'), one('Cube1', 'loc', 0)), (('Y', 'green'), one('Cube1', 'loc', 1)), (('Z', 'blue'), one('Cube1', 'loc', 2))], 570, -1)])]),
    30: dict(take='2.1-origin', track=[(0, 59), (60, 119), (120, 251), (252, 461)], steps=[
        S(0, 'Cube1에 0을 넣으면', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, .05)]),
        S(1, '방 한가운데로?', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1), chip(*beneath('2.1-origin', 60, (0, 0, 0)), '방 한가운데  0, 0, 0', 'blue', .1, 36, True)]),
        S(2, '원래 큐브의 자리로', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1), chip(*beneath('2.1-origin', 60, (0, 0, 0)), '방 한가운데  0, 0, 0', 'blue', -1, 36, True)]),
        S(3, '원래 큐브에서 잰 거리', over=[values(1290, 60, 'Cube1  위치', [('X   Y   Z', place('Cube1'))], 570, -1)])]),
    31: dict(take='2.1-two', track=[(610, 644), (645, 776), (777, 891), (891, 920), (920, 962)], steps=[
        S(0, '맨 위의 Cube를 고르면', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0)]), S(1, '둘이 함께 돌아간다', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=0, at=-1)]),
        S(2, 'Cube1만 고르면', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]), S(3, '원래 큐브는 그대로', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)]),
        S(4, '무엇을 골랐는지 확인', over=[dialog(70, 90, 470, '디테일 위쪽 목록', PARTS, mark=1, at=-1)])]),
    32: [S(0, '여러 군데에 쓰고 싶다면', pic=('2.1-two', 380)), S(1, '하나로 저장하기', pic=('2.1-two', 380)), S(2, 'Cube 고르기  →  액터 메뉴', focus=(406, 18, 478, 56), view=(0, 0, 1307, 622)),
         S(3, '스태틱 메시로 변환', focus=(406, 202, 734, 237), view=(380, 100, 980, 386))],
    33: [S(0, 'Meshes 폴더 만들기', '콘텐츠 아래', (18, 162, 552, 186), view=(0, 60, 561, 327), over=[chip(330, 215, '콘텐츠  →  Meshes', 'gold', .2, 38)]),
         S(1, '이름  SampleCubeMesh', '저장', (356, 555, 454, 588), view=(0, 330, 561, 596), kind=REMADE, over=[field((54, 500, 552, 525), 'SampleCubeMesh', at=.1)]),
         S(2, '새로 생긴 모델', '이름은 정한 대로 나온다', (980, 288, 1110, 489), pic='2.1-31')],
    34: [S(0, '한 덩어리가 된 모델', pic=('2.1-copies', 0, 40)), S(1, '위쪽 큐브만 움직일 수 없다', pic=('2.1-copies', 0, 40)), S(2, '뚜껑을 열어야 한다면', pic=('2.1-lid', 40, 221)), S(3, '뚜껑은 따로 둔다', pic=('2.1-lid', 222, 329))],
    35: dict(take='2.1-copies', track=[(0, 20), (20, 47), (48, 210), (210, 281)], steps=[
        S(0, 'SampleCubeMesh'), S(1, '두 번 끌어다 놓기'), S(2, '하나만 돌리고 줄이면', over=[values(1290, 60, '스케일', [('왼쪽', size('Left')), ('오른쪽', size('Right'))], 570, .05)]),
        S(3, '자리와 크기는 액터마다', over=[values(1290, 60, '스케일', [('왼쪽', size('Left')), ('오른쪽', size('Right'))], 570, -1)])]),
    36: [S(0, '머티리얼 슬롯', '모델을 더블 클릭', (1545, 195, 2078, 420)), S(1, '재료를 넣는 자리', focus=(1545, 195, 2078, 420), view=(1159, 60, 2081, 499)), S(2, '슬롯이 하나뿐이면', pic=('2.1-slots', 0, 59)),
         S(3, '두 부분이 함께 바뀐다', pic=('2.1-slots', 60, 143), over=[chip(560, 90, '슬롯 1개', 'gold', -1, 42, True)])],
    37: [S(0, '저장하기 전에', pic=('2.1-slots', 100)), S(1, '두 큐브의 머티리얼을 다르게', pic=('2.1-slots', 100)), S(2, '슬롯이 두 개로', focus=(1536, 198, 2078, 400), pic='2.1-33', view=(1160, 60, 2081, 498)),
         S(3, '한쪽만 바꿀 수 있다', pic=('2.1-slots', 130, 251), over=[chip(1360, 90, '슬롯 2개', 'gold', -1, 42, True)])],
    38: dict(take='2.1-copies', track=[(250, 281), (282, 389), (390, 419), (420, 527)], steps=[
        S(0, '모델의 머티리얼을 바꾸면'), S(1, '놓은 것이 모두 바뀐다', over=[chip(960, 90, '같은 원본을 쓰니까', 'gold', .3, 40, True)]), S(2, '하나만 다르게'), S(3, '레벨에서 그 액터만')]),
    39: [S(0, '바닥 깔기', pic=('2.1-plane', 10)), S(1, '셰이프  →  평면', focus=PLANE_ROW, pic='2.1-04', view=(0, 230, 438, 440 + 28)),
         S(2, 'X와 Y를 10으로', pic=('2.1-plane', 40, 200), over=[values(1290, 60, 'Plane  디테일', [('스케일', size('Plane'))], 570, .05)]),
         S(3, '가로세로 10미터', pic=('2.1-plane', 200, 251), over=[values(1290, 60, 'Plane  디테일', [('스케일', size('Plane'))], 570, -1)])],
    40: dict(take='2.1-plane', track=[(230, 251), (252, 359), (340, 359), (360, 575)], steps=[
        S(0, '잔디 머티리얼'), S(1, '평면 위에 끌어다 놓기'), S(2, '두께가 없는 판'), S(3, '아래에서 올려다보면', '안 보일 수 있다')]),
    41: dict(take='2.1-shapes', track=[(0, 47), (48, 143), (144, 239), (240, 383)], steps=[
        S(0, '공, 원기둥, 원뿔', over=[chip(*spot('2.1-shapes', 10, (0, -190, 150)), '스피어', 'gold', .1, 36, True), chip(*spot('2.1-shapes', 10, (0, 0, 150)), '실린더', 'gold', .3, 36, True), chip(*spot('2.1-shapes', 10, (0, 190, 150)), '원뿔', 'gold', .5, 36, True)]),
        S(1, '공의 Z를 줄이면'), S(2, '원기둥의 Z를 늘리면'), S(3, '원뿔을 높이면')]),
    42: [S(0, '공을 옮겨도', '원뿔은 그대로', pic=('2.1-shapes', 384, 540)), S(1, '서로 다른 액터', pic=('2.1-shapes', 540, 599)), S(2, '한 액터에 붙인 부품', '함께 움직였다', pic=('2.1-two', 630, 776))],
    43: dict(take='2.1-ten', track=[(0, 40), (40, 80), (80, 95), (96, 335)], steps=[
        S(0, '처음 질문'), S(1, '모델은 하나면 된다', over=[chip(960, 80, '의자 모델 1개  →  의자 액터 10개', 'gold', .1, 42, True)]), S(2, '모양은 함께, 자리는 따로', over=[chip(960, 80, '의자 모델 1개  →  의자 액터 10개', 'gold', -1, 42, True)]),
        S(3, '그래서 하나만 뒤로')]),
    44: dict(board=recap, steps=[S(0, '모양은 스태틱 메시'), S(1, '자리는 트랜스폼, 겉모습은 머티리얼'), S(2, '셋을 나눠서 생각하기'), S(3, '다음 시간', '조명과 카메라')]),
}
