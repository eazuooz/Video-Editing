"""TM05: one instruction, two different outcomes. Time all trials from frame 120."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 14)),
                             (19, 21, 21, 21, 24, 24, 20, 21, 24, 19, 24, 23, 10)))
CUE_FRAMES = {}
GAME = "마리오 테니스 에이스  ·  Maveo83"
DEMO = "얌얌코딩  ·  Unity 시연"
FULL = (0, 0, 1920, 1080)
TRACK = ((205, 320, 877, 698), (1040, 320, 1712, 698))
VIEWS = ((90, 286, 868, 716), (1050, 286, 1828, 716))
SOUND = {"01": (30.25, 34.35), "08": (20.2, 23.7)}


def audio_windows(scene):
    if scene not in SOUND:
        return ()
    a, b = SOUND[scene]
    return (("court", 0., (b - a) / REFERENCE_SECONDS[scene], a, b),)


def cue(scene, line, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return (starts[line - 1] if len(starts) >= line
            else round(60 * REFERENCE_SECONDS[scene] * ratio))


def tracks(f, img, captions, views=TRACK):
    for j in range(2):
        x = 88 + 914 * j
        f.text(x + 415, 210, captions[j], 44, G if not j else Y)
        f.pic(x, 269, 830, 467, img, views[j])


def distances(f, frame, right_speed=.60):
    # The DS07 root positions travel from -2 to +2. A camera zoom changes
    # the image distance only. Both rulers always span the same four units.
    seconds = (frame - 120) / 60
    for j, (rate, color) in enumerate(((.60, G), (right_speed, Y))):
        x = 101 + 914*j
        distance = min(4., max(0., seconds*rate))
        tip = x + round(638*distance/4)
        f.line(x, 766, x+638, 766, GRID, 10)
        f.line(x+638, 750, x+638, 782, WHITE, 4)
        f.line(x, 766, tip, 766, color, 10)
        f.dot(tip, 766, color, 11)
        label = "도착" if distance==4 else f"{distance:.2f} / 4"
        f.text(x+728,765,label,31,color if distance==4 else WHITE)


def tennis(f, img):
    f.im.paste(img.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))


def opening(i, grab):
    if i < 420:
        stamp = 30.25 + i / 60 if i < 246 else 31.53 + (i - 246) / 120
        label = "1배속" if i < 246 else "1/2배속"
        f = Frame("선수를 좀 더 빠르게 해 주세요", GAME + "  ·  " + label)
        tennis(f, grab("court", stamp))
        return f
    f = Frame("어느 부분을 바꾸시겠어요?", GAME)
    for j, (t, name) in enumerate(((31.6, "오른쪽에서 출발"), (32.5, "가운데로 이동"), (33.1, "받아치기"))):
        x = 90 + 590 * j
        f.pic(x, 248, 560, 350, grab("court", t), (570, 415, 1570, 1040))
        f.text(x + 280, 698, name, 46, G if j == 1 else WHITE)
    return f


def handoff(i, grab):
    f = Frame("말이 건너가며 빠진 것", "가상의 개발팀  ·  마리오 테니스 에이스 / Maveo83")
    for j, (line, color, t, role, speech) in enumerate((
            (1, G, 33.1, "디렉터의 의도", "먼 공도 한 번 더 받아낼 수 있게"),
            (3, Y, 31.6, "기획자에게 한 말", "이동을 좀 더 민첩하게"),
            (5, R, 32.5, "마지막에 들은 말", "발을 더 빨리 움직여 주세요"))):
        if i < cue("02", line, .25 * j):
            continue
        y = 186 + j * 222
        f.pic(95, y, 311, 175, grab("court", t), (837, 647, 1445, 989))
        f.text(470, y + 37, role, 39, color, "l")
        f.text(470, y + 120, speech, 55, WHITE, "l")
        if j:
            f.line(470, y - 24, 1770, y - 24, GRID, 3)
    return f


def footsteps(i, grab):
    if i < 360:
        frame, rate = 135 + i % 120, f"1배속   {i // 120 + 1} / 3"
    elif i < 570:
        frame, rate = 138 + (i - 360) // 3, "1/3배속"
    elif i < 849:
        frame, rate = 255 + (i - 570), "남은 길  ·  1배속"
    else:
        frame, rate = 520, "동시 도착"
    f = Frame("걸음만 더 바쁘게 바꿔 보면", DEMO + "  ·  " + rate)
    img = grab("step", frame / 60)
    if 360 <= i < 570:
        # Close crop on the synchronized gait cycle, not an artificial re-pose.
        views = ((196, 368, 708, 656), (1031, 368, 1543, 656))
    else:
        views = TRACK
    labels = (("보행 재생  0.45배", "보행 재생  1.05배") if 360 <= i < 570
              else ("천천히 디딘다", "자주 디딘다"))
    tracks(f, img, labels, views)
    distances(f,frame)
    if i >= 849:
        f.note("발을 딛는 박자를 바꿔도 도착은 같습니다.")
    elif 360 <= i < 570:
        f.note("양쪽 몸이 출발선에서 멀어지는 속력은 같습니다.")
    else:
        f.note("몸이 출발선에서 얼마나 멀어졌는지도 보세요.")
    return f


def speed(i, grab):
    if i < 420:
        f = Frame("이동 속력을 바꾸면?", DEMO + "  ·  1배속")
        tracks(f, grab("travel", 2 + i / 60), ("초당 0.60", "초당 1.05"))
        distances(f,120+i,1.05)
        f.note("출발선에서 목표선까지 거리 4  ·  게임 안의 단위")
        return f
    # Compare one shared instant before showing the two different finish times.
    split = max(485, cue("04", 5, .54))
    if i < split:
        f = Frame("오른쪽이 도착한 바로 그 순간", DEMO + "  ·  같은 시각")
        tracks(f, grab("travel",349/60), ("왼쪽은 1.71 남음","오른쪽 도착"))
        distances(f,349,1.05)
        f.note("출발 후 약 3.8초   ·   오른쪽이 먼저 끝에 닿습니다.")
        return f
    f = Frame("같은 거리에 걸린 시간", DEMO + "  ·  각자 도착한 순간")
    for j, (frame, name) in enumerate(((520, "왼쪽"), (349, "오른쪽"))):
        x = 88 + j * 914
        f.pic(x, 269, 830, 467, grab("travel", frame / 60), TRACK[j])
        f.text(x + 415, 205, f"{name}   약 {(frame - 120) / 60:.1f}초", 51, G if not j else Y)
    f.note("초당 60프레임으로 측정  ·  약 2.9초 차이")
    return f


def guests(i, grab):
    f = Frame("누구의 일이 달라질까?", "설명할 범위  ·  Unity 시연")
    for j, (key, label) in enumerate((("step", "발을 빠르게"), ("travel", "도착을 빠르게"))):
        x = 140 + 892 * j
        f.pic(x, 227, 716, 403, grab(key, 5.8), TRACK[1])
        f.text(x + 358, 690, label, 45, (G, Y)[j])
    if i >= cue("05", 6, .61):
        f.text(960, 818, "처음 방향을 정할 때와 수정할 때  ·  해당 작업자와 함께", 42, WHITE)
    return f


def room(i, grab):
    f = Frame("같은 화면으로 설명하는 자리", GAME + "  ·  구성 예시")
    f.pic(97, 239, 932, 524, grab("court", 32.9), FULL)
    for line, ratio, y, label, people in (
            (1, 0., 209, "방향과 규칙", "결정할 사람과 이동 담당"),
            (2, .15, 375, "선수의 모습", "모델링과 애니메이션 담당"),
            (3, .25, 541, "공이 닿는 순간", "시각 효과와 소리 담당")):
        if i >= cue("06", line, ratio):
            f.text(1120, y, label, 36, M, "l")
            f.text(1120, y + 74, people, 46, WHITE, "l")
    if i >= cue("06", 4, .40):
        f.text(1120, 730, "팀장도 함께  ·  관심 있는 동료는 참관", 36, G, "l")
    if i >= cue("06", 7, .75):
        f.note("큰 화면과 마이크로 뒷자리까지")
    return f


def deadline(i, grab):
    start = cue("07", 2, .14)
    elapsed = min(max(i - start, 0), 240)
    f = Frame("공이 4초 뒤에 온다면?", "연습 조건 예시  ·  Unity 이동 시연")
    tracks(f, grab("travel", 2 + elapsed / 60), ("기존 이동", "이동 속력 변경"))
    if elapsed < 240:
        f.text(960, 821, f"출발 후  {elapsed / 60:.2f}초", 46, WHITE)
    else:
        f.text(503, 821, "4초  ·  아직 선 앞", 44, R)
        f.text(1417, 821, "4초  ·  벌써 도착", 44, Y)
    return f


def answer(i, grab):
    if i < 210:
        f = Frame("마지막 질문까지 함께 듣기", GAME + "  ·  1배속")
        tennis(f, grab("court", 20.2 + i / 60))
        return f
    f = Frame("언제까지 더 빨라야 하나요?", GAME + "  ·  개발 회의 예시")
    for j, (start, label) in enumerate(((31.5, "공을 받으러 갈 때"), (33.1, "받고 돌아갈 때"))):
        x = 88 + 914 * j
        t = start + min(i - 210, 71) / 60
        f.pic(x, 269, 830, 467, grab("court", t), FULL)
        f.text(x + 415, 210, label, 44, WHITE)
    if i >= cue("08", 6, .71):
        f.text(503, 820, "이동 속력 올리기", 45, G)
        f.text(1417, 820, "기존 속력 유지", 45, Y)
    return f


def camera(i, grab):
    f = Frame("다른 코트에서는 왜 느려 보일까?", DEMO + "  ·  동일한 인물")
    start = cue("09", 3, .2)
    frame = min(524, 120 + max(0, i - start))
    tracks(f, grab("camera", frame / 60), ("가까운 카메라", "먼 카메라"), VIEWS)
    distances(f,frame)
    if frame < 520:
        f.note("화면에서는 다르게 보여도 이동 거리는 같습니다.")
    else:
        f.note("작게 보이는 오른쪽도 같은 시각에 도착")
    return f


def review(i, grab):
    f = Frame("동료의 피드백을 내 작업에 쓰려면?", DEMO + "  ·  관찰 지점")
    for j, (k, t, title, short, view) in enumerate((
            ("travel", 6, "도착이 늦나?", "선에 닿은 시각", TRACK[0]),
            ("step", 4.5, "발이 굼뜬가?", "발을 딛는 박자", TRACK[0]),
            ("camera", 8.67, "멀리서 보나?", "카메라와의 거리", VIEWS[1]))):
        x = 99 + 586 * j
        f.pic(x, 307, 550, 309, grab(k, t), view)
        f.text(x + 275, 246, title, 44, WHITE)
        if i >= cue("10", 3 + j, .23 + j * .14):
            f.text(x + 275, 700, short, 43, G)
    return f


def cost(i, grab):
    f = Frame("10분 동안 모이면 얼마나 들까?", "참석자 시간 합계  ·  가정")
    f.pic(1203, 233, 598, 336, grab("travel", 6), TRACK[1])
    f.text(1502, 647, "공통 설명에 쓰는 시간과", 41, WHITE)
    f.text(1502, 715, "다시 고치는 시간", 41, WHITE)
    if i < cue("11", 2, .13):
        f.text(598, 376, "모인 사람 수 × 회의 시간", 61, Y)
        f.text(598, 512, "다시 할 일은 얼마나 줄어들까?", 46, WHITE)
    for j, (line, ratio, minutes, name, value, color) in enumerate((
            (2, .13, 300, "30명 × 10분", "5시간", Y),
            (4, .36, 500, "50명 × 10분", "8시간 20분", R),
            (6, .61, 360, "재작업  3명 × 2시간", "6시간", G))):
        if i >= cue("11", line, ratio):
            y = 234 + 194 * j
            f.text(104, y, name, 44, WHITE, "l")
            f.text(1084, y, value, 48, color, "r")
            f.line(104, y + 75, 1084, y + 75, GRID, 21)
            f.line(104, y + 75, 104 + round(980 * minutes / 500), y + 75, color, 21)
    f.text(960, 821, "회의 준비와 자리 이동에 드는 시간은 별도", 38, M)
    return f


def wrap_up(i, grab):
    f = Frame("언제 자리를 떠나도 될까?", "공통 설명과 세부 조율  ·  Maveo83 / Unity")
    f.pic(88, 273, 830, 467, grab("court", 32.9), FULL)
    f.text(503, 210, "모두가 들을 결정", 43, G)
    f.text(503, 810, "받으러 갈 때만 빨라진다", 42, WHITE)
    if i >= cue("12", 3, .26):
        start = cue("12", 3, .26)
        f.pic(1002, 273, 830, 467, grab("step", 2 + min(215, i - start) / 60), TRACK[1])
        f.text(1417, 210, "담당자끼리 맞출 부분", 43, Y)
        f.text(1417, 810, "발이 닿는 순간에 소리 맞추기", 42, WHITE)
    return f


def recap(i, grab):
    f = Frame("무엇을 바꿀지 함께 정하는 순간", "오늘의 정리  ·  Maveo83 / Unity")
    f.pic(88, 204, 830, 467, grab("court", 32.9), FULL)
    f.pic(1002, 204, 830, 467, grab("travel", 6), TRACK[1])
    f.arrow(929, 437, 990, 437, Y, 7)
    f.text(503, 749, "공을 더 받아내려면?", 46, G)
    if i >= cue("13", 2, .2):
        f.text(1417, 749, "4초 안에 도착", 46, Y)
    if i >= cue("13", 3, .48):
        f.text(960, 841, "공을 받으러 갈 때만  ·  질문과 답까지 함께", 39, WHITE)
    return f


SCENES = {"01": opening, "02": handoff, "03": footsteps, "04": speed, "05": guests,
          "06": room, "07": deadline, "08": answer, "09": camera, "10": review,
          "11": cost, "12": wrap_up, "13": recap}


def render(scene, progress, grab):
    size = round(60 * REFERENCE_SECONDS[scene])
    i = min(size - 1, max(0, round(progress * size)))
    return SCENES[scene](i, grab).im
