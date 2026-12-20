"""WE08. Compare what directors notice, then test one framing choice in Unity.

Indices are local 60 Hz image samples. No mock controller response, attack
outcome, or teammate is composited into the commercial or native recordings.
"""
from PIL import Image

from early import BG, G, GRID, M, WHITE, Y, Frame

REFERENCE_SECONDS = dict(zip((f"{i:02d}" for i in range(1, 13)),
                             (22, 21, 17, 19, 18, 20, 16, 22, 15, 17, 20, 10)))
CUE_FRAMES = {}
MIN_ACTION = {"01": 810, "03": 540, "04": 480, "05": 600, "08": 1080,
              "09": 540, "11": 540, "12": 510}
PEN = (360, 162, 1520, 820)
SLOT = (707, 871, 853, 1026)
CAVE = (642, 110, 1794, 722)


def cue(s, n, ratio):
    starts = CUE_FRAMES.get(s, ())
    return starts[n-1] if len(starts) >= n else round(ratio * REFERENCE_SECONDS[s] * 60)


def take_start(s):
    # Intro stills may move, but both real-time game audio intervals must stay intact.
    total = round(REFERENCE_SECONDS[s] * 60)
    if s == "01":
        return min(total - 810, max(0, cue(s, 3, .22) - 103))
    if s == "03":
        return min(total - 540, max(0, cue(s, 2, .13) - 56))
    if s == "05":
        return min(total - 600, max(0, cue(s, 2, .15) - 85))
    if s == "11":
        return min(total - 360, cue(s, 4, .46))
    raise KeyError(s)


def audio_windows(scene):
    # The Slime Rancher 2 playthrough has a separate host. Do not use their voice.
    specs = {"03": ("spellsAudio", 1, 10), "05": ("pikminAudio", 7.5, 15.5)}
    if scene not in specs:
        return ()
    key, a, b = specs[scene]
    start = take_start(scene)
    total = round(REFERENCE_SECONDS[scene] * 60)
    return ((key, start/total, (start + round(60*(b-a)))/total, a, b),)


def plate(src, title, status):
    """Keep the game HUD and reserve space beside it for a detail or a question."""
    f = Frame("", "")
    f.d.rectangle((0, 0, 1919, 889), fill=BG)
    f.im.paste(src.resize((1408, 792), Image.Resampling.BILINEAR), (37, 53))
    f.text(1682, 118, title, 39, G)
    f.text(1682, 185, status, 34, M)
    f.line(1510, 237, 1854, 237, GRID)
    return f


def status(t, duration):
    return "실제 플레이  ·  1배속" if 0 <= t < duration else "정지 화면"


def zoom_slot(f, src, x, y):
    f.pic(x-140, y-148, 280, 297, src, SLOT)


def ranch(grab, i):
    t = i - take_start("01")
    # One cut on "울타리": skip only the approach, keeping both changes at 1x.
    if t >= 430:
        t += 156
    n = 180 + min(809, max(t, 0))
    src = grab("slime", n/60)
    if t < 810:
        f = plate(src, "슬라임 랜처 2", status(t, 810))
        f.text(1682, 334, "첫 번째 칸", 42, Y)
        zoom_slot(f, src, 1682, 557)
        f.text(1682, 778, "같은 화면 확대", 33, M)
        return f.im
    f = Frame("왜 목장에서 총을 쏠까요?", "슬라임 랜처 2  ·  같은 칸 비교")
    for x, time, label in ((88, 6.45, "빨아들이면"), (985, 16., "우리에 풀어 주면")):
        src = grab("slime", time)
        f.pic(x, 197, 846, 476, src, (0, 0, 1920, 1080))
        f.pic(x+146, 688, 164, 174, src, SLOT)
        f.text(x+362, 768, label, 45, G if x == 88 else Y, "l")
    return f.im


def team(grab, i):
    f = Frame("이 장면을 보고 뭘 물어볼까요?", "가상 회의  ·  슬라임 랜처 2")
    for j, (time, text, color) in enumerate(((4.7, "얼마나 멀리 쏠까?", G),
                                              (16, "한 마리만 두면 외로울까?", Y))):
        x = 88 + 896*j
        f.pic(x, 210, 848, 481, grab("slime", time), PEN)
        if i >= cue("02", 5+j, .41+j*.16):
            f.text(x+424, 776, text, 52, color)
    return f.im


def spell(grab, i):
    t = i - take_start("03")
    src = grab("spells", 1 + min(539, max(0, t))/60)
    if t < 540:
        f = plate(src, "고스트와이어 도쿄", status(t, 540))
        for j, (start, text) in enumerate(((0, "조준"), (330, "당기기"), (471, "쥐기"))):
            color = Y if start <= t < (330,471,540)[j] else M
            f.text(1682, 389+j*139, text, 54, color)
        return f.im
    f = Frame("마지막에 손이 어떻게 바뀌었죠?", "고스트와이어 도쿄  ·  정지 확대")
    for x, n, title in ((88, 480, "모으고"), (985, 549, "꽉 쥔다")):
        f.pic(x, 215, 846, 481, grab("spells", n/60), (224, 310, 1520, 1047))
        f.text(x+423, 780, title, 50, Y if x == 985 else G)
    return f.im


def two_ideas(grab, i):
    t = min(179, i//2)
    f = Frame("한 가지만 더 다듬는다면?", "가상 회의  ·  " + ("0.5배속" if i < 360 else "정지"))
    ideas = (("spells", 390, "고스트와이어 도쿄", "주먹을 쥘 때 진동 한 번", G, 3),
             ("slime", 810, "슬라임 랜처 2", "새 친구를 반기는 슬라임", Y, 5))
    for j, (key, start, name, idea, color, turn) in enumerate(ideas):
        x = 88 + 897*j
        n = (549 if not j else 960) if i >= 360 else start + t
        f.text(x+423, 205, name, 38, M)
        f.pic(x, 263, 846, 476, grab(key, n/60), (0, 0, 1920, 1080))
        if i >= cue("04", turn, .26 if not j else .55):
            f.text(x+423, 810, "제안  ·  " + idea, 43, color)
    return f.im


def cave(grab, i):
    t = i - take_start("05")
    if t < 480:
        src = grab("pikmin", 7.5 + max(t, 0)/60)
        f = plate(src, "피크민 4", status(t, 600))
        for j, text in enumerate(("와치", "초록색 원", "작은 잎들")):
            c = Y if j == (0 if t < 141 else 1 if t < 269 else 2) else M
            f.text(1682, 385+j*146, text, 50, c)
        return f.im
    return before_after(grab, i >= cue("05", 6, .75))


def before_after(grab, after):
    f = Frame("작은 피크민은 어디로 갔을까요?", "피크민 4  ·  정지 확대")
    for j, (time, caption, color) in enumerate(((11.5, "입김이 나오기 직전", G),
                                                (12.6, "입김이 뻗는 순간", Y))):
        x = 85 + j*899
        f.pic(x, 251, 850, 452, grab("pikmin", time), CAVE)
        f.text(x+425, 785, caption, 46, color)
        if j == int(after):
            # Source stills (x 1316, y 368) and (x 1278, y 343), mapped from CAVE.
            cx, cy = x+(470 if after else 497), 424 if after else 442
            box = (cx-105, cy-81, cx+105, cy+81)
            f.d.ellipse(box, outline=BG, width=11)
            f.d.ellipse((box[0]+3, box[1]+3, box[2]-3, box[3]-3), outline=color, width=6)
    return f.im


def rewind(grab, i):
    # At 0.5x it takes 96 frames to reach the breath at 12.30 s.
    start = max(0, cue("06", 4, .42)-96)
    if start <= i < start+180:
        f = Frame("작은 피크민을 다시 보세요", "피크민 4  ·  0.5배속 확대")
        src = grab("pikmin", 11.5 + ((i-start)//2)/60)
        f.pic(339, 181, 1242, 660, src, CAVE)
        return f.im
    if i < cue("06", 6, .65):
        return before_after(grab, i >= start+180)
    f = Frame("오른쪽의 작은 잎을 보세요", "피크민 4  ·  같은 위치 확대")
    for j,(t,label,c) in enumerate(((12.3,"입김 앞에 보이던 동료",G),
                                    (12.5,"0.2초 뒤",Y))):
        x=85+j*899
        f.pic(x,230,850,479,grab("pikmin",t),(1030,200,1660,555))
        # Mark the leaf and body, without guessing an attack result.
        cx=x+(612 if not j else 558)
        f.dot(cx,404,BG,79,True)
        f.dot(cx,404,c,72,True)
        f.text(x+425,782,label,46,c)
    return f.im


def scale_tradeoff(grab, i):
    if i >= cue("07", 7, .87):
        return walk(grab, 180, "이번에는 제가 고를게요", "구도 비교  ·  정지")
    f = Frame("어디까지 보여 줘야 할까요?", "피크민 4  ·  같은 장면")
    src = grab("pikmin", 11.5)
    f.pic(90, 226, 884, 497, src, (0, 0, 1920, 1080))
    f.text(532, 798, "주변까지 한눈에", 45, G)
    if i >= cue("07", 2, .2):
        crop=(985,187,1660,619)
        box=tuple(round(90+p*884/1920 if j%2==0 else 226+p*497/1080) for j,p in enumerate(crop))
        f.d.rectangle(box,outline=Y,width=6)
        f.arrow(box[2]+12,(box[1]+box[3])//2,1042,(box[1]+box[3])//2,Y,7)
        f.pic(1054, 226, 776, 497, src, crop)
        f.text(1442, 798, "작은 잎을 크게", 45, Y)
    return f.im


def walk(grab, n, title, rate, *, measure=None):
    f = Frame(title, "Unity  ·  " + rate)
    src = grab("walk", n/60)
    for j, (source_x, label, c) in enumerate(((64, "인물이 가운데", G), (995, "인물이 왼쪽", Y))):
        x = 80 + 900*j
        f.text(x+430, 231, label, 48, c)
        # Same-scale rectangles from the two cameras, no crop into the barrel.
        f.im.paste(src.crop((source_x, 337, source_x+860, 709)), (x, 320))
        pivot = x + (426 if not j else 266)
        if measure == "behind":
            f.line(x+16, 729, pivot-53, 729, c, 8)
            f.line(x+16, 710, x+16, 749, c, 6)
            f.line(pivot-53, 710, pivot-53, 749, c, 6)
            f.text(x+430, 814, ("뒤가 더 넓어요", "뒤가 더 좁아요")[j], 41, c)
        elif measure == "front":
            f.arrow(pivot+64, 753, x+840, 753, c, 7)
            f.text(x+430, 825, ("앞이 더 좁아요", "앞이 더 넓어요")[j], 41, c)
        elif measure == "barrel":
            if j:
                f.d.rectangle((x+735, 459, x+859, 680), outline=Y, width=7)
            f.text(x+430, 789, ("아직 안 보여요", "나무통이 보여요")[j], 46, c)
    return f.im


def walk_repeats(grab, i):
    if i < 1080:
        cycle, n = divmod(i, 360)
        prompt = ("어느 쪽에 나무통이 먼저 보일까요?", "화면 오른쪽 끝을 보세요", "이번에는 등 뒤를 보세요")[cycle]
        return walk(grab, n, prompt, f"1배속  ·  {cycle+1}/3",
                    measure=(None, "front", "behind")[cycle])
    return walk(grab, 180, "앞과 뒤, 어떻게 나눌까요?", "정지 비교", measure="behind")


def walk_again(grab, i):
    if i < 180:
        return walk(grab, 90+i//2, "앞길을 미리 보려면?", "0.5배속", measure="front")
    if i < 240:
        return walk(grab, 180, "같은 순간  ·  출발 3초 뒤", "정지 비교", measure="barrel")
    if i < 420:
        return walk(grab, 180+(i-240)//2, "뒤에 남는 공간은?", "0.5배속", measure="behind")
    return walk(grab, 180, "친구가 뒤따라온다고 상상해 보세요", "정지 비교", measure="behind")


def route_plan(grab, i, final):
    f = Frame("앞길과 친구, 언제 누구를 볼까요?" if final else "카메라를 멋있게 잡아 줘?",
              "가상 기획안  ·  길모퉁이")
    f.text(529, 239, "인물 뒤쪽 여유  ·  Unity", 40, G)
    src = grab("walk", 3)
    f.im.paste(src.crop((64, 337, 924, 709)), (99, 318))
    f.line(115, 733, 464, 733, G, 8)
    f.arrow(465, 733, 117, 733, G, 7)
    f.text(529, 808, "이 공간에 친구가 남는다면?", 39)
    # This drawing is separate from the recording. It illustrates a design request.
    f.line(1041, 589, 1522, 589, GRID, 139)
    f.line(1452, 590, 1452, 202, GRID, 139)
    f.arrow(1100, 589, 1201, 589, M)
    f.arrow(1452, 365, 1452, 234, M)
    if final or i >= cue("10", 3, .28):
        f.dot(1296, 589, Y, 28)
        f.text(1296, 709, "친구", 42, Y)
        f.dot(1452, 450, G, 28)
        f.text(1555, 450, "나", 42, G)
        text = "직선은 앞길, 모퉁이는 친구" if final else "친구를 한 걸음 더 보여 주기"
        if not final and i >= cue("10", 7, .85):
            text = "앞길을 놓치진 않을까?"
        f.text(1430, 810, text, 44, Y)
    return f.im


def back_home(grab, i):
    t = i - take_start("11")
    if t < 0:
        return route_plan(grab, i, True)
    if t >= 360:
        f = Frame("여러분은 어디에 눈이 가셨어요?", "슬라임 랜처 2  ·  우리 안 정지 확대")
        f.pic(325, 154, 1270, 720, grab("slime", 23), PEN)
        return f.im
    f = plate(grab("slime", 18+t/60), "슬라임 랜처 2", "실제 플레이  ·  1배속")
    for y, text in ((409,"한 마리 더"), (471,"찾으러 갈까?"), (636,"여기 더"), (698,"머무를까?")):
        f.text(1682, y, text, 46, Y if y > 600 else WHITE)
    return f.im


def recap(grab, i):
    f = Frame("내가 자꾸 보는 걸 한 문장으로", "오늘의 정리")
    samples = (("slime", 16, PEN, "내가 보는 것"),
               ("pikmin", 11.5, CAVE, "동료가 보는 것"),
               ("walk", 3, (64, 307, 924, 794), "팀에 건넬 말"))
    for j, (k, t, area, label) in enumerate(samples):
        x = 81 + 595*j
        if j and i < cue("12", j+1, j*.22):
            continue
        f.pic(x, 248, 567, 321, grab(k, t), area)
        f.text(x+283, 644, label, 48, (M, G, Y)[j])
    if i >= cue("12", 4, .6):
        f.text(960, 793, "모퉁이에서 친구를 한 걸음만 더 보여 줘.", 59, Y)
    return f.im


def render(scene, progress, grab):
    length = round(REFERENCE_SECONDS[scene] * 60)
    if length < MIN_ACTION.get(scene, 1):
        raise ValueError(("WE08 shot too short", scene, length))
    i = min(length-1, round(progress * length))
    if scene == "06":
        return rewind(grab, i)
    if scene == "10":
        return route_plan(grab, i, False)
    return {"01": ranch, "02": team, "03": spell, "04": two_ideas, "05": cave,
            "07": scale_tradeoff, "08": walk_repeats, "09": walk_again,
            "11": back_home, "12": recap}[scene](grab, i)
