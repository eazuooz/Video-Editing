"""GE24. Unity jump telemetry compared against a hypothetical last-room target."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (19, 24, 18, 22, 19, 18, 19, 20, 19, 18, 23, 10)))
CUE_FRAMES = {}
BOSS = "엘든 링  ·  Teal Nation Ent."
MARIO = "슈퍼 마리오 오디세이  ·  Fox - No Copyright Gameplay"
DEMO = "얌얌코딩  ·  Unity"
# DS03/09. Ground-to-actor heights from positions[0/1].y, frames 90..160.
# The exit threshold is a design example. No door was in the recording.
GOAL = 1.2
CROPS = ((236, 288, 580, 778), (1150, 288, 1494, 778))
PEAK = (106, 125)
HEIGHTS = (
    (0, 0), (0.1167, 0.1167), (0.23, 0.23), (0.34, 0.34),
    (0.55, 0.55), (0.65, 0.65), (0.6817, 0.7467), (0.6817, 0.7467),
    (0.71, 0.84), (0.735, 0.93), (0.7567, 1.0167), (0.775, 1.1),
    (0.8017, 1.2567), (0.81, 1.33), (0.81, 1.33), (0.815, 1.4),
    (0.8167, 1.4667), (0.815, 1.53), (0.81, 1.59), (0.79, 1.7),
    (0.775, 1.75), (0.775, 1.75), (0.7567, 1.7967), (0.735, 1.84),
    (0.71, 1.88), (0.6817, 1.9167), (0.65, 1.9483), (0.5767, 2.0017),
    (0.5767, 2.0017), (0.535, 2.0233), (0.49, 2.0417), (0.4417, 2.0567),
    (0.39, 2.0683), (0.335, 2.0767), (0.2767, 2.0817), (0.215, 2.0833),
    (0.15, 2.0817), (0.0817, 2.0767), (0, 2.0567), (0, 2.0417),
    (0, 2.0233), (0, 2.0017), (0, 1.9767), (0, 1.9483),
    (0, 1.9167), (0, 1.8817), (0, 1.8817), (0, 1.8433),
    (0, 1.8017), (0, 1.7567), (0, 1.7083), (0, 1.6567),
    (0, 1.6017), (0, 1.4817), (0, 1.4167), (0, 1.3483),
    (0, 1.2767), (0, 1.2017), (0, 1.1233), (0, 1.0417),
    (0, 1.0417), (0, 0.9567), (0, 0.8683), (0, 0.7767),
    (0, 0.6817), (0, 0.5833), (0, 0.4817), (0, 0.3767),
    (0, 0.1567), (0, 0.0417), (0, 0),
)
LIVE = {
    "01": ("margit", 10.3, 7, "한 대만 더 맞혔으면…"),
    "08": ("odyssey", 905, 9, "상자를 열면 오른쪽 위에"),
    "09": ("odyssey", 2093, 10, "가시에 닿은 뒤에도"),
    "11": ("margit", 24.1, 10, "같이 싸울까, 혼자 도전할까?"),
}


def audio_windows(scene):
    if scene not in LIVE:
        return ()
    key, start, length, _ = LIVE[scene]
    sound = "margitAudio" if key == "margit" else key
    return ((sound, 0., length / REFERENCE_SECONDS[scene], start, start + length),)


def at(scene, cue, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return starts[cue - 1] if len(starts) >= cue else round(60 * REFERENCE_SECONDS[scene] * ratio)


def live(scene, i, grab):
    key, start, _, title = LIVE[scene]
    f = Frame(title, (BOSS if key == "margit" else MARIO) + "  ·  1배속")
    raw = grab(key, start + i / 60)
    f.im.paste(raw.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))
    return f.im


def strip(f, x, y, length, c):
    for j in range(20):
        left = x + j * length
        f.d.rectangle((left, y, left + length - 7, y + 30), fill=c)


def last_room(i, grab):
    f = Frame("스무 시간 뒤에 마지막 방에 닿았다면", "가상의 모험")
    f.text(130, 285, "지금까지 걸어온 길", 46, G, "l")
    f.text(1420, 285, "20시간", 50, WHITE, "r")
    strip(f, 130, 360, 65, G)
    f.line(1510, 296, 1510, 463, R, 15)
    f.text(1666, 378, "결말", 60, Y)
    f.text(1510, 538, "마지막 방", 50, R)
    if i >= at("01", 5, .54):
        f.text(132, 607, "첫날     다시 한번!", 48, WHITE, "l")
        f.text(132, 723, "사흘째   오늘은 그만할까…", 48, Y, "l")
    return f


def health(i, grab):
    if i >= at("02", 8, .69):
        f = Frame("실패를 되풀이한다면", "가상의 가게  ·  매달 손익")
        f.text(97, 208, "몇 월부터 적자일까?", 50, WHITE, "l")
        for j, value in enumerate((4, 2, -3, -5)):
            x = 225 + 328 * j
            y = 481 - value * 38
            c = G if value > 0 else R
            f.d.rectangle((x - 74, min(y, 481), x + 74, max(y, 481)), fill=c)
            f.text(x, y + (-43 if value > 0 else 43), f"{value:+}만", 41, c)
            f.text(x, 806, f"{j+1}월", 44)
        f.line(90, 481, 1368, 481, WHITE, 3)
        f.text(1458, 411, "3월부터 적자", 49, R, "l")
        f.text(1458, 537, "어떤 지출이", 43, WHITE, "l")
        f.text(1458, 609, "늘었을까?", 43, WHITE, "l")
        return f
    if i >= at("02", 6, .49):
        f = Frame("체력을 올리면 더 높이 뛸 수 있을까?", DEMO + "  ·  점프 실측")
        meter(f, grab, 0, 106, 167, 523, "짧게 누르기", target=False)
        f.text(1060, 327, "물약을 쓸 기회는 늘어도", 48, G, "l")
        f.text(1060, 469, "점프의 최고 높이는", 53, WHITE, "l")
        f.text(1060, 562, "그대로입니다.", 53, WHITE, "l")
        return f
    f = Frame("물약을 마실 기회가 생기는 순간", "역할 수행 게임  ·  가상의 전투")
    f.text(120, 235, "적의 공격 한 번", 46, WHITE, "l")
    f.text(1120, 235, "피해 100", 48, Y, "c")
    for n, hp in enumerate((99, 105)):
        if n and i < at("02", 4, .3):
            break
        y = 378 + 270 * n
        f.text(122, y - 43, f"체력 {hp}", 47, WHITE, "l")
        f.line(120, y + 33, 120 + hp * 10, y + 33, R, 50)
        if n:
            f.line(1120, y + 33, 1170, y + 33, G, 50)
        f.line(1120, y - 12, 1120, y + 78, Y, 6)
        f.text(1287, y + 27, "5 남음  ·  물약 사용" if n else "0 남음  ·  쓰러짐",
               45, G if n else R, "l")
    return f


def meter(f, grab, side, n, x, y, caption, target=True):
    # Use the actual recorded height rather than the animated shoe position.
    value = HEIGHTS[min(70, max(0, n-90))][side]
    c = G if side else R
    f.pic(x, y-246, 344, 490, grab("jump", n/60), CROPS[side])
    f.text(x+172, y-279, caption, 44, c)
    axis, bottom = x+436, y+246
    f.line(axis, bottom-479, axis, bottom, GRID, 68)
    if value > 0:
        f.line(axis, bottom-round(value*221), axis, bottom, c, 68)
    if target:
        top = bottom-round(GOAL*221)
        f.line(axis-70, top, axis+248, top, Y, 6)
        f.text(axis+156, top-42, "목표 1.20", 39, Y)
    f.text(axis+156, bottom-92, "높이", 34, M)
    f.text(axis+156, bottom-32, f"{value+1e-8:.2f}", 54, c)


def jump_time(i, last=128):
    # Three complete trials at normal speed. Then isolate takeoff up to the chosen observation frame.
    if i < 360:
        return 60+i%120, f"1배속  {i//120+1}/3"
    if i < 360 + (last-89)*3:
        return 90+(i-360)//3, "1/3배속"
    return None, "정지"


def miss(i, grab):
    n, speed = jump_time(i)
    f = Frame("마지막 방의 노란 선", DEMO+"  ·  "+speed)
    meter(f, grab, 0, n if n is not None else 106, 170, 525, "짧게 누르기")
    f.text(1365, 257, "가상의 규칙", 42, M)
    f.text(1365, 363, "높이 1.20을 넘으면", 54, Y)
    f.text(1365, 449, "문이 열린다", 54, WHITE)
    if n is None:
        f.line(1020, 540, 1710, 540, GRID, 4)
        f.text(1365, 634, "최고 높이  0.82", 48, R)
        f.text(1365, 718, "0.38이 모자라요", 47, WHITE)
    return f


def retry(i, grab):
    n, speed = jump_time(i, last=107)
    hints = n is None and i >= at("04", 6, .71)
    same = n if n is not None else 107
    tag = speed if n is not None else ("각자 최고점" if hints else "같은 순간")
    f = Frame("점프 버튼을 누르는 길이", DEMO+"  ·  "+tag)
    for side, label in enumerate(("짧게  ·  0.1초", "길게  ·  0.4초")):
        meter(f, grab, side, PEAK[side] if hints else same, 117+929*side, 510, label)
    if hints:
        f.note("힌트   “점프 버튼을 조금 더 길게 눌러 보세요.”")
    elif n is None:
        f.text(514, 819, "하강 시작", 48, R)
        f.text(1410, 819, "선을 넘고 상승 중", 48, G)
    else:
        f.note("두 점프가 동시에 출발합니다.")
    return f


def wording(i, grab):
    show = i >= at("05", 5, .53)
    f = Frame("실패한 사람에게 어떤 말을 건넬까?", "가상의 안내 문구  ·  " + DEMO)
    meter(f, grab, 0, 106, 151, 519, "같은 마지막 방")
    if show:
        f.text(1040, 295, "직접 일시 정지했을 때", 42, G, "l")
        f.text(1040, 460, "점프 힌트 보기", 57, WHITE, "l")
        f.line(1040, 545, 1740, 545, GRID, 4)
        f.text(1040, 640, "그대로 계속하기", 57, WHITE, "l")
    else:
        f.text(1040, 320, "실패할 때마다 자동으로", 42, R, "l")
        f.text(1040, 466, "“또 실패했습니다.”", 56, WHITE, "l")
        f.text(1040, 561, "“난이도를 낮출까요?”", 56, WHITE, "l")
    return f


def skip(i, grab):
    f = Frame("마지막 방을 건너뛴다면", "가상의 경로  ·  " + DEMO)
    for side, label in enumerate(("지금 막힌 방", "직접 해냈을 때")):
        meter(f, grab, side, PEAK[side], 112+954*side, 487, label)
    f.arrow(863, 475, 1016, 475, G)
    f.text(939, 405, "도전", 37, G)
    if i >= at("06", 2, .15):
        f.arrow(287, 754, 287, 811, Y)
        f.line(287, 817, 473, 817, Y, 6)
        f.text(511, 814, "이 방만 건너뛰고 결말 보기", 45, Y, "l")
    if i >= at("06", 5, .61):
        f.arrow(1087, 814, 1275, 814, G, 7)
        f.text(1327, 814, "나중에 다시 도전", 45, G, "l")
    return f


def save(i, grab):
    f = Frame("난이도를 바꾸면 어디서 시작할까?", "두 가지 설계  ·  가상의 모험")
    f.pic(167, 218, 344, 490, grab("jump", 106/60), CROPS[0])
    f.text(339, 768, "같은 마지막 방", 45, Y)
    for n, (c, title) in enumerate(((R, "새 게임에서만 변경"), (G, "현재 저장에서 변경"))):
        if n and i < at("07", 5, .55):
            break
        y = 195 + n * 330
        f.text(655, y + 35, title, 44, c, "l")
        strip(f, 655, y + 115, 57, G)
        f.text(1790, y + 35, "지나온 20시간", 38, M, "r")
        if n:
            f.text(655, y + 226, "마지막 방에서 이어 하기", 45, G, "l")
            f.arrow(1767, y + 226, 1767, y + 158, G)
        else:
            f.arrow(1781, y + 207, 659, y + 207, R)
            f.text(655, y + 264, "처음으로", 40, R, "l")
    return f


def heart(i, grab):
    f = Frame("라이프UP하트로 생긴 여유", MARIO)
    for j, (stamp, region, label) in enumerate((
            (907.5, (1520, 0, 1920, 360), "열기 전  ·  3"),
            (909.5, (640, 28, 1280, 604), "왕관이 달린 하트"),
            (912, (1520, 0, 1920, 360), "얻은 뒤  ·  6"))):
        x = 92 + j * 613
        f.pic(x, 207, 510, 459, grab("odyssey", stamp), region)
        f.text(x + 255, 750, label, 48, G if j == 2 else WHITE)
        if j:
            f.arrow(x - 84, 432, x - 20, 432, Y, 10)
    return f


def cactus(i, grab):
    f = Frame("한 번 실수해도 이어 갈 수 있다", MARIO)
    f.pic(94, 187, 1136, 639, grab("odyssey", 2097.3), (300, 117, 1836, 981))
    f.text(1325, 260, "선인장에 닿은 뒤", 43, M, "l")
    f.text(1325, 424, "6", 92, WHITE, "l")
    f.arrow(1437, 424, 1586, 424, Y, 11)
    f.text(1650, 424, "5", 92, Y, "l")
    if i >= at("09", 6, .7):
        f.text(1325, 614, "상자가 없어도?", 43, WHITE, "l")
        f.text(1325, 723, "어시스트 모드", 53, G, "l")
    return f


def assist(i, grab):
    f = Frame("어시스트 모드로 바꾼다면", "닌텐도 공식 기능 설명  ·  도식")
    travel = i >= at("10", 3, .29)
    f.pic(90, 228, 892, 502, grab("odyssey", 2101 if travel else 2098), (0, 0, 1920, 1080))
    f.text(536, 801, "모래 왕국 자료 화면  ·  Fox - No Copyright Gameplay", 30, M)
    if travel:
        f.text(1110, 265, "목적지까지 길 안내", 51, Y, "l")
        for a, b, c, d in ((1127, 556, 1356, 556), (1368, 545, 1368, 412), (1383, 402, 1680, 402)):
            f.arrow(a, b, c, d, G, 9)
        f.dot(1110, 556, WHITE, 16)
        f.dot(1714, 402, Y, 24, True)
        f.text(1110, 625, "현재 위치", 39, WHITE, "l")
        f.text(1714, 482, "목적지", 39, Y)
    else:
        f.text(1110, 265, "가만히 서서 라이프 회복", 48, Y, "l")
        f.text(1110, 444, "멈춰 서기", 44, WHITE, "l")
        f.arrow(1351, 444, 1484, 444, G)
        f.text(1537, 444, "자동 회복", 44, G, "l")
    if i >= at("10", 5, .59):
        f.line(1110, 715, 1784, 715, GRID, 4)
        f.text(1110, 794, "원할 때 일반 모드로 복귀", 46, G, "l")
    return f


def spirits(i, grab):
    f = Frame("끔찍한 흉조 멀기트와 다시 싸운다면", BOSS)
    f.pic(87, 193, 1100, 619, grab("margit", 24.5), (287, 67, 1919, 985))
    f.dot(1043, 501, G, 128, True)
    f.text(1262, 283, "화면 속 선택", 38, G, "l")
    f.text(1262, 371, "영체와 함께 싸우기", 50, WHITE, "l")
    if i >= at("11", 5, .48):
        f.line(1262, 498, 1797, 498, GRID, 4)
        f.text(1262, 593, "내가 원한다면", 38, Y, "l")
        f.text(1262, 677, "혼자서 다시 도전", 50, WHITE, "l")
    return f


def recap(i, grab):
    f = Frame("스무 시간을 지키는 선택", DEMO + "  ·  오늘의 정리")
    for side, label in enumerate(("막힌 자리에서 도움 받기", "원할 때 다시 끄기")):
        meter(f, grab, side, PEAK[side], 117+929*side, 510, label)
    if i >= at("12", 3, .46):
        f.text(960, 837, "지금까지 걸어온 길은 그대로", 48, WHITE)
    return f


POST = {"01": last_room, "02": health, "03": miss, "04": retry, "05": wording,
        "06": skip, "07": save, "08": heart, "09": cactus, "10": assist,
        "11": spirits, "12": recap}


def render(scene, progress, grab):
    size = round(REFERENCE_SECONDS[scene] * 60)
    i = max(0, min(size - 1, round(progress * size)))
    if scene in LIVE and i < LIVE[scene][2] * 60:
        return live(scene, i, grab)
    return POST[scene](i, grab).im
