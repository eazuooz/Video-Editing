"""WE14. Put the impulse to tell someone into a playable example.

The Unity recording and its telemetry are both indexed from zero at 60 Hz.
Highlights describe the existing run. The second projectile is a sketch only.
"""
from math import sin, pi
from PIL import Image

from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,13)),
                             (21, 18, 18, 18, 17, 17, 17, 17, 16, 17, 17, 10)))
CUE_FRAMES = {}
LEFT, RIGHT = (284, 402, 844, 738), (1076, 402, 1636, 738)
EARLY, CLEAR, TOUCH, LATE = 160, 195, 234, 277
INK = "#182820"
PAPER = "#f9edc8"
PINK = "#ffaec5"
TAKES = {"01": (510, 720), "10": (1290, 480)}


def cue(s, n, position):
    marks = CUE_FRAMES.get(s, ())
    return marks[n-1] if len(marks) >= n else round(REFERENCE_SECONDS[s]*60*position)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    start, length = TAKES[scene]
    return (("armsAudio", 0., length/(60*REFERENCE_SECONDS[scene]), start/60, (start+length)/60),)


def demo(grab, n):
    return grab("dodge", n/60)


def panel(f, src, side, x, y, w):
    f.pic(x, y, w, round(w*.6), src, side)


def note(f, x, y, w, h, label):
    f.d.rectangle((x, y, x+w, y+h), fill=PAPER)
    f.text(x+42, y+56, label, 38, INK, "l")
    f.line(x+36, y+111, x+w-36, y+111, "#a9ac8f", 3)


def game(grab, scene, i):
    start, length = TAKES[scene]
    if i >= length:
        if scene == "10":
            return private_note(grab, i)
        f = Frame("야, 나 진짜 재밌는 거 생각났어.", "점심시간  ·  가상의 대화")
        f.pic(84, 200, 1072, 603, grab("arms", 15.6), (0,0,1920,1080))
        f.text(1484, 398, "친구에게", 51, M)
        f.text(1484, 493, "먼저 말할까?", 60, Y)
        if i >= cue("01", 8, .86):
            f.text(1484, 649, "일단 한 장부터", 50, G)
        return f.im
    f = Frame("", "")
    f.d.rectangle((0,0,1919,889), fill=BG)
    gameplay = grab("arms", (start+i)/60)
    f.im.paste(gameplay.resize((1440, 810), Image.Resampling.BILINEAR), (30, 40))
    f.text(1692, 113, "ARMS", 53, Y)
    f.text(1692, 190, "닌텐도  ·  1배속", 34, M)
    f.line(1509, 255, 1875, 255, GRID, 4)
    lines = (("주먹이", "다가올 때") if i < 330 else ("피하기만", "해도 재밌을까?")) if scene == "01" else ("다음 공격은", "언제 올까?")
    for j, line in enumerate(lines):
        f.text(1692, 433 + j*78, line, 46, G if j else WHITE)
    f.text(1692, 802, "Arkzen's Archive", 33, M)
    return f.im


def blank(grab, i):
    f = Frame("얘기하고 나니 벌써 뿌듯한데", "가상의 하루")
    f.text(469, 228, "점심시간", 44, G)
    f.pic(105, 297, 728, 410, grab("arms", 15.6), (0,0,1920,1080))
    if i >= cue("02", 3, .33):
        f.text(469, 785, "“오, 재밌겠는데?”", 48)
    if i >= cue("02", 4, .46):
        f.arrow(878, 515, 1026, 515, M)
        note(f, 1092, 205, 735, 615, "퇴근 직전  ·  기획 메모")
        if i >= cue("02", 5, .57):
            f.text(1141, 390, "피하는 게임", 55, INK, "l")
            for y in range(465, 790, 90):
                f.line(1136, y, 1782, y, "#c8c7a8", 3)
    return f.im


def impulse(grab, i):
    f = Frame("그 얘기를 딱 한 장면에 담아 보면?", "말하고 싶은 마음")
    f.pic(82, 284, 808, 455, grab("arms", 15.6), (0,0,1920,1080))
    f.text(486, 210, "게임을 보고 떠오른 생각", 44, M)
    if i >= cue("03", 4, .44):
        f.arrow(912, 504, 1007, 504)
        f.text(1435, 210, "친구에게 보여 줄 장면", 44, G)
        panel(f, demo(grab, 138), LEFT, 1057, 284, 758)
    if i >= cue("03", 5, .61):
        f.text(960, 808, "내가 직접 피한다면 언제 움직일까?", 50, Y)
    return f.im


def first_page(grab, i):
    f = Frame("오늘 완성할 기획 한 장", "회피 게임  ·  초안")
    note(f, 93, 206, 660, 596, "해 보고 싶은 것")
    for j, text in enumerate(("보스전", "번개 공격", "친구와 대결")):
        if j < 2 or i >= cue("04", 2, .15):
            f.text(167, 406+j*126, text, 53, INK, "l")
    if i >= cue("04", 3, .33):
        f.arrow(807, 504, 946, 504)
        f.text(1400, 252, "친구가 움찔할 한순간", 51, Y)
    if i >= cue("04", 5, .57):
        panel(f, demo(grab, 126), LEFT, 1002, 318, 798)
        f.text(1401, 831, "분홍색 공이 닿기 전에 피한다.", 41, G)
    return f.im


def side_by_side(grab, n, title, rate, phase):
    f = Frame(title, "Unity  ·  " + rate)
    src = demo(grab, n)
    for j, crop in enumerate((LEFT, RIGHT)):
        x = 82 + 899*j
        cx = x + 428
        panel(f, src, crop, x, 245, 856)
        label = ("왼쪽", "오른쪽")[j]
        if phase == 2:
            active = n >= (EARLY if j else LATE)
            f.text(cx, 192, label + ("  ·  입력" if active else "  ·  대기"), 44, G if active else M)
            if active:
                f.arrow(x+70, 637, x+70, 411, Y, 10)
        else:
            f.text(cx, 192, label, 43, M)
        if phase == 1:
            f.line(x+97, 804, x+762, 804, GRID, 6)
            f.arrow(x+762, 804, x+97, 804, PINK, 7)
        if phase == 2 and n >= TOUCH:
            f.text(cx, 819, "경로를 벗어남" if j else "공에 닿음", 41, G if j else R)
    return f.im


def three_passes(grab, i):
    if i < 720:
        j, tick = divmod(i, 240)
        title = ("둘 다 움직이면 둘 다 피할까요?", "이번엔 공의 길을 따라 보세요",
                 "입력이 들어오는 순간을 보세요")[j]
        return side_by_side(grab, tick+120, title, f"1배속  ·  {j+1}/3", j)
    return side_by_side(grab, 330, "두 사람 모두 위로 움직였어요", "마지막 자세  ·  정지", 2)


def sequence(grab, i):
    if i < 300:
        return side_by_side(grab, 144+i//2, "누가 먼저 움직였을까?", "0.5배속", 2)
    f = Frame("공이 지나갈 때 어디에 있었을까?", "Unity  ·  같은 시각의 두 사람")
    stages = ((CLEAR, "먼저 피한 순간"), (TOUCH, "공이 닿은 순간"), (LATE, "늦은 입력"))
    selected = 0 if i < 350 else 1 if i < cue("06", 5, .60) else 2
    for row, label in enumerate(("왼쪽", "오른쪽")):
        f.text(155, 412+302*row, label, 48, M)
    for j, (n, label) in enumerate(stages):
        src = demo(grab, n)
        x = 302 + j*511
        for idx, area in enumerate((LEFT, RIGHT)):
            panel(f, src, area, x, 276+302*idx, 464)
        color = (G, R, Y)[j]
        f.text(x+232, 206, label, 43, color)
        if j == selected:
            f.d.rectangle((x-8,268,x+471,865), outline=color, width=6)
    return f.im


def coworker(grab, i):
    back = i >= cue("07", 6, .69)
    src = demo(grab, TOUCH if back else 330)
    f = Frame("어느 순간에 결과가 갈렸다고 봤어요?", "가상 대화  ·  첫 시연")
    for j, crop in enumerate((LEFT, RIGHT)):
        panel(f, src, crop, 80+j*899, 201, 856)
    if back:
        f.text(960, 799, "그럼 공이 닿을 때로 돌아가 볼까요?", 49, Y)
    elif i >= cue("07", 4, .42):
        f.text(960, 799, "동료  “난 둘 다 피한 줄 알았는데?”", 51, G)
    return f.im


def mark(grab, i):
    # Match the marked frame to “여기예요”, leaving room to finish the replay.
    slack = max(0, round(REFERENCE_SECONDS["08"]*60)-462-90)
    wait = min(slack, max(0, cue("08", 5, .51)-276))
    if i >= 462+wait:
        f = Frame("어떻게 알려 주면 좋을까요?", "팀 제안  ·  접촉 표시")
        panel(f, demo(grab, TOUCH), LEFT, 90, 245, 890)
        f.text(1418, 372, "짧은 소리", 58, G)
        if i >= cue("08", 8, .83):
            f.text(1418, 570, "잠시 바뀌는 옷 색", 55, Y)
        return f.im
    repeat = i >= 186+wait
    t = i-186-wait if repeat else min(i, 185)
    hold = repeat and 90 <= t < 180
    n = TOUCH if hold else 144+t-(90 if repeat and t>=180 else 0)
    title = "왼쪽을 한 번 더 볼게요" if repeat else "왼쪽에서 공이 보이나요?"
    f = Frame(title, "Unity  ·  " + ("접촉 정지" if hold else "1배속"))
    panel(f, demo(grab,n), LEFT, 94, 193, 1080)
    if hold:
        f.dot(638, 574, Y, 176, True)
        f.arrow(1006, 400, 811, 492, Y, 8)
        f.text(1505, 425, "공에 닿았어요", 54, Y)
        f.text(1505, 529, "편집으로 표시한 순간", 39, M)
    else:
        f.text(1505, 467, "공은 오른쪽에서", 48, WHITE)
        f.arrow(1683, 566, 1327, 566, PINK, 12)
    return f.im


def brainstorm(grab, i):
    f = Frame("한 장면을 같이 보면 질문이 생겨요", "가상의 기획 회의")
    panel(f, demo(grab,TOUCH), LEFT, 99, 275, 780)
    f.text(490, 813, "공에 닿은 순간", 44, Y)
    f.text(1399, 263, "어떻게 알려 줄까?", 54, WHITE)
    f.arrow(1267, 346, 1142, 489, G)
    f.arrow(1534, 346, 1659, 489, Y)
    f.text(1142, 573, "소리", 56, G)
    f.text(1659, 573, "색 변화", 56, Y)
    if i >= cue("09", 5, .59):
        f.text(1399, 766, "다음에 같이 시험할 일", 44, M)
    return f.im



def private_note(grab, i):
    f = Frame("친구에게 보내려던 글을 적어 둡니다", "가상의 메모")
    panel(f, demo(grab, 150), LEFT, 80, 273, 746)
    f.text(453, 803, "지금 만든 장면  ·  공 한 개", 43, G)
    note(f, 952, 228, 865, 554, "내일 시험할 일")
    f.text(1006, 435, "두 번째 공은", 60, INK, "l")
    f.text(1006, 532, "언제 보내면 재밌을까?", 56, INK, "l")
    if i >= cue("10", 7, .81):
        f.line(1008, 592, 1587, 592, "#cc9152", 6)
    return f.im


def next_idea(grab, i):
    f = Frame("어떤 말이 듣고 싶어요?", "두 번째 공  ·  구상 중")
    f.text(461, 226, "지금의 시연", 46, G)
    panel(f, demo(grab, 150), LEFT, 86, 292, 750)
    note(f, 967, 202, 850, 514, "내일의 실험  ·  공을 던지는 간격")
    start = cue("11", 6, .63)
    gap = round(432 + 107*sin(2*pi*max(0, i-start)/257))
    f.arrow(1065, 492, 1720, 492, INK, 6)
    for x, name in ((1107, "첫 공"), (1107+gap, "다음 공")):
        f.dot(x, 492, "#ba477a", 33)
        f.text(x, 398, name, 42, INK)
    f.text(1107+gap//2, 614, "얼마나 기다릴까?", 43, INK)
    if i >= cue("11", 4, .42):
        f.text(960, 810, "듣고 싶은 한마디    “아, 잠깐만. 한 번만 더 해 볼게.”", 48, Y)
    return f.im


def recap(grab, i):
    f = Frame("자랑하고 싶을 때, 딱 한 장면부터", "오늘의 정리")
    for j, (frame, crop, label) in enumerate(((CLEAR, RIGHT, "한 장면을 완성하고"),
                                            (TOUCH, LEFT, "그때의 반응을 묻기"))):
        x = 95 + j*948
        f.text(x+382, 221, label, 47, G if j==0 else Y)
        panel(f, demo(grab, frame), crop, x, 281, 764)
    f.arrow(888, 510, 1014, 510, M)
    if i >= cue("12", 3, .51):
        f.text(960, 816, "“어느 순간에 결과가 갈렸다고 봤어요?”", 51, WHITE)
    return f.im


SCENES = {"02": blank, "03": impulse, "04": first_page, "05": three_passes,
          "06": sequence, "07": coworker, "08": mark, "09": brainstorm,
          "11": next_idea, "12": recap}


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene]*60)
    i = min(total-1, round(progress*total))
    if scene in TAKES:
        return game(grab, scene, i)
    return SCENES[scene](grab, i)
