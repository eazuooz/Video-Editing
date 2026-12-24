"""WE23. Both views show one Unity jump; the meeting and the review request are fictional."""
from PIL import Image
from early import Frame, BG, M, G, GRID, R, Y, WHITE

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 14)),
                             (19, 22, 20, 23, 18, 20, 20, 22, 20, 23, 23, 15, 10)))
CUE_FRAMES = {}
TAKES = {"02": (360, 630), "04": (1440, 660), "12": (660, 150)}
CROPS = ((65, 234, 925, 778), (995, 234, 1855, 778))
START, TOP, GROUND = 90, 125, 161
BASE_Y = 607


def cue(scene, k, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return starts[k-1] if len(starts) >= k else round(60*REFERENCE_SECONDS[scene]*ratio)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    start, length = TAKES[scene]
    return (("hill", 0., length/(60*REFERENCE_SECONDS[scene]), start/60, (start+length)/60),)


def hillside(f, grab, t, x, y, w):
    shot = grab("hill", t)
    f.im.paste(shot.resize((w, round(w*.72)), Image.Resampling.BILINEAR), (x, y))


def panel(f, src, j, x, y, w, baseline=False):
    x0, y0, x1, y1 = CROPS[j]
    f.pic(x, y, w, round(w*(y1-y0)/(x1-x0)), src, CROPS[j])
    if baseline:
        # Use the same height on both crops even when the left camera rises.
        floor = y + round((BASE_Y-y0)*w/(x1-x0))
        for dx in range(8,w-8,31):
            f.line(x+dx, floor, x+min(dx+19,w-5), floor, Y, 4)


def intro(grab, i):
    f = Frame("“점프 높이 좀 올려 주세요.”", "가상 회의  ·  Unity 시연")
    panel(f, grab("jump", (i if i<240 else TOP)/60), 0, 126, 178, 1020)
    f.text(1524, 279, "디렉터의 첫 부탁", 45, M)
    f.text(1524, 378, "더 높은 점프", 58, Y)
    if i >= cue("01", 5, .53):
        f.text(1524, 545, "신입의 질문", 43, M)
        f.text(1524, 634, "“지금 높이를", 52, G)
        f.text(1524, 723, "그대로 두면요?”", 52, G)
    f.text(635, 857, "처음 화면  ·  "+("1배속" if i<240 else "정지"), 37, M)
    return f.im


def game(grab, scene, i):
    start, length = TAKES[scene]
    if i >= length:
        if scene == "04":
            return seller(grab, i)
        if scene == "12":
            return revisit(grab, i-length)
        f = Frame("제가 보고 싶었던 순간", "슈퍼 마리오 64  ·  정지")
        hillside(f, grab, 12, 85, 175, 951)
        f.text(1440, 357, "몸이 붕 뜨는 느낌", 53, G)
        if i >= cue(scene, 7, .73):
            f.text(1440, 534, "신입의 제안", 41, M)
            f.text(1440, 640, "“카메라를 바꿔 볼까요?”", 51, Y)
        return f.im
    f = Frame("", "")
    f.d.rectangle((0,0,1919,889), fill=BG)
    hillside(f, grab, (start+i)/60, 77, 40, 1125)
    f.text(1532, 137, "슈퍼 마리오 64", 47, Y)
    f.text(1532, 228, "Nintendo 64  ·  1배속", 38, M)
    text = {"02": ("오르막길에서", "몸이 뜨는 순간"),
            "04": ("저 위까지", "직접 가 본다면?"),
            "12": ("처음 떠올린", "점프의 느낌")}[scene]
    f.text(1532, 434, text[0], 55)
    f.text(1532, 542, text[1], 53, G)
    f.line(1292, 687, 1772, 687)
    f.text(1532, 773, "LongplayArchive", 39, M)
    return f.im


def roles(grab, i):
    f = Frame("같은 두 사람, 반대로 선 이유", "가상의 팀")
    panel(f, grab("jump", TOP/60), 0, 75, 274, 650)
    f.text(400, 733, "혼자서는 만들 수 없는 장면", 40, M)
    reverse = i >= cue("03", 4, .36)
    for j, x in enumerate((1037, 1570)):
        if j and not reverse:
            continue
        color = (Y,G)[j]
        f.text(x, 224, ("방향을 정할 때", "도움이 필요할 때")[j], 43, color)
        f.text(x, 370, ("디렉터", "담당자")[j], 57)
        f.text(x, 731, ("담당자", "디렉터")[j], 57)
        f.arrow(x-63, 633 if j else 450, x-63, 450 if j else 633, color, 10)
        f.text(x+76, 540, ("방향", "부탁")[j], 45, color)
    return f.im


def seller(grab, i):
    f = Frame("게임을 건네는 사람과 고르는 사람", "유통과 선택")
    hillside(f, grab, 31, 90, 229, 774)
    f.text(1378, 259, "퍼블리셔", 54)
    f.arrow(1266, 337, 1266, 495, Y)
    f.text(1459, 418, "게임을 소개", 49, Y)
    f.text(1378, 588, "플레이어", 57, G)
    if i >= cue("04", 7, .63):
        f.text(1378, 749, "내 돈과 시간을 쓸까?", 51, G)
    return f.im


def invitation(grab, i):
    f = Frame("다시 회의실로", "가상의 팀  ·  지민 님")
    panel(f, grab("jump", TOP/60), 0, 87, 218, 813)
    f.text(1393, 276, "디렉터", 40, M)
    f.text(1393, 364, "보여 주고 싶은 느낌", 50, Y)
    if i >= cue("05", 4, .35):
        f.text(1393, 498, "카메라 담당자", 40, M)
        f.text(1393, 586, "촬영 방법 제안", 50, G)
    if i >= cue("05", 6, .67):
        f.text(960, 790, "“지민 님, 두 화면을 나란히 볼 수 있을까요?”", 53)
    return f.im


def pair(grab, n, title, tag, labels, note="", baseline=False, choose=False):
    f = Frame(title, tag)
    src = grab("jump", n/60)
    for j in (0,1):
        x = 75+j*908
        panel(f, src, j, x, 244, 850, baseline)
        f.text(x+425, 204, labels[j], 43, (M,G)[j])
        if j and choose:
            f.d.rectangle((x-7,237,x+857,789), outline=G, width=6)
    if note:
        f.text(960, 828, note, 45, Y)
    return f.im


def takes(grab, i):
    # The jump keeps replaying every four seconds; the headings follow the spoken cues
    # ("한 번 더요", "마지막으로 바닥을") and the replay stops at its apex once the floor line is on screen.
    again, floor = cue("06", 3, .3), cue("06", 6, .7)
    apex = floor + (TOP-floor) % 240
    if apex-floor < 45:
        apex += 240
    if i >= apex:
        return pair(grab, TOP, "어느 쪽이 더 높이 뛰는 것 같아요?", "Unity  ·  같은 순간",
                    ("몸을 따라가는 카메라", "높이를 유지한 카메라"), "점프는 한 번, 카메라는 두 대", True)
    step = (i >= again) + (i >= floor)
    return pair(grab, i % 240, ("같은 점프를 두 카메라로 찍으면?", "인물의 위치만 보세요",
                                "이번엔 바닥을 따라가 보세요")[step],
                "Unity  ·  1배속", ("왼쪽", "오른쪽"),
                ("", "몸은 화면에서 얼마나 올라갈까요?", "점선은 처음 바닥의 높이예요.")[step], step==2)


def ground(grab, i):
    if i < 200:
        return pair(grab, 80+i//2, "처음 발밑에 선을 그어 보면", "Unity  ·  0.5배속",
                    ("몸을 따라감", "높이를 유지함"), "노란 점선과 바닥 사이를 보세요.", True)
    f = Frame("한 번의 점프, 두 개의 시점", "Unity  ·  정지 비교")
    for j, n in enumerate((START, TOP)):
        x = 408+j*708
        src = grab("jump", n/60)
        f.text(x+312, 202, ("뛰기 직전", "가장 높이 떴을 때")[j], 43, (M,Y)[j])
        for k in (0,1):
            panel(f, src, k, x+77, 240+310*k, 470, True)
    f.text(222, 388, "몸을 따라감", 45, M)
    f.text(222, 694, "높이를 유지", 45, G)
    return f.im



def respect(grab, i):
    heard = i >= cue("08", 5, .48)
    return pair(grab, TOP, "다른 의견을 꺼내지 못했다면?", "가상 회의",
                ("디렉터가 원한 느낌", "지민 님이 찾은 방법") if heard else ("처음 본 모습", "놓칠 뻔한 모습"),
                "다른 생각 덕분에 선택지가 하나 늘었어요." if heard else "“신입이 뭘 알아요? 시킨 대로 하세요.”")


def address(grab, i):
    f = Frame("동료의 이름을 먼저 부르기", "가상 회의")
    for j, n in enumerate((START, TOP)):
        panel(f, grab("jump",n/60), 1, 166, 169+351*j, 532, True)
    f.text(1282, 304, "“지민 님,", 64, G)
    if i >= cue("09", 5, .48):
        f.text(1282, 445, "어느 순간을 보고", 55)
        f.text(1282, 539, "그 생각을 하셨어요?”", 55)
    if i >= cue("09", 7, .69):
        f.text(1282, 719, "질문 뒤에는 끝까지 듣기", 43, Y)
    return f.im


def mail(grab, i):
    f = Frame("외부 검수를 부탁한다면", "가상 메일  ·  예시")
    src = grab("jump", TOP/60)
    for j in (0,1):
        panel(f, src, j, 125, 179+340*j, 518)
    f.text(819, 260, "점프 화면 검토 부탁드립니다", 53, G, "l")
    f.line(819, 339, 1815, 339)
    for k, line in enumerate(("안녕하세요. 같은 점프를 두 방식으로 찍었습니다.",
                              "어느 쪽에서 몸이 올라가는 느낌이 더 잘 보이나요?",
                              "의견 주시면 다음 촬영에 반영하겠습니다.")):
        if i >= cue("10", 6+k, .53+.15*k):
            f.text(819, 447+119*k, line, 41, Y if k==1 else WHITE, "l")
    return f.im


def reply(grab, i):
    high = i < cue("11", 4, .42)
    return pair(grab, TOP if high else GROUND, "어떻게 정했는지 동료에게 답하기", "가상 회의  ·  선택",
                ("몸을 따라감", "선택  ·  높이를 유지함"),
                "바닥이 그대로라 몸이 뜨는 게 잘 보여요." if high else "다음 확인  ·  높은 절벽에서도 머리가 다 보일까?",
                True, True)


def revisit(grab, tick):
    if tick < 100:
        f = Frame("동료의 제안을 직접 찍어 보니", "Unity  ·  1배속")
        panel(f, grab("jump", (80+tick)/60), 1, 442, 193, 1036)
        return f.im
    return pair(grab, TOP, "동료의 제안을 직접 찍어 보니", "Unity  ·  정지 비교",
                ("처음 본 모습", "제안을 담은 모습"), "같은 점프에서 다른 느낌을 찾았어요.")


def recap(grab, i):
    return pair(grab, TOP, "방향은 내가 정해도, 동료의 손을 빌립니다", "오늘의 정리",
                ("원하는 장면을 말하고", "방법을 함께 찾기"), "“이 느낌을 살리려면 어떻게 찍어 볼까요?”")


SCENES = {"01":intro, "03":roles, "05":invitation, "06":takes, "07":ground,
          "08":respect, "09":address, "10":mail, "11":reply, "13":recap}


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene]*60)
    i = min(total-1, round(progress*total))
    if scene in TAKES:
        return game(grab, scene, i)
    return SCENES[scene](grab, i)
