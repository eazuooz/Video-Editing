"""WE15. Compare the DS18/07 pivots while tracking their shared translation."""
from math import sin, cos, pi
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f"{i:02d}": sec for i, sec in enumerate(
    (16, 20, 21, 21, 16, 24, 19, 18, 20, 20, 18, 10), 1)}
CUE_FRAMES = {}
PLAY = {"02": (19.25, 28.), "08": (35.9, 42.9)}
# DS18/07 telemetry, frame 300. Camera is orthographic, 12 units high.
ROOT_X = (-5.783, 4.883)
PPU = 1080 / 12
TOP = 346


def cue(s, n, guess):
    frames = CUE_FRAMES.get(s, ())
    return frames[n-1]/60 if len(frames) >= n else REFERENCE_SECONDS[s]*guess


def start(s):
    a, b = PLAY[s]
    return max(0., min(cue(s, 2, .17), REFERENCE_SECONDS[s]-(b-a)))


def audio_windows(s):
    if s not in PLAY:
        return ()
    a, b = PLAY[s]
    total = REFERENCE_SECONDS[s]
    t = start(s)
    return (("peachAudio", t / total, (t+b-a) / total, a, b),)


def ring(f, x, y, radius, color):
    f.dot(x, y, BG, radius+5, True)
    f.dot(x, y, color, radius, True)


def shot(f, grab, sec, lane, x, y, w=800):
    """Deduct only common translation. Do not rotate, morph or redraw the sword."""
    n = int(sec * 60 + 1e-6)
    travel = .08 * min(11., max(0., n / 60 - 5))
    root = round(960 + (ROOT_X[lane] + travel) * PPU)
    f.pic(x, y, w, round(w*438/600), grab("pivot", sec),
          (root-300, TOP, root+300, TOP+438))


def mark_grip(f, x, y, scale, displaced):
    # Camera tilt projects the initial grip at y=553. At 90 degrees,
    # the right grip has moved 1.05 units sideways and up around its pivot.
    ox, oy = x+300*scale, y+(553-TOP)*scale
    ring(f, ox, oy, 36*scale, WHITE)
    if displaced:
        nx, ny = x+(300+1.05*PPU)*scale, y+(460-TOP)*scale
        ring(f, nx, ny, 34*scale, R)
        f.arrow(ox+32*scale, oy-32*scale, nx-30*scale, ny+30*scale, R, 6)


def vote(t, grab):
    f = Frame("어느 궤적이 더 깔끔해 보이세요?", "가상 투표  ·  9명")
    for j, (x, r) in enumerate([(491, 224), (1429, 120)]):
        f.d.ellipse((x-r, 456-r, x+r, 456+r), outline=G, width=11)
        votes = "2표" if not j else "7표"
        f.text(x, 456, votes if t >= cue("01", 4, .55) else ("가" if not j else "나"),
               70, Y if t >= cue("01", 4, .55) else WHITE)
        f.text(x, 778, "큰 원" if not j else "작은 원", 46, WHITE)
    return f


def gameplay(s, t, grab):
    attack = s == "02"
    a, b = PLAY[s]
    near = t - start(s)
    f = Frame("프린세스 피치 Showtime!", "Nintendo  ·  LongplayArchive")
    if near < b-a:
        f.pic(320, 159, 1280, 720, grab("peach", a+max(0,near)), (0,0,1920,1080))
        return f
    stamps = (21.10, 26.60) if attack else (38.80, 40.40)
    labels = ("오른쪽으로 벤 순간", "왼쪽으로 벤 순간") if attack else ("망치를 올리면", "곧 내려찍는다")
    for j, x in enumerate((85, 995)):
        f.pic(x, 211, 840, 472, grab("peach", stamps[j]), (0,0,1920,1080))
        if attack:
            # Point at the outer edge of the blue trail in the two freeze frames.
            a, b = (745, 601) if not j else (102, 244)
            f.arrow(x+a, 415, x+b, 415, BG, 17)
            f.arrow(x+a, 415, x+b, 415, Y, 9)
        else:
            dx, y = (178, 330) if not j else (314, 500)
            ring(f, x+dx, y, 82, Y)
        f.text(x+420, 776, labels[j], 48, G if not j else Y)
    f.arrow(936, 449, 985, 449, M)
    return f


def pivot(t, grab, highlight=False):
    # At normal speed the capture runs from t=5 to 16. On the second
    # pass stop at source frame 465 and compare both quarter turns.
    if highlight:
        stop = max(5.5, min(cue("04", 3, .42), REFERENCE_SECONDS["04"]-4.))
        sec = 5 + 2.75*clamp((t-stop+5.5)/5.5)
        tag = "Unity  ·  90도 정지" if t >= stop else "Unity  ·  0.5배속"
        f = Frame("흰 원은 처음 잡은 자리입니다", tag)
    else:
        run = max(0., min(cue("03", 3, .39), REFERENCE_SECONDS["03"]-11.2))
        sec = 5 + min(11., max(0., t-run))
        f = Frame("같은 검, 같은 회전 속도", "Unity  ·  해설용 시연")
    for j, x in enumerate((98, 1022)):
        shot(f, grab, sec, j, x, 216)
        f.text(x+400, 179, "가  ·  큰 원" if j == 0 else "나  ·  작은 원", 38, G if not j else Y)
        if highlight:
            mark_grip(f, x, 216, 800/600, j == 1 and t >= stop)
    if highlight and t >= stop:
        f.text(498, 851, "손잡이가 흰 원 안에 남는다", 38, G)
        f.text(1422, 851, "손잡이가 흰 원을 벗어난다", 38, R)
    elif not highlight:
        f.text(960, 851, "검 끝과 손잡이를 함께 보세요", 38, M)
    return f


def questions(t, grab):
    f = Frame("표결에서 빠진 질문", "가상 회의")
    shot(f, grab, 7.75, 1, 90, 198, 870)
    mark_grip(f, 90, 198, 870/600, True)
    f.text(1048, 277, "7명이 고른 이유", 42, Y, "l")
    f.text(1048, 376, "적을 덜 가려서", 54, WHITE, "l")
    if t >= cue("05", 4, .54):
        f.line(1048, 486, 1817, 486, GRID, 4)
        f.text(1048, 586, "움직여 보고 알게 된 점", 42, R, "l")
        f.text(1048, 697, "손잡이가 손을 벗어난다", 53, WHITE, "l")
    return f


def care(t, grab):
    f = Frame("메탈 기어 솔리드 3  ·  부상을 살피는 과정", "게임 규칙 도식")
    # Simplified authored diagram only. No borrowed menu or character portrait.
    f.dot(352, 292, M, 45)
    f.line(352, 364, 352, 557, M, 57)
    for dx in (-1, 1):
        f.line(352, 390, 352+dx*112, 460, M, 39)
        f.line(352+dx*112, 460, 352+dx*143, 542, M, 37)
        f.line(352, 540, 352+dx*78, 715, M, 44)
    ring(f, 469, 482, 65, R)
    f.line(540, 482, 694, 482, R, 5)
    f.text(352, 806, "다친 곳 확인", 48, WHITE)
    f.text(738, 352, "어디를 다쳤나?", 49, R, "l")
    if t >= cue("06", 3, .26):
        f.arrow(797, 420, 797, 551, M)
        f.text(738, 630, "상태에 맞게 치료", 49, WHITE, "l")
    if t >= cue("06", 5, .7):
        f.arrow(1190, 620, 1321, 620, M)
        f.text(1568, 557, "다음 싸움은", 43, Y)
        f.text(1568, 660, "더 조심할까?", 49, Y)
    return f


def corner(t, grab):
    f = Frame("회의에서 예상하기 어려운 것", "플레이 상황 가정")
    f.text(94, 284, "기획서를 읽을 때", 47, M, "l")
    f.text(94, 392, "부상 확인  →  도구 선택", 49, WHITE, "l")
    f.line(94, 490, 808, 490, GRID, 4)
    f.text(94, 603, "직접 해 본 뒤", 47, G, "l")
    if t >= cue("07", 3, .39):
        f.text(94, 708, "다음 모퉁이에서 망설일까?", 47, WHITE, "l")
    # A top-down corner. The player slows down just before the blind spot.
    f.d.rectangle((990, 216, 1804, 815), fill=GRID)
    f.d.rectangle((1240, 453, 1804, 815), fill=BG)
    f.d.polygon([(1240,453),(1704,285),(1704,453)], fill="#4f4531")
    f.dot(1667, 350, R, 27)
    f.text(1667, 269, "적", 38, WHITE)
    u = clamp((t - cue("07", 3, .39)) / 4.5)
    y = 752 - 276*(1-(1-u)**3)
    f.line(1113, 752, 1113, y, G, 6)
    f.dot(1113, y, G, 28)
    f.text(1441, 548, "시야 밖", 40, M)
    return f


def swing(f, cx, cy, elapsed, short, hazard=False, scale=1.):
    """Same grip, sweep and radius. Only the displayed arc's lifetime varies."""
    start = -90
    angle = start + min(360, max(0., 90*elapsed))
    radius = round(231*scale)
    box = (cx-radius, cy-radius, cx+radius, cy+radius)
    if hazard and elapsed >= 2.55:
        # Both warnings appear at the same instant, behind the trail.
        rise = clamp((elapsed-2.55)/.60)
        x, y = cx + 210, cy + round(61-116*rise)
        f.line(x, y, x-72, y+121, M, 18)
        # The head is perpendicular to the shaft. Wider end caps keep
        # its silhouette legible in the two small mobile panels.
        for along, half, depth in ((0, 44, 23), (-44, 9, 28), (44, 9, 28)):
            f.d.polygon([(x+.86*u-.51*v, y+.51*u+.86*v)
                         for u, v in ((along-half, -depth), (along+half, -depth),
                                      (along+half, depth), (along-half, depth))], fill=R)
    f.d.arc(box, max(start, angle-90) if short else start, angle,
            fill=G, width=max(8, round(32*scale)))
    theta = angle*pi/180
    x, y = cos(theta), sin(theta)
    f.line(cx, cy, cx+(radius-10)*x, cy+(radius-10)*y, WHITE, round(15*scale))
    f.line(cx-24*x, cy-24*y, cx+39*x, cy+39*y, Y, round(17*scale))
    f.line(cx+35*x-32*y, cy+35*y+32*x, cx+35*x+32*y, cy+35*y-32*x, Y, round(10*scale))
    f.dot(cx, cy, Y, max(10, int(13*scale)))


def test(t, grab, hazard):
    s = "11" if hazard else "09"
    f = Frame("망치가 먼저 눈에 들어온 쪽은?" if hazard else "축은 그대로, 빛만 짧게",
              "가상 비교  ·  원리 도식")
    run = min(cue(s, 2, .21), REFERENCE_SECONDS[s]-5)
    elapsed = t - run
    if elapsed >= 5.4 and REFERENCE_SECONDS[s]-run >= 10.4:
        elapsed -= 5.4
    for j, x in enumerate((500, 1420)):
        swing(f, x, 460, elapsed, bool(j), hazard)
        f.text(x, 787, "한 바퀴 남기기" if not j else "최근 ¼바퀴만 남기기", 46, WHITE)
    return f


def decision(t, grab):
    f = Frame("반대한다면, 어떤 장면 때문인가요?", "디렉터의 판단")
    shot(f, grab, 7.75, 1, 202, 194, 576)
    mark_grip(f, 202, 194, 576/600, True)
    f.pic(1065, 194, 746, 420, grab("peach", 38.8), (0, 0, 1920, 1080))
    f.text(490, 685, "손잡이가 손에서 벗어남", 43, R)
    f.text(1438, 685, "적의 공격 신호가 가려질 수 있음", 43, Y)
    if t >= cue("10", 4, .54):
        f.note("먼저 시험할 안  ·  손잡이 축을 유지하고 잔상 시간을 줄인다")
    return f


def recap(t, grab):
    f = Frame("표를 센 다음에 할 일", "오늘의 정리")
    f.d.ellipse((235, 300, 505, 570), outline=G, width=9)
    f.text(370, 435, "7표", 69, WHITE)
    shot(f, grab, 7.75, 1, 690, 251, 530)
    mark_grip(f, 690, 251, 530/600, True)
    swing(f, 1540, 436, 4., True, scale=.67)
    for x, label in [(370, "이유 듣기"), (955, "움직여 보기"), (1540, "판단하고 책임지기")]:
        f.text(x, 732, label, 46, WHITE)
    f.arrow(575, 437, 665, 437, M)
    f.arrow(1242, 437, 1341, 437, M)
    return f


def render(scene, progress, grab):
    length = REFERENCE_SECONDS[scene]
    t = min(round(progress*length*60)/60, length-1/60)
    if scene in PLAY:
        return gameplay(scene, t, grab).im
    if scene in ("03", "04"):
        return pivot(t, grab, scene == "04").im
    if scene in ("09", "11"):
        return test(t, grab, scene == "11").im
    return {"01":vote, "05":questions, "06":care, "07":corner,
            "10":decision, "12":recap}[scene](t, grab).im
