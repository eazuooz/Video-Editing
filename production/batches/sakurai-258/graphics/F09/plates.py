"""GR09 · Independent style tests and selected commentary footage."""
from math import cos, pi, sin

from early import BG, G, GRID, M, R, WHITE, Y, CaptureFrame as Frame, clamp

REFERENCE_SECONDS = {f"{i:02d}": d for i, d in enumerate(
    (19, 32, 25, 30, 23, 26, 28, 30, 25, 27, 25, 24, 30, 10), 1)}
CUE_FRAMES = {}
CAP = 86.4
ROBOT = 97.8
FEED = "얼티밋  ·  LongplayArchive"
GAME = (0, 0, 1920, 1080)
BLUE = "#86bde2"
SLATE = "#263e40"


def audio_windows(scene):
    return ()


def cue(s, k, ratio):
    starts = CUE_FRAMES.get(s, ())
    return starts[k-1]/60 if len(starts) >= k else REFERENCE_SECONDS[s]*ratio


def meter(f, x, y, width, u, col=G):
    f.line(x, y, x+width, y, GRID, 6)
    x1 = x + width*clamp(u)
    f.line(x, y, x1, y, col, 7)
    f.dot(x1, y, col, 11)


def ring(f, x, y, r, col=Y):
    f.dot(x, y, BG, r+4, True)
    f.dot(x, y, col, r, True)


def pair(f, grab):
    f.pic(86, 186, 644, 636, grab("fight", CAP), (0, 103, 741, 835))
    f.pic(762, 186, 1072, 636, grab("fight", ROBOT), (204, 315, 1164, 885))


def feed(f, grab, stamp, prompt, u):
    f.pic(86, 181, 1200, 675, grab("fight", stamp), GAME)
    f.text(1564, 376, prompt, 45, Y)
    meter(f, 1365, 504, 406, u)
    f.text(1564, 615, "기본 속도", 40, M)


def open_fight(t, grab):
    f = Frame("빨간 모자와 금속 로봇이 한 무대에?", FEED)
    if t < 5:
        feed(f, grab, 102.05+t, "두 선수를 보세요", t/5)
    else:
        pair(f, grab)
        ring(f, 284, 345, 150)
        if t >= cue("01", 3, .39):
            ring(f, 1051, 612, 85, G)
            ring(f, 1552, 252, 61, G)
            ring(f, 1752, 311, 65, G)
    return f


def lineup(t, grab):
    f = Frame("둘을 따로 보면 무엇이 먼저 보이나요?", FEED)
    if t < cue("02", 4, .63):
        pair(f, grab)
        f.text(412, 855, "부드러운 곡선", 35, Y)
        f.text(1296, 855, "금속 관절과 전선", 35, G)
    else:
        f.pic(87, 209, 605, 600, grab("fight", CAP), (0, 113, 737, 844))
        f.pic(738, 211, 1095, 410, grab("fight", CAP), (370, 647, 704, 772))
        ring(f, 511, 697, 78)
        f.text(1286, 729, "멜빵바지의 천 느낌", 48, Y)
        if t >= cue("02", 5, .82):
            f.text(1286, 825, "색     ·     질감     ·     비율     ·     장비     ·     표정", 37)
    return f


def red_cap(t, grab):
    f = Frame("1. 색  ·  같은 모자에서 뽑은 두 가지 빨강", FEED)
    f.pic(86, 183, 1030, 640, grab("fight", CAP), (0, 102, 531, 432))
    for j, (x, y, rgb, label) in enumerate(((86, 168, (249,103,102), "밝은 쪽"),
                                           (297, 300, (152,33,22), "챙과 만나는 쪽"))):
        if t < cue("03", j+2, (.17,.36)[j]):
            continue
        ring(f, 86+1030*x/531, 183+640*(y-102)/330, 39, WHITE)
        top = 216 + 299*j
        f.d.rectangle((1210, top, 1385, top+171), fill=rgb)
        f.text(1610, top+41, label, 42)
        f.text(1610, top+136, "  ".join(map(str,rgb)), 42, M)
    if t >= cue("03", 4, .57):
        f.text(1510, 797, "화면에서 잰 RGB  ·  9×9 중앙값", 33, M)
    return f


def red_channel(t, grab):
    f = Frame("빨강을 40만큼 더하면?", "8비트 표시 예제  ·  가정")
    for j, n in enumerate((255,210)):
        x = 105 + 923*j
        col = (Y,G)[j]
        start = cue("04", j+3, (.34,.51)[j])
        value = min(255, n+round(40*clamp((t-start)/1.2)))
        f.text(x+384, 229, ("이미 상한", "밝아질 여유")[j], 47, col)
        for dx, v in ((0,n), (449,value)):
            f.d.rectangle((x+dx,325,x+dx+314,506), fill=(v,72,67))
            f.text(x+dx+157, 579, str(v), 57)
        f.arrow(x+339, 416, x+424, 416, col)
        if t >= start:
            f.text(x+387, 359, "+40", 34, col)
        meter(f, x, 682, 763, value/255, col)
        f.text(x, 735, "0", 34, M)
        f.text(x+763, 735, "255", 34, M)
    f.note("원색을 조금 누그러뜨리면 밝기 차이를 줄 여유가 생깁니다." if t>=cue("04",5,.69) else "여기서는 빨강 채널만 올립니다.")
    return f


def tactile(t, grab):
    f = Frame("2. 질감  ·  얼굴을 가려도 알아볼까요?", "얼티밋  ·  Nintendo")
    crops = ((264, 70, 1670, 1020), (300, 60, 1706, 1010))
    if t >= cue("05", 4, .57):
        crops = ((584, 472, 1049, 786), (423, 279, 818, 546))
    for j, (key, stamp, label) in enumerate((("tie", 3.6, "동키콩  ·  털"),
                                               ("crown", 3.1+t if t<2.15 else 5.01, "킹크루루  ·  비늘"))):
        x = 86+895*j
        f.pic(x, 217, 850, 574, grab(key, stamp), crops[j])
        f.text(x+425, 837, label, 39, (Y,G)[j])
    return f


def fabric(t, grab):
    f = Frame("같은 몸, 같은 동작, 다른 재질", "Unreal Engine  ·  두 녹화 비교")
    playing = t < 10
    near = not playing and t < max(12, cue("06", 5, .8))
    for j, (key, label) in enumerate((("solid","단색 재질"), ("surface","복장의 재질"))):
        x = 84+896*j
        shot = grab(key, t if playing else 8.4)
        f.text(x+428, 211, label, 44, (Y,G)[j])
        if playing:
            f.pic(x, 263, 856, 525, shot, (275, 165, 1645, 1005))
        elif near:
            f.pic(x, 263, 856, 525, shot, (689, 266, 1231, 598))
            ring(f, x+425, 494, 66, (Y,G)[j])
        else:
            f.pic(x, 285, 856, 482, shot, GAME)
    if playing:
        meter(f, 86, 845, 1746, t/10)
    else:
        f.text(960, 836, "가슴 앞의 같은 지점" if near else "한 발 물러나서 다시 비교해 보세요.", 38)
    return f


def density(t, grab):
    f = Frame("어디까지 자세히 그려야 할까요?", "천의 결  ·  도식과 Unreal 시연")
    reduce = t >= cue("07",4,.48)
    for j, key in enumerate(("solid","surface")):
        x = 88 + 902*j
        if reduce:
            f.pic(x, 225, 838, 471, grab(key,2.5), GAME)
            f.text(x+419, 754, ("단색 재질","복장의 재질")[j], 42, (Y,G)[j])
        else:
            strength = clamp((t-cue("07",j+1,.22*j))/2)
            delta = round((0,63)[j]*(1-strength)+strength*23)
            f.d.rectangle((x,239,x+838,639), fill=(49,92,127))
            col = (49+delta,92+delta,127+delta)
            for u in range(0,839,18):
                f.line(x+u,240,x+u,638,col,5)
            for v in range(0,400,16):
                f.line(x,239+v,x+838,239+v,col,4)
            f.text(x+419, 737, ("밋밋한 쪽에 더하기","복잡한 쪽에서 덜기")[j], 44, (Y,G)[j])
    if reduce:
        f.note("무늬와 팔의 방향, 어느 쪽을 먼저 읽게 되나요?")
    return f


def mannequin(f, x, heads, color):
    # Dimensions are for this measuring diagram alone.
    top = 226
    unit = 480/heads
    neck = top + unit
    hip = top + 256
    f.d.ellipse((x-unit*.40, top, x+unit*.40, neck), fill=color)
    f.d.polygon([(x-63, neck+11),(x+63, neck+11),(x+43, hip),(x-43, hip)], fill=SLATE)
    for sign in (-1,1):
        f.line(x+sign*69, neck+17, x+sign*86, hip+62, M, 24)
        f.line(x+sign*27, hip-9, x+sign*42, top+462, M, 35)
        f.line(x+sign*24, top+470, x+sign*70, top+470, M, 20)
    f.line(x+181,top,x+181,top+480,GRID)
    for i in range(heads+1):
        f.line(x+148,top+i*unit,x+212,top+i*unit,color)
    f.text(x+77, 766, f"{heads}등신", 43, color)


def scale(t, grab):
    f = Frame("3. 비율  ·  키가 같은 두 사람", "등신 비교  ·  가상의 수치")
    f.line(140, 219, 1775, 219)
    f.line(140, 712, 1775, 712)
    mannequin(f, 454, 6, Y)
    mannequin(f, 1300, 8, G)
    if t>=cue("08",3,.29):
        f.text(960, 350, "머리 길이", 40)
        f.text(960, 446, "80   /   60", 55)
        f.text(960, 532, "같은 키 480 px", 36, M)
    if t>=cue("08",5,.6):
        f.text(960, 847, "베요네타  ·  대난투에 맞춘 체형 조정 사례", 37, M)
    return f


def robot(t, grab):
    f = Frame("4. 장비  ·  로봇의 어떤 부품이 보이나요?", FEED)
    if t < 9.5:
        f.pic(88, 186, 1150, 656, grab("fight", ROBOT), (176, 315, 1176, 886))
        f.text(1538, 342, "두 개의 렌즈", 44, Y)
        ring(f, 935, 250, 61)
        ring(f, 1138, 311, 66)
        if t >= cue("09",3,.3):
            ring(f, 440, 638, 92, G)
            f.text(1538, 604, "관절과 전선", 44, G)
    elif t < 14.6:
        feed(f, grab, 107.1+t-9.5, "대전 화면으로", (t-9.5)/5.1)
    else:
        f.pic(88, 186, 1142, 642, grab("fight", 124.4), GAME)
        f.text(1540, 475, "뻗은 팔의 방향", 44, Y)
        f.arrow(797, 355, 638, 355, Y, 9)
    return f


def gear(t, grab):
    f = Frame("어디에 쓰는 장비일까요?", "장비의 기능  ·  설명용 단면")
    f.text(469, 235, "우주복", 45, Y)
    f.text(1406, 235, "눈길을 걷는 신발", 45, G)
    f.d.ellipse((298, 320, 640, 652), fill=SLATE, outline=M, width=9)
    f.d.rounded_rectangle((323, 382, 615, 506), radius=59, fill=BG, outline=Y, width=8)
    f.d.rounded_rectangle((311, 566, 627, 640), radius=25, fill=SLATE, outline=Y, width=8)
    f.text(469, 738, "목둘레의 연결부", 39)
    f.d.polygon([(1150,332),(1370,332),(1455,494),(1640,532),(1671,580),(1144,580)], fill=SLATE)
    f.line(1141, 586, 1675, 586, G, 22)
    if t>=cue("10",4,.5):
        for x in range(1170,1651,80):
            f.d.polygon([(x-19,597),(x+19,597),(x,644)],fill=G)
        for x in (1192,1320,1507,1527,1616):
            f.dot(x,621,WHITE,14)
        f.text(1406, 738, "돌기와 눈의 흔적", 39)
    f.text(960, 839, "어디에서 살아왔는지 짐작하게 해 주는 작은 단서", 37, M)
    return f


def eyelid(f, x, closed, lid):
    y = 485
    # The pupil on the left narrows. A lid covers both iris and sclera on the right.
    f.d.ellipse((x-208,y-142,x+208,y+142), fill=WHITE)
    h = 110 if lid else max(4, 110*(1-closed))
    f.d.ellipse((x-84,y-h,x+84,y+h), fill=BG)
    if lid and closed > 0:
        bottom = y - 143 + 287*closed
        f.d.rectangle((x-209,y-144,x+209,bottom),fill=BG)
        span = 208*(max(0,1-((bottom-y)/143)**2)**.5)
        if closed>.9:
            span=max(span,151)
        f.line(x-span, bottom, x+span, bottom, G, 9)


def eyes(t, grab):
    f = Frame("5. 표정  ·  눈을 감는 두 가지 방법", "표현의 차이  ·  도식")
    for j, x in enumerate((496, 1424)):
        f.text(x, 225, ("눈동자만 가늘게","눈꺼풀로 가리기")[j], 45, (Y,G)[j])
        begin = cue("11", j+2, (.17,.34)[j])
        amount = clamp((t-begin)/1.1)
        if t > cue("11", 4, .56):
            elapsed = t-cue("11",4,.56)
            amount = .5+.5*cos(pi*min(elapsed,6)/1.5)
        eyelid(f, x, amount, j==1)
        f.text(x, 770, ("흰 부분은 보인다","흰 부분도 닫힌다")[j], 41)
    return f


def grin(t, grab):
    f = Frame("주먹이 올라가면 표정은 어떻게 바뀔까요?", "얼티밋  ·  Nintendo")
    first = round(60*min(REFERENCE_SECONDS["12"]-1.8, max(7, cue("12",5,.78))))/60
    if first <= t < first+1.75:
        f.pic(91, 174, 1216, 684, grab("tie", 2.2+t-first), GAME)
        f.text(1576, 439, "주먹과 입", 48, Y)
        f.text(1576, 585, "기본 속도", 38, M)
    else:
        for x, stamp, crop, label in ((85, 2.35, (421,39,1601,893), "다문 입"),
                                       (989, 3.6, (456,8,1636,862), "드러난 이")):
            f.pic(x, 186, 842, 610, grab("tie",stamp), crop)
            f.text(x+421, 841, label, 40)
        if t>=cue("12",3,.4):
            ring(f, 1536, 516, 119)
    return f


def hit(t, grab):
    f = Frame("다시 대전으로  ·  언제 부딪혔을까요?", FEED)
    if t<5:
        feed(f, grab, 113.5+t, "번쩍이는 곳", t/5)
    else:
        for x, stamp, label in ((86,116.2,"닿기 직전"),(989,116.4,"효과가 보일 때")):
            f.pic(x, 193, 842, 474, grab("fight",stamp), GAME)
            f.text(x+421, 718, label, 41)
        if t>=cue("13",3,.41):
            delayed = cue("13",4,.59) <= t < cue("13",5,.83)
            f.text(165, 826, "빛  |", 38, Y)
            f.text(352, 826, "소리  ●", 38, G)
            f.line(1100, 826, 1828, 826, GRID, 6)
            f.line(1386, 791, 1386, 859, Y, 7)
            f.dot(1707 if delayed else 1386, 826, G, 16)
            f.text(770, 826, "가정  ·  소리만 늦춘다면?" if delayed else "가정  ·  빛과 소리가 동시에", 37)
    return f


def recap(t, grab):
    f = Frame("서로 다른 개성을 같은 무대에", "오늘의 정리  ·  LongplayArchive")
    f.pic(86, 180, 1184, 666, grab("fight",120.2+t if t<4.95 else 102.4), GAME)
    for j, title in enumerate(("색", "질감", "몸의 비율", "장비", "표정")):
        y = 282+114*j
        f.text(1404, y, str(j+1), 42, G if t>j*.72 else M)
        f.text(1493, y, title, 48, WHITE, "l")
    return f


SHOTS = (open_fight, lineup, red_cap, red_channel, tactile, fabric, density,
         scale, robot, gear, eyes, grin, hit, recap)


def render(scene, progress, grab):
    length = REFERENCE_SECONDS[scene]
    t = min(round(progress*length*60)/60, length-1/60)
    return SHOTS[int(scene)-1](t, grab).im
