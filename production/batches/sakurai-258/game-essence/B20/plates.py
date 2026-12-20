"""GE20. One rally, one race and a matched six-draw Unity experiment."""
from PIL import Image

from early import Frame, BG, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{j:02d}" for j in range(1, 14)),
                             (21, 19, 19, 21, 22, 21, 22, 21, 22, 23, 20, 23, 10)))
CUE_FRAMES = {}
COURT = "마리오 테니스 에이스  ·  Maveo83"
KART = "마리오 카트 8 디럭스  ·  Spazbo4 / LongplayArchive"
FIT = "Marc Ruef  ·  youtube.com/@mruef  ·  CC BY 4.0"
PAIR = "Maveo83  ·  Spazbo4 / LongplayArchive"
BOARD = (0, 0, 1920, 1080)
# Start and duration in 60 Hz ticks. 10 replays a single shot with sound only once.
LIVE = {
    "01": ("court", 180, 540, "시합이 끝났는데도 한 번 더?"),
    "03": ("court", 1680, 240, "아곤   경쟁  ·  상대 두 명은 어디에?"),
    "04": ("kart", 1800, 480, "알레아   우연  ·  상자 속엔?"),
    "05": ("kart", 1200, 540, "경주가 시작되는 순간"),
    "06": ("kart", 3180, 780, "도로를 따라 몸도 기울어진다면"),
    "07": ("kart", 2850, 300, "다음 상자도 같은 물건일까?"),
    "10": ("court", 282, 120, "라켓에 공이 닿는 순간"),
    "11": ("fit", 900, 840, "링 피트 어드벤처  ·  몸을 기울이면"),
    "12": ("court", 2340, 300, "다시 처음의 테니스 코트로"),
}


def audio_windows(scene):
    if scene not in LIVE or scene == "11":
        return ()
    key, start, length, _ = LIVE[scene]
    return ((key, 0., length / (60 * REFERENCE_SECONDS[scene]), start / 60, (start + length) / 60),)


def at(scene, cue, ratio):
    frames = CUE_FRAMES.get(scene, ())
    return frames[cue - 1] if len(frames) >= cue else round(60 * REFERENCE_SECONDS[scene] * ratio)


def moving(title, tag, raw):
    f = Frame(title, tag)
    f.im.paste(raw.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))
    return f


def rally(i, grab):
    f = Frame("시합이 끝났는데도 한 번 더?", COURT + "  ·  정지")
    f.pic(90, 186, 1056, 594, grab("court", 5.55), (240, 162, 1680, 972))
    f.text(1222, 295, "친구와의 연습을 상상해 보세요", 36, G, "l")
    f.text(1222, 442, "“이번엔 네가", 57, WHITE, "l")
    f.text(1222, 536, "치기 좋은 데로 줄게.”", 57, WHITE, "l")
    if i >= at("01", 6, .64):
        f.text(1222, 703, "점수는 세지 않기로 했다", 40, Y, "l")
    return f


def classify(i, grab):
    f = Frame("놀이를 읽는 네 가지 질문", PAIR)
    f.text(90, 218, "로제 카이와   『놀이와 인간』", 47, WHITE, "l")
    f.text(1824, 218, "1958년  ·  프랑스어 초판", 39, M, "r")
    for j, (k, t, name, ask) in enumerate((
            ("court", 5.55, "경쟁", "이길 수 있을까?"),
            ("kart", 33, "우연", "뭐가 나올까?"),
            ("kart", 27, "모의", "누가 되어 볼까?"),
            ("kart", 58.5, "현기증", "몸이 기울었나?"))):
        x = 86 + 444 * j
        f.pic(x, 309, 414, 233, grab(k, t), BOARD)
        if i >= at("02", 4 if j < 2 else 5, .40 if j < 2 else .54):
            c = (G, Y, WHITE, R)[j]
            f.line(x, 558, x + 414, 558, c, 7)
            f.text(x + 207, 635, name, 60, c)
            f.text(x + 207, 737, ask, 43, WHITE)
    return f


def opponents(i, grab):
    f = Frame("아곤   경쟁  ·  상대의 빈틈 읽기", COURT + "  ·  코스 제안")
    f.pic(97, 174, 800, 675, grab("court", 12.5), (320, 0, 1600, 1080))
    for x, y, r in ((528, 284, 62), (406, 409, 56)):
        f.dot(x, y, BG, r + 4, True)
        f.dot(x, y, G, r, True)
    f.text(1025, 305, "네트 앞에 한 명", 53, G, "l")
    f.text(1025, 393, "코트 뒤쪽에 한 명", 53, G, "l")
    if i >= at("03", 5, .48):
        # Hypothetical shot, never presented as the rally's measured ball path.
        f.arrow(466, 661, 675, 366, BG, 16)
        f.arrow(466, 661, 675, 366, Y, 9)
        f.dot(693, 339, Y, 24, True)
        f.line(1025, 486, 1770, 486, GRID, 4)
        f.text(1025, 595, "저 빈 곳으로 보내 볼까?", 53, Y, "l")
        f.text(1025, 718, "노란 화살표는 가상의 타구 방향", 38, M, "l")
    return f


def slot(grab):
    f = Frame("알레아   우연  ·  내가 고를 수 있는 건?", KART)
    f.pic(90, 256, 960, 540, grab("kart", 33), BOARD)
    f.text(90, 198, "내 선택   상자로 방향을 튼다", 43, G, "l")
    f.arrow(570, 574, 578, 486, G, 11)
    f.pic(1150, 256, 672, 540, grab("kart", 35.6), (45, 0, 463, 336))
    f.text(1150, 198, "뽑기 결과   빨강 등껍질", 43, Y, "l")
    return f


def grid(grab):
    f = Frame("미미크리   모의  ·  내가 레이서라면", KART)
    f.pic(88, 185, 1152, 648, grab("kart", 27), BOARD)
    f.dot(381, 316, G, 83, True)
    f.arrow(564, 704, 406, 551, Y, 9)
    f.text(1324, 305, "출발 신호", 53, G, "l")
    f.text(1324, 418, "불이 바뀌자마자", 45, WHITE, "l")
    f.text(1324, 507, "어디로 파고들까?", 45, WHITE, "l")
    f.text(1324, 688, "노랑은 주행 경로 예시", 37, Y, "l")
    return f


def banking(grab):
    f = Frame("일링크스   현기증  ·  길이 기운다", KART)
    f.pic(88, 185, 1152, 648, grab("kart", 58.5), BOARD)
    for x in range(129, 1194, 45):
        f.line(x, 603, x + 24, 603, G, 7)
    f.line(142, 617, 791, 214, Y, 8)
    f.text(1324, 345, "코스의 가장자리", 49, Y, "l")
    f.text(1324, 481, "화면의 수평선", 49, G, "l")
    f.text(1324, 666, "어느 쪽에 몸이", 44, WHITE, "l")
    f.text(1324, 746, "따라가나요?", 44, WHITE, "l")
    return f


def banana(i, grab):
    f = Frame("운으로 얻은 바나나, 언제 쓸까?", PAIR)
    f.pic(90, 248, 647, 480, grab("kart", 50.8), (10, 0, 482, 350))
    f.text(90, 198, "우연   바나나를 얻었다", 42, Y, "l")
    if i >= at("07", 7, .72):
        f.pic(836, 248, 994, 480, grab("court", 12.5), (210, 40, 1701, 760))
        f.text(836, 198, "경쟁   상대가 뭘 할지 읽는다", 42, G, "l")
        f.note("둘 다 상대가 다음에 뭘 할지 예상해야 합니다.")
    else:
        f.text(966, 366, "지금 길에 놓을까?", 58, G, "l")
        f.line(966, 483, 1750, 483, GRID, 5)
        f.text(966, 605, "뒤를 지키려고 아껴 둘까?", 58, WHITE, "l")
    return f


def spend(i, grab):
    if i < 450:
        frame = 240 + i % 150
        tag = f"1배속  ·  {1 + i // 150} / 3"
    elif i < 558:
        frame = 285 + (i - 450) // 3
        tag = "1/3배속"
    else:
        frame, tag = 360, "사용 직후"
    f = Frame("동전 한 개로 바뀌는 것", "얌얌코딩  ·  Unity 가상 추첨  ·  " + tag)
    f.pic(112, 255, 1696, 416, grab("chest", frame / 60), (50, 335, 1870, 781))
    f.text(514, 202, "기본 확률    20%", 46, G)
    f.text(1406, 202, "동전 사용 전    20%" if frame < 300 else "동전 사용 후    60%", 46, Y)
    if frame < 300:
        f.dot(1325, 524, Y, 64, True)
        f.arrow(1492, 530, 1408, 530, Y, 10)
    else:
        f.line(1229, 344, 1411, 344, Y, 6)
        f.line(1229, 333, 1229, 355, Y)
        f.line(1411, 333, 1411, 355, Y)
    f.text(960, 745, "색칠한 부분이 넓을수록 빨간 보상이 나올 확률이 커집니다.", 45, WHITE)
    if i >= at("08", 7, .89):
        f.note("같은 순서로 여섯 번씩 뽑아 봅시다.")
    return f


def draw_six(i, grab):
    # Both chests consume the same six samples. Only the threshold changes.
    single = i < 552
    fifth = 552 <= i < max(710, at("09", 5, .56))
    frame = 576 + i if single else 985 if fifth else 1080
    tally = sum(frame >= event for event in (600, 696, 793, 888, 985, 1080))
    red = sum(frame >= event for event in (600, 696, 985))
    f = Frame("같은 난수 여섯 개, 서로 다른 확률", "얌얌코딩  ·  Unity 가상 추첨  ·  " +
              (f"{tally} / 6" if single else "다섯 번째 확대" if fifth else "최종 결과"))
    f.text(514, 203, "기본 확률    20%", 46, G)
    f.text(1406, 203, "동전 사용 후    60%", 46, Y)
    raw = grab("chest", frame / 60)
    if fifth:
        for n, cx in enumerate((626, 1411)):
            x = 110 + n * 902
            f.pic(x, 262, 790, 395, raw, (cx - 481, 452, cx + 119, 752))
            f.dot(x + 633, 500, G if not n else Y, 66, True)
        f.text(514, 730, "다섯 번째   보라색 병", 44)
        f.text(1406, 730, "다섯 번째   빨간 보석", 44)
    else:
        f.pic(112, 255, 1696, 416, raw, (50, 335, 1870, 781))
        f.text(514, 734, "빨간 보상    0개", 47)
        f.text(1406, 734, f"빨간 보상    {red}개", 47, R)
        f.note("다섯 번째 물건에 주목하세요." if single else "이번 여섯 번의 결과입니다. 다시 뽑으면 달라질 수 있어요.")
    return f


def stroke(i, grab):
    if i < 840:
        regular = i < 360
        delta = i % 120 if regular else (i - 360) // 4
        speed = f"1배속  ·  {i // 120 + 1} / 3" if regular else "1/4배속"
        return moving("데이지가 공을 받아치는 순간", COURT + "  ·  " + speed,
                      grab("court", (282 + delta) / 60))
    f = Frame("눈과 귀로 전해지는 몸의 느낌", PAIR)
    f.pic(87, 268, 839, 472, grab("court", 6.1), (598, 284, 1766, 941))
    f.pic(994, 268, 839, 472, grab("kart", 58.5), BOARD)
    f.text(87, 206, "라켓을 뻗자 공이 튄다", 44, G, "l")
    f.text(994, 206, "코너를 돌자 길이 기운다", 44, Y, "l")
    return f


def bend(grab):
    f = Frame("내 몸의 움직임이 공격이 된다", FIT)
    for j, (stamp, label) in enumerate(((15.5, "링을 들고 기울이기"), (24, "적 위로 숫자가 뜬다"))):
        x = 87 + 907 * j
        f.pic(x, 261, 839, 472, grab("fit", stamp), BOARD)
        f.text(x, 201, label, 44, (G, Y)[j], "l")
    f.note("링 피트 어드벤처")
    return f


def friendly(i, grab):
    f = Frame("같은 코트에서 목적지가 달라진다", COURT + "  ·  가상의 연습")
    f.pic(87, 219, 880, 594, grab("court", 6.1), (283, 37, 1643, 955))
    near = i >= at("12", 4, .40)
    # One stationary opponent and two possible targets on an explanatory court.
    x, y, w, h = 1150, 196, 580, 484
    f.d.rectangle((x, y, x + w, y + h), outline=M, width=5)
    f.line(x, 438, x + w, 438, WHITE, 7)
    f.line(x + 55, y, x + 55, y + h, GRID)
    f.line(x + w - 55, y, x + w - 55, y + h, GRID)
    f.dot(1295, 283, WHITE, 22)
    f.dot(1455, 601, G, 22)
    f.text(1295, 349, "친구", 36)
    f.text(1455, 653, "나", 34, G)
    f.arrow(1465, 575, 1588, 318, GRID if near else Y, 9)
    f.dot(1604, 285, GRID if near else Y, 27, True)
    if near:
        f.arrow(1447, 575, 1396, 324, G, 9)
        f.dot(1388, 287, G, 27, True)
    f.text(1440, 781, "이어 가려면 친구 손 가까이" if near else "이기려면 친구에게서 멀리",
           44, G if near else Y)
    return f


def recap(i, grab):
    f = Frame("점수를 세지 않아도", COURT + "  ·  오늘의 질문")
    for j, (stamp, label) in enumerate(((41, "이기고 싶은 한 점"), (6.1, "이어 가고 싶은 한 번"))):
        x = 87 + j * 907
        f.pic(x, 237, 839, 472, grab("court", stamp), BOARD)
        f.text(x + 420, 192, label, 44, (Y, G)[j])
    if i >= at("13", 3, .39):
        f.text(960, 804, "그래도 한 번 더 하고 싶은 건 뭔가요?", 55)
    return f


def render(scene, progress, grab):
    length = round(REFERENCE_SECONDS[scene] * 60)
    i = min(length - 1, max(0, round(progress * length)))
    if scene in LIVE and scene != "10":
        key, start, duration, title = LIVE[scene]
        if i < duration:
            tag = {"court": COURT, "kart": KART, "fit": FIT}[key]
            return moving(title, tag + "  ·  1배속", grab(key, (start + i) / 60)).im
    fixed = {"04": slot, "05": grid, "06": banking, "11": bend}
    if scene in fixed:
        f = fixed[scene](grab)
    else:
        make = {"01": rally, "02": classify, "03": opponents, "07": banana,
                "08": spend, "09": draw_six, "10": stroke, "12": friendly, "13": recap}
        f = make[scene](i, grab)
    return f.im
