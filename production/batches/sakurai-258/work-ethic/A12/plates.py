"""WE12 • Align each observation with its own source and the listener's question.

The two Unity passes begin exactly 720 source frames apart. Only the four
real-time gameplay excerpts have source audio, never the slow replays.
"""
from early import BG, G, GRID, M, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f"{i:02d}": length for i, length in enumerate(
    (18, 20, 20, 20, 19, 22, 25, 20, 20, 17, 19, 20, 20, 10), 1)}
CUE_FRAMES = {}

# Sources carry either a separate audio file or their own track (Celeste).
PLAY = {
    "02": ("sports", "sportsAudio", .9, 13.9),
    "03": ("celeste", "celeste", 52., 65.5),
    "05": ("wonder", "wonderAudio", 18.35, 27.35),
    "08": ("celeste", "celeste", 61.75, 65.25),
}
CREDIT = {
    "sports": ("닌텐도 스위치 스포츠  ·  검술", "SpectreBull  /  LongplayArchive"),
    "celeste": ("셀레스트  ·  대시", "UltraPita  /  Celeste"),
    "wonder": ("슈퍼 마리오브라더스 원더", "LongplayArchive  /  Nintendo"),
}
FIELD = (264, 380, 1656, 796)
SWORD = (438, 200, 1470, 742)
DASH = (798, 380, 1838, 1004)
AIR = (295, 0, 1715, 852)


def cue(s, n, guess):
    offsets = CUE_FRAMES.get(s, ())
    if len(offsets) >= n:
        return offsets[n-1]/60.
    return REFERENCE_SECONDS[s]*guess


def audio_windows(s):
    if s not in PLAY:
        return ()
    _, key, x, y = PLAY[s]
    visible = min(REFERENCE_SECONDS[s], y-x)
    return ((key, 0., visible/REFERENCE_SECONDS[s], x, x+visible),)


def fullscreen(s, t, grab):
    key, _, start, end = PLAY[s]
    if t >= end - start:
        return None
    f = Frame(*CREDIT[key])
    f.pic(320, 158, 1280, 720, grab(key, start+t), (0, 0, 1920, 1080))
    return f


def focus(f, x, y, r, color=Y):
    # A contrasting rim keeps the pointer legible against any game background.
    f.dot(x, y, BG, r+6, True)
    f.dot(x, y, color, r, True)


# Verified at 60 fps in the DS14/06 recording. Half-open hit intervals, then
# the first absent item frame on the second pass, all relative to each start.
HITS = ((229, 282), (336, 391))
PICKUP = 377
PASS_OFFSET = 720


def hit_number(n):
    return next((j for j, (start, end) in enumerate(HITS, 1) if start <= n < end), 0)


def floor_mark(f, x, y, width, n, pause):
    # Mark the floor, away from the actor. Same camera crop in every replay.
    scale = width / 1392
    hit = hit_number(n)
    if pause or not hit:
        return
    cx = x + round((424 if hit == 1 else 493)*scale)
    dy = y + round(266*scale)
    half = round(66*scale)
    f.line(cx-half, dy, cx+half, dy, Y, 9)
    for px in (cx-half, cx+half):
        f.line(px, dy-16, px, dy, Y, 8)


def attempt(t, grab, pause=False):
    # The running start puts both impacts under "맞고, 또 맞아요".
    # The stacked replay later shows both runs from rest.
    n = min(96 + round(t*60), 449 if pause else 419)
    offset = PASS_OFFSET if pause else 0
    held = n == (449 if pause else 419)
    f = Frame("이번엔 발사를 쉬어 봅니다" if pause else "한 번쯤 기다려 주시겠어요?",
              "Unity  ·  해설용 시연  ·  " + ("정지" if held else "1배속"))
    f.pic(90, 217, 1740, 520, grab("approach", (n+offset)/60), FIELD)
    floor_mark(f, 90, 217, 1740, n, pause)
    if n < 178:
        focus(f, 960, 473, 73)
    if pause and n >= PICKUP:
        focus(f, 960, 473, 82, G)
    if n < 229:
        f.text(960, 812, "왼쪽에서 출발해 가운데 아이템까지", 45, WHITE)
    elif pause and t < 7.5:
        f.text(960, 812, "아이템 획득" if n >= PICKUP else "오른쪽은 대기", 46, G)
    elif not pause and t < 7:
        if hit_number(n):
            label = "첫 번째 피격" if hit_number(n) == 1 else "두 번째 피격"
        else:
            label = "다시 달리기" if n < HITS[-1][0] else "아이템이 남았어요"
        f.text(960, 812, label, 46, Y)
    elif pause:
        f.text(960, 812, "처음 놀러 온 친구라면 다음에 뭘 해 볼까?", 46, G)
    else:
        # Same state, two possible partners. The answer depends on the session.
        focus(f, 960, 473, 73)
        f.text(495, 814, "첫판을 배우는 친구", 46, G)
        if t >= cue("01", 5, .70):
            f.line(960, 780, 960, 850, GRID)
            f.text(1425, 814, "내일 대회에 나갈 친구", 46, Y)
    return f


def sports(t, grab):
    f = fullscreen("02", t, grab)
    if f is not None:
        return f
    f = Frame("상대의 검이 가로라면?", "검술 훈련  ·  두 순간")
    for x, sec, label in [(89, 11.4, "상대는 가로 수비"), (1007, 12.5, "나도 가로로 휘두르기")]:
        f.pic(x, 259, 824, 433, grab("sports", sec), SWORD)
        f.text(x+412, 759, label, 45, Y if sec < 12 else G)
    for color, w in ((BG, 15), (Y, 8)):
        f.line(555, 626, 757, 626, color, w)
    f.arrow(926, 478, 995, 478)
    return f


def climb(t, grab):
    f = fullscreen("03", t, grab)
    if f is not None:
        return f
    f = Frame("절벽 아래에서 어느 방향으로?", "셀레스트  ·  대시 순간")
    f.pic(90, 208, 1080, 648, grab("celeste", 64.65), DASH)
    # Arrow sits beside the blue trail, away from the bird and the ledge.
    f.arrow(230, 676, 439, 467, Y, 10)
    f.text(1260, 362, "대시", 66, Y, "l")
    f.text(1260, 498, "짧은 거리를", 46, WHITE, "l")
    f.text(1260, 581, "빠르게 이동", 46, WHITE, "l")
    return f


def evening(t, grab):
    f = Frame("같이 게임을 좋아해도", "저녁을 보내는 방법")
    f.pic(90, 190, 770, 462, grab("celeste", 64.65), DASH)
    f.pic(1060, 190, 770, 462, grab("sports", 12.5), (399, 143, 1449, 773))
    f.text(475, 720, "혼자 한 번 더", 47, G)
    f.text(1445, 720, "친구와 한 판 더", 47, Y)
    if t >= cue("04", 5, .74):
        f.note("같은 사람도 주말에 조카가 놀러 오면?")
    elif t >= cue("04", 3, .41):
        f.note("산책 중에 잠깐" if t < cue("04", 4, .6) else "퇴근 뒤 고정 멤버와")
    return f


def wonder(t, grab):
    f = fullscreen("05", t, grab)
    if f is not None:
        return f
    f = Frame("다음 차례를 건네는 순간", "가족이 함께 본다면")
    for x, sec, text, color in [(100, 21.9, "익숙한 점프", M), (1000, 26.56, "낯선 긴 코", Y)]:
        crop = AIR if sec < 22 else (586, 0, 1386, 480)
        f.pic(x, 224, 820, 492, grab("wonder", sec), crop)
        f.text(x+410, 789, text, 48, color)
    f.arrow(931, 469, 991, 469)
    return f


def reach(t, grab):
    f = Frame("얼마나 많은 사람이 이 게임을 골랐을까?", "슈퍼 마리오브라더스 원더")
    past = t >= cue("06", 4, .51)
    f.pic(87, 220, 1010, 606, grab("wonder", 26.56 if past else 21.9), AIR)
    if not past:
        f.text(1184, 307, "전 세계 판매량", 46, G, "l")
        if t >= cue("06", 2, .19):
            f.text(1184, 462, "1,344만 장", 88, Y, "l")
        f.text(1184, 617, "2024년 3월기", 43, WHITE, "l")
        f.text(1184, 720, "닌텐도 결산 자료  ·  3쪽", 35, M, "l")
    else:
        f.text(1184, 318, "한 작품을 고른 두 이유", 44, G, "l")
        f.line(1184, 396, 1800, 396, GRID, 4)
        f.text(1184, 507, "알려 주고 싶은 점프", 46, WHITE, "l")
        if t >= cue("06", 6, .81):
            f.text(1184, 651, "궁금해지는 긴 코", 46, Y, "l")
    return f


def branch(f, x, y, x2, y2, color, amount):
    # A single eased fork connects the shared start to two distinct activities.
    prev = (x, y)
    for i in range(1, int(48*clamp(amount))+1):
        r = i/48
        pt = round(x+(x2-x)*r), round(y+(y2-y)*r*r*(3-2*r))
        f.line(*prev, *pt, color, 13)
        prev = pt
    if amount >= 1:
        f.dot(*prev, color, 13)


def tree(t, grab):
    f = Frame("같은 출발, 갈라지는 취향", "두 사람이 자란 과정  ·  예시")
    f.pic(83, 319, 560, 336, grab("wonder", 26.56), AIR)
    f.text(363, 734, "함께 성공한 첫 점프", 44, WHITE)
    if t >= cue("07", 3, .28):
        f.line(648, 485, 884, 485, M, 36)
        f.text(766, 422, "공통 경험", 35, M)
        f.dot(884, 485, WHITE, 17)
    for n, guess, y, color, key, sec, rect, label in [
        (5, .53, 321, G, "sports", 12.5, SWORD, "다 같이 웃는 한 판"),
        (6, .75, 677, Y, "celeste", 64.65, DASH, "내 기록을 줄이는 연습"),
    ]:
        begin = cue("07", n, guess)
        if t >= begin:
            branch(f, 884, 485, 1178, y, color, (t-begin)/.65)
            f.pic(1236, y-140, 460, 242 if key == "sports" else 276, grab(key, sec), rect)
            f.text(1466, y+172, label, 39, color)
    return f


def detail(t, grab):
    f = fullscreen("08", t, grab)
    if f is not None:
        return f
    # Always play the whole second; wait on the arrow until its cue if needed.
    start = max(3.5, min(cue("08", 3, .3), REFERENCE_SECONDS["08"]-6.5))
    if t < start:
        f = Frame("새가 가리킨 방향", "셀레스트  ·  대시 직전")
        f.pic(390, 170, 1140, 684, grab("celeste", 64.25), DASH)
        return f
    if t < start+4:
        f = Frame("한 번의 대시", "셀레스트  ·  0.25배속")
        f.pic(390, 170, 1140, 684, grab("celeste", 64.25+(t-start)*.25), DASH)
        elapsed = t-start
        if .9 < elapsed < 2.8:
            delta = round(234*clamp((elapsed-.9)/.92))
            if delta > 19:
                f.arrow(481, 624, 481+delta, 624-delta, Y, 10)
        return f
    f = Frame("조금 더 일찍 눌렀다면?", "대시 직전부터 착지까지")
    for j, (stamp, caption) in enumerate([(64.25, "절벽 아래"), (64.65, "오른쪽 위로 대시"), (65.2, "착지")]):
        x = 92+j*600
        f.pic(x, 291, 540, 324, grab("celeste", stamp), DASH)
        f.text(x+270, 715, caption, 43, G if j==1 else WHITE)
        if j < 2:
            f.arrow(x+546, 450, x+594, 450, M, 6)
    return f


def niche(t, grab):
    f = Frame("누구에게는 이 한 동작이 저녁의 전부", "틈새시장")
    if t < cue("09", 4, .60):
        f.pic(86, 215, 1020, 612, grab("celeste", 64.65), DASH)
        f.text(1200, 331, "틈새시장", 68, G, "l")
        f.text(1200, 492, "특정한 취향에", 50, WHITE, "l")
        f.text(1200, 576, "집중한 시장", 50, WHITE, "l")
    else:
        f.pic(90, 210, 1740, 520, grab("approach", 3.92), FIELD)
        f.note("누가 내일도 이 게임을 켤까?")
    return f


def compare(t, grab):
    # The readers walk independent portions of one recording on the same tick.
    # First 0.2–7.2 s at 1x. Then replay the two hits and the pickup at 0.5x.
    i = round(60*t)
    replay = max(459, min(round(60*cue("11", 4, .51)), round(60*REFERENCE_SECONDS["11"])-438))
    if i < replay:
        n = min(12+i, 432)
        speed = "1배속" if n < 432 else "결과"
    else:
        n = min(198+(i-replay)//2, 405)
        speed = "0.5배속" if n < 405 else "결과"
    f = Frame("같은 시각, 같은 출발선", "Unity  ·  " + speed)
    top = "발사" if n < 229 else "피격으로 멈춤" if hit_number(n) else "다시 달림"
    bottom = "대기" if n < 60 else "계속 달림"
    if n >= PICKUP:
        top, bottom = "아이템이 남았다", "아이템 획득"
    for y, offset, color, label, detail in [
        (186, 0, Y, "견제 유지", top),
        (534, PASS_OFFSET, G, "발사 중지", bottom),
    ]:
        f.pic(85, y, 1044, 312, grab("approach", (n+offset)/60), FIELD)
        floor_mark(f, 85, y, 1044, n, offset != 0)
        if n >= PICKUP:
            focus(f, 607, y+153, 53, color)
        f.text(1210, y+87, label, 48, color, "l")
        f.text(1210, y+196, detail, 52, WHITE, "l")
    return f


def choice(t, grab):
    f = Frame("다음 한 판에서 무엇을 볼까?", "플레이테스트  ·  가설")
    for j, (stamp, case, rule, measure, color) in enumerate([
        (19.2, "처음 온 친구", "아이템을 써 볼 시간", "한 판 더 하자고 할까?", G),
        (3.92, "연습 상대", "같은 견제 반복", "출발 시점을 바꿀까?", Y),
    ]):
        if j and t < cue("12", 4, .56):
            continue
        y = 206+j*349
        f.pic(90, y, 977, 292, grab("approach", stamp), FIELD)
        f.text(1150, y+43, case, 39, color, "l")
        f.text(1150, y+137, rule, 47, WHITE, "l")
        if t >= cue("12", 3+2*j, .38 if not j else .8):
            f.text(1150, y+237, measure, 45, color, "l")
    return f


def ask(t, grab):
    f = Frame("어제의 한 판을 물어보세요", "플레이어 인터뷰")
    for x, key, sec, crop in [
        (86, "sports", 12.5, (399, 143, 1449, 773)),
        (690, "celeste", 64.65, DASH),
        (1294, "wonder", 26.56, AIR),
    ]:
        f.pic(x, 197, 540, 324, grab(key, sec), crop)
    f.text(960, 628, "어제는 누구랑 무슨 게임을 했어요?", 55, WHITE)
    if t >= cue("13", 3, .38):
        f.text(960, 774, "오늘도 그걸 다시 켠 이유는요?", 54, Y)
    return f


def recap(t, grab):
    n = min(198 + round(t*60)//2, 432)
    f = Frame("우리 게임을 다시 켤 사람", "오늘의 정리  ·  Unity  ·  " + ("0.5배속" if n < 432 else "결과"))
    for x, offset, label, color in [(85, 0, "견제를 연습할 친구", Y), (985, PASS_OFFSET, "첫판을 배우는 친구", G)]:
        f.pic(x, 232, 850, 340, grab("approach", (n+offset)/60), (409, 380, 1449, 796))
        if n >= PICKUP:
            focus(f, x+450, 399, 54, color)
        f.text(x+425, 650, label, 47, color)
    f.note("누구랑, 어떤 순간을 다시 즐기고 싶을까?" if t < cue("14", 3, .68)
           else "다시 하고 싶은 순간부터 정하고 규칙 고르기")
    return f


RENDERERS = (attempt, sports, climb, evening, wonder, reach, tree, detail,
             niche, lambda t, grab: attempt(t, grab, True), compare, choice, ask, recap)


def render(scene, progress, grab):
    duration = REFERENCE_SECONDS[scene]
    t = min(round(progress*duration*60)/60, duration-1/60)
    return RENDERERS[int(scene)-1](t, grab).im
