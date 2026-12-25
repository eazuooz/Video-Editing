"""Pictures of lesson 1.2: the camera moves, or the chair moves. Format in early.py, takes in viewport/takes_1_2.py."""
from early import *

ZONE = [(2, '1.2 에디터의 기초'), (12, '화면의 다섯 곳'), (17, '보는 방향'), (24, '그리는 방법'), (30, '물건 옮기기'), (37, '카메라 움직이기'),
        (42, '툴바와 플레이'), (44, '확인과 정리')]
KIND = {f'1.2-{n:02d}': '5.4 화면' for n in (7, 10, 11, 12, 24, 30, 31, 39, 40, 41, 42, 44, 45, 46, 47)}
ALL = (0, 0, 1280, 720)


CHAIR = lambda x, y: ((x - 38, y - 40, 0), (x + 38, y + 40, 112))


# --- boards -------------------------------------------------------------------------------------

def levels(im, t, starts, j, dt):
    r = cards(im, t, starts, [(0, '방 레벨', '의자와 테이블이 있는 공간', ('1.2-modes', 40), None), (1, '마을 레벨', '집과 길이 있는 공간', ('1.2-village', VILLAGE), None),
                              (1, '동굴 레벨', '바위로 막힌 공간', ('1.2-cave', 10), None)], top=130)
    if j == 2:
        a, b = r[1], r[2]
        y = a[1] + 60
        q = ramp(dt, .1, .7)
        base.shaft(im, (a[2] - 70, y), (b[0] + 90, y), GOLD, q, 12)
        if q > .5:
            im2 = im.copy()
            tx(im2, ((a[2] + b[0]) / 2 + 10, y - 62), '입구에서 이동', 38, ivory, 'mm')
            im.paste(im2)


def whole(im, t, starts, j, dt):
    box(im, (60, 40, 1860, 880), '#121A20', 20, GREEN if j == 0 else LINE, 5 if j == 0 else 3)
    tx(im, (110, 92), 'MyProject', 46, GREEN)
    tx(im, (370, 94), '프로젝트 = 게임 전체', 36, ivory)
    cards(im, t, starts, [(0, '방 레벨', '저장되어 있음', ('1.2-modes', 40), None), ((1, 3), '마을 레벨', '다시 열면 그대로' if j == 3 else '저장되어 있음', ('1.2-village', VILLAGE), None),
                          ((1, 2), '동굴 레벨', '지금 연 레벨' if j == 2 else '저장되어 있음', ('1.2-cave', 10), None)], size=(520, 380), top=170)
    if j == 2:
        tx(im, (960, 800), '마을이 안 보여도 지워진 것이 아닙니다', 40, GOLD, 'mm')


def original(im, t, starts, j, dt):
    r = cards(im, t, starts, [((0, 2, 3), '에셋 (Asset)' if j == 3 else '의자 모델', '서랍 속 원본  ·  1개', ('1.2-alone', 10), (420, 40, 1500, 1040)),
                              ((1, 3), '액터 (Actor)' if j == 3 else '레벨', '레벨에 놓은 의자  ·  2개', ('1.2-modes', 40), None)], size=(780, 520), top=100, wait=True)
    if j <= 1:
        a, b = r
        for k, y in enumerate((330, 500)):
            base.shaft(im, (a[2] - 200, y), (b[0] + 130, y - 40 + 60 * k), GOLD, ramp(t, starts[0] + .5 + .8 * k, starts[0] + 1.1 + .8 * k), 12)


def label(im, rect, text, color=ivory):
    w = font(34).getlength(text) + 40
    x, y = rect[0] + 16, rect[1] + 14
    box(im, (x, y, round(x + w), y + 56), INK, 10, color, 3)
    tx(im, (x + w / 2, y + 28), text, 34, ivory, 'mm')


BIG, TOP, SIDE = (50, 40, 1130, 840), (1170, 40, 1870, 430), (1170, 450, 1870, 840)


def panes(im, t, starts, j, dt):
    if j == 0:
        pic = pic_of('1.2-12')
        cam = camera(pic, (0, 480, 730, 1014), None)
        im.paste(paint(pic, cam))
        return onto((341, 827, 648, 896), cam)
    play(im, BIG, '1.2-modes', 40, (.12, 0., .88, 1.))
    label(im, BIG, '원근  ·  평소에 보는 모습', GOLD if j == 1 else LINE)
    q = ramp(t, starts[2], starts[2] + .35)
    if q > 0:
        layer = im.copy()
        play(layer, TOP, '1.2-lift-top', 0, (.1, .1, .9, .894))
        play(layer, SIDE, '1.2-lift-side', 0, (.1, .1, .9, .894))
        label(layer, TOP, '위', BLUE)
        label(layer, SIDE, '옆', BLUE)
        im.paste(Image.blend(im, layer, q))


LEFT, RIGHT = (50, 100, 940, 700), (980, 100, 1870, 700)


def float_up(im, t, starts, j, dt):
    up = 200
    at = up if j < 2 else min(300, round(20 + dt * 60))
    play(im, LEFT, '1.2-lift-top', at, (.1, .02, .9, .98))
    tx(im, (LEFT[0] + 445, 745), '위에서 본 화면', 40, GOLD if j == 0 else ivory, 'mm')
    base.fit_text(im, LEFT[0] + 445, 805, '의자가 테이블 옆에 있다' if j < 2 else '올라가도 거의 그대로', 34, 860, SUB, 'mm')
    q = ramp(t, starts[1], starts[1] + .35)
    if q > 0:
        layer = im.copy()
        play(layer, RIGHT, '1.2-lift-side', at, (.1, .02, .9, .98))
        tx(layer, (RIGHT[0] + 445, 745), '옆에서 본 화면', 40, GOLD if j else ivory, 'mm')
        base.fit_text(layer, RIGHT[0] + 445, 805, '공중에 떠 있다' if j < 2 else '높이가 바로 보인다', 34, 860, SUB, 'mm')
        im.paste(Image.blend(im, layer, q))


def recap(im, t, starts, j, dt):
    if j >= 2:
        cards(im, t, starts, [(2, '큐브', '다음 시간', ('1.2-cube', 10), (480, 200, 1440, 900)), (3, '모양을 바꾸고 이어 붙여 물건 만들기', '2.1 기본 도형으로 물체 만들기', ('1.2-cube', 370), None)],
              size=(780, 520), top=100)
        return
    seconds = round(t * 60)
    a = 20 + seconds % 380
    play(im, LEFT, '1.2-wheel', a, (.05, .05, .95, .974), GOLD if j == 0 else LINE)
    tx(im, (495, 745), '화면만 달라졌다', 40, GOLD if j == 0 else ivory, 'mm')
    tx(im, (495, 808), '의자 위치  0   117   0   →   그대로  =  카메라', 32, SUB, 'mm')
    if j == 1:
        k = 240 + min(150, round(dt * 60))
        state = states_of('1.2-cube')[k]
        play(im, RIGHT, '1.2-cube', k, (.05, .05, .95, .974), GOLD)
        tx(im, (1425, 745), '디테일의 값이 달라졌다', 40, GOLD, 'mm')
        tx(im, (1425, 808), f"큐브 위치 X  0   →   {state['values']['Cube']['loc'][0]:.0f}   =  물건", 32, SUB, 'mm')


VILLAGE = 37
FLAG = spot('1.2-icons', 20, (0, 0, 100), 0)
START = round(FLAG[0] - 80), round(FLAG[1] - 70), round(FLAG[0] + 80), round(FLAG[1] + 70)
BAR, PORT, LIST, DETAIL, DRAWER = (8, 58, 624, 94), (303, 103, 930, 504), (2, 103, 299, 504), (935, 103, 1274, 686), (6, 691, 128, 719)
OUT = [('Chair_A', 'item'), ('Chair_B', 'item'), ('Statue', 'item'), ('Table', 'item')]


def zone(*names, at=-1., last=()):
    """Outlines and Korean names of the editor's five areas; names in last appear one after another."""
    places = dict(툴바=(BAR, 316, 122), 뷰포트=(PORT, 616, 480), 아웃라이너=(LIST, 150, 480), 디테일=(DETAIL, 1104, 660), 콘텐츠_드로어=(DRAWER, 120, 668))
    out = []
    for i, name in enumerate((*names, *last)):
        when = at if name in names else .1 + 1.05 * (i - len(names))
        rect, x, y = places[name]
        out += [frame(rect, 'gold' if name in last else 'green', when), chip(x, y, name.replace('_', ' '), 'gold' if name in last else 'green', when, 32)]
    return out


ROOMCARD = [('의자 위치', place('Chair_B')), ('의자 크기', size('Chair_B'))]
SCENES = {
    1: dict(take='1.2-zoom', track=[(30, 263), (263, 263), (263, 263)], steps=[
        S(0, '의자가 갑자기 커졌다'),
        S(1, '의자의 크기를 키웠을까', over=[chip(520, 90, '① 의자를 키웠다?', 'gold', .1, 42, True)]),
        S(2, '카메라가 다가갔을까', over=[chip(520, 90, '① 의자를 키웠다?', 'sub', -1, 42, True), chip(1400, 90, '② 카메라가 다가갔다?', 'gold', .1, 42, True)])]),
    2: [S(0, '1.2 언리얼 에디터의 기초', view=ALL), S(1, '무엇이 어디에 있을까', view=ALL, over=[frame(r, 'green', .1 + .25 * i) for i, r in enumerate((BAR, PORT, LIST, DETAIL, DRAWER))]),
        S(2, '카메라 따로, 의자 따로', view=(303, 103, 930, 402), over=[chip(420, 140, '카메라', 'blue', .1, 40), chip(560, 380, '의자', 'gold', .7, 40)])],
    3: [S(0, '연습할 방 열기', view=(0, 0, 1540, 733)), S(1, '콘텐츠 드로어', '에디터 맨 아래', (8, 700, 122, 733), view=(0, 370, 770, 736)),
        S(2, 'StarterContent  →  Maps', '왼쪽 폴더 목록', (50, 265, 300, 288), view=(0, 90, 900, 518)), S(3, 'Minimal_Default 더블 클릭', '레벨 파일', (1442, 92, 1648, 412), view=(1010, 40, 1990, 506)),
        S(4, '의자와 테이블이 있는 방', pic=('1.2-modes', 40))],
    4: dict(board=levels, steps=[S(0, '레벨 (Level)', '게임에 나오는 공간 하나'), S(1, '공간마다 레벨 하나'), S(2, '입구에서 이어 준다')]),
    5: dict(board=whole, steps=[S(0, '프로젝트', '게임 전체'), S(1, '레벨', '그 안에 있는 장소'), S(2, '동굴을 열면', '마을은 화면에서만 사라진다'), S(3, '마을 레벨을 다시 열기')]),
    6: [S(0, '다른 버전으로 만든 프로젝트', view=ALL),
        S(1, '프로젝트 변환 창', view=ALL, kind=REMADE, over=[dialog(540, 270, 840, '프로젝트 변환', [('다른 버전으로 만든 프로젝트입니다.', 'text'), ('이 버전으로 바꿔서 열까요?', 'text')], '사본 열기')]),
        S(2, '사본 열기 (Open a Copy)', view=ALL, kind=REMADE, over=[dialog(540, 270, 840, '프로젝트 변환', [('다른 버전으로 만든 프로젝트입니다.', 'text'), ('이 버전으로 바꿔서 열까요?', 'text')], '사본 열기', 'button', at=-1)]),
        S(3, '원본은 그대로', '사본만 새 버전으로', view=ALL, kind=REMADE, over=[chip(560, 420, '원본  ·  예전 버전 그대로', 'green', .1, 44, True), chip(1360, 420, '사본  ·  새 버전으로 변환', 'gold', .5, 44, True)])],
    7: [S(0, '에디터의 다섯 곳', view=ALL), S(1, '툴바와 뷰포트', view=ALL, over=zone(last=('툴바', '뷰포트'))),
        S(2, '아웃라이너와 디테일', view=ALL, over=zone('툴바', '뷰포트', last=('아웃라이너', '디테일'))),
        S(3, '콘텐츠 드로어', view=ALL, over=zone('툴바', '뷰포트', '아웃라이너', '디테일', last=('콘텐츠_드로어',)))],
    8: dict(take='1.2-hidden', track=[(0, 20), (20, 59), (60, 335)], steps=[
        S(0, '아웃라이너 (Outliner)', '레벨에 놓은 물건의 목록', over=[dialog(70, 90, 430, '아웃라이너', OUT)]),
        S(1, '의자 뒤에 가려진 물건', over=[dialog(70, 90, 430, '아웃라이너', OUT, at=-1), chip(960, 800, '뒤에 무엇이 있을까?', 'blue', .1, 38, True)]),
        S(2, '이름을 누르면 선택된다', 'Statue', over=[dialog(70, 90, 430, '아웃라이너', OUT, mark=2, at=-1)])]),
    9: [S(0, '디테일 (Details)', '위치, 회전, 크기', (946, 360, 1216, 440), view=(690, 330, 1270, 606)),
        S(1, '빛을 고르면', '밝기 (Intensity)', (952, 496, 1218, 522), pic='2.2-07', view=(690, 330, 1270, 606)),
        S(2, '이름부터 확인하기', '지금 고른 물건', (972, 132, 1062, 157), view=(690, 90, 1270, 366))],
    10: [S(0, '화면에서 고르기', 'Chair_B', (652, 254, 754, 370), view=ALL), S(1, '아웃라이너의 이름', 'Chair_B', (56, 369, 298, 392), view=ALL),
         S(2, '디테일의 위치', '0,  117,  0', (946, 361, 1216, 387), view=ALL),
         S(3, '세 곳이 같은 의자', view=ALL, over=[frame((652, 254, 754, 370), 'gold', -1), frame((56, 369, 298, 392), 'gold', -1), frame((946, 361, 1216, 387), 'gold', -1), frame((972, 132, 1062, 157), 'gold', .1)])],
    11: [S(0, '콘텐츠 드로어 (Content Drawer)', '자료를 꺼내는 서랍', (18, 1072, 1836, 1366), view=(0, 560, 1842, 1427)),
         S(1, 'Ctrl + Space', '열고 닫기', (12, 1378, 138, 1410), view=(0, 1000, 900, 1427), over=[key(1240, 470, 'Ctrl', .1), chip(1392, 470, '+', 'sub', .1, 36, True), key(1560, 470, 'Space', .1)]),
         S(2, '모델, 소리, 재질', '폴더에서 꺼내 쓰기', (50, 185, 300, 387), pic='1.2-11', view=(0, 90, 900, 518))],
    12: dict(board=original, steps=[S(0, '같은 모델을 두 번 끌어다 놓기'), S(1, '레벨에 의자 두 개'), S(2, '원본은 하나'), S(3, '에셋과 액터', '원본 / 레벨에 놓은 것')]),
    13: [S(0, '뷰포트 툴바', '보는 방법을 바꾸는 버튼', (34, 130, 1462, 168), pic='1.2-07', view=(0, 60, 1500, 774)), S(1, '뷰포트 옵션', view=(0, 0, 341, 162)),
         S(2, '실시간 (Realtime)', '켜져 있어야 움직인다', (18, 111, 326, 144), view=(0, 0, 341, 162))],
    14: dict(board=panes, steps=[S(0, '레이아웃  →  3 패널', '화면 나누기'), S(1, '큰 화면', '평소 모습'), S(2, '작은 화면', '위와 옆')]),
    15: dict(board=float_up, steps=[S(0, '위에서 보면 괜찮아 보인다'), S(1, '옆에서 보면 떠 있다'), S(2, '위에서는 높이가 보이지 않는다')]),
    16: dict(take='1.2-near', track=[(0, 60), (60, 89), (90, 205), (222, 437)], steps=[
        S(0, '원근 (Perspective)', '사람이 보는 모습'),
        S(1, '같은 의자 두 개', '가까우면 크게, 멀면 작게', over=[chip(*spot('1.2-near', 80, (-250, -45, 125)), '가까운 의자', 'gold', .1, 36, True), chip(*spot('1.2-near', 80, (170, 75, 135)), '먼 의자', 'blue', .6, 36, True)]),
        S(2, '먼 의자의 크기를 키우면', over=[values(1290, 60, '먼 의자  디테일', [('크기', size('Far'))])]),
        S(3, '옆에서 보면', '한쪽만 크다', over=[values(1290, 60, '먼 의자  디테일', [('크기', size('Far'))], at=-1)])]),
    17: dict(take='1.2-flat', track=[(30, 110), (110, 119), (120, 179)], steps=[
        S(0, '직교 (Orthographic)', '위, 앞, 옆에서 본 모습'), S(1, '거리가 달라도 크기가 같다', over=[chip(560, 140, '앞의 의자', 'gold', .1, 36, True), chip(1420, 140, '뒤의 의자', 'blue', .4, 36, True)]),
        S(2, '높이와 간격 맞추기')]),
    18: dict(take='1.2-modes', track=[(0, 80)] * 4, steps=[
        S(0, '그리는 방법 바꾸기', '뷰 모드'), S(1, '라이팅 포함 (Lit)', '평소 모습', over=[chip(300, 90, '라이팅 포함', 'gold', .1, 42, True)]), S(2, '빛과 그림자', over=[chip(300, 90, '라이팅 포함', 'gold', -1, 42, True)]),
        S(3, '의자 아래의 그림자', focus=around('1.2-modes', 40, (-60, -165, 0), (60, -60, 12)), over=[chip(300, 90, '라이팅 포함', 'gold', -1, 42, True)])]),
    19: dict(take='1.2-modes', track=[(70, 150), (150, 170), (150, 170), (150, 170)], steps=[
        S(0, '언릿 (Unlit)', '빛을 끈 모습', over=[chip(300, 90, '언릿', 'gold', .35, 42, True)]), S(1, '물건의 색만 남는다', focus=around('1.2-modes', 40, (-60, -165, 0), (60, -60, 12)), over=[chip(300, 90, '언릿', 'gold', -1, 42, True)]),
        S(2, '안 보이던 무늬가 보인다면', over=[chip(300, 90, '언릿', 'gold', -1, 42, True)]), S(3, '조명을 고친다', over=[chip(300, 90, '언릿', 'gold', -1, 42, True)])]),
    20: dict(take='1.2-modes', track=[(160, 240), (240, 260), (240, 260)], steps=[
        S(0, '와이어프레임 (Wireframe)', '선으로만', over=[chip(300, 90, '와이어프레임', 'gold', .35, 42, True)]), S(1, '지운 것이 아니라 뼈대', over=[chip(300, 90, '와이어프레임', 'gold', -1, 42, True)]),
        S(2, '겹치거나 숨은 물건 찾기', over=[chip(300, 90, '와이어프레임', 'gold', -1, 42, True)])]),
    21: dict(take='1.2-modes', track=[(30, 60), (30, 60), (268, 330), (330, 350)], steps=[
        S(0, '의자의 어두운 줄'), S(1, '색일까, 그림자일까', focus=around('1.2-modes', 40, *CHAIR(0, -117), 0)), S(2, '디테일 라이팅 (Detail Lighting)', '원래 색을 뺀다', over=[chip(320, 90, '디테일 라이팅', 'gold', .2, 42, True)]),
        S(3, '빛과 굴곡만', '남아 있으면 그림자', over=[chip(320, 90, '디테일 라이팅', 'gold', -1, 42, True)])]),
    22: dict(take='1.2-modes', track=[(340, 420), (420, 440), (420, 440), (30, 60)], steps=[
        S(0, '리플렉션 (Reflections)', '모든 표면이 거울', over=[chip(300, 90, '리플렉션', 'gold', .35, 42, True)]), S(1, '주변이 비치는 모습', over=[chip(300, 90, '리플렉션', 'gold', -1, 42, True)]),
        S(2, '보는 방법만 바뀐다', over=[chip(300, 90, '리플렉션', 'gold', -1, 42, True)]), S(3, '되돌리면 원래 의자', over=[chip(300, 90, '라이팅 포함', 'gold', .1, 42, True)])]),
    23: dict(take='1.2-modes', track=[(30, 60), (440, 500), (500, 530), (500, 530)], steps=[
        S(0, '의자 다리 사이', '지나갈 수 있을까', focus=around('1.2-modes', 40, (-38, -157, 0), (38, -77, 45), 4)), S(1, '플레이어 콜리전 (Player Collision)', over=[chip(330, 90, '플레이어 콜리전', 'gold', .2, 42, True)]),
        S(2, '캐릭터가 부딪히는 모양', over=[chip(330, 90, '플레이어 콜리전', 'gold', -1, 42, True)]), S(3, '한 덩어리라서 막힌다', focus=around('1.2-modes', 40, *CHAIR(0, -117), 0), over=[chip(330, 90, '플레이어 콜리전', 'gold', -1, 42, True)])]),
    24: [S(0, '격자와 아이콘', pic=('1.2-icons', 20)), S(1, '표시 (Show)', '항목별로 켜고 끄기', (284, 230, 562, 261), view=(130, 60, 572, 270)),
         S(2, '숨겼을 뿐, 그대로 있다', pic=('1.2-icons', 90)), S(3, '라이팅 포함으로 돌아오기', 'Lit', (644, 105, 706, 130), pic='1.2-05', view=(303, 60, 930, 358))],
    25: dict(take='1.2-move', track=[(0, 44), (44, 107), (108, 335)], steps=[
        S(0, '테이블 고르기'), S(1, 'W  ·  이동 도구', over=[key(180, 120, 'W', .1)]), S(2, '파란 화살표  ·  위아래', over=[key(180, 120, 'W', -1), values(1290, 60, 'Table  디테일', [('위치  X  Y  Z', place('Table'))], 570, .1)])]),
    26: dict(take='1.2-turn', track=[(0, 53), (54, 269), (270, 323), (324, 515)], steps=[
        S(0, 'E  ·  회전 도구', over=[key(180, 120, 'E', .1)]), S(1, '잡아 돌리면', '방향이 바뀐다', over=[key(180, 120, 'E', -1), values(1290, 60, 'Chair_B  디테일', [('회전  Z', lambda s: f"{s['values']['Chair_B']['rot'][1]:.0f}°")], 570, .1)]),
        S(2, 'R  ·  스케일 도구', over=[key(180, 120, 'R', .1)]), S(3, '가운데를 끌면', '전체 크기', over=[key(180, 120, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('스케일', size('Chair_B'))], 570, .1)])]),
    27: dict(take='1.2-axes', track=[(0, 30), (30, 60), (60, 89), (90, 179)], steps=[
        S(0, '비스듬히 놓인 의자'), S(1, '앞은 어느 쪽?'), S(2, '월드 (World)', '방이 기준', over=[chip(300, 90, '월드  ·  방 기준', 'blue', .1, 42, True)]), S(3, '로컬 (Local)', '의자가 기준', over=[chip(300, 90, '로컬  ·  의자 기준', 'gold', .1, 42, True)])]),
    28: dict(take='1.2-axes', track=[(70, 130), (130, 179), (396, 520), (180, 347)], steps=[
        S(0, '지구 모양 버튼', '월드와 로컬 바꾸기'), S(1, '화살표만 돌아간다'), S(2, '같은 벽으로 밀기', '월드', over=[chip(300, 90, '월드  ·  방 기준', 'blue', .1, 42, True)]), S(3, '앉는 방향으로 당기기', '로컬', over=[chip(300, 90, '로컬  ·  의자 기준', 'gold', .1, 42, True)])]),
    29: dict(take='1.2-snap', track=[(10, 41), (42, 200), (222, 330), (330, 425)], steps=[
        S(0, '스냅 (Snap)', '정해 둔 만큼씩'), S(1, '이동 스냅 10', '10센티미터씩', over=[values(1290, 60, 'Chair_B  디테일', [('위치  X', lambda s: f"{s['values']['Chair_B']['loc'][0]:.0f} cm")], 570, .05)]),
        S(2, '회전 스냅 15', '15도씩', over=[values(1290, 60, 'Chair_B  디테일', [('돌린 각도', lambda s: f"{-90 - s['values']['Chair_B']['rot'][1]:.0f}°")], 570, .05)]),
        S(3, '여섯 번이면 90도', over=[values(1290, 60, 'Chair_B  디테일', [('돌린 각도', lambda s: f"{-90 - s['values']['Chair_B']['rot'][1]:.0f}°")], 570, -1)])]),
    30: [S(0, '아이콘', '켜고 끄기', (44, 4, 80, 38), over=[chip(100, -34, '이동', 'gold', .1, 40), chip(148, 76, '회전', 'gold', .3, 40), chip(234, -34, '스케일', 'gold', .5, 40)]),
         S(1, '숫자', '한 번에 움직이는 간격', (80, 4, 108, 38), over=[chip(100, -34, '이동', 'gold', -1, 40), chip(148, 76, '회전', 'gold', -1, 40), chip(234, -34, '스케일', 'gold', -1, 40)]),
         S(2, '자꾸 튄다면', '간격이 넓다', pic=('1.2-snap', 42, 200)), S(3, '숫자를 줄이거나 아이콘 끄기', focus=(44, 4, 108, 38))],
    31: dict(take='1.2-find', track=[(0, 20), (40, 107), (107, 107), (108, 236)], steps=[
        S(0, '카메라 움직이기'), S(1, '이름 고르기', 'Chair_B', over=[dialog(70, 90, 430, '아웃라이너', [('Chair_A', 'item'), ('Chair_B', 'item'), ('Table', 'item')], mark=1)]),
        S(2, 'F  ·  고른 물건으로', '뷰포트에 마우스를 올린 뒤', over=[key(180, 120, 'F', .1)]), S(3, '의자가 화면 가운데로', over=[key(180, 120, 'F', -1)])]),
    32: dict(take='1.2-wheel', track=[(20, 190), (190, 190), (190, 190), (290, 422)], steps=[
        S(0, '마우스 휠', '앞으로, 뒤로', over=[mouse(150, 170, 'wheel'), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, .1)]),
        S(1, '커 보여도', over=[mouse(150, 170, 'wheel', -1), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1)]),
        S(2, '의자의 값은 그대로', over=[values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1), frame((1276, 190, 1874, 352), 'gold', .1, True)]),
        S(3, '카메라가 다가간 장면', over=[mouse(150, 170, 'wheel', -1), values(1290, 60, '값 비교', [('카메라 위치', eye), *ROOMCARD], 570, -1)])]),
    33: dict(take='1.2-look', track=[(0, 47), (48, 179), (180, 221), (222, 467)], steps=[
        S(0, '오른쪽 버튼 누른 채', '마우스 움직이기', over=[mouse(150, 170, 'R')]), S(1, '그 자리에서 둘러보기', '고개 돌리기', over=[mouse(150, 170, 'R', -1)]),
        S(2, '의자가 화면 밖으로', over=[mouse(150, 170, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('위치', place('Chair_B'))], 570, .1)]),
        S(3, '의자의 위치는 그대로', over=[mouse(150, 170, 'R', -1), values(1290, 60, 'Chair_B  디테일', [('위치', place('Chair_B'))], 570, -1)])]),
    34: dict(take='1.2-pan', track=[(0, 47), (48, 215), (216, 300), (300, 437)], steps=[
        S(0, '두 버튼을 함께 누르고 끌기', over=[mouse(150, 170, 'LR')]), S(1, '앞을 본 채 옆으로, 위로', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, .1)]),
        S(2, '고개를 돌릴 때와 비교', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, -1)]),
        S(3, '보는 방향은 그대로', over=[mouse(150, 170, 'LR', -1), values(1290, 60, '카메라', [('위치', eye), ('보는 방향', lambda s: f"{s['turn'][1]:.0f}°")], 570, -1)])]),
    35: dict(take='1.2-walk', track=[(20, 185), (198, 323), (336, 479), (479, 479), (479, 479)], steps=[
        S(0, '오른쪽 버튼  +  W A S D', over=[mouse(150, 170, 'R', -1), key(360, 100, 'W', .1), key(260, 200, 'A', .1), key(360, 200, 'S', .1), key(460, 200, 'D', .1)]),
        S(1, '걷듯이 움직이기', over=[mouse(150, 170, 'R', -1), key(360, 100, 'W', -1), key(260, 200, 'A', -1), key(360, 200, 'S', -1), key(460, 200, 'D', -1)]),
        S(2, 'E 위로, Q 아래로', over=[mouse(150, 170, 'R', -1), key(300, 150, 'E', .1), chip(420, 150, '위로', 'green', .1, 34, True), key(300, 260, 'Q', .8), chip(430, 260, '아래로', 'green', .8, 34, True)]),
        S(3, '버튼을 놓고 W', over=[mouse(150, 170, '', -1), key(300, 170, 'W', .1)]), S(4, '이동 도구가 켜진다', over=[mouse(150, 170, '', -1), key(300, 170, 'W', -1), chip(530, 170, '이동 도구', 'red', .1, 38, True)])]),
    36: dict(take='1.2-fov', track=[(20, 200), (204, 360), (372, 425), (425, 449)], steps=[
        S(0, '오른쪽 버튼  +  C', '좁게 보기', over=[mouse(150, 170, 'R', -1), key(320, 170, 'C', .1), values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, .1)]),
        S(1, '오른쪽 버튼  +  Z', '넓게 보기', over=[mouse(150, 170, 'R', -1), key(320, 170, 'Z', .1), values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)]),
        S(2, '카메라는 제자리', over=[values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)]),
        S(3, '한눈에 들어오는 넓이', '화각 (FOV)', over=[values(1290, 60, '카메라', [('위치', eye), ('화각', lambda s: f"{s['fov']:.0f}°")], 570, -1)])]),
    37: [S(0, '카메라 속도', '뷰포트 오른쪽 위', (326, 6, 380, 36)), S(1, '빠르면 낮추기', focus=(34, 70, 336, 92)), S(2, '넓은 땅', '올리기', (34, 70, 336, 92), over=[arrow((180, 81), (316, 81), 'green', .1)]),
         S(3, '작은 부분', '내리기', (34, 70, 336, 92), over=[arrow((180, 81), (52, 81), 'blue', .1)])],
    38: [S(0, '메인 툴바', focus=BAR, pic='1.2-05', view=(0, 40, 640, 345)), S(1, '저장', '지금 레벨  ·  Ctrl + S', (12, 60, 42, 91), pic='1.2-05', view=(0, 40, 520, 288)),
         S(2, '물건이 안 골라지면', focus=(114, 60, 257, 92), pic='1.2-05', view=(0, 40, 520, 288)), S(3, '선택 모드 (Selection Mode)', focus=(114, 60, 257, 92), pic='1.2-05', view=(0, 40, 520, 288))],
    39: [S(0, '추가 버튼', focus=(54, 40, 112, 77), view=(0, 0, 362, 172)), S(1, '라이트와 셰이프', '조명, 큐브', (74, 316, 306, 398), view=(0, 250, 362, 422)),
         S(2, '블루프린트', '게임의 규칙', (92, 22, 156, 63), pic='1.2-42', view=(0, 0, 546, 260)), S(3, '시퀀서', '카메라 연출', (26, 15, 84, 54), pic='1.2-44', view=(0, 0, 342, 163))],
    40: [
        S(0, '플레이 (Play)', focus=(484, 62, 510, 90), pic='1.2-05', view=(303, 40, 930, 338)), S(1, '만든 게임이 바로 실행', pic='1.2-05', view=(303, 100, 930, 398), over=[chip(400, 136, '플레이 중', 'green', .1, 34)]),
        S(2, '보던 곳과 다른 데서 시작', pic=('1.2-icons', 20)), S(3, '플레이어 스타트 (Player Start)', '시작하는 자리', START, pic=('1.2-icons', 20)), S(4, 'Esc  ·  편집 화면으로', pic='1.2-05', view=(303, 100, 930, 398), over=[key(960, 780, 'Esc', .1)])],
    41: dict(take='1.2-played', track=[(10, 170), (180, 245), (245, 245), (245, 245)], steps=[
        S(0, '플레이하는 동안', over=[chip(280, 90, '플레이 중', 'green', -1, 42, True)]), S(1, '멈추면 원래 자리로', over=[chip(280, 90, '멈춤', 'gold', .1, 42, True)]),
        S(2, '계속 남기려면'), S(3, '멈춘 뒤에 고치고 저장', over=[key(830, 780, 'Ctrl', .1), key(990, 780, 'S', .1)])]),
    42: [S(0, '플랫폼', '완성한 게임 내보내기', (4, 13, 114, 50), pic='1.2-46', view=(0, 0, 525, 250)), S(1, '세팅', '레벨의 규칙', (8, 10, 104, 43), pic='1.2-47', view=(0, 0, 346, 165)),
         S(2, '툴바에서 위치만 기억하기', pic='1.2-07', view=(700, 60, 1842, 604), over=[frame((752, 78, 860, 116), 'gold', .1), frame((1732, 78, 1824, 116), 'gold', .4)])],
    43: dict(take='1.2-cube', track=[(0, 10), (10, 40), (48, 227), (240, 371), (371, 371)], steps=[
        S(0, '직접 확인해 보기'), S(1, 'X 값 적어 두기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, .1)]),
        S(2, '① 카메라로 다가갔다 물러나기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)]),
        S(3, '② 빨간 화살표로 옮기기', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)]),
        S(4, 'X 값은 언제 바뀌었나?', over=[values(1290, 60, 'Cube  디테일', [('위치  X', lambda s: f"{s['values']['Cube']['loc'][0]:.0f}")], 570, -1)])]),
    44: dict(board=recap, steps=[S(0, '화면만 달라졌다', '카메라'), S(1, '값이 달라졌다', '물건'), S(2, '다음 시간  2.1', '기본 도형으로 물체 만들기'), S(3, '큐브와 공으로 물건 만들기')]),
}
