"""TM07. Show ordinary commercial gameplay, documented fixes and Unity tests separately."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 17)),
                             (18, 20, 20, 19, 21, 22, 22, 23, 21, 22, 21, 18, 22, 22, 25, 10)))
CUE_FRAMES = {}
GAME = "스매시브라더스  ·  LongplayArchive"
CAPCOM = "스트리트 파이터 6  ·  Capcom France"
OUR = "얌얌코딩  ·  Unity 실험"
FULL = (0, 0, 1920, 1080)
GATES = ((208, 318, 928, 786), (992, 318, 1712, 786))
WATER = ((204, 246, 932, 795), (987, 246, 1715, 795))
SOUND = {"02": ("peach", 21.5, 28.7), "06": ("spirit", 50., 59.),
         "07": ("thrower", 8.6, 13.1)}


def audio_windows(scene):
    if scene not in SOUND:
        return ()
    k, a, b = SOUND[scene]
    return ((k, 0., (b - a) / REFERENCE_SECONDS[scene], a, b),)


def cue(scene, line, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return (starts[line - 1] if len(starts) >= line
            else round(60 * REFERENCE_SECONDS[scene] * ratio))


def play(f, img):
    f.im.paste(img.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))


def pair(f, raw, rects, labels):
    for j, rect in enumerate(rects):
        x = 88 + 914 * j
        f.text(x + 415, 209, labels[j], 42, G if not j else Y)
        if rects == WATER:
            f.pic(x + 72, 262, 686, 517, raw, rect)
        else:
            f.pic(x + 22, 262, 786, 511, raw, rect)


def open_gate(i, grab):
    if i < 450:
        t = 4.5 + i / 60
        state = "열쇠를 얻기 전" if t < 6 else "열쇠 획득" if t < 10 else "열쇠로 열기"
    else:
        t = 16 + min(i - 450, 149) / 60
        state = "저장한 문" if t < 17 else "다시 불러온 문"
    f = Frame("테스트도 안 해 봤나?", OUR + "  ·  오류 예시")
    f.pic(115, 180, 1015, 660, grab("gate", t), GATES[0])
    f.text(1200, 338, state, 57, WHITE, "l")
    if t >= 17:
        f.line(1200, 424, 1782, 424, GRID, 4)
        f.text(1200, 521, "문은 다시 잠겼는데", 47, R, "l")
        f.text(1200, 633, "열쇠는 0개", 53, R, "l")
    return f


def fight(i, grab):
    if i < 432:
        f = Frame("이 대전에서 무엇을 볼까?", GAME + "  ·  1배속")
        play(f, grab("peach", 21.5 + i / 60))
        return f
    f = Frame("한 경기에도 질문이 둘", GAME)
    f.pic(87, 227, 948, 533, grab("peach", 27.5), FULL)
    f.text(1103, 271, "플레이 테스트", 46, G, "l")
    f.text(1103, 378, "공방이 재미있나?", 52, WHITE, "l")
    f.line(1103, 478, 1808, 478, GRID, 3)
    f.text(1103, 578, "버그 테스트", 46, Y, "l")
    f.text(1103, 684, "규칙대로 작동하나?", 52, WHITE, "l")
    return f


def roster(i, grab):
    f = Frame("무엇을 하나로 셀까?", "닌텐도 공식 소개와 파이터 번호 기준")
    f.pic(92, 233, 768, 432, grab("peach", 23), FULL)
    f.text(476, 746, "피치와 러플레  ·  LongplayArchive", 34, M)
    for j, (line, ratio, label, amount) in enumerate((
            (1, 0., "기본 74명과 추가 12명", "86명"),
            (4, .4, "트레이너 한 명 → 포켓몬 셋", "+2"),
            (6, .73, "호무라와 히카리 구별", "+1"),
            (7, .85, "동작을 따로 볼 때", "89가지"))):
        if i < cue("03", line, ratio):
            continue
        y = 247 + 165 * j
        f.text(939, y, label, 40, WHITE, "l")
        f.text(1820, y, amount, 53, G if j == 3 else Y, "r")
        if j != 3:
            f.line(939, y + 81, 1820, y + 81, GRID, 3)
    return f


def slots(i, grab):
    f = Frame("두 자리를 나눠 세어 보자", GAME + "  ·  계산 예시")
    f.text(642, 203, "두 번째 선택", 38, M)
    for j, name in enumerate(("피치", "러플레")):
        f.text(480 + j * 342, 292, name, 42, G)
        f.text(211, 459 + j * 203, name, 42, Y)
    f.text(211, 292, "첫 선택", 36, M)
    for row, col, line, n in ((0, 1, 1, 1), (1, 0, 2, 2), (0, 0, 3, 3), (1, 1, 4, 4)):
        x, y = 318 + col * 342, 371 + row * 203
        on = i >= cue("04", line, (line - 1) * .125)
        f.d.rectangle((x, y, x + 320, y + 176), outline=G if on else GRID, width=4)
        if on:
            f.text(x + 160, y + 88, str(n), 58, WHITE)
    f.pic(1090, 213, 695, 391, grab("peach", 23), FULL)
    if i >= cue("04", 5, .56):
        f.text(1437, 718, "89 × 89 = 7,921가지", 51, Y)
    else:
        f.text(1437, 718, "같은 파이터도 선택 가능", 40, WHITE)
    return f


def cases(i, grab):
    f = Frame("한 경기에서 딱 세 가지만 더", "가정한 조건  ·  LongplayArchive")
    for j, (t, label) in enumerate(((24, "기술"), (26, "입력 시점"), (27.5, "아이템 유무"))):
        x = 89 + 592 * j
        f.pic(x, 182, 555, 312, grab("peach", t), FULL)
        if i >= cue("05", (1, 3, 5)[j], (0., .29, .53)[j]):
            f.text(x + 277, 574, label + ("  2 × 2", "  3가지", "  2가지")[j], 42, WHITE)
    if i >= cue("05", 6, .69):
        f.text(960, 710, "7,921 × 4 × 3 × 2 = 190,104가지", 57, Y)
        f.text(960, 818, "대결  ×  기술  ×  입력 시점  ×  아이템 유무", 37, M)
    else:
        f.text(960, 731, "두 자리를 정하는 것만  7,921가지", 48, G)
    return f


def find_case(i, grab):
    if i < 540:
        f = Frame("여기에 지형과 장치까지", GAME + "  ·  스피릿 배틀")
        play(f, grab("spirit", 50 + i / 60))
        return f
    f = Frame("처음 찾기와 영상대로 따라 하기", "가상의 탐색 예시  ·  LongplayArchive")
    for r in range(6):
        for c in range(10):
            x, y = 103 + c * 78, 292 + r * 78
            target = i >= cue("06", 5, .53) and (r, c) == (3, 8)
            f.d.rectangle((x, y, x + 57, y + 57), fill=Y if target else GRID)
    f.text(484, 219, "어떤 조건에서 생겼을까?", 43, G)
    f.pic(986, 242, 820, 461, grab("spirit", 53), FULL)
    f.text(1396, 776, "조건을 알면 그때만 다시 볼 수 있다", 41, WHITE)
    f.text(486, 810, "한 칸은 하나의 조건 조합", 36, M)
    return f


def command(i, grab):
    if i < 702:
        t = 8.6 + i / 60 if i < 270 else 9.7 + (i - 270) // 3 / 60
        f = Frame("한 번에 두 사람을 움직이는 기술", CAPCOM + ("  ·  1배속" if i < 270 else "  ·  1/3배속"))
        play(f, grab("thrower", t))
        return f
    f = Frame("잡기가 끝나면 조작이 돌아올까?", CAPCOM)
    for j, (t, label) in enumerate(((9.9, "붙잡기"), (10.5, "함께 회전"), (11.5, "내려찍기"))):
        x = 92 + 590 * j
        f.pic(x, 262, 552, 368, grab("thrower", t), (306, 0, 1596, 860))
        f.text(x + 276, 707, label, 45, (G, Y, WHITE)[j])
    f.note("상대가 그 순간 돌진했다면 어느 쪽이 먼저일까?")
    return f


def rise(i, grab):
    f = Frame("기술 도중에 물이 차오르면?", OUR + "  ·  1배속" if i < 990 else OUR + "  ·  도착")
    frame = min(1169, 180 + i)
    pair(f, grab("wet", frame / 60), WATER, ("처음 자리로 복귀", "높은 발판으로 복귀"))
    f.note("두 인물이 떠 있는 동안 수면이 올라옵니다." if 540 <= frame < 840 else
           "수면 아래 도착   /   수면 위 도착" if frame >= 1080 else "하늘색 물과 흰 발판의 높이를 비교해 보세요.")
    return f


def land(i, grab):
    if i < 150:
        frame, label = 180, "출발 위치"
    elif i < 690:
        frame, label = 960 + (i - 150) % 180, f"1배속   {(i - 150) // 180 + 1} / 3"
    elif i < 960:
        frame, label = 1020 + (i - 690) // 3, "1/3배속"
    else:
        frame, label = 1140, "두 도착점"
    f = Frame("출발 좌표만 믿어도 될까?", OUR + "  ·  " + label)
    pair(f, grab("wet", frame / 60), WATER, ("이전 좌표", "지금의 발판"))
    if i < 150:
        for j, px in enumerate((630, 1300)):
            x0, y0, x1, y1 = WATER[j]
            x = 160 + j * 914 + round((px - x0) * 686 / (x1 - x0))
            y = 262 + round((750 - y0) * 517 / (y1 - y0))
            f.dot(x, y, Y, 32, True)
        f.note("출발할 때의 바닥 높이  0")
    elif i < 960:
        f.note("내려오는 순간, 발이 수면 위에 있나요?")
    else:
        f.note("왼쪽  0    <    수면  0.90    <    오른쪽  1.35")
    return f


def terrain(i, grab):
    if i < cue("10", 4, .42):
        f = Frame("좁은 골짜기에 동시에 닿는다면?", "스테이지 만들기  ·  모양 예시")
        f.line(154, 295, 525, 666, M, 12)
        f.line(525, 666, 896, 295, M, 12)
        f.dot(525, 500, Y, 114, True)
        if i >= cue("10", 3, .28):
            f.dot(445, 580, R, 13)
            f.dot(605, 580, R, 13)
            f.text(525, 754, "두 경사면에 닿는 지점", 42, WHITE)
        f.pic(1004, 270, 798, 449, grab("spirit", 51), FULL)
        f.text(1403, 790, "일반 지형 예시  ·  LongplayArchive", 34, M)
        return f
    f = Frame("블록을 부쉈더니 땅을 통과했다", "닌텐도 9.0.1 업데이트  ·  기록 재구성")
    for j, name in enumerate(("특정 위치에 블록 생성", "상대가 블록을 파괴", "상대가 땅을 통과")):
        x = 360 + j * 595
        f.text(x, 267, name, 42, WHITE)
        f.line(x - 243, 571, x + 243, 571, M, 17)
        if j == 0:
            f.d.rectangle((x - 127, 441, x - 5, 563), outline=Y, width=8)
        elif j == 1:
            for a, b in ((-105, 452), (-167, 512), (-39, 525)):
                f.d.rectangle((x + a, b, x + a + 32, b + 32), fill=Y)
        f.dot(x + 60, 678 if j == 2 else 508, G, 53)
        if j == 2:
            f.arrow(x + 60, 432, x + 60, 611, R)
    f.note("초록색 원은 블록을 부순 상대  ·  스티브와 알렉스 관련 수정 사례")
    return f


def spirits(i, grab):
    if i < 540:
        f = Frame("능력을 얻은 다음이라면?", GAME + "  ·  스피릿 배틀")
        play(f, grab("spirit", 72 + i / 60))
        return f
    f = Frame("성장한 뒤 같은 행동을 해도 될까?", "스피릿 효과  ·  닌텐도 공식 설명")
    f.pic(97, 240, 856, 482, grab("spirit", 75), FULL)
    f.text(525, 787, "스피릿 배틀  ·  LongplayArchive", 36, M)
    f.text(1042, 249, "확인할 조건 예시", 41, G, "l")
    f.text(1042, 393, "공중 공격", 54, WHITE, "l")
    f.arrow(1088, 483, 1088, 578, Y)
    f.text(1042, 670, "공중 공격 강화 후", 54, WHITE, "l")
    return f


def budget(i, grab):
    f = Frame("한 번씩 돌리는 데 걸릴 시간", "계산 예시  ·  LongplayArchive / Capcom France")
    f.pic(95, 196, 583, 328, grab("peach", 23), FULL)
    f.pic(95, 546, 583, 323, grab("thrower", 10.5), FULL)
    for line, ratio, y, text, c in (
            (1, .0, 285, "대전 조건  190,104가지", WHITE),
            (3, .34, 433, "조건 하나에 30초씩 가정", WHITE),
            (4, .5, 581, "총 5,703,120초", M),
            (5, .66, 730, "1,584시간 12분", Y)):
        if i >= cue("12", line, ratio):
            f.text(828, y, text, 62, c, "l")
    return f


def restore(i, grab):
    f = Frame("문을 열고 저장한 뒤", OUR + "  ·  같은 열쇠 사용")
    frame = 300 + i if i < 420 else min(1409, 900 + i - 420)
    pair(f, grab("gate", frame / 60), GATES,
         ("열쇠가 남았나?", "이미 열었나?") if frame >= 1020 else ("왼쪽 문", "오른쪽 문"))
    f.note("열쇠가 보이는 시점" if frame < 360 else "열쇠를 얻었습니다." if frame < 600 else
           "문을 열면 열쇠는 사라집니다." if frame < 1020 else "같은 기록에서 다시 시작" if frame < 1140 else
           "똑같이 이동해도 오른쪽만 통과")
    return f


def regression(i, grab):
    if i < 474:
        if i < 354:
            frame, label = 960 + i % 118, f"1배속   {i // 118 + 1} / 3"
        else:
            frame, label = 1005 + (i - 354) // 4, "1/4배속"
        f = Frame("다시 불러오는 순간을 보면", OUR + "  ·  " + label)
        pair(f, grab("gate", frame / 60), GATES, ("열쇠 보유 여부만 확인", "열렸다는 기록 유지"))
        f.note("왼쪽 문만 다시 닫힙니다." if frame >= 1020 else "두 문이 모두 열려 있습니다.")
        return f
    f = Frame("수정 뒤에도 이전 규칙이 지켜질까?", OUR + "  ·  회귀 테스트")
    for j, (t, caption, sub) in enumerate(((4.5, "열쇠를 얻기 전", "잠겨 있어야 한다"),
                                          (16.5, "열쇠를 쓴 다음", "문이 열린다"),
                                          (23, "다시 불러온 뒤", "계속 통과할 수 있다"))):
        x = 92 + j * 590
        f.text(x + 277, 220, caption, 42, WHITE)
        f.pic(x, 300, 554, 360, grab("gate", t), GATES[1])
        f.text(x + 277, 734, sub, 40, G if j == 0 else Y)
    f.note("새 확인 과제  ·  문을 열기 전의 저장 파일을 불러오면?")
    return f


def judgement(i, grab):
    f = Frame("내가 출시 전에 먼저 막을 문제", "진행에 미치는 영향  ·  Unity 실험")
    f.pic(114, 237, 752, 489, grab("gate", 17.5), GATES[0])
    f.text(490, 799, "열쇠가 없어 길이 막힌다면?", 42, Y)
    if i >= cue("15", 7, .71):
        f.arrow(891, 482, 1051, 482, G)
        f.pic(1080, 237, 752, 489, grab("gate", 23), GATES[1])
        f.text(1456, 799, "다시 지나갈 수 있게", 42, G)
    else:
        f.pic(1080, 237, 648, 489, grab("wet", 19), WATER[0])
        f.text(1404, 799, "돌아온 곳이 물에 잠겼다면?", 42, Y)
    return f


def recap(i, grab):
    f = Frame("버그 테스트가 끝없이 느껴지는 이유", "오늘의 정리  ·  LongplayArchive / Unity")
    f.pic(83, 219, 832, 468, grab("peach", 23), FULL)
    f.text(499, 779, "규칙이 만나면 조합이 늘고", 43, G)
    if i >= cue("16", 2, .31):
        f.pic(1053, 219, 720, 468, grab("gate", 23), GATES[1])
        f.text(1413, 779, "고치면 다시 확인한다", 43, Y)
    return f


SCENES = {"01": open_gate, "02": fight, "03": roster, "04": slots, "05": cases,
          "06": find_case, "07": command, "08": rise, "09": land, "10": terrain,
          "11": spirits, "12": budget, "13": restore, "14": regression,
          "15": judgement, "16": recap}


def render(scene, progress, grab):
    size = round(60 * REFERENCE_SECONDS[scene])
    i = min(size - 1, max(0, round(progress * size)))
    return SCENES[scene](i, grab).im
