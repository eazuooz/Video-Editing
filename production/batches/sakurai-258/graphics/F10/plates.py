"""GR10. Separate the viewer's task from the pixels on screen."""
from early import BG, G, GRID, M, R, WHITE, Y, CaptureFrame as Frame, clamp

REFERENCE_SECONDS = {f"{i:02d}": length for i, length in enumerate(
    (16, 18, 17, 16, 18, 17, 17, 17, 17, 19, 18, 18, 18, 10), 1)}
CUE_FRAMES = {}
PLAY = {
    "01": ("kart", "kart", 43.1, 51.45),
    "02": ("kart", "kart", 6., 8.35),
    "07": ("margit", "margitAudio", .5, 8.2),
    "09": ("kart", "kart", 43.1, 51.45),
}
FULL = (0, 0, 1920, 1080)
LEDGE = (562, 285, 947, 819)
TRACK = "마리오 카트 8 디럭스"
FIGHT = "엘든 링  ·  멀기트"


def cue(s, n, guess):
    offsets = CUE_FRAMES.get(s, ())
    return offsets[n-1]/60 if len(offsets) >= n else REFERENCE_SECONDS[s]*guess


def audio_windows(s):
    if s not in PLAY:
        return ()
    _, key, x, y = PLAY[s]
    span = min(y-x, REFERENCE_SECONDS[s])
    return ((key, 0., span/REFERENCE_SECONDS[s], x, x+span),)


def ring(f, x, y, r, color):
    f.dot(x, y, BG, r+5, True)
    f.dot(x, y, color, r, True)


def full(f, src):
    f.pic(320, 158, 1280, 720, src, FULL)
    return f


def pair(f, grab, entries):
    for col, (key, stamp, title) in enumerate(entries):
        x = 92+896*col
        f.text(x+420, 228, title, 45, (G,Y)[col])
        f.pic(x, 295, 840, 472, grab(key, stamp), FULL)
    return f


def race(s, t, grab):
    aim = s == "01"
    if aim:
        f = full(Frame("이번 커브에서 어느 상자를 노리시겠어요?", TRACK+"  ·  정지"), grab("kart", 47.6))
        if t >= cue("01", 5, .78):
            ring(f, 771, 321, 67, Y)
    else:
        f = Frame("다음 행동을 위해 먼저 볼 곳", "두 장면 비교")
        pair(f, grab, [("margit",3.58,"무기를 쥔 팔"),("kart",47.6,"코너로 이어지는 길")])
        ring(f, 545, 394, 53, G)
        if t >= cue("09", 5, .79):
            ring(f, 1443, 477, 68, Y)
        f.note("그때 가장 놓치기 싫었던 순간은?")
    return f


def stadium(s, t, grab):
    intro = s == "02"
    f = Frame("방금 지나온 같은 건물" if intro else "저 장식을 지우면 무엇이 사라질까?", TRACK)
    left = 6.4 if intro else 6+min(1.18, max(0, t-cue(s,3,.35)))
    right = (46.8+min(.8, max(0, t-cue(s,3,.35))) if intro
             else 46.5+min(2.45, max(0, t-cue(s,4,.56))))
    pair(f, grab, [("kart",left,"경기장에 들어올 때"),("kart",right,"상자를 향해 달릴 때")])
    if intro:
        ring(f, 685, 460, 106, G)
        if right >= 47.59:
            ring(f, 1285, 402, 48, Y)
    elif right >= 48.94:
        ring(f, 1386, 492, 64, Y)
    f.note("왜 달리는 동안에는 놓치기 쉬울까요?" if intro else "장소를 알리는 장식과 방향을 알려 주는 상자")
    return f


def photo(t, grab):
    bend = t >= cue("03", 3, .50)
    f = full(Frame("앞차를 따라잡으려면?" if bend else "기념사진을 한 장 찍는다면?",
                   TRACK+"  ·  같은 프레임"), grab("kart", 47.6))
    if bend:
        ring(f, 900, 432, 75, G)
    elif t >= cue("03", 2, .22):
        ring(f, 771, 321, 67, Y)
    return f


def ledge(f, grab, frame):
    f.pic(168, 172, 500, 694, grab("edge", frame/60), LEDGE)


def geometry(s, t, grab):
    faces = s == "04"
    n = 120
    if faces:
        repeat = max(2.1, min(cue(s,3,.36), REFERENCE_SECONDS[s]-2.2))
        n = min(227, 102+round(60*(t if t < repeat else t-repeat)))
    f = Frame("발판 끝에서 무슨 일이 생겼나요?" if faces else "발밑에 무엇이 닿나요?", "Unity 시연  ·  오른쪽은 원리도")
    ledge(f, grab, n)
    if faces and t < cue(s,4,.56):
        f.text(1230, 317, "출발", 52, G)
        f.arrow(1230, 378, 1230, 465, M)
        f.text(1230, 532, "발판 끝을 지나는 순간", 55, Y)
        f.text(1230, 726, "아래 칸으로 착지", 45)
        return f
    a, b, c, d = (847,490), (1075,337), (1675,337), (1447,490)
    color = G if faces else Y
    if not faces and t >= cue(s,2,.21):
        f.d.polygon((a,d,(1447,623),(847,623)), fill="#563e21",outline=Y,width=5)
        f.d.polygon((c,d,(1447,623),(1675,470)), fill="#352b18",outline=Y,width=5)
    f.d.polygon((a,b,d), fill="#1a483d", outline=color, width=6)
    f.d.polygon((b,c,d), fill="#26594f", outline=color, width=6)
    if faces:
        f.text(1260, 234, "두 삼각형이 만나는 선", 42, G)
        f.line(*b,*d,Y,8)
        f.text(1260, 672, "폴리곤  ·  면을 그리는 다각형", 47)
    else:
        f.text(1260, 234, "보이는 윗면", 43, G)
        if t >= cue(s,2,.21):
            f.text(1260, 715, "받치는 범위  ·  Box Collider", 45, Y)
            if t >= cue(s,4,.57):
                f.text(1260, 823, "이 범위로 물체가 닿는지 확인", 40)
    return f


# Samples from Unity DS08/02 leftY. Same 15-tick step, actual y coordinates.
DROP = ((141,1.399), (156,1.2052), (171,.7), (186,-.1177), (201,-1.2479))


def fall(t, grab):
    n = min(215, 120+round(t*60)//4)
    tag = "아래 칸에 착지" if n >= 202 else "낙하 중" if n >= 141 else "위 칸에 서 있을 때"
    f = Frame("같은 시간 동안 얼마나 떨어질까?", "Unity  ·  "+("0.25배속" if n<215 else "정지"))
    ledge(f, grab, n)
    f.text(1250, 217, "게임 속 0.25초마다 찍은 높이", 44, G)
    f.line(866, 307, 1637, 307, GRID)
    f.line(866, 742, 1637, 742, GRID)
    last = None
    for i, (num, y) in enumerate(DROP):
        if n < num:
            break
        xy = 902+i*171, round(307+(1.4-y)*161)
        if last:
            f.line(*last,*xy,G,6)
            f.dot(*last, G, 12)
        f.dot(*xy, Y, 16)
        last = xy
    f.text(1250, 820, tag, 46, Y)
    return f


def danger(t, grab):
    f = full(Frame("한 번만 더 맞으면 끝이라면?", FIGHT+"  ·  가정"), grab("margit",3.58))
    if t >= cue("07", 4, .65):
        ring(f, 1013, 306, 82, Y)
    return f


def blow(t, grab):
    if t < 8:
        return full(Frame("언제 내려칠까요?", FIGHT+"  ·  0.25배속"), grab("margit",2.94+t/4))
    f = Frame("어느 순간부터 다음 동작을 예상했나요?", FIGHT)
    for j, (title, stamp, color) in enumerate([
            ("다가오기",2.94,M),("팔이 들린 순간",3.58,Y),("내려친 뒤",4.42,G)]):
        x = 90+591*j
        f.text(x+279, 237, title, 43, color)
        f.pic(x,316,558,405,grab("margit",stamp),(476,58,1782,1006))
    ring(f, 922, 384, 50, Y)
    f.note("피할 공간은 어느 쪽에 보이세요?" if t >= cue("08",5,.77) else "같은 공격의 세 순간")
    return f


def capsule(f, grab, x, y, w, falling):
    # The images are two cover drafts made from our own recording.
    h = round(w*.54)
    f.d.rectangle((x,y,x+w,y+h), fill="#101e1b")
    f.d.rectangle((x+w//2,y,x+w,y+h), fill="black")
    crop = (547,288,765,522) if not falling else LEDGE
    thumb = w//2 if not falling else round(h*385/534)
    f.pic(x+w-thumb,y,thumb,h,grab("edge",(178 if falling else 120)/60),crop)
    color = Y if falling else G
    f.line(x,y,x,y+h,color,8)
    f.text(x+w*.26,y+h*.36,"한 칸",round(w*.103),WHITE)
    f.text(x+w*.26,y+h*.64,"아래",round(w*.103),color)
    if falling:
        f.arrow(x+round(w*.63),y+round(h*.37),x+round(w*.63),y+round(h*.78),Y,7)


def listing(t, grab):
    f = Frame("한 번도 해 본 적 없는 게임이라면?", "상점 검색 목록  ·  구성 예시")
    f.text(232,228,"게임 검색",42,G,"l")
    f.line(232,284,1682,284)
    for j in range(2):
        y = 325+j*231
        if j and t < cue("11",3,.48):
            continue
        capsule(f,grab,235,y,352,bool(j))
        f.text(681, y+89, "한 칸 아래", 49, WHITE, "l")
        f.text(1660, y+89, "표지 시안 "+("B" if j else "A"), 38, M,"r")
    f.note("작은 캡슐  ·  상점에서 처음 만나는 그림" if t >= cue("11",3,.48) else "가장 먼저 눈에 들어오는 건?")
    return f


def covers(t, grab):
    f = Frame("어느 쪽을 눌러 보고 싶으세요?", "한 칸 아래  ·  가상 게임 표지")
    for j in range(2):
        x = 96+900*j
        f.text(x+414,224,("인물이 먼저","동작이 먼저")[j],45,(G,Y)[j])
        capsule(f, grab, x,297,828,bool(j))
    if t >= cue("12",4,.66):
        f.note("어떤 게임을 떠올리셨나요?")
    return f


def test(t, grab):
    f = Frame("기대한 재미를 정말 해 봤나요?", "표지와 Unity 시연")
    f.text(547, 239, "표지에서 기대한 일", 46, Y)
    capsule(f,grab,157,322,780,True)
    start = cue("13",2,.22)
    n = min(227, 102+round(max(0,t-start)*60))
    f.pic(1192,176,485,673,grab("edge",n/60),LEDGE)
    if t >= start:
        f.text(547,820,"착지할 곳을 직접 골랐나요?",44)
    return f


def recap(t, grab):
    f = Frame("다음 테스트에서 물어볼 두 가지", "오늘의 정리")
    f.text(508,235,"플레이하기 전",47,Y)
    capsule(f,grab,106,314,804,True)
    f.text(508,823,"무슨 재미를 기대했나요?",42)
    f.text(1405,235,"플레이하는 동안",47,G)
    f.pic(1005,305,800,450,grab("kart",47.6),FULL)
    f.text(1405,823,"어디를 먼저 봤나요?",42)
    return f


def render(scene, progress, grab):
    seconds = REFERENCE_SECONDS[scene]
    t = min(round(progress*seconds*60)/60,seconds-1/60)
    if scene in PLAY:
        key, _, start, end = PLAY[scene]
        if t < end-start:
            label = FIGHT if key == "margit" else TRACK
            title = {"01":"어느 상자를 노리시겠어요?", "02":"경기장에 들어서는 순간",
                     "07":"보스가 먼저 하는 일", "09":"이번에는 왼쪽 위를 따라가 보세요"}[scene]
            return full(Frame(title,label+"  ·  1배속"),grab(key,start+t)).im
    if scene in ("01","09"):
        return race(scene,t,grab).im
    if scene in ("02","10"):
        return stadium(scene,t,grab).im
    if scene in ("04","05"):
        return geometry(scene,t,grab).im
    draw = {"03":photo, "06":fall, "07":danger, "08":blow, "11":listing, "12":covers, "13":test, "14":recap}
    return draw[scene](t,grab).im
