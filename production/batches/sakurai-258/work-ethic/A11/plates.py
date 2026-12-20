"""WE11. Only existing field footage and a verified two-take Unreal capture.

The practice pitch is a game proposal. Lines on it do not describe a real
soccer ruling. Both figures on camera are captured animation assets, never
synthetic blends. Coordinates in the pose details refer to that same capture.
"""
from PIL import Image

from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (17, 16, 18, 19, 13, 16, 21, 17, 18, 19, 19, 10)))
CUE_FRAMES = {}
MIN_ACTION = {"01": 600, "02": 450, "05": 480, "06": 540, "10": 510, "12": 600}
PITCH = "#153a2d"
BLUE = "#9ac8fc"
FEET = ((207, 565, 780, 915), (1150, 565, 1723, 915))
BODY = ((126, 205, 835, 905), (1086, 205, 1795, 905))


def cue(s, n, fraction):
    starts = CUE_FRAMES.get(s, ())
    return starts[n-1] if len(starts) >= n else round(REFERENCE_SECONDS[s] * 60 * fraction)


def audio_windows(scene):
    # The sports stream contains a commentator. Keep the VO and the channel bed.
    return ()


def game_frame(grab, n):
    # The field source is native 30p. Hold each real frame for 2 ticks at 60p.
    return grab("field", n/30)


def pair(grab, n):
    return grab("stop", n/60)


def field_frame(grab, n, label):
    # Uncropped, including the broadcaster inset. Graphics stay in the margin.
    f = Frame("", "")
    f.d.rectangle((0, 0, 1919, 889), fill=BG)
    src = game_frame(grab, n)
    f.im.paste(src.resize((1440, 810), Image.Resampling.BILINEAR), (30, 40))
    f.text(1695, 118, "EA SPORTS FC 25", 39, G)
    f.text(1695, 188, label, 37, M)
    f.line(1513, 266, 1877, 266, GRID, 4)
    f.text(1695, 809, "Cottage Hill FC", 33, M)
    return f


def follow_turn(f, n, x, y, width):
    # Centres of the near-side white shirt in the uncropped 1920 x 1080 picture.
    # Follow the same runner across the full view and the smaller replay.
    first = 156
    centres = ((765,620), (804,614), (855,614), (906,602), (933,587),
               (954,584), (1002,578), (1050,578), (1086,578), (1101,578),
               (1092,581), (1056,578), (1014,575), (951,566), (912,551),
               (843,542), (786,533), (744,530), (696,512), (663,491))
    k, delta = divmod(n-first, 6)
    if not 0 <= k < len(centres)-1:
        return
    scale = width/1920
    ax, ay = centres[k]
    bx, by = centres[k+1]
    cx = x+round((ax+(bx-ax)*delta/6)*scale)
    cy = y+round((ay+(by-ay)*delta/6)*scale)
    radius = round(83*scale)
    f.dot(cx, cy, BG, radius+2, True)
    f.dot(cx, cy, Y, radius, True)


def opening(grab, i, total):
    start = min(total-600, max(0, cue("01", 5, .54)-372))
    t = i - start
    n = 15 + max(0, min(299, t//2))
    f = field_frame(grab, n, "1배속" if 0 <= t < 600 else "정지 화면")
    follow_turn(f, n, 30, 40, 1440)
    if t < 0:
        lines = ("좋은 안이", "두 개라면?")
    elif t < 372:
        lines = ("골문으로", "모여드는 순간")
    elif t < 600:
        lines = ("다시", "방향을 바꿔요")
    else:
        lines = ("발을 멈추는", "게임이라면?")
    for y, text in zip((458, 532), lines):
        f.text(1695, y, text, 47, Y)
    return f.im


def pitch(f, x, y, width, height, phase):
    # A schematic position marker, not a composite of an imagined movement.
    f.d.rectangle((x, y, x+width, y+height), fill=PITCH)
    for j in range(6):
        col = x + j*width//6
        f.line(col, y, col, y+height, GRID, 3)
    edge = x + round(width*.8)
    f.line(edge, y, edge, y+height, WHITE, 10)
    cur = x + round(width*(.23 + .51*clamp(phase)))
    mid = y + height//2
    f.arrow(x+28, mid, cur-42, mid, G, 6)
    f.dot(cur, mid, Y, 23)
    f.text(x+30, y+52, "선수 위치", 36, Y, "l")
    f.text(edge+27, y+50, "선", 37, WHITE, "l")


def rule(grab, i):
    if i < 150:
        n, rate = 165 + i//2, "1배속"
    elif i < 450:
        n, rate = 165 + (i-150)//4, "0.5배속"
    else:
        n, rate = 239, "정지"
    f = Frame("선 바로 앞에 멈추는 게임", "새 게임 기획")
    f.text(551, 218, "FC 25  ·  " + rate, 44, M)
    f.pic(83, 292, 944, 531, game_frame(grab, n), (0,0,1920,1080))
    follow_turn(f, n, 83, 292, 944)
    f.text(1458, 218, "가상의 연습장", 44, G)
    pitch(f, 1087, 296, 747, 389, (i-cue("02", 2, .19))/138)
    f.text(1460, 771, "선을 넘지 않고 가장 가까이", 46, Y)
    return f.im


def feet(f, grab, n, x, y, w=341):
    src = pair(grab, n)
    for j, crop in enumerate(FEET):
        f.pic(x+(w+14)*j, y, w, round(w*350/573), src, crop)


def options(grab, i):
    f = Frame("어떤 발이 앞에 와 있을까?", "첫 초안  ·  언리얼 정지 자세")
    feet(f, grab, 0, 97, 261, 392)
    f.text(496, 588, "같은 걷기에도 두 가지 출발 자세", 42, G)
    f.arrow(933, 390, 1021, 390, M)
    if i >= cue("03", 4, .43):
        f.text(1092, 283, "1안  ·  발에 맞춰 두 가지", 50, Y, "l")
        f.text(1092, 377, "왼발용과 오른발용을 구분", 39, M, "l")
    if i >= cue("03", 6, .72):
        f.line(1091, 472, 1806, 472, GRID, 4)
        f.text(1092, 571, "2안  ·  공통 동작 한 가지", 50, BLUE, "l")
        f.text(1092, 665, "양쪽에서 같은 자세로 연결", 39, M, "l")
    return f.im


def handoff(grab, i):
    f = Frame("두 가지 다 가능하다고 써 두면?", "가상 회의")
    feet(f, grab, 24, 119, 300)
    f.text(464, 609, "발에 맞춰 두 가지", 47, Y)
    f.text(464, 696, "또는 공통 동작 하나", 47, BLUE)
    for j, (role, line) in enumerate((("애니메이터", "동작을 몇 개 만들까요?"),
                                       ("프로그래머", "어느 발인지 구분할까요?"))):
        if i >= cue("04", 2+2*j, .12+.25*j):
            f.text(973, 253+242*j, role, 36, G, "l")
            f.text(973, 342+242*j, line, 52, WHITE, "l")
    if i >= cue("04", 6, .64):
        f.text(1336, 775, "무엇을 포기해도 될까?", 49, R)
    return f.im


def movements(grab, n, title, rate, show_gap=False):
    f = Frame(title, "언리얼  ·  " + rate)
    src = pair(grab, n)
    for j, crop in enumerate(BODY):
        x = 167 + j*877
        f.pic(x, 188, 710, 701, src, crop)
        if show_gap:
            # Keep both arrows off the legs. Mark the projected soles on the floor.
            end = (551, 822) if j == 0 else (1552, 813)
            start = (551, 677) if j == 0 else (1687, 678)
            f.arrow(*start, *end, BG, 10)
            f.arrow(*start, *end, "#ba3529", 6)
            for a, b in (((403,487), (616,704)) if j == 0 else ((1439,1539),)):
                f.line(a, 865, b, 865, "#ba3529", 10)
    return f.im


def repeat(grab, i):
    if i < 360:
        j, n = divmod(i, 120)
        title = ("같은 걷기에서 멈추기", "두 발 사이를 보세요", "마지막 자세는 어떨까요?")[j]
        return movements(grab, n, title, f"1배속  ·  {j+1}/3")
    resume = cue("05", 5, .75)
    if i < resume:
        return movements(grab, 24, "두 발 사이의 간격", "0.4초 정지", True)
    n = 25 + i - resume
    if n < 90:
        return movements(grab, n, "두 발이 멈출 때까지", "1배속")
    return movements(grab, 90, "나란히 앞을 보고 선 순간", "1.5초 정지")


def compare(grab, i):
    if i < 240:
        return movements(grab, i//2, "끝까지 발을 따라가 보세요", "0.5배속")
    f = Frame("마지막 자세만 보면 놓치는 차이", "언리얼  ·  같은 시각의 두 동작")
    for j, row in enumerate(("왼쪽", "오른쪽")):
        f.text(170, 416+307*j, row, 48, G if not j else BLUE)
    # The narration has already described the ending during slow motion.
    focus = 0 if i < cue("06", 6, .59) else 1 if i < cue("06", 8, .85) else 2
    for col, (n, label) in enumerate(((0, "시작"), (24, "0.4초"), (90, "1.5초"))):
        x = 330 + 503*col
        src = pair(grab, n)
        f.text(x+230, 207, label, 42, WHITE)
        for j, crop in enumerate(FEET):
            f.pic(x, 271+307*j, 460, 281, src, crop)
        if col == focus:
            f.d.rectangle((x-9,262,x+469,868), outline=Y, width=6)
    return f.im


def contract(grab, i):
    f = Frame("손을 떼는 순간부터 정하기", "가상 게임  ·  첫 제안")
    pitch(f, 83, 273, 759, 335, 1)
    f.text(461, 705, "기록은 그 자리에서 확정", 46, Y)
    if i >= cue("07", 3, .3):
        feet(f, grab, 24, 1022, 328, 393)
        f.text(1421, 705, "앞발에 맞춰 정지 동작 선택", 45, G)
        f.arrow(881, 467, 987, 467, M)
    if i >= cue("07", 6, .55):
        f.text(958, 821, "하나의 기록  ·  두 가지 동작", 47, WHITE)
    return f.im


def blend_question(grab, i):
    f = Frame("한 동작으로 연결해 볼까요?", "팀 제안  ·  연결 구조")
    feet(f, grab, 0, 115, 282, 370)
    f.text(493, 619, "시작 자세 두 가지", 48, G)
    if i >= cue("08", 2, .16):
        f.arrow(910, 405, 1159, 405, Y)
        f.pic(1277, 244, 349, 345, pair(grab, 90), BODY[0])
        f.text(1451, 660, "공통 정지 후보", 45, Y)
    if i >= cue("08", 5, .57):
        f.text(960, 801, "애니메이션 블렌딩  ·  두 동작을 섞어 연결하기", 47, WHITE)
    return f.im


def disputed_call(f, i, start):
    # Hypothetical discrepancy from the proposed rules, never a measured input.
    f.text(461, 237, "가정  ·  기록은 선 앞에", 47, Y)
    f.d.rectangle((84, 309, 838, 689), fill=PITCH)
    f.line(580, 309, 580, 689, WHITE, 10)
    f.text(615, 363, "선", 35, WHITE, "l")
    f.line(139, 419, 485, 419, Y, 7)
    f.dot(485, 419, Y, 18)
    f.text(312, 366, "기록한 위치", 37, Y)
    # The shoe slides past the line as the recorded position stays put.
    u = clamp((i-start)/82)
    x = 485 + round(210*u*u*(3-2*u))
    color = G if x < 580 else R
    f.d.polygon(((x-243, 515), (x-193, 532), (x-157, 501), (x-85, 552),
                 (x-24, 564), (x-4, 582), (x, 614), (x-251, 614)), fill=color)
    for j in range(3):
        f.line(x-150+21*j, 519+14*j, x-170+21*j, 544+14*j, BG, 7)
    f.line(x-251, 612, x, 612, WHITE, 10)
    if x > 580:
        f.line(580, 651, x, 651, R, 6)
        for xx in (580, x):
            f.line(xx, 638, xx, 664, R, 6)
        f.text(461, 776, "발끝은 선을 넘었어요", 47, R)


def synchronized_inputs(f, grab, i):
    f.text(461, 243, "두 번 다 똑같이", 48, G)
    head = 286 + round(277*clamp(i / max(1, cue("09", 2, .15)-12)))
    for j, label in enumerate(("두 동작", "한 동작")):
        y = 380 + j*149
        f.text(106, y, label, 38, G if not j else BLUE, "l")
        f.line(286, y, 828, y, GRID, 13)
        f.line(286, y, head, y, G if not j else BLUE, 13)
        f.dot(head, y, Y, 14)
    f.line(563, 306, 563, 607, Y, 5)
    f.text(553, 682, "같은 시점에 손 떼기", 42, Y)
    if i >= cue("09", 3, .27):
        f.pic(117, 712, 198, 121, pair(grab, 24), FEET[0])
        f.pic(341, 712, 198, 121, pair(grab, 24), FEET[1])
        f.text(672, 777, "발끝 확인", 37, M)


def experiment(grab, i):
    f = Frame("두 안을 어떻게 시험할까요?", "검증 계획")
    start = cue("09", 4, .42)
    if i >= start:
        disputed_call(f, i, start)
    else:
        synchronized_inputs(f, grab, i)
    f.line(915, 213, 915, 788, GRID, 4)
    for j, text in enumerate(("기록된 위치가 같은가?", "발끝이 미끄러져 보이나?", "판정을 납득할 수 있나?")):
        if i >= cue("09", (2, 4, 6)[j], (.15, .42, .73)[j]):
            f.text(1053, 298+j*187, str(j+1), 49, Y)
            f.text(1131, 298+j*187, text, 47, WHITE, "l")
    return f.im


def dribbler(f, n):
    # Native camera at 30p. Only mark the measured near-side dribble.
    points = ((720,834,590), (728,844,601), (735,858,603), (743,862,592),
              (750,868,582), (758,894,578), (765,941,569), (773,995,560),
              (780,1048,550), (788,1091,549), (795,1127,558), (803,1130,560))
    for (a, x, y), (b, xx, yy) in zip(points, points[1:]):
        if a <= n <= b:
            f.dot(round(x+(xx-x)*(n-a)/(b-a)), round(y+(yy-y)*(n-a)/(b-a)), Y, 60, True)
            break


def distance(grab, i, total):
    start = min(total-510, max(0, cue("10", 3, .27) - 130))
    t = i - start
    if t < 510:
        n = 654+max(t, 0)//2
        frame = field_frame(grab, n, "1배속" if t >= 0 else "정지 화면")
        dribbler(frame, n)
        for y, line in ((419, "오른쪽 아래"), (488, "선수의 발이"), (557, "보이세요?")):
            frame.text(1695, y, line, 46, Y if 720 <= n <= 803 else M)
        return frame.im
    return sizes(grab, t-510)


def sizes(grab, i):
    # A legibility check at two display sizes, not a simulated in-game scale.
    f = Frame("같은 동작도 작게 보면?", "언리얼  ·  크기 비교" + ("  ·  1배속" if i < 120 else "  ·  정지"))
    src = pair(grab, i if i < 120 else 24)
    f.pic(182, 212, 605, 597, src, BODY[0])
    f.text(1336, 322, "같은 장면을 작은 크기로", 44, M)
    f.pic(1259, 446, 154, 152, src, BODY[0])
    f.text(1336, 724, "발끝까지 읽힐까?", 49, Y)
    return f.im


def revision(grab, i):
    if i < max(120, cue("11", 3, .33)):
        return sizes(grab, i)
    f = Frame("두 번째 방법을 택할 조건", "가상 게임  ·  수정 제안")
    pitch(f, 88, 239, 726, 341, 1)
    f.text(451, 692, "한 발 차이도 읽히게", 50, Y)
    for j, text in enumerate(("발이 자연스럽게 멈춘다", "기록에 고개가 끄덕여진다", "작업 시간이 줄어든다")):
        if j < 2 or i >= cue("11", 4, .45):
            f.text(1017, 287+141*j, "•", 53, G)
            f.text(1088, 287+141*j, text, 46, WHITE, "l")
    if i >= cue("11", 5, .56):
        f.text(1386, 759, "남는 시간은 판정 표시 개선에", 43, Y)
    return f.im


def recap(grab, i):
    f = Frame("기획서에는 가장 좋은 한 가지부터", "오늘의 정리")
    feet(f, grab, 24, 92, 324, 351)
    f.text(450, 655, "앞발에 맞춰 멈춘다", 48, G)
    f.text(988, 288, "첫 제안", 37, M, "l")
    f.text(988, 376, "두 가지 정지 동작", 52, Y, "l")
    if i < cue("12", 2, .29):
        f.text(988, 507, "또는 공통 동작 하나", 46, M, "l")
        f.line(981, 508, round(981 + 413*clamp(i/48)), 508, R, 6)
    if i >= cue("12", 2, .29):
        f.text(988, 511, "지킬 기준", 37, M, "l")
        f.text(988, 600, "발끝과 기록이 어긋나지 않게", 49, WHITE, "l")
    if i >= cue("12", 3, .52):
        f.text(961, 807, "더 좋은 방법은 함께 시험하고 채택하기", 46, G)
    if i >= cue("12", 4, .71):
        amount = clamp((i-cue("12", 4, .71))/121)
        f.line(563, 855, 563+round(795*amount), 855, G, 5)
    return f.im


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene] * 60)
    if total < MIN_ACTION.get(scene, 1):
        raise ValueError(("WE11 clip length", scene, total))
    i = min(total-1, round(total*progress))
    if scene == "01":
        return opening(grab, i, total)
    if scene == "10":
        return distance(grab, i, total)
    return {"02": rule, "03": options, "04": handoff, "05": repeat,
            "06": compare, "07": contract, "08": blend_question,
            "09": experiment, "11": revision, "12": recap}[scene](grab, i)
