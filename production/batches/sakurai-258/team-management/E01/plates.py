"""TM01. Keep the proposed team's notes separate from measured game behavior."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (21, 20, 21, 23, 23, 21, 24, 24, 19, 23, 24, 10)))
CUE_FRAMES = {}
UNITY = "얌얌코딩  ·  Unity 시연"
SONIC = "소닉 오리진스  ·  LongplayArchive"
FIELD = (316, 222, 1866, 772)
TOP = (86, 270, 872, 708)
SIDE = (1044, 270, 1830, 708)


def audio_windows(scene):
    if scene == "03":
        return (("green", 0., 7.5 / REFERENCE_SECONDS[scene], 29.5, 37.),)
    return ()


def cue(scene, line, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return (starts[line - 1] if len(starts) >= line
            else round(60 * REFERENCE_SECONDS[scene] * ratio))


def pair(f, pictures, labels, rect):
    for j, (pic, label) in enumerate(zip(pictures, labels, strict=True)):
        x = 89 + 916 * j
        f.pic(x, 267, 826, 460, pic, rect)
        f.text(x + 413, 206, label, 44, G if not j else Y)


def world(f, raw):
    f.im.paste(raw.crop(FIELD), (185, 197))


def map_cut(i, source_first, source_open, source_close, show, hide):
    """Keep both 1x transitions. Cut only the wait in the middle of the big map."""
    start = max(0, show - (source_open-source_first))
    omitted = max(0, source_close-source_first + start-hide)
    cut = (show + hide)//2
    skip = omitted if i >= cut else 0
    index = source_first + max(0, i-start) + skip
    return index, f"중간 {skip/60:.1f}초 생략" if skip else "1배속"


def opening(i, grab):
    show = max(62, cue("01", 2, .14) + 30)
    hide = max(show+90, cue("01", 4, .32) + 29)
    idx, tag = map_cut(i, 660, 706, 1277, show, hide)
    if idx == 660:
        tag = "지도를 열기 전"
    elif idx >= 1349:
        tag = "지도를 접은 뒤  ·  위치 비교"
    f = Frame("지도를 보느라 공격을 놓쳤다면?", UNITY + "  ·  " + tag)
    world(f, grab("orb", min(idx, 1349) / 60))
    if idx == 660:
        f.dot(1182, 450, Y, 47, True)
        f.note("상자 왼쪽의 공이 어디까지 가는지 보세요.")
    elif idx >= 1349:
        f.dot(1182, 450, Y, 43, True)
        f.text(1182, 350, "처음", 38, Y)
        f.arrow(1114, 451, 853, 451, Y, 7)
        f.text(794, 350, "지금", 38, WHITE)
        if i >= cue("01", 7, .75):
            f.note("저 공이 적의 공격이라면 누가 이 장면을 봐야 할까요?")
    return f


def two_views(i, grab):
    show = max(112, cue("02", 2, .11) + 19)
    hide = max(show+58, cue("02", 3, .23) + 19)
    idx, tag = map_cut(i, 180, 292, 503, show, hide)
    if idx < 600:
        f = Frame("지도를 펼치면 잠깐 쉴 수 있을까?", UNITY + "  ·  다른 시연  ·  " + tag)
        world(f, grab("pause", idx / 60))
        f.note("인물의 발과 지도의 흰 네모를 보세요.")
        return f
    f = Frame("같은 지도를 두고 다른 생각", "개발팀 사례  ·  두 가지 시연")
    f.text(494, 220, "지도 쪽에서 본 장면", 43, G)
    f.pic(94, 292, 800, 385, grab("pause", 6), (345, 228, 1509, 788))
    f.text(494, 745, "지도를 펼치면 발걸음이 멎는다", 41, WHITE)
    if i >= cue("02", 6, .63):
        f.text(1426, 220, "공격 쪽에서 본 장면", 43, Y)
        for j, t in enumerate((13, 20)):
            x = 1026 + 408 * j
            f.pic(x, 292, 392, 385, grab("orb", t), (855, 277, 1301, 715))
        f.text(1426, 745, "공은 그동안에도 계속 움직인다", 41, WHITE)
    return f


def tunnel(i, grab):
    if i < 780:
        t = 29.5 + i / 60 if i < 450 else 32.5 + (i - 450) // 2 / 60
        f = Frame("내가 그린 벽은 어디에 쓰일까?", SONIC + ("  ·  1배속" if i < 450 else "  ·  1/2배속"))
        f.im.paste(grab("green", t).resize((1248, 702), Image.Resampling.NEAREST), (336, 167))
        return f
    f = Frame("갈색 벽에서 구불구불한 길로", SONIC)
    img = grab("green", 33.2)
    f.pic(110, 260, 446, 446, img, (636, 62, 896, 322))
    f.arrow(595, 483, 724, 483, Y)
    f.pic(775, 191, 1040, 585, img, (0, 0, 1920, 1080))
    f.note("이 길을 지나가는 모습까지 보면 어떤 점이 신경 쓰일까요?")
    return f


def bulletin(i, grab):
    if i < cue("04", 4, .35):
        f = Frame("벽 한 조각이 게임이 되기까지", "팀 내 정보 공유")
        items = (("orb", 19, (706, 224, 1496, 664), "작업 소식", "바꾼 이유를 적고"),
                 ("passage", 5.4, TOP, "오늘의 한 컷", "동료의 화면을 보고"),
                 ("orb", 21.5, (698, 286, 1484, 724), "다 같이 시연", "함께 돌려 봅니다"))
        for j, (k, t, rect, title, action) in enumerate(items):
            x = 104 + 596*j
            f.text(x+257, 255, title, 48, Y if j == 2 else G)
            f.pic(x, 332, 514, 286, grab(k, t), rect)
            f.text(x+257, 704, action, 38, WHITE)
            if j: f.arrow(x-65, 475, x-16, 475, G, 6)
        return f
    f = Frame("매일 짧은 작업 소식 한 편", "팀 내부 예시  ·  오늘의 작업 소식")
    for j, t in enumerate((11.5, 14)):
        x = 88 + 904 * j
        f.pic(x, 175, 840, 298, grab("orb", t), FIELD)
    for line, ratio, y, title, words in (
            (4, .35, 549, "바꾼 일", "필요할 때 지도를 크게 펼친다."),
            (6, .57, 669, "이유", "작은 지도에선 길이 꺾이는 자리가 잘 안 보인다."),
            (7, .74, 789, "결정", "동료는 싸우는 중이다. 지도 안에서도 전투는 계속된다.")):
        if i >= cue("04", line, ratio):
            f.line(100, y - 58, 1820, y - 58, GRID, 3)
            f.text(121, y, title, 43, G, "l")
            f.text(421, y, words, 43, WHITE, "l")
    return f


def reply(i, grab):
    f = Frame("공격을 만든 동료의 답글", "팀 내부 예시  ·  작업 소식")
    pair(f, (grab("orb", 12), grab("orb", 19)), ("지도를 펼친 직후", "7초 뒤"),
         (706, 224, 1496, 664))
    if i >= cue("05", 4, .38):
        # A fixed pair of crops. Only reveal the location after the viewer has tried to find it.
        for x, source_x in ((89, 1280), (1005, 1043)):
            cx = x + round((source_x-706) * 826/790)
            f.dot(cx, 530, Y, 45, True)
            f.arrow(cx, 385, cx, 470, Y, 6)
    if i >= cue("05", 6, .60):
        f.text(960, 814, "결정한 이유와 아직 걱정되는 점을 함께 적습니다.", 43, G)
    elif i >= cue("05", 2, .15):
        f.text(960, 815, "“잠깐만요. 지도가 커지면 공이 가려지겠는데요?”", 46, WHITE)
    return f


def picture(i, grab):
    f = Frame("오늘의 한 컷", "팀 내부 예시  ·  개발 중인 화면")
    f.pic(108, 199, 1114, 621, grab("passage", 5.4), TOP)
    f.text(1534, 284, "사진에 제목 붙이기", 42, G)
    f.line(1273, 355, 1796, 355, GRID, 4)
    if i >= cue("06", 7, .76):
        f.text(1534, 475, "용사를 찾습니다.", 51, WHITE)
    if i >= cue("06", 8, .9):
        f.text(1534, 590, "보물은 그대로 있고요.", 43, Y)
    return f


def passage(i, grab):
    if i < 450:
        idx, label = 255 + i % 150, f"1배속   {i // 150 + 1} / 3"
    elif i < 642:
        idx, label = 294 + (i - 450) // 3, "1/3배속"
    else:
        idx, label = 324, "같은 순간"
    raw = grab("passage", idx / 60)
    f = Frame("다리 아래에 숨은 주인공", UNITY + "  ·  " + label)
    for j, (rect, desc) in enumerate(((TOP, "위에서"), (SIDE, "옆에서"))):
        x = 89 + 916 * j
        f.pic(x, 267, 826, 460, raw, rect)
        f.text(x + 413, 206, desc, 44, G if not j else Y)
    if i >= cue("07", 6, .65):
        f.text(960, 814, "가려지는 동안에도 위치를 알려 줄까요?", 44, WHITE)
    elif i >= cue("07", 3, .32):
        f.text(960, 814, "“다리 통행료를 안 내서 그런가 봐요.”", 44, Y)
    return f


def showcase(i, grab):
    f = Frame("몇 달에 한 번, 같이 돌려 보기", "팀 내부 예시  ·  프로젝트 발표회")
    for j, (line, ratio, t, what, rect) in enumerate((
            (5, .48, 9, "상자로 가는 길", (752, 376, 1460, 730)),
            (6, .59, 14, "큼직한 지도", (596, 277, 1304, 631)),
            (7, .74, 21.5, "통로 위를 지나는 공", (776, 374, 1484, 728)))):
        active = i >= cue("08", line, ratio)
        x = 92 + 590 * j
        f.text(x + 277, 289, what, 41, G if active else M)
        f.pic(x, 358, 554, 277, grab("orb", t), rect)
        if active:
            f.line(x, 670, x + 553, 670, G, 5)
    if i >= cue("08", 8, .84):
        f.note("각자 만든 것이 한 화면에 모이면 어떻게 보일까요?")
    return f


def disappearance(i, grab):
    if i < 630:
        idx = 1200 + i % 150 if i < 450 else 1245 + (i - 450) // 3
        rate = f"1배속   {i // 150 + 1} / 3" if i < 450 else "1/3배속"
        f = Frame("분홍빛이 살아나는 순간", UNITY + "  ·  " + rate)
        world(f, grab("orb", idx / 60))
        f.note("상자 왼쪽에 있는 공을 따라가 보세요.")
        return f
    f = Frame("지도를 접기 직전과 직후", UNITY + "  ·  한 프레임 차이")
    pair(f, (grab("orb", 1276 / 60), grab("orb", 1277 / 60)),
         ("전체 지도를 보는 동안", "작은 지도로 돌아왔을 때"), (676, 285, 1292, 628))
    f.note("같은 공이 주변과 함께 어두워졌습니다.")
    return f


def outline(i, grab):
    f = Frame("다음에는 무엇을 확인할까?", "수정 제안  ·  외곽선은 편집 표시")
    img = grab("orb", 19)
    pair(f, (img, img), ("개발 화면", "외곽선을 남긴다면?"), (671, 279, 1287, 622))
    # At frame 1140 the center is (1043, 476). This is an editorial proposal.
    if i >= cue("10", 2, .11):
        f.dot(1504, 531, Y, 47, True)
    if i >= cue("10", 6, .56):
        f.text(502, 810, "길은 여전히 잘 읽히나?", 41, G)
    if i >= cue("10", 7, .72):
        f.text(1418, 810, "공이 다가오는 게 보이나?", 41, Y)
    return f


def pride(i, grab):
    f = Frame("내가 만든 게 쓰이는 순간", SONIC + "  ·  Unity 시연")
    start = cue("11", 3, .23)
    t = 31.5 + min(max(i - start, 0), 269) / 60
    left = grab("green", t)
    f.pic(90, 282, 816, 459, left, (0, 0, 1920, 1080))
    f.text(498, 211, "벽 한 조각이 이어진 길", 42, G)
    if i >= cue("11", 5, .54):
        f.pic(1014, 282, 816, 459, grab("orb", 19), (720, 218, 1520, 668))
        f.text(1422, 211, "공 하나에서 시작된 질문", 42, Y)
    f.note("한 팀이 함께 만든 장면을 돌아보는 이유")
    return f


def recap(i, grab):
    f = Frame("어디에 쓰이는지 보이도록", "오늘의 정리  ·  Unity 시연")
    for j, (k, t, rect, title, question) in enumerate((
            ("orb", 19, (706, 224, 1496, 664), "매일 작업 소식", "왜 바꿨을까?"),
            ("passage", 5.4, TOP, "오늘의 한 컷", "무엇이 보일까?"),
            ("orb", 21.5, (698, 286, 1484, 724), "다 같이 시연", "한데 모으면 어떨까?"))):
        x = 92 + 590 * j
        f.text(x + 277, 249, title, 46, WHITE)
        f.pic(x, 332, 554, 309, grab(k, t), rect)
        if i >= cue("12", j + 1, .25 * j):
            f.text(x + 277, 746, question, 44, (G, Y, WHITE)[j])
    return f


SCENES = {"01": opening, "02": two_views, "03": tunnel, "04": bulletin,
          "05": reply, "06": picture, "07": passage, "08": showcase,
          "09": disappearance, "10": outline, "11": pride, "12": recap}


def render(scene, progress, grab):
    size = round(60 * REFERENCE_SECONDS[scene])
    i = min(size - 1, max(0, round(progress * size)))
    return SCENES[scene](i, grab).im
