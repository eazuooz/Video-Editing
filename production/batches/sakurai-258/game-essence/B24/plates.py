"""GE24. Two actual jump attempts on the same route, compared on a 60 Hz clock."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (19, 24, 18, 22, 19, 18, 19, 20, 19, 18, 23, 10)))
CUE_FRAMES = {}
BOSS = "엘든 링  ·  Teal Nation Ent."
MARIO = "슈퍼 마리오 오디세이  ·  Fox - No Copyright Gameplay"
DEMO = "얌얌코딩  ·  Unity"
# Crops are of the right-hand trial in the unaltered Unity capture.
JUMP = (1042, 305, 1642, 676)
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
        f = Frame("체력을 더 올리면 이 턱도 넘을까?", DEMO + "  ·  첫 시도")
        f.pic(90, 178, 1000, 618, grab("jump", 4.55), JUMP)
        f.text(1170, 343, "버틸 기회는 늘어도", 53, G, "l")
        f.text(1170, 458, "발판까지의 거리는", 53, WHITE, "l")
        f.text(1170, 544, "그대로입니다.", 53, WHITE, "l")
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


def miss(i, grab):
    if i < 450:
        n = 150 + i % 150
        speed = f"1배속  ·  {i // 150 + 1} / 3"
    elif i < 585:
        n = 231 + (i - 450) // 3
        speed = "1/3배속"
    else:
        n = 282
        speed = "벽 앞에서 정지"
    f = Frame("왜 턱을 못 넘었을까?", DEMO + "  ·  같은 시도  ·  " + speed)
    f.pic(90, 174, 1116, 690, grab("jump", n / 60), JUMP)
    f.line(702, 693, 887, 693, G, 9)
    f.text(1262, 291, "민트색 선은 턱 높이", 44, G, "l")
    if i < 450:
        f.text(1262, 446, "발끝은 언제", 55, WHITE, "l")
        f.text(1262, 536, "낮아질까요?", 55, WHITE, "l")
    else:
        f.pic(1280, 351, 468, 289, grab("jump", 216 / 60), JUMP)
        f.text(1514, 682, "조금 전에는 턱보다 높았다", 36, M)
        if n >= 267:
            f.dot(659, 801, R, 52, True)
            f.text(1514, 788, "벽 앞에선 턱 아래", 46, R)
    return f


def retry(i, grab):
    # One aligned pass, a shared hold at the collision, then only the successful jump continues.
    resume = max(245, min(at("04", 6, .65), round(REFERENCE_SECONDS["04"] * 60) - 210))
    progress = min(i, 117)
    finish = min(635, 330 + progress + max(0, i - resume))
    f = Frame("같은 지점에서 출발한 두 번의 점프", DEMO + "  ·  같은 장애물")
    for n, frame in enumerate((150 + progress, finish)):
        y = 168 + n * 361
        f.pic(370, y, 550, 340, grab("jump", frame / 60), JUMP)
        c = G if n else R
        f.text(213, y + 156, "재도전" if n else "첫 시도", 43, c)
        f.line(672, y + 255, 762, y + 255, G, 5)
        # Horizontal positions sampled at the first airborne frame of each attempt.
        x = 634 if n else 551
        f.arrow(x, y + 337, x, y + 293, c, 9)
    f.text(1040, 260, "화살표는 뛰기 시작한 곳", 42, M, "l")
    if i >= 117:
        f.text(1040, 383, "먼저 뛰면 내려오는 중", 52, R, "l")
        f.line(1040, 514, 1770, 514, GRID, 5)
        f.text(1040, 640, "늦게 뛰면 올라가는 중" if finish == 447 else
               "이번엔 턱을 넘었다" if finish < 600 else "목표 도착", 52, G, "l")
        if finish >= 600:
            f.text(1040, 760, "힌트는 뛰어오를 위치만", 45, WHITE, "l")
    return f


def wording(i, grab):
    show = i >= at("05", 5, .53)
    f = Frame("실패한 사람에게 어떤 말을 건넬까?", "가상의 안내 문구  ·  " + DEMO)
    f.pic(92, 207, 910, 563, grab("jump", 424 / 60 if show else 4.55), JUMP)
    if show:
        f.arrow(524, 756, 524, 692, G, 12)
        f.text(1090, 295, "직접 일시 정지했을 때", 42, G, "l")
        f.text(1090, 460, "점프할 위치 보기", 57, WHITE, "l")
        f.line(1090, 545, 1740, 545, GRID, 4)
        f.text(1090, 640, "그대로 계속하기", 57, WHITE, "l")
    else:
        f.text(1090, 320, "실패할 때마다 자동으로", 42, R, "l")
        f.text(1090, 466, "“또 실패했습니다.”", 56, WHITE, "l")
        f.text(1090, 561, "“난이도를 낮출까요?”", 56, WHITE, "l")
    return f


def skip(i, grab):
    f = Frame("막힌 방 하나를 지나갈 수 있다면", "가상의 경로  ·  " + DEMO)
    for n, (t, s, c) in enumerate(((4.55, "지금 막힌 방", Y), (10.05, "직접 넘어 본 순간", G))):
        x = 91 + 971 * n
        f.text(x, 216, s, 44, c, "l")
        f.pic(x, 277, 765, 473, grab("jump", t), JUMP)
    f.arrow(886, 468, 1025, 468, G)
    f.text(955, 401, "도전", 37, G)
    if i >= at("06", 2, .15):
        f.arrow(470, 769, 470, 837, Y)
        f.line(470, 843, 650, 843, Y, 6)
        f.text(690, 839, "이 방만 건너뛰고 다음 이야기로", 41, Y, "l")
    if i >= at("06", 5, .61):
        f.arrow(1300, 839, 1396, 839, G, 7)
        f.text(1425, 839, "나중에 다시 도전", 42, G, "l")
    return f


def save(i, grab):
    f = Frame("난이도를 바꾸면 어디서 시작할까?", "두 가지 설계  ·  가상의 모험")
    for n, (t, c, title) in enumerate(((4.55, R, "새 게임에서만 변경"), (10.1, G, "현재 저장에서 변경"))):
        if n and i < at("07", 5, .55):
            break
        y = 195 + n * 330
        f.pic(91, y, 460, 284, grab("jump", t), JUMP)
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
    for n, (stamp, text) in enumerate(((4.55, "막힌 자리에서 도움 받기"), (10.1, "원할 때 다시 끄기"))):
        x = 91 + 918 * n
        f.text(x + 410, 208, text, 48, Y if not n else G)
        f.pic(x, 260, 820, 507, grab("jump", stamp), JUMP)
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
