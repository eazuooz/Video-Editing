"""WE09: a stolen key, one written rule, one test, a new question.

Times below are seconds into the local source files. The capture is never
slowed down to fill narration. lesson_video.bind provides ASR cue starts.
"""
from math import cos, pi, sin

from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp, ink


REFERENCE_SECONDS = {f"{n:02d}": t for n, t in enumerate(
    (16, 18, 17, 18, 20, 15, 19, 18, 19, 10), 1)}
CUE_FRAMES = {}
# Source images have a built-in DS16 header and footer. Retain just the rooms.
LEFT = (164, 316, 964, 796)
RIGHT = (954, 316, 1754, 796)
# Stable close-up from local 27.25, distinct from the bench and basket.
KEYSHOT = (508, 312, 1568, 948)
GAME = {"01": ("goose", 19.5, 28.), "08": ("basket", 4.2, 10.2)}
FIRST = "처음엔 열쇠가 있어야 문이 열린다."
NEXT = "한번 연 문은 다시 불러와도 열려 있다."


def cue(scene, number, fallback):
    starts = CUE_FRAMES.get(scene, ())
    if len(starts) >= number:
        return starts[number - 1] / 60
    return fallback * REFERENCE_SECONDS[scene]


def audio_windows(scene):
    if scene not in GAME:
        return ()
    key, a, b = GAME[scene]
    length = min(REFERENCE_SECONDS[scene], b - a)
    return ((key + "Audio", 0., length / REFERENCE_SECONDS[scene], a, a + length),)


def typing(f, x, y, words, elapsed, duration, size=52, color=WHITE):
    count = int(len(words) * clamp(elapsed / duration))
    if count:
        f.text(x, y, words[:count], size, color, "l")
    if count < len(words) and int(abs(elapsed) * 2.5) % 2 == 0:
        cursor = x + (ink(words[:count], size, color).width if count else 0)
        f.line(cursor, y-28, cursor, y+28, G, 5)


# Local PTS and key centres measured on a 380 × 214 preview, until pickup.
KEY_CENTRES = (
    (23.35, 216, 151), (23.5, 225, 154), (23.75, 221, 158), (23.90, 214, 159),
    (24.00, 205, 156), (24.04, 201, 150), (24.10, 196, 153), (24.25, 193, 156), (24.35, 205, 157),
    (24.50, 221, 160), (24.60, 233, 166), (24.75, 245, 175), (24.85, 252, 181),
    (25.00, 251, 172), (25.15, 243, 167), (25.30, 236, 167), (25.45, 230, 174),
    (25.60, 214, 182),
)


def mark_key(f, pts):
    for (a, x, y), (b, u, v) in zip(KEY_CENTRES, KEY_CENTRES[1:]):
        if a <= pts < b:
            mix = (pts-a) / (b-a)
            cx = 320 + round((x + mix * (u-x)) * 1280 / 380)
            cy = 159 + round((y + mix * (v-y)) * 720 / 214)
            f.dot(cx, cy, BG, 68, True)
            f.dot(cx, cy, Y, 63, True)
            return


def game(scene, t, grab):
    """Reserve an independent caption strip and keep the whole original picture."""
    key, a, b = GAME[scene]
    if t >= b-a:
        return None
    f = Frame("Untitled Goose Game", "Spazbo4  /  LongplayArchive")
    # Keep the 16:9 image large, including the key near the bottom of the frame.
    f.pic(320, 159, 1280, 720, grab(key, a+t), (0, 0, 1920, 1080))
    if scene == "01":
        mark_key(f, a+t)
    return f


def opening(t, grab):
    f = game("01", t, grab)
    if f is not None:
        return f
    f = Frame("저 열쇠로 뭘 해 볼까?", "Untitled Goose Game  ·  장면 관찰")
    f.pic(86, 216, 1010, 606, grab("goose", 27.25), KEYSHOT)
    # At 27.25 s the key hangs from the beak near source (976, 684).
    f.dot(532, 570, BG, 77, True)
    f.dot(532, 570, Y, 70, True)
    f.arrow(760, 376, 599, 514, Y, 8)
    f.text(1180, 320, "내 게임에 넣고 싶은 것", 43, G, "l")
    f.line(1180, 391, 1810, 391, GRID, 3)
    typing(f, 1180, 494, "열쇠로 여는 문", t-8.5, 1.1, 68)
    if t >= max(9.8, cue("01", 7, .74)):
        f.text(1180, 642, "어디서부터 시작할까?", 44, Y, "l")
    return f


def empty(t, grab):
    f = Frame("오늘 저녁에 문 하나 만들기", "한 시간 뒤")
    f.text(90, 227, "찾아본 자료", 43, G, "l")
    f.pic(90, 290, 730, 438, grab("goose", 27.25), KEYSHOT)
    if t >= cue("02", 2, .20):
        f.pic(90, 290, 730, 438, grab("door", 2.1), LEFT)
    f.text(455, 810, "문과 열쇠" if t >= cue("02", 2, .20) else "물고 가는 열쇠", 42, M)
    f.line(900, 214, 900, 825)
    f.text(980, 227, "내 기획서", 43, G, "l")
    f.text(980, 360, "열쇠로 여는 문", 65, WHITE, "l")
    for y in (545, 665, 785):
        f.line(980, y, 1810, y, GRID, 3)
    if int(t*2) % 2 == 0:
        f.line(980, 450, 980, 506, G, 5)
    return f


def one_line(t, grab):
    f = Frame("같이 한 줄 써 봅시다", "실습  ·  기획")
    f.text(95, 278, "열쇠로 여는 문", 59, WHITE, "l")
    start = cue("03", 3, .34)
    f.line(95, 475, 1825, 475, GRID, 3)
    typing(f, 95, 406, FIRST, t-start, max(.45, cue("03", 4, .56)-start-.18), 62, Y)
    if t >= cue("03", 5, .65):
        f.pic(95, 516, 570, 342, grab("door", 2.1), LEFT)
        f.text(755, 598, "직접 해 볼 일", 43, G, "l")
        if t >= cue("03", 6, .82):
            f.text(755, 735, "빈손으로 문을 밀어 본다", 60, WHITE, "l")
    return f


def key_sketch(t, grab):
    f = Frame("그림을 미뤄 뒀다면", "실습  ·  스케치")
    f.text(452, 228, "관찰", 46, M)
    f.text(1382, 228, "손으로 그려 보기", 46, G)
    f.pic(90, 307, 730, 438, grab("door", 2.1), LEFT)
    f.line(900, 238, 900, 800)
    f.arrow(439, 477, 335, 642, Y, 8)
    f.text(452, 821, "발밑의 열쇠", 40, WHITE)
    # One continuous stroke for the bow, one for the stem, then two teeth.
    ring = clamp((t-cue("04", 2, .25)) / 1.03)
    shaft = clamp((t-cue("04", 2, .25)-1.08) / .8)
    for j in range(int(96*ring)):
        a = j*pi/48
        b = (j+1)*pi/48
        f.line(1123+122*cos(a), 500+122*sin(a), 1123+122*cos(b), 500+122*sin(b), Y, 24)
    if shaft:
        f.line(1237, 500, 1237+476*shaft, 500, Y, 24)
    for j, x in enumerate((1570, 1698)):
        amount = clamp((t-cue("04", 3, .44)-j*.33) / .32)
        if amount:
            f.line(x, 500, x, 500+amount*(75+j*41), Y, 24)
    if t >= cue("04", 4, .53):
        f.text(1382, 774, "원 하나와 선 세 개", 45, WHITE)
    return f


def try_door(t, grab):
    f = Frame("발밑에 보이면 바로 열릴까?", "Unity  ·  해설용 시연")
    # Hold source 5.40 for one second while "아직 줍기 전" is on screen.
    # Continue at native speed. The key disappears at +6.35, in the pause.
    elapsed = t - clamp(t - 4.75)
    stamp = min(.65+elapsed, 11.65-1/60)
    f.pic(88, 204, 1050, 630, grab("door", stamp), LEFT)
    if 4.75 <= t < 6.35:
        f.arrow(193, 633, 363, 735, BG, 15)
        f.arrow(193, 633, 363, 735, Y, 8)
    # The key is still on the floor before 6 s. The door opens from 10 to 11 s.
    step = 0 if stamp < 6 else 1 if stamp < 10 else 2
    for i, words in enumerate(("열쇠를 줍기 전", "열쇠를 주웠다", "문이 열린다")):
        if i > step:
            break
        y = 294 + i*151
        color = G if i == step else M
        f.dot(1230, y, color, 13)
        f.text(1280, y, words, 49, color, "l")
        if i:
            f.line(1230, y-124, 1230, y-27, GRID, 4)
    if t >= max(12., cue("05", 7, .70)):
        f.text(1210, 771, "다시 켜도 열려 있을까?", 44, Y, "l")
    return f


def another_line(t, grab):
    f = Frame("한 줄을 시험하니 생긴 질문", "재시작하면?")
    f.text(960, 222, FIRST, 48, M)
    for x, sec, label in [(150, 2.1, "다시 잠길까?"), (1090, 11.4, "열려 있을까?")]:
        f.pic(x, 293, 680, 408, grab("door", sec), LEFT)
        f.text(x+340, 744, label, 43, WHITE)
    start = cue("06", 5, .74)
    if t >= start:
        typing(f, 481, 838, NEXT, t-start, max(.7, REFERENCE_SECONDS["06"]-start-.4), 51, Y)
    return f


def passage(t, grab):
    """Replay the actual 19–23 s crossing interval in plan view.

    Both stills are from 17.4 s. Top-down movement follows the two pass
    conditions in Ds1318Stage.cs without showing a head behind the arch.
    """
    f = Frame("같은 이동 입력, 다른 결과", "경로 도식  ·  위에서 본 문")
    restored = grab("reload", 17.4)
    step = clamp((t - 7.) / 4.)
    for x, box, color, label in [(508, LEFT, R, "문이 닫혔다"), (1412, RIGHT, G, "문이 열려 있다")]:
        f.pic(x-220, 182, 440, 264, restored, box)
        f.text(x, 508, label, 45, color)
        for side in (-1, 1):
            f.line(x+side*314, 659, x+side*82, 659, M, 24)
        # The same walking command is blocked on the left.
        y = 761 if box == LEFT else 761 - 191*step
        if box == LEFT:
            f.line(x-82, 659, x+82, 659, R, 24)
        else:
            f.line(x-82, 659, x-82, 585, G, 13)
            f.line(x+82, 659, x+82, 585, G, 13)
            f.line(x, 761, x, y, G, 7)
        f.dot(x, y, color, 22)
    if step >= 1:
        f.text(508, 823, "열쇠만 확인", 43, R)
        f.text(1412, 823, "문을 열었다는 기록도 확인", 43, G)
    else:
        f.note("두 문 모두 ‘열림’으로 저장했어요. 다시 읽는 방법이 달라요.")
    return f


def reload_test(t, grab):
    # In the forward view, the lintel occludes the actor late in the crossing.
    # Cut to the path diagram just before then and replay the whole move.
    if t >= 7.:
        return passage(t, grab)
    f = Frame("열쇠를 쓰고 저장한 뒤", "Unity  ·  같은 시점에 불러오기")
    stamp = 13.95+t
    source = grab("reload", stamp)
    for x, region, label, color in (
        (90, LEFT, "왼쪽", R), (990, RIGHT, "오른쪽", G)
    ):
        f.pic(x, 272, 840, 504, source, region)
        value = "열린 문" if stamp < 17 else ("다시 잠김" if region == LEFT else "열린 채로 복원")
        f.text(x+420, 210, f"{label}  ·  {value}", 44, color if stamp >= 17 else WHITE)
        if stamp >= 17:
            f.line(x, 779, x+840, 779, color, 8)
    if stamp >= 19:
        f.note("같은 입력을 줘도 오른쪽만 지나가요.")
    elif stamp >= 17:
        f.note("다시 불러왔어요. 두 사람 모두 열쇠는 없어요.")
    else:
        f.note("두 문 모두 열쇠를 한 번 썼습니다.")
    return f


def temptation(t, grab):
    f = game("08", t, grab)
    if f is not None:
        return f
    f = Frame("다시 돌아갈 곳", "Unity  ·  왼쪽 저장 파일")
    start = max(6., min(cue("08", 6, .80), REFERENCE_SECONDS["08"]-4.))
    stamp = 17.4 if t < start else min(14.2+t-start, 18.2-1/60)
    f.pic(90, 201, 1060, 636, grab("reload", stamp), LEFT)
    f.text(1230, 312, "이어 할 일", 42, G, "l")
    f.text(1230, 439, "막혔던 문으로", 56, WHITE, "l")
    if t >= start:
        f.text(1230, 586, "저장 파일 불러오기", 43, Y, "l")
    return f


def tomorrow(t, grab):
    f = Frame("오늘 한 일에서 내일 첫 동작으로", "실행한 뒤에 정리하기")
    tasks = [("door", 2.1, "빈손으로 문을 밀어 봄"),
             ("door", 11.4, "열쇠로 문을 열어 봄"),
             ("reload", 17.4, "왼쪽 저장 파일 불러오기")]
    for i, (key, sec, label) in enumerate(tasks):
        if i and t < cue("09", (1, 3, 4)[i], (0., .34, .54)[i]):
            continue
        y = 270 + 225*i
        color = Y if i == 2 else G
        f.pic(112, y-96, 320, 192, grab(key, sec), LEFT)
        f.text(521, y, "내일" if i == 2 else "오늘", 45, color, "l")
        f.text(767, y, label, 51, WHITE, "l")
        if i < 2:
            f.line(1674, y, 1698, y+20, G, 12)
            f.line(1696, y+20, 1742, y-28, G, 12)
        elif t >= cue("09", 5, .68):
            f.text(767, y+91, "그리고 문 앞으로 걷기", 44, Y, "l")
    return f


def recap(t, grab):
    f = Frame("오늘 딱 한 줄부터", "오늘의 정리")
    for i, (key, sec, task, detail) in enumerate((
        ("door", 2.1, "한 줄 쓰기", "처음엔 열쇠가 필요하다"),
        ("door", 11.4, "시험해 보기", "직접 열어 본다"),
        ("reload", 17.4, "다음 행동 찾기", "다시 불러와 본다"),
    )):
        x = 90+600*i
        f.pic(x, 307, 540, 324, grab(key, sec), LEFT)
        f.text(x+270, 225, task, 47, Y if i == 0 else G)
        f.text(x+270, 736, detail, 40, WHITE)
        if i < 2:
            f.arrow(x+549, 468, x+589, 468, M, 6)
    return f


SCENES = (opening, empty, one_line, key_sketch, try_door, another_line,
          reload_test, temptation, tomorrow, recap)


def render(scene, progress, grab):
    duration = REFERENCE_SECONDS[scene]
    t = min(round(progress*duration*60)/60, duration-1/60)
    return SCENES[int(scene)-1](t, grab).im
