"""GE27: distinguish recorded scores, public move data, and suggested rules."""
from PIL import Image

from early import Frame, BG, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (19, 20, 19, 21, 19, 19, 22, 19, 20, 22, 23, 10)))
CUE_FRAMES = {}
NES = "슈퍼 마리오브라더스  ·  Gameplay Project"
DK = "슈퍼 스매시브라더스 얼티밋  ·  공식 파이터 소개"
UNITY = "얌얌코딩  ·  Unity"
GAME = (384, 0, 1536, 1080)
FULL = (0, 0, 1920, 1080)
FINISH = (133.86, 194.29)
# Use only one finish jingle during the two parallel recordings.
SOUND = {"01": (130.5, 5.8), "05": (90.8, 4.5)}


def audio_windows(scene):
    if scene not in SOUND:
        return ()
    start, length = SOUND[scene]
    return (("nes", 0., length / REFERENCE_SECONDS[scene], start, start + length),)


def at(scene, cue, ratio):
    cues = CUE_FRAMES.get(scene, ())
    return cues[cue - 1] if len(cues) >= cue else round(60 * REFERENCE_SECONDS[scene] * ratio)


def pixel(f, x, y, w, h, src, crop):
    f.im.paste(src.crop(crop).resize((w, h), Image.Resampling.NEAREST), (x, y))


def finish(i, grab):
    live = i < 348
    f = Frame("같은 골인에 3천 점 차이", NES + ("  ·  1배속" if live else "  ·  높이 비교"))
    for j, (start, course, points, c) in enumerate((
            (130.5, "1-2", "5,000점", G), (190.5, "1-3", "2,000점", Y))):
        cx = 503 + 914 * j
        img = grab("nes", start + i / 60 if live else FINISH[j])
        if live:
            pixel(f, cx - 336, 226, 672, 630, img, GAME)
            f.text(cx, 187, course, 40, c)
        else:
            center = (957, 984)[j]
            f.text(cx, 209, course + "    " + points, 51, c)
            pixel(f, cx - 302, 268, 604, 316, img, (center - 302, 145, center + 302, 461))
            pixel(f, cx - 146, 612, 292, 162, img, (center - 26, 762, center + 120, 843))
    if not live:
        f.note("깃대의 초록색 꼭대기와 마리오가 닿은 높이를 비교해 보세요.")
    return f


def lock(i, grab):
    f = Frame("마지막 열쇠를 썼다면?", "설계 예시  ·  해독제가 필요한 던전")
    f.text(960, 217, "처음에 받은 열쇠  1개", 47, WHITE)
    reveal = i >= at("02", 3, .27)
    for j, x in enumerate((546, 1374)):
        color = (G, Y)[j]
        f.arrow(900 + 120 * j, 265, x + (60 if not j else -60), 337, color)
        f.d.rectangle((x - 174, 369, x + 174, 628), outline=color, width=7)
        if j and reveal:
            f.pic(x - 109, 390, 218, 218, grab("save", 4), (478, 514, 652, 688))
        else:
            f.text(x, 503, "빈 방" if reveal else "?", 62, color)
        f.text(x, 698, ("열어 본 문" if not j else "잠긴 문") if reveal else ("왼쪽 문" if not j else "오른쪽 문"), 42, color)
    if reveal:
        f.text(960, 436, "남은 열쇠", 38, M)
        f.text(960, 531, "0개", 52, R)
    if i >= at("02", 6, .72):
        f.arrow(747, 626, 1173, 626, M, 6)
        f.text(960, 695, "새 열쇠를 찾는 길?", 37, M)
        f.note("열쇠를 다시 구할 수 있나?   돌아오는 데 얼마나 걸리나?")
    return f


def boxes(f, grab, n, reveal=True):
    raw = grab("save", n / 60)
    for j, cx in enumerate((568, 1351)):
        x = 112 + 915 * j
        f.pic(x, 267, 782, 408, raw, (cx - 253, 454, cx + 253, 718))
        label = "받은 물건을 저장" if j else "받은 물건을 저장하지 않음"
        f.text(x + 391, 205, label if reveal else ("오른쪽 상자" if j else "왼쪽 상자"),
               43, G if j else Y)
    if n >= 180:
        f.text(503, 732, "보석" if n >= 840 else "물약", 50, R if n >= 840 else WHITE)
        f.text(1418, 732, "물약", 50, WHITE)


def save(i, grab):
    if i < 285:
        n = 120 + i
    elif i < 345:
        n = 404
    else:
        n = min(929, 750 + i - 345)
    f = Frame("받은 물건을 다시 확인해 보자", UNITY + "  ·  저장과 불러오기")
    boxes(f, grab, n, reveal=False)
    if n >= 840:
        f.note("불러온 직후  ·  왼쪽만 달라졌다")
    elif n >= 360:
        f.note("각각 저장한 뒤 불러오기")
    return f


def reload_reward(i, grab):
    if i < 360:
        n, label = 780 + i % 120, f"1배속  ·  {i // 120 + 1} / 3"
    elif i < 488:
        n, label = 825 + (i - 360) // 4, "1/4배속"
    else:
        n, label = 840, "결과 비교"
    f = Frame("같은 물약이 어떻게 바뀌었지?", UNITY + "  ·  " + label)
    if i < 488:
        boxes(f, grab, n)
        f.note("다시 뽑기" if n >= 840 else "왼쪽의 보라색 병을 보세요.")
        return f
    for j, (n, what) in enumerate(((839, "불러오기 직전"), (840, "바로 다음 프레임"))):
        x = 115 + 900 * j
        f.pic(x, 264, 775, 450, grab("save", n / 60), (340, 454, 795, 718))
        f.text(x + 387, 206, what, 44, G if not j else R)
    f.arrow(915, 495, 990, 495, Y, 9)
    f.note("가정   해독제를 찾으러 10분을 더 걸어야 한다면?" if i >= at("04", 6, .69) else
           "물건을 기록하지 않은 쪽에서 다시 뽑은 결과")
    return f


def shell(i, grab):
    if i < 270:
        f = Frame("등껍질이 움직인 다음을 보세요", NES + "  ·  1배속")
        pixel(f, 592, 171, 736, 690, grab("nes", 90.8 + i / 60), GAME)
        return f
    f = Frame("점수가 오른 순간을 나눠 보면", NES)
    for j, (stamp, name, add) in enumerate((
            (92.75, "밟기 전", ""),
            (93.085, "한 마리를 밟고", "+100"),
            (93.45, "옆의 적까지", "+500   +500"))):
        x = 94 + 590 * j
        raw = grab("nes", stamp)
        f.text(x + 273, 209, name, 45, Y if j == 2 else WHITE)
        pixel(f, x, 263, 546, 364, raw, (661, 534, 1315, 970))
        pixel(f, x + 108, 654, 330, 60, raw, (487, 103, 707, 143))
        if add:
            f.text(x + 273, 762, add, 43, G)
    f.text(960, 846, "세 장면 모두 코인은 13개", 37, M)
    return f


def clap(i, grab):
    # First the same 1.2 s clip three times. Native music is not repeated underneath.
    if i < 504:
        if i < 216:
            delta, label = i % 72, f"1배속   {i // 72 + 1} / 3"
        else:
            delta, label = (i - 216) // 4, "1/4배속"
        f = Frame("동키콩의 옆 스매시  ·  " + label, DK)
        f.im.paste(grab("dk", 5.45 + delta / 60).resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))
        return f
    f = Frame("손을 모으기 전에 피했다면?", DK)
    for j, (stamp, caption) in enumerate(((5.75, "두 팔을 벌린다"), (6.05, "앞에서 모은다"), (6.59, "균형을 잡는다"))):
        x = 88 + 586 * j
        f.pic(x, 280, 568, 320, grab("dk", stamp), FULL)
        f.text(x + 284, 675, caption, 43, (G, Y, WHITE)[j])
    f.note("몸을 크게 쓰는 동안 상대도 움직일 수 있습니다.")
    return f


def startup(i, grab):
    f = Frame("얼마나 먼저 공격을 결정할까?", "동키콩  ·  Ultimate Frame Data")
    f.text(94, 214, "공격이 처음 닿을 수 있는 프레임", 45, WHITE, "l")
    for j, (n, label, color) in enumerate(((5, "약공격 첫 타", G), (22, "옆 스매시", Y))):
        if j and i < at("07", 4, .38):
            continue
        y = 343 + 245 * j
        f.text(94, y, label, 45, color, "l")
        f.text(1150, y, f"{n}번째", 52, color, "r")
        for pos in range(22):
            x = 94 + pos * 49
            f.d.rectangle((x, y + 53, x + 39, y + 115),
                          fill=color if pos == n - 1 else GRID if pos < n else BG,
                          outline=GRID if pos != n - 1 else color, width=3)
    f.pic(1234, 288, 590, 332, grab("dk", 6.2 if i >= at("07", 7, .78) else 5.75), FULL)
    f.text(1529, 689, "옆 스매시  ·  공식 소개 영상", 34, M)
    f.note("모으지 않은 옆 스매시가 17프레임 늦게 닿습니다." if i >= at("07", 5, .5) else
           "한 칸은 게임 속 1프레임")
    return f


def spacing(i, grab):
    f = Frame("붙어서 맞힐 때와 끝에 걸칠 때", "기본 대미지  ·  Ultimate Frame Data")
    f.pic(95, 193, 1032, 580, grab("dk", 6.52), FULL)
    for j, (x, y, label, pct, color) in enumerate((
            (529, 487, "가까운 팔 쪽", "21%", G),
            (412, 575, "멀리 뻗은 손 쪽", "22%", Y))):
        if i < at("08", j + 4, .39 + j * .17):
            continue
        f.dot(x, y, BG, 50, True)
        f.dot(x, y, color, 46, True)
        f.text(1212, 300 + j * 233, label, 44, color, "l")
        f.text(1212, 402 + j * 233, pct, 71, color, "l")
    f.text(611, 836, "동키콩 공식 소개 영상  ·  부위 표시", 35, M)
    f.text(1506, 836, "모으기와 대전 배율 적용 전", 36, M)
    return f


def wheel(i, grab):
    f = Frame("운반차의 어디를 노릴까?", "규칙 제안  ·  Unity 차량 자료")
    f.pic(115, 246, 960, 480, grab("car", 5.2), (481, 528, 801, 688))
    f.text(1193, 303, "넓은 차체", 45, Y, "l")
    f.text(1193, 393, "100점", 58, WHITE, "l")
    f.arrow(1097, 318, 796, 425, Y, 9)
    if i >= at("09", 4, .42):
        f.dot(395, 567, G, 56, True)
        f.text(1193, 569, "작은 바퀴", 45, G, "l")
        if i >= at("09", 6, .67):
            f.text(1193, 667, "속도가 줄어든다면?", 52, WHITE, "l")
            f.note("부위 파괴로 따라잡을 기회를 주는 예")
    return f


def gap(i, grab):
    if i < 630:
        frame, label = 300 + i % 210, f"1배속  ·  {i // 210 + 1} / 3"
    elif i < 900:
        frame, label = 360 + (i - 630) // 3, "1/3배속"
    else:
        frame, label = 450, "가속 직후"
    f = Frame("추격차를 한 번 가속하면", UNITY + "  ·  " + label)
    f.text(495, 248, "기본 속도 유지", 48, M)
    f.text(1425, 248, "노란 차만 한 번 가속", 48, Y)
    f.pic(80, 316, 1760, 300, grab("car", frame / 60), (80, 480, 1840, 780))
    # Sampled distance between object origins, not the space between the bumpers.
    dist = 3.3 - max(0, min(90, frame - 360)) * .01
    f.text(495, 710, "간격  3.30", 60, WHITE)
    f.text(1425, 710, f"간격  {dist:.2f}", 60, G if dist < 3.3 else WHITE)
    f.note("두 차량의 중심 사이 거리  ·  게임 안의 단위")
    return f


def gem(i, grab):
    f = Frame("기본 보상의 열 배를 건다면?", "규칙 제안  ·  Unity 자료")
    car = grab("car", 5.2)
    f.pic(105, 254, 770, 385, car, (481, 528, 801, 688))
    f.text(490, 198, "기본 운반차", 46, WHITE)
    f.text(490, 712, "100점", 52, M)
    if i >= at("11", 2, .14):
        f.pic(1045, 254, 770, 385, car, (155, 528, 475, 688))
        f.text(1430, 198, "보석 운반차", 46, Y)
        f.pic(1680, 258, 126, 135, grab("save", 14.5), (505, 526, 631, 661))
        f.text(1430, 712, "1,000점", 52, Y)
    if i >= at("11", 5, .49):
        f.note("단단한 차체  ·  3초 뒤 샛길로 도망간다")
    return f


def recap(i, grab):
    f = Frame("점수를 붙이기 전의 두 질문", "오늘의 정리  ·  Gameplay Project / 얌얌코딩")
    pixel(f, 105, 240, 797, 474, grab("nes", 133.86), (566, 145, 1363, 619))
    f.text(503, 800, "무엇을 더 해냈을까?", 53, G)
    if i >= at("12", 2, .29):
        f.pic(1018, 240, 797, 474, grab("save", 14.5), (346, 454, 790, 718))
        f.text(1417, 800, "어떤 실수를 했을까?", 53, Y)
    return f


SCENES = {"01": finish, "02": lock, "03": save, "04": reload_reward, "05": shell,
          "06": clap, "07": startup, "08": spacing, "09": wheel, "10": gap,
          "11": gem, "12": recap}


def render(scene, progress, grab):
    size = round(60 * REFERENCE_SECONDS[scene])
    i = min(size - 1, max(0, round(progress * size)))
    return SCENES[scene](i, grab).im
