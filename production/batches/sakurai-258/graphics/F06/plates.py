"""GR06. A five-stop field guide to stage surfaces, with the DS18 pivot test."""
from math import cos, sin, pi

from early import Frame, BG, GRID, M, G, R, Y, WHITE, clamp

REFERENCE_SECONDS = {f"{n:02}": d for n, d in enumerate(
    (22, 33, 26, 29, 26, 26, 30, 27, 24, 28, 23, 24, 26, 24, 24, 30, 10), 1)}
CUE_FRAMES = {}
FULL = (0, 0, 1920, 1080)
SWITCH = "Switch  ·  LongplayArchive"
WII = "Wii U  ·  LongplayArchive"
PROMO = "Switch  ·  Nintendo"
TOUR = (
    ("league", 8.45, "하나 포켓몬리그", "Switch", "불빛과 발판"),
    ("hill", 85.01, "윈디 힐", "Switch", "풍차의 회전축"),
    ("port", 83.51, "마리오 U 월드", "Wii U", "먼저 바뀌는 배경"),
    ("tower", 6.1, "갈치 주차장", "Switch", "꺾이는 길"),
    ("port", 151.01, "해적선", "Wii U", "다가오는 배"),
)


def audio_windows(scene):
    return ()


def cue(s, k, ratio):
    starts = CUE_FRAMES.get(s, ())
    return starts[k-1]/60 if len(starts) >= k else REFERENCE_SECONDS[s]*ratio


def ring(f, x, y, r, col=Y):
    f.dot(x, y, BG, r+4, True)
    f.dot(x, y, col, r, True)


def guide(f, p, q, col=G):
    f.line(*p, *q, BG, 14)
    f.line(*p, *q, col, 7)


def still(f, pic, label, detail, crop=FULL, color=Y):
    f.pic(82, 176, 1216, 684, pic, crop)
    f.text(1570, 380, label, 48, color)
    f.line(1370, 501, 1770, 501)
    f.text(1570, 627, detail, 40)


def play(f, grab, key, start, end, t, prompt):
    if round(t*60) >= round((end-start)*60):
        return False
    still(f, grab(key, start+t), prompt, "기본 속도", color=G)
    x = 1370 + 400*t/(end-start)
    f.line(1370, 501, x, 501, G, 7)
    f.dot(x, 501, G, 10)
    return True


def ship(t, grab):
    f = Frame("오른쪽의 흰 돛이 보이나요?", WII)
    if play(f, grab, "port", 152.4, 157.8, t, "작은 배에 주목"):
        return f
    can_land = t >= cue("01", 3, .38)
    still(f, grab("port", 155.01), "잠깐 서는 곳" if can_land else "올라탈 수 있을까?", "작은 배의 갑판" if can_land else "흰 돛 아래")
    ring(f, 1040, 520, 115)
    if can_land:
        guide(f, (992, 766), (1243, 766))
    if t >= cue("01", 4, .62):
        f.arrow(620, 601, 909, 718, Y, 11)
    return f


def gallery(t, grab, finish=False):
    title = "어디로 뛸지 알려 주는 물건" if finish else "다섯 곳의 발판을 따라가 봅시다"
    f = Frame(title, "LongplayArchive  ·  Nintendo")
    for j, (key, sec, name, platform, hint) in enumerate(TOUR):
        x = 86 + 588*(j%3)
        y = 169 + 359*(j//3)
        f.pic(x, y, 550, 276, grab(key, sec), (0, 40, 1920, 1004))
        f.text(x, y+313, hint if finish else name, 40, WHITE, "l")
        f.text(x+550, y+313, platform, 34, M, "r")
    if finish:
        f.text(1546, 607, "장소의 특징", 47, Y)
        f.arrow(1546, 656, 1546, 724)
        f.text(1546, 788, "다음 행동", 48, G if t>=cue("16", 3, .45) else M)
    else:
        f.text(1546, 554, "얼티밋  ·  추가 콘텐츠 포함", 34, M)
        for k, item in enumerate(("스테이지 115곳", "최대 8명 대전", "목표 60 fps")):
            if t >= cue("02", k+2, .13+.12*k):
                f.text(1546, 634+86*k, item, 45, (Y, G, WHITE)[k])
    return f


def league(t, grab):
    f = Frame("하나 포켓몬리그  ·  계단의 끝을 따라가면", SWITCH)
    if play(f, grab, "league", 7.45, 10.50, t, "먼 곳의 문"):
        return f
    if t < cue("03", 5, .66):
        still(f, grab("league", 8.45), "저 안쪽으로", "지붕과 계단")
        ring(f, 567, 274, 98)
        if t >= cue("03", 3, .37):
            f.arrow(540, 500, 540, 345, Y, 10)
    else:
        still(f, grab("league", 9.4), "바로 발밑에", "가느다란 불빛", (510, 180, 1470, 720), R)
        ring(f, 778, 573, 125, R)
    return f


def landing(t, grab):
    f = Frame("시선은 안으로, 발판은 옆으로", SWITCH)
    if play(f, grab, "league", 10.5, 16.75, t, "피치의 착지"):
        return f
    if t < cue("04", 4, .53):
        still(f, grab("league", 13.5), "위쪽 발판", "피치의 발밑")
        ring(f, 677, 675, 79)
        if t >= cue("04", 3, .33):
            guide(f, (563, 790), (807, 790), R)
    else:
        still(f, grab("league", 8.45), "안으로  ↑", "옆으로  →")
        f.arrow(541, 522, 541, 311, Y, 11)
        if t >= cue("04", 5, .68):
            f.arrow(627, 453, 875, 453, G, 11)
            f.arrow(310, 742, 960, 742, G, 11)
    return f


def hills(t, grab):
    f = Frame("윈디 힐  ·  풀 아래에는 무엇이 보일까요?", SWITCH)
    if play(f, grab, "hill", 82.05, 88.35, t, "커다란 꽃"):
        return f
    if t < cue("05", 3, .36):
        still(f, grab("hill", 82.6), "꽃 아래 경사", "초록색 길")
        ring(f, 688, 401, 84)
    else:
        still(f, grab("hill", 87.01), "두 가지 갈색", "소닉의 언덕" if t >= cue("05", 5, .77) else "어디서 봤을까?", (0, 490, 960, 1030))
        if t >= cue("05", 5, .77):
            guide(f, (123, 411), (686, 411))
            guide(f, (686, 411), (1284, 615))
    return f


def wind(t, grab):
    f = Frame("언덕 오른쪽에 걸린 판을 찾아보세요", SWITCH)
    if play(f, grab, "hill", 88.35, 95.23, t, "오른쪽 날개"):
        return f
    if t < cue("06", 4, .59):
        still(f, grab("hill", 85.01), "나무 날개", "밝은 테두리", (960, 15, 1920, 555))
        ring(f, 588, 525, 160)
    else:
        still(f, grab("hill", 92.51), "풍차가 돈다면", "다음 위치는?")
        ring(f, 978, 293, 119)
        ring(f, 1152, 678, 103, G)
    return f


def pivot(t, grab):
    f = Frame("같은 속도, 다른 회전축", "Unity  ·  회전 실험")
    i = round(t*60)
    if i <= 660:
        f.text(485, 224, "축이 중심에", 46, G)
        f.text(1435, 224, "축이 한쪽에", 46, Y)
        f.pic(93, 285, 1734, 411, grab("pivot", (300+i)/60), (93, 331, 1827, 742))
        f.line(94, 761, 1826, 761, GRID)
        f.dot(94+1732*i/660, 761, G, 12)
        f.note("노랑 십자  ·  회전축             청록 점  ·  물체의 중심             빨간 선  ·  방향")
    elif t < cue("07", 5, .66) or t >= cue("07", 6, .84):
        final = t >= cue("07", 6, .84)
        f.text(485, 224, "축이 중심에", 46, G)
        f.text(1435, 224, "축이 한쪽에", 46, Y)
        stamp = 13.25 if final else 7.75
        f.pic(93, 285, 1734, 411, grab("pivot", stamp), (93, 331, 1827, 742))
        f.note("270°   두 빨간 선 모두 오른쪽을 향합니다." if final else "90°   노란 십자가와 청록 점 사이를 보세요.")
    else:
        for j, (stamp, label) in enumerate(((5, "시작"), (7.75, "아래"), (10.5, "옆"), (13.25, "위"))):
            x = 84 + 444*j
            f.text(x+211, 240, label, 45, G if j%2 else WHITE)
            f.pic(x, 312, 422, 298, grab("pivot", stamp), (1130, 350, 1682, 740))
            f.text(x+211, 697, f"{j*90}°", 41, Y)
        f.note("오른쪽 물체의 중심은 회전축 둘레를 돕니다.")
    return f


def orbit(t, grab):
    f = Frame("축에서 멀어질수록 얼마나 더 갈까요?", "발판 실험  ·  가정")
    turn = max(0, t-cue("08", 2, .2))/11
    theta = pi*2*min(turn, 1)
    for x, r, label in ((495, 188, "축에서 멀리"), (1425, 94, "축 가까이")):
        f.text(x, 219, label, 46)
        y = 506
        f.dot(x, y, GRID, r, True)
        px, py = x+r*cos(theta), y+r*sin(theta)
        f.line(x, y, px, py, M, 9)
        f.dot(x, y, Y, 17)
        f.d.rectangle((px-58, py-13, px+58, py+13), fill=G)
        if turn >= .5:
            f.line(x-r, y, x+r, y, Y, 4)
            f.dot(x-r, y, Y, 10)
            f.dot(x+r, y, Y, 10)
    f.note("같은 시간에 한 바퀴  ·  반지름이 두 배면 지나가는 거리도 두 배" if turn>=1 else "두 발판 모두 한 바퀴에 11초")
    return f


def worlds(t, grab):
    f = Frame("마리오 U 월드  ·  어디부터 바뀔까요?", WII)
    if play(f, grab, "port", 78, 87.75, t, "뒤와 앞을 비교"):
        return f
    switch = cue("09", 4, .62)
    floor = cue("09", 5, .8) + 1.7
    if t < switch:
        still(f, grab("port", 80.1), "연두색 풍경", "아래는 풀밭")
    elif t < floor:
        still(f, grab("port", 83.51), "뒤쪽의 바위", "아래는 아직 풀밭")
    else:
        still(f, grab("port", 86.01), "뒤쪽의 바위", "아래도 돌판")
    return f


def layers(t, grab):
    f = Frame("먼 곳의 풍경과 발밑을 따로 봅시다", WII)
    stage = sum(t>=cue("10", k, p) for k, p in ((3, .29), (4, .53)))
    for j, (stamp, back, floor) in enumerate(((80.1, "언덕", "잔디"), (83.51, "바위", "잔디"), (86.01, "바위", "돌판"))):
        x = 86+590*j
        col = Y if j==stage else M
        f.text(x+277, 226, ("처음", "풍경이 먼저", "발판이 나중에")[j], 43, col)
        f.pic(x, 295, 554, 312, grab("port", stamp), FULL)
        f.line(x, 609, x+554, 609, col, 6)
        f.text(x+277, 690, "배경    "+back, 46, Y if j>0 else WHITE)
        f.text(x+277, 793, "발판    "+floor, 46, G if j<2 else Y)
    return f


def slab(t, grab):
    f = Frame("두 끝의 높이는 어떻게 달라질까요?", WII)
    if play(f, grab, "port", 87.85, 96.1, t, "돌판의 양끝"):
        return f
    for x, stamp, ends, label in ((87, 89.5, (260, 582, 731, 568), "거의 수평"), (990, 94.1, (1244, 577, 1727, 621), "오른쪽으로 기울기")):
        f.pic(x, 203, 842, 474, grab("port", stamp), FULL)
        a, b, c, d = ends
        guide(f, (a, b), (c, d), Y)
        f.dot(a, b, Y)
        f.dot(c, d, Y)
        f.text(x+421, 783, label, 48)
    return f


def ramp(t, grab):
    f = Frame("갈치 주차장  ·  간판과 경사로", PROMO)
    if play(f, grab, "tower", 4.5, 6.15, t, "간판 아래"):
        return f
    if t < cue("12", 3, .38):
        still(f, grab("tower", 5.25), "글자와 철망", "도시의 표식")
        ring(f, 251, 468, 133)
        ring(f, 617, 285, 93)
    else:
        still(f, grab("tower", 6.1), "평지에서", "경사로로")
        guide(f, (297, 771), (559, 781))
        guide(f, (559, 781), (1058, 858))
        if t >= cue("12", 4, .6):
            ring(f, 724, 296, 99)
    return f


def silhouettes(t, grab):
    f = Frame("선만 보고 장소를 맞혀 볼까요?", "관찰한 특징  ·  간단한 도식")
    for j, label in enumerate(("높은 발판", "회전하는 발판", "이어진 경사로", "가운데 기둥")):
        x = 292 + j*440
        col = G if t >= cue("13", j+2, .2+.19*j) else GRID
        if j==0:
            f.line(x-169, 600, x+169, 600, col, 14)
            f.line(x-143, 420, x-21, 420, col, 14)
        elif j==1:
            f.line(x-167, 469, x-33, 578, col, 14)
            f.dot(x+48, 436, col, 92, True)
            f.line(x+48, 436, x+48, 344, col, 8)
            f.line(x, 344, x+96, 344, col, 16)
        elif j==2:
            f.line(x-170, 401, x-70, 401, col, 14)
            f.line(x-70, 401, x+82, 558, col, 14)
            f.line(x+82, 558, x+165, 558, col, 14)
        else:
            f.line(x-148, 604, x+148, 604, col, 14)
            f.line(x, 271, x, 604, col, 11)
            for y in (347, 468):
                f.line(x-60, y, x+60, y, col, 14)
        if col==G:
            f.text(x, 729, label, 43, WHITE)
    return f


def mast(t, grab):
    f = Frame("해적선  ·  흔들리는 물결 위의 발판", WII)
    if play(f, grab, "port", 133.1, 142.9, t, "돛대 한가운데"):
        return f
    if t < max(12.2, cue("14", 4, .57)):
        still(f, grab("port", 137.01), "넓은 갑판", "양쪽 끝의 높이")
        guide(f, (91, 539), (544, 688))
        guide(f, (802, 690), (1031, 636))
    else:
        still(f, grab("port", 147.01), "짧은 발판 두 개", "오른쪽도 보세요")
        guide(f, (549, 359), (753, 359))
        guide(f, (519, 564), (744, 564))
    return f


def sail(t, grab):
    f = Frame("작은 배도 잠깐 무대가 됩니다", WII)
    if play(f, grab, "port", 146, 152.4, t, "흰 돛의 위치"):
        return f
    if t < 8.3:
        still(f, grab("port", 151.01), "작은 흰 돛", "오른쪽 아래")
        ring(f, 1111, 682, 106, Y)
    else:
        still(f, grab("port", 155.01), "잠시 머물까?", "큰 배로 돌아갈까?")
        guide(f, (994, 771), (1253, 771))
        if t >= cue("15", 4, .65):
            f.arrow(892, 664, 613, 596, Y, 12)
        else:
            ring(f, 706, 681, 78, G)
    return f


def recap(t, grab):
    f = Frame("풍경이 다음 발 디딜 곳이 됩니다", "오늘의 정리  ·  LongplayArchive")
    for x, j, caption in ((86, 0, "발밑의 불빛"), (677, 1, "날개의 위치"), (1268, 4, "배가 다가올 때")):
        key, stamp, name, platform, _ = TOUR[j]
        f.text(x+277, 243, name, 42)
        f.pic(x, 313, 554, 312, grab(key, stamp), FULL)
        f.text(x+277, 730, caption, 49, G)
        f.text(x+277, 820, platform, 35, M)
    return f


SHOTS = (ship, gallery, league, landing, hills, wind, pivot, orbit, worlds,
         layers, slab, ramp, silhouettes, mast, sail, None, recap)


def render(scene, progress, grab):
    length = REFERENCE_SECONDS[scene]
    t = min(round(progress*length*60)/60, length-1/60)
    if scene == "16":
        return gallery(t, grab, finish=True).im
    return SHOTS[int(scene)-1](t, grab).im
