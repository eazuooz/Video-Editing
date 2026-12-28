"""TM11. Commercial game footage is ordinary play. Ticket 17 is a teaching example."""
from PIL import Image

from early import Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 19)),
                             (19, 18, 18, 21, 20, 20, 20, 22, 24, 23, 24, 23, 21, 22, 21, 22, 22, 10)))
CUE_FRAMES = {}
ZELDA = "야생의 숨결  ·  Archive 64"
UNITY = "얌얌코딩  ·  Unity 실험"
TICKET = "가상 티켓 17  ·  Unity 실험"
FULL = (0, 0, 1920, 1080)
CHESTS = ((318, 446, 818, 776), (1102, 446, 1602, 776))
JACKET = (1230, 145, 1780, 669)
SAVING = (62, 977, 254, 1058)
AUDIO = {"01": (("route", 22, 27),), "02": (("route", 4.5, 12.5),),
         "05": (("hill", 4, 12),), "14": (("route", 36, 48), ("hill", 19, 25)),
         "15": (("hero", 98, 110),)}


def audio_windows(scene):
    size = REFERENCE_SECONDS[scene]
    cursor = 0
    for key, start, end in AUDIO.get(scene, ()):
        stop = cursor + end - start
        yield key, cursor / size, stop / size, start, end
        cursor = stop


def cue(scene, line, ratio):
    starts = CUE_FRAMES.get(scene, ())
    return (starts[line - 1] if len(starts) >= line
            else round(60 * REFERENCE_SECONDS[scene] * ratio))


def play(f, raw):
    f.im.paste(raw.resize((1248, 702), Image.Resampling.BILINEAR), (336, 167))


def chest(f, raw, side, x, y, w):
    f.pic(x, y, w, round(.66*w), raw, CHESTS[side])


def row(f, x, y, label, text, offset = 233, size = 43, color=WHITE):
    f.text(x, y, label, 38, M, "l")
    f.text(x + offset, y, text, size, color, "l")


def outfit(i, grab):
    if i < 300:
        f = Frame("링크의 옷이 바뀌는 동안", ZELDA + "  ·  1배속   1 / 3")
        play(f, grab("route", 22 + i / 60))
        return f
    if i < 600:
        t = 24 + (i - 300) % 150 / 60
        tag = f"1배속   {2 + (i - 300) // 150} / 3"
    elif i < 840:
        t = 24.8 + (i - 600) // 4 / 60
        tag = "1/4배속"
    else:
        t, tag = 25.8, "정지"
    f = Frame("저장 표시가 보이시나요?", ZELDA + "  ·  " + tag)
    raw = grab("route", t)
    f.pic(89, 199, 1112, 625, raw, FULL)
    f.d.rectangle((105, 757, 244, 816), outline=Y, width = 5)
    f.text(1510, 250, "왼쪽 아래", 40, M)
    f.pic(1294, 311, 432, 182, raw, SAVING)
    f.text(1510, 553, "저장 중", 50, Y)
    if i >= 690:
        f.text(1510, 694, "다시 켜면 어떤 옷일까?", 43, WHITE)
    return f


def agreement(i, grab):
    if i < 480:
        f = Frame("방한복을 받았을 때", ZELDA + "  ·  1배속")
        play(f, grab("route", 4.5 + i / 60))
        return f
    f = Frame("무엇을 언제 기록할까?", ZELDA + "  ·  확인할 질문")
    f.pic(100, 244, 660, 371, grab("route", 10), FULL)
    for j, t in enumerate((24.5, 25.8)):
        x = 883 + 500 * j
        f.pic(x, 218, 422, 402, grab("route", t), JACKET)
        f.text(x + 211, 687, ("장비 전", "장비 후")[j], 45, (M, G)[j])
    f.text(430, 686, "방한복 획득", 45, Y)
    f.note("기획에 적힌 약속과 실제 결과를 비교한다")
    return f


def report(i, grab):
    frame = 120 + i if i < 300 else min(955, 720 + i - 300)
    f = Frame("저장하고 다시 켰더니", UNITY + "  ·  오류 예시")
    chest(f, grab("save", frame / 60), 0, 103, 191, 991)
    for j, (when, text, color) in enumerate(((180, "물약을 받음", G), (360, "저장", WHITE),
                                             (840, "불러오자 보석", R))):
        if frame >= when:
            y = 280 + 161 * j
            if j:
                f.arrow(1211, y - 115, 1211, y - 56, M)
            f.text(1184, y, text, 54, color, "l")
    if i >= cue("03", 6, .74):
        f.text(1184, 787, "그런데 제 쪽은 멀쩡해요", 43, WHITE, "l")
    return f


def builds(i, grab):
    f = Frame("어느 빌드로 확인했나요?", "가상의 버전 번호  ·  Unity 비교")
    raw = grab("save", 15)
    for j, (name, rule) in enumerate((("오전  ·  41번", "다시 뽑음"), ("오후  ·  42번", "저장한 값"))):
        x = 177 + j * 895
        f.text(x + 335, 223, name, 47, Y if not j else G)
        chest(f, raw, j, x, 278, 670)
        f.text(x + 335, 782, rule, 46, WHITE)
    return f


def split(i, grab):
    if i < 480:
        f = Frame("상자 하나를 다시 보려면", ZELDA + "  ·  1배속")
        play(f, grab("hill", 4 + i / 60))
        return f
    f = Frame("어떤 일을 나눌까?", ZELDA + "  ·  분담 예시")
    for j, (key, t, label) in enumerate((("hill", 10.2, "보상 수량"),
                                         ("route", 10, "새 장비 획득"),
                                         ("route", 26, "착용 상태"))):
        x = 90 + 587 * j
        f.pic(x, 243, 553, 311, grab(key, t), FULL)
        f.text(x + 276, 627, label, 44, (Y, WHITE, G)[j])
    f.note("누가 어떤 조건을 확인했을까?")
    return f


def checklist(i, grab):
    f = Frame("누구도 맡지 않은 칸", "가상 분담표  ·  Archive 64 / Unity")
    for x, label in ((712, "확인할 것"), (1180, "받았을 때"), (1610, "불러온 뒤")):
        f.text(x, 214, label, 43, M)
    for j, (name, k, t, rect, owners) in enumerate((
            ("방한복", "route", 10, FULL, ("민지", "서준")),
            ("폭탄 화살 5발", "hill", 10.2, FULL, ("현우", "민지")),
            ("물약", "save", 13, CHESTS[0], ("서준", "미배정")))):
        y = 361 + 191 * j
        f.line(98, y - 92, 1822, y - 92, GRID, 3)
        width = 248 if j == 2 else 288
        f.pic(275 - width//2, y - 81, width, 162, grab(k, t), rect)
        f.text(712, y, name, 47, WHITE)
        for col, owner in enumerate(owners):
            empty = j == 2 and col == 1
            if empty and i < cue("06", 5, .56):
                continue
            f.text(1180 + 430 * col, y, owner, 48, R if empty else G)
    f.d.rectangle((1418, 657, 1802, 830), outline=R if i >= cue("06", 5, .56) else M, width = 6)
    return f


def repeat(i, grab):
    if i < 360:
        t, tag = 13 + i % 120 / 60, f"1배속   {i//120 + 1} / 3"
    elif i < 600:
        t, tag = 13.5 + (i - 360) // 4 / 60, "1/4배속"
    else:
        t, tag = 14.5, "전후 비교"
    f = Frame("언제 보석으로 변할까?", UNITY + "  ·  " + tag)
    if i < 600:
        chest(f, grab("save", t), 0, 110, 189, 989)
        f.text(1175, 340, "불러오기 전" if t < 14 else "불러온 직후", 54, WHITE, "l")
        f.text(1175, 523, "보라색 물약" if t < 14 else "빨간 보석", 63, G if t < 14 else R, "l")
        f.text(1175, 705, "같은 순서로 재현하기", 41, M, "l")
    else:
        for j, (t, label) in enumerate(((3.5, "물약 획득"), (6, "저장"), (14.5, "불러오기"))):
            x = 92 + 590*j
            chest(f, grab("save", t), 0, x, 234, 552)
            f.text(x + 276, 681, label, 48, R if j == 2 else G)
        f.note("물약을 받았던 기록에서 시작")
    return f


def ticket(i, grab):
    f = Frame("티켓 17   불러오면 물약이 바뀜", TICKET)
    for j, (t, label) in enumerate(((13.5, "기대    물약"), (14.5, "실제    보석"))):
        y = 183 + j*348
        chest(f, grab("save", t), 0, 177, y, 436)
        f.text(394, y+318, label, 39, G if not j else R)
    for j, (a, b) in enumerate((("실행 환경", "PC에서 41번 빌드"),
                                  ("준비", "물약 획득  ·  초기값 50"),
                                  ("재현 순서", "저장 후 불러오기"),
                                  ("다시 뽑기", "초기값 162"),
                                  ("첨부", "직전 기록과 짧은 영상"))):
        row(f, 780, 242 + 139*j, a, b, 246)
        if j < 4:
            f.line(780, 307 + 139*j, 1816, 307 + 139*j, GRID, 3)
    return f


def severity(i, grab):
    f = Frame("보석이 더 비싸도 괜찮을까?", TICKET)
    for j, (t, name) in enumerate(((13.5, "길을 열 물약"), (14.5, "대신 받은 보석"))):
        x = 114 + j*398
        chest(f, grab("save", t), 0, x, 324, 370)
        f.text(x+185, 658, name, 43, (G, Y)[j])
    f.text(938, 246, "팀에서 정한 심각도 예시", 44, M, "l")
    for j, (line, label, risk, color) in enumerate(((5, "A", "진행할 길이 막힘", Y),
                                                   (6, "S", "게임 정지  ·  저장 손상", R))):
        if i >= cue("09", line, .43 + .18*j):
            y = 422 + 178*j
            f.text(1014, y, label, 65, color)
            f.text(1110, y, risk, 49, WHITE, "l")
    f.note("진행에 꼭 필요한 물약이라고 가정합니다")
    return f


def owner(i, grab):
    f = Frame("언제, 누가 손댈까?", "가정한 상황  ·  Archive 64 / Unity")
    if i < cue("10", 6, .55):
        f.pic(89, 226, 845, 475, grab("route", 25.8), FULL)
        f.text(512, 773, "정상적인 장비 화면", 38, M)
        f.text(1010, 269, "그림이 틀렸다면?", 51, WHITE, "l")
        row(f, 1010, 435, "심각도", "진행에는 영향 없음", 191, 43)
        row(f, 1010, 574, "우선순위", "내일 시연 전 수정", 191, 43, Y)
        if i >= cue("10", 4, .34):
            f.text(1010, 740, "보류할 때도 이유를 남긴다", 41, G, "l")
        return f
    raw = grab("route", 25.8)
    for j, (what, who, src, rect) in enumerate((
            ("장비 아이콘", "아티스트", raw, (409, 307, 668, 480)),
            ("캐릭터 동작", "애니메이터", raw, (1210, 185, 1810, 585)),
            ("저장한 값", "프로그래머", grab("save", 14.2), CHESTS[0]))):
        x = 102 + j*593
        f.text(x+257, 223, what, 45, WHITE)
        f.pic(x, 285, 515, 342, src, rect)
        f.arrow(x+257, 652, x+257, 723, M, 6)
        f.text(x+257, 800, who, 50, (WHITE, WHITE, G)[j])
    return f


def values(i, grab):
    tick = min(1019, 120 + i)
    f = Frame("그림이 틀렸나, 값이 바뀌었나?", UNITY + ("  ·  1배속" if i < 900 else "  ·  두 결과"))
    raw = grab("save", tick/60)
    for j, label in enumerate(("다시 추첨", "확정값 복원")):
        x = 160 + 908*j
        f.text(x+344, 223, label, 47, (Y, G)[j])
        chest(f, raw, j, x, 281, 688)
        changed = tick >= 840 and j == 0
        text = "추첨 전" if tick < 180 else "1   보석" if changed else "0   물약"
        f.text(x+344, 807, text, 52, R if changed else WHITE)
    return f


def variations(i, grab):
    f = Frame("한 번 맞았다고 고쳐진 걸까?", "Unity 실험  ·  같은 추첨식 검산")
    chest(f, grab("save", 14.5), 1, 111, 322, 540)
    f.text(380, 255, "저장해 둔 물약", 48, G)
    for j, name in enumerate(("초기값", "다시 추첨", "확정값 복원")):
        f.text(859+j*398, 242, name, 42, M)
    for j, (seed, outcome) in enumerate(((50, "물약"), (162, "보석"), (163, "동전"))):
        y = 390+j*146
        f.line(700, y-71, 1810, y-71, GRID, 3)
        f.text(859, y, str(seed), 52, WHITE)
        if i >= cue("12", 4, .30):
            f.text(1257, y, outcome, 51, Y if j == 0 else R)
        if i >= cue("12", 7, .73):
            f.text(1655, y, "물약", 51, G)
    f.note("실제 비교 화면은 162   ·   50과 163은 계산 예시")
    return f


def history(i, grab):
    f = Frame("해결한 기록이 다시 필요한 순간", "가상 작업표  ·  Unity 실험")
    if i < cue("13", 6, .61):
        chest(f, grab("save", 14.25), 1, 148, 285, 548)
        f.text(422, 737, "17번   물약 유지 확인", 44, G)
        for j, (line, label, relation) in enumerate(((1, "17번 해결", "검사 기록 보존"),
                                                   (4, "18번 같은 원인", "중복 건 병합"),
                                                   (5, "23번 연관 신고", "서로 연결"))):
            if i>=cue("13", line, (0,.38,.50)[j]):
                y = 277+192*j
                f.text(840, y, label, 44, WHITE, "l")
                f.arrow(1229, y, 1333, y, M)
                f.text(1396, y, relation, 43, G if j == 0 else Y, "l")
    else:
        for j, (label, n) in enumerate((("민지", 6), ("서준", 2))):
            y = 337+237*j
            f.text(214, y, label, 52, WHITE)
            for k in range(n):
                x = 422+177*k
                f.d.rectangle((x, y-46, x+133, y+46), fill=Y if not j else G)
            f.text(1639, y, f"{n}건", 55, WHITE)
        f.note("담당별 건수로 일이 몰린 곳을 찾아본다")
    return f


def paths(i, grab):
    if i < 1080:
        first = i < 720
        f = Frame("산에서 무엇을 챙겨 왔나요?" if first else "다른 구간도 따라가 보자",
                  ZELDA + "  ·  1배속")
        play(f, grab("route", 36+i/60) if first else grab("hill", 19+(i-720)/60))
        return f
    f = Frame("같은 비탈에 도착했더라도", ZELDA + "  ·  경로 비교")
    for j, (t, label) in enumerate(((39, "바위에서 호박(보석) 획득"), (47.5, "비탈로 이동"))):
        f.pic(102+898*j, 204, 816, 459, grab("route", t), FULL)
        f.text(510+898*j, 727, label, 44, (G, Y)[j])
    f.note("지나온 길과 소지품까지 함께 기록한다")
    return f


def cpu(i, grab):
    if i < 720:
        f = Frame("사람도 참여한 대전 장면", "스매시브라더스  ·  LongplayArchive  ·  1배속")
        play(f, grab("hero", 98+i/60))
        return f
    f = Frame("밤새 자동 대전을 돌린다면?", "설명용 기록 예시  ·  LongplayArchive")
    f.pic(89, 243, 812, 457, grab("hero", 109), FULL)
    f.text(495, 782, "실황은 P1과 CPU의 경기", 39, M)
    f.text(1004, 235, "가상의 자동 검사", 42, M, "l")
    for j, (name, outcome) in enumerate((("경기 101", "종료"), ("경기 102", "끝나지 않음"), ("경기 103", "종료"))):
        row(f, 1004, 387+j*142, name, outcome, 310, 48, R if j == 1 else G)
    f.text(1004, 818, "102번의 조건과 끝 장면 확인", 43, Y, "l")
    return f


def relay(i, grab):
    f = Frame("다른 지역의 동료가 이어 보려면", TICKET)
    for j, region in enumerate(("일본", "북미", "유럽")):
        x = 315+645*j
        f.text(x, 254, region, 54, G)
        if j < 2:
            f.arrow(x+144, 240, x+501, 240, M, 6)
            f.arrow(x+501, 273, x+144, 273, M, 6)
    chest(f, grab("save", 13.5), 0, 135, 382, 559)
    f.text(415, 816, "불러오기 직전", 42, WHITE)
    for j, (a, b) in enumerate((("첨부", "물약을 받은 저장 기록"), ("버전", "같은 빌드인가?"), ("호환성", "받은 파일이 열리는가?"))):
        row(f, 847, 441+154*j, a, b, 230, 46, G if not j else WHITE)
    return f


def regression(i, grab):
    if i < cue("17", 6,.63):
        f = Frame("새 상자까지 전부 물약이 된다면?", "회귀 테스트  ·  Regression Test")
        for j, name in enumerate(("이미 연 상자", "새 상자")):
            x = 160+901*j
            raw = grab("save", 14.25 if not j else 1.5)
            chest(f, raw, 1 if not j else 0, x, 276, 671)
            f.text(x+335, 214, name, 45, M)
            f.text(x+335, 803, ("저장한 보상이 남나?", "첫 추첨을 하나?")[j], 47, (G, Y)[j])
        return f
    f = Frame("저장 화면으로 어디까지 알 수 있을까?", ZELDA)
    f.pic(103, 232, 931, 524, grab("route", 25.8), FULL)
    f.text(1112, 281, "직접 본 것", 44, G, "l")
    f.text(1112, 390, "장비 교체 중 저장 표시", 46, WHITE, "l")
    f.line(1112, 507, 1807, 507, GRID, 4)
    f.text(1112, 610, "확인할 것", 44, Y, "l")
    f.text(1112, 718, "불러온 뒤 입고 있는 옷", 46, WHITE, "l")
    return f


def recap(i, grab):
    f = Frame("티켓 한 장이 이어 주는 일", "오늘의 정리  ·  Unity 실험")
    chest(f, grab("save", 14.3), 1, 96, 246, 697)
    f.text(444, 774, "17번   물약이 남아 있다", 42, G)
    for j, (label, desc) in enumerate((("재현", "빌드와 순서 기록"), ("수정", "원인에 맞게 배정"), ("확인", "테스터가 다시 검사"))):
        row(f, 948, 285+205*j, label, desc, 216, 47, G if j == 2 else WHITE)
        if j < 2:
            f.arrow(986, 340+205*j, 986, 431+205*j, M, 6)
    return f


SCENES = dict(zip(REFERENCE_SECONDS, (outfit, agreement, report, builds, split, checklist,
             repeat, ticket, severity, owner, values, variations, history, paths, cpu,
             relay, regression, recap), strict=True))


def render(scene, progress, grab):
    size = round(60*REFERENCE_SECONDS[scene])
    i = min(size-1, max(0, round(progress*size)))
    return SCENES[scene](i, grab).im
