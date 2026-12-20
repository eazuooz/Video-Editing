"""TM14. Distinguish ordinary footage, historical accounts and our own comparison."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (17, 23, 21, 19, 17, 20, 22, 18, 23, 20, 21, 10)))
CUE_FRAMES = {}
SPORT = "스위치 스포츠  ·  LongplayArchive"
KIRBY = "별의 커비  ·  LongplayArchive"
FALCON = "얼티밋  ·  Super Smash Bros. 공식"
UNITY = "얌얌코딩  ·  Unity 거리 실험"
FULL = (0, 0, 1920, 1080)
GUARD = (523, 135, 1495, 783)
CHECKS = (1458, 493, 1906, 771)
PANELS = ((234, 399, 862, 771), (1019, 399, 1647, 771))
AUDIO = {"03": ("sportAudio", 14.5, 20.5), "05": ("puff", 94, 104.5),
         "06": ("puff", 104.5, 113)}


def audio_windows(scene):
    if scene in AUDIO:
        key, start, stop = AUDIO[scene]
        yield key, 0., (stop - start) / REFERENCE_SECONDS[scene], start, stop


def cue(scene, line, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return (starts[line - 1] if len(starts) >= line
            else round(60 * REFERENCE_SECONDS[scene] * ratio))


def play(f, source):
    f.im.paste(source.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))


def opener(i, grab):
    f = Frame("지금 어느 쪽으로 휘두를까요?", SPORT + "  ·  검술")
    if i < 159:
        play(f, grab("sport", 14.5 + i / 60))
        return f
    raw = grab("sport", 15.7)
    f.pic(118, 193, 961, 641, raw, GUARD)
    f.text(1463, 248, "오른쪽 성공 표시", 42, M)
    f.pic(1204, 319, 518, 322, raw, CHECKS)
    if i >= cue("01", 4, .52):
        f.text(1463, 749, "힌트를 먼저 줄까?", 52, Y)
    return f


def invitation(i, grab):
    if i < 330:
        f = Frame("처음 해 보는 사람의 자리", SPORT + "  ·  경기장 예시")
        play(f, grab("sport", 29 + i / 60))
        return f
    f = Frame("친구 집에 놀러 온 것처럼", "HAL 연구소의 회고  ·  자리 배치 예시")
    f.d.rectangle((139, 231, 891, 344), outline=M, width=5)
    f.text(515, 285, "게임 화면", 45)
    for x, title in ((321, "참가자"), (708, "친구")):
        f.dot(x, 517, G, 56, True)
        f.text(x, 645, title, 44)
    f.line(947, 195, 947, 740, GRID, 4)
    for j, line in enumerate(("개발 중인 게임", "함께 온 친구들", "준비한 간식")):
        f.text(1061, 284 + j * 157, line, 55, (WHITE, G, Y)[j], "l")
    f.note("무엇을 해야 할지 모르는 첫 순간을 지켜본다")
    return f


def practice(i, grab):
    if i < 360:
        f = Frame("검술 연습을 따라가 보자", SPORT + "  ·  일반 플레이")
        play(f, grab("sport", 14.5 + i / 60))
        return f
    if i < 624:
        label = "1배속   " + ("2 / 3" if i < 492 else "3 / 3")
        t = 16.5 + (i - 360) % 132 / 60
    else:
        label, t = "성공 표시", 18.4
    f = Frame("동그라미가 어떻게 바뀌었을까?", SPORT + "  ·  " + label)
    raw = grab("sport", t)
    f.pic(92, 201, 939, 626, raw, GUARD)
    f.pic(1183, 305, 555, 345, raw, CHECKS)
    f.text(1460, 737, "공격 성공  2회" if i >= 624 else "오른쪽 표시 확대", 46, G)
    return f


def followup(i, grab):
    if i < 396:
        f = Frame("체크가 생긴 순간을 다시 보면", SPORT + "  ·  1/3배속")
        play(f, grab("sport", 16.5 + i // 3 / 60))
        return f
    f = Frame("두 번 성공하면 다 이해한 걸까?", SPORT + "  ·  관찰 예시")
    for j, (t, label) in enumerate(((17.1, "성공 전"), (17.6, "한 번"), (18.4, "두 번"))):
        x = 115 + 591 * j
        f.pic(x, 218, 502, 312, grab("sport", t), CHECKS)
        f.text(x + 251, 605, label, 46, (M, G, G)[j])
    if i >= cue("04", 5, .63):
        f.note("다음 질문   각도가 달라지면 첫 시도도 바뀔까?")
    else:
        f.note("눈으로 확인할 수 있는 건 표시가 두 칸 찼다는 것")
    return f


def kirby(i, grab, after):
    f = Frame("멈춘 뒤의 행동까지 보자" if after else "가만히 있으면 지루한 걸까?",
              KIRBY + "  ·  일반 플레이")
    length = 510 if after else 630
    t = (104.5 if after else 94.) + min(i, length - 1) / 60
    raw = grab("puff", t)
    f.im.paste(raw.resize((760, 684), Image.Resampling.NEAREST), (116, 179))
    if i < length:
        if after:
            high = t < 108.5
            label = "위쪽을 보세요" if high else "아래쪽을 보세요"
            sub = "여기서 어디로 갈까?" if high else "아래에서 다시 만난 적"
        else:
            label, sub = "오른쪽 통로", "적이 다음에 나올 곳은?"
        f.text(1001, 313, label, 49, G, "l")
        f.text(1001, 471, sub, 51, WHITE, "l")
        f.text(1001, 680, "1배속", 38, M, "l")
    elif after:
        f.text(1001, 294, "질문 예시", 43, G, "l")
        f.text(1001, 454, "아까 거기서", 56, WHITE, "l")
        f.text(1001, 555, "무슨 생각을 했어?", 56, WHITE, "l")
        f.text(1001, 725, "한 판이 끝나고 물어보기", 42, M, "l")
    else:
        f.text(1001, 304, "같은 멈춤, 두 가지 추측", 44, M, "l")
        f.text(1001, 454, "지루했을까?", 55, Y, "l")
        f.text(1001, 611, "다음을 기다렸을까?", 55, G, "l")
    return f


def choice(i, grab):
    f = Frame("함께 해 보기 전에", "참여자를 위한 제안  ·  LongplayArchive")
    f.pic(97, 231, 762, 429, grab("sport", 30), FULL)
    f.text(478, 739, "출시된 검술 게임 화면 예시", 38, M)
    for j, (label, desc) in enumerate((("미공개 게임", "어디까지 보여 줄까?"),
                                       ("아이와 보호자", "무엇을 왜 기록할까?"),
                                       ("참여 중에도", "언제든 멈출 수 있게"))):
        f.text(1013, 228 + 215 * j, label, 40, M, "l")
        f.text(1013, 318 + 215 * j, desc, 51, G if j == 2 else WHITE, "l")
    return f


def story(i, grab):
    f = Frame("초대작 테스트에서 기억에 남은 일", FALCON)
    f.text(552, 232, "당시의 일화", 42, G)
    f.text(552, 383, "첫 스매시브라더스", 54)
    f.arrow(552, 478, 552, 582, M, 7)
    f.text(552, 681, "팔콘 펀치 명중", 55, Y)
    f.text(1414, 232, "후속작의 캡틴 팔콘", 42, Y)
    pivot = cue("08", 5, .61)
    if i < pivot:
        raw = grab("falcon", 3.8)
        f.pic(989, 313, 847, 477, raw, FULL)
    else:
        age = i - pivot
        raw = grab("falcon", 2.4 + age / 60 if age < 96 else 15.73)
        f.pic(989, 313, 847, 477, raw, FULL)
    return f


def punch(i, grab):
    if i < 432:
        t = 15.3 + i % 144 / 60
        rate = f"1배속   {i//144 + 1} / 3"
    elif i < 816:
        t = 15.5 + (i - 432) // 4 / 60
        rate = "1/4배속"
    else:
        f = Frame("멀리 날아가는 순간", FALCON + "  ·  후속작")
        for j, (at, label) in enumerate(((15.73, "주먹을 뒤로"), (16.02, "명중"), (17.02, "화면 끝까지"))):
            x = 83 + 594 * j
            f.pic(x, 227, 565, 318, grab("falcon", at), FULL)
            f.text(x + 282, 635, label, 46, (M, WHITE, Y)[j])
        f.note("초대작의 회고   멀리 날아가는 모습에 감탄한 참가자")
        return f
    f = Frame("주먹이 닿고 난 다음을 보세요", FALCON + "  ·  " + rate)
    play(f, grab("falcon", t))
    return f


def impact(i, grab):
    if i < 720:
        t, rate = 9.5 + i % 240 / 60, f"1배속   {i//240 + 1} / 3"
    elif i < 960:
        t, rate = 11.5 + (i - 720) // 2 / 60, "1/2배속"
    else:
        t, rate = 13.4, "두 결과"
    f = Frame("같은 타격에서 어디까지 밀릴까?", UNITY + "  ·  " + rate)
    raw = grab("boost", t)
    for j, rect in enumerate(PANELS):
        x = 105 + 915 * j
        f.text(x + 399, 219, ("시작 피해 0", "시작 피해 30")[j], 46, G if j == 0 else Y)
        f.pic(x, 273, 798, 473, raw, rect)
    f.note("발밑의 짧은 세로선이 타격 전 위치입니다")
    return f


def distance(i, grab):
    f = Frame("거리가 30% 늘면 재미도 30% 늘까?", UNITY + "  ·  실험 안의 거리")
    raw = grab("boost", 13.4)
    for j, rect in enumerate(PANELS):
        f.pic(108, 190 + 344 * j, 546, 323, raw, rect)
        y = 351 + 344 * j
        f.text(828, y, ("1.65", "2.145")[j], 52, G if not j else Y)
    f.text(1130, 232, "두 거리의 비", 40, M, "l")
    f.text(1130, 345, "2.145 ÷ 1.65 = 1.30", 52, WHITE, "l")
    f.line(1092, 460, 1810, 460, GRID, 4)
    if i >= cue("11", 3, .35):
        f.text(1130, 562, "다음에 살펴볼 것", 40, M, "l")
        f.text(1130, 669, "한 판 더 고른다면?", 52, G, "l")
        if i >= cue("11", 5, .69):
            f.text(1130, 794, "순서도 바꿔 보기", 42, Y, "l")
    return f


def recap(i, grab):
    f = Frame("첫 시도에서 놓치지 말 것", "오늘의 정리  ·  LongplayArchive / Unity")
    f.pic(99, 236, 546, 339, grab("sport", 17.1), CHECKS)
    f.pic(693, 236, 546, 339, grab("sport", 18.4), CHECKS)
    f.pic(1287, 236, 546, 339, grab("boost", 13.4), PANELS[1])
    for j, label in enumerate(("시도부터 보고", "이유를 묻고", "다음 선택도 보자")):
        f.text(372 + 594 * j, 702, label, 46, (G, WHITE, Y)[j])
    return f


SCENES = {"01": opener, "02": invitation, "03": practice, "04": followup,
          "05": lambda i, g: kirby(i, g, False), "06": lambda i, g: kirby(i, g, True),
          "07": choice, "08": story, "09": punch, "10": impact,
          "11": distance, "12": recap}


def render(scene, progress, grab):
    size = round(60 * REFERENCE_SECONDS[scene])
    i = min(size - 1, max(0, round(progress * size)))
    return SCENES[scene](i, grab).im
