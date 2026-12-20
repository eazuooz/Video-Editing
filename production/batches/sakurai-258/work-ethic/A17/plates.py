"""A17. The two matches illustrate a question. All measurements belong to our Unity trial."""
from PIL import Image
from early import Frame, BG, WHITE, M, G, Y, R, GRID

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (22, 22, 20, 19, 21, 20, 19, 22, 22, 22, 22, 10)))
CUE_FRAMES = {}
TAKES = {"01": ("sf2", 12, 510), "02": ("sf4", 60, 600), "10": ("sf2", 1260, 540)}
MATCH = {"sf2": ("슈퍼 스트리트 파이터 II 터보", "FightSpy"),
         "sf4": ("울트라 스트리트 파이터 IV", "Elijagames8")}
SIDES = ((82, 382, 940, 746), (980, 382, 1838, 746))
FIRST, SECOND, THIRD = 241, 314, 353
ARRIVE_RIGHT, ARRIVE_LEFT = 443, 524


def cue(scene, index, ratio):
    marks = CUE_FRAMES.get(scene, ())
    return marks[index-1] if len(marks) >= index else round(60*REFERENCE_SECONDS[scene]*ratio)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    key, start, span = TAKES[scene]
    return ((key+"Audio", 0., span/(60*REFERENCE_SECONDS[scene]), start/60, (start+span)/60),)


def still(f, src, x, y, w):
    f.pic(x, y, w, round(9*w/16), src, (0, 0, 1920, 1080))


def panel(f, src, side, x, y, w):
    f.pic(x, y, w, round(w*364/858), src, SIDES[side])


def battle(grab, scene, i):
    key, start, length = TAKES[scene]
    if i >= length:
        return reflection(grab, scene, i)
    # The 30 fps recording is held for two output frames per source picture.
    elapsed = i - i%2 if key == "sf4" else i
    src = grab(key, (start+elapsed)/60)
    f = Frame("", "")
    f.d.rectangle((0, 0, 1919, 889), fill=BG)
    f.im.paste(src.resize((1440, 810), Image.Resampling.BILINEAR), (32, 40))
    subtitle = {"01": ("지금", "들어갈까?"), "02": ("언제 거리를", "좁힐까?"),
                "10": ("두 사람의", "간격을 보세요")}[scene]
    name, author = MATCH[key]
    f.text(1690, 123, name.split(" 파이터")[0], 38, M)
    f.text(1690, 186, "파이터"+name.split(" 파이터")[1], 43, Y)
    for j, text in enumerate(subtitle):
        f.text(1690, 416+80*j, text, 48, G if j else WHITE)
    f.line(1510, 668, 1870, 668)
    f.text(1690, 736, "경기  ·  1배속", 39, M)
    f.text(1690, 805, author, 39, M)
    return f.im


def reflection(grab, scene, i):
    if scene == "10":
        f = Frame("두 사람이 거리를 재며 싸운다", "슈퍼 스트리트 파이터 II 터보  ·  정지")
        for j, t in enumerate((21.7, 22.7)):
            x = 78+910*j
            still(f, grab("sf2", t), x, 217, 850)
            f.text(x+425, 754, ("발이 닿기 전", "발끝이 닿을 만큼 가까이")[j], 45, (M,G)[j])
        if i >= cue("10", 7, .74):
            f.text(960, 842, "한 문장을 읽은 팀원들이 같은 순간을 떠올렸을까요?", 41, Y)
        return f.im
    pitch = scene == "01"
    key = "sf2" if pitch else "sf4"
    f = Frame("다음 공격까지 너무 오래 걸려요" if pitch else "쏘는 사람은 빨리 쏘고 싶어요",
              "경기를 보고 떠올린 가상 기획")
    still(f, grab(key, 2.4 if pitch else 3.5), 85, 192, 1032)
    f.text(600, 829, MATCH[key][0]+"  ·  정지", 36, M)
    f.text(1494, 341, "우리 게임이라면?", 44, M)
    if pitch or i < cue("02", 8, .85):
        f.text(1494, 495, "다음 공격을", 56)
        f.text(1494, 593, "더 빠르게?", 61, Y)
    else:
        f.text(1494, 495, "그럼 상대는", 57)
        f.text(1494, 593, "언제 들어가죠?", 57, G)
    return f.im


def promise(grab, i):
    f = Frame("어떤 순간을 우리 게임에 가져올까?", "핵심 콘셉트")
    for j, (key, t) in enumerate((("sf2", 2.4), ("sf4", 3.5))):
        still(f, grab(key, t), 83+535*j, 215, 503)
    f.arrow(1152, 356, 1238, 356, M)
    panel(f, grab("duel", 3), 1, 1264, 243, 563)
    f.text(596, 561, "두 경기에서 눈에 들어온 간격", 40, M)
    f.text(1546, 561, "우리의 실험", 40, G)
    if i >= cue("03", 3, .28):
        f.line(220, 656, 1700, 656, GRID, 4)
        f.text(960, 765, "상대가 헛친 순간, 그 틈을 타고 파고든다.", 65, Y)
    return f.im


def comparison(grab, n, title, tag, mode):
    f = Frame(title, tag)
    src = grab("duel", n/60)
    for j in (0, 1):
        x, color = 75+j*901, (G,Y)[j]
        center = x+419
        label = ("왼쪽", "오른쪽")[j]
        if mode in ("shots", "slow"):
            label += ("  ·  회복 0.3초", "  ·  회복 4초")[j]
        f.text(center, 235, label, 51, color)
        panel(f, src, j, x, 313, 838)
        if mode in ("shots", "slow"):
            count = sum(n >= a for a in ((FIRST,) if j else (FIRST, SECOND, THIRD)))
            for k in range(3):
                f.dot(center-177+66*k, 745, color if k<count else M, 19, k>=count)
            f.text(center+102, 745, f"{count}회 발사", 43, color)
        elif n >= ARRIVE_RIGHT:
            arrived = n >= (ARRIVE_RIGHT if j else ARRIVE_LEFT)
            f.text(center, 753, "접근 완료" if arrived else "아직 이동 중", 48, color if arrived else M)
    if mode == "result":
        gap = (ARRIVE_LEFT-ARRIVE_RIGHT)/60
        f.text(960, 835, f"우리 시연에서 오른쪽이 {gap:.2f}초 먼저 도착했어요.", 41, G)
    if mode == "shots":
        f.text(960, 836, "각자 한 번에 한 발  ·  최대 세 번 발사", 38, M)
    return f.im


def trial(grab, i):
    if i < 660:
        return comparison(grab, i, "양쪽에서 민머리 캐릭터를 따라가 보세요", "Unity 자체 실험  ·  1배속  1/3", "approach")
    return comparison(grab, 450, "어느 쪽이 먼저 가까이 갔을까요?", "같은 시각  ·  정지", "approach")


def fire(grab, i):
    if i < 420:
        return comparison(grab, 180+i, "이번엔 몇 발을 쏘는지 보세요", "Unity 자체 실험  ·  1배속  2/3", "shots")
    return comparison(grab, 378, "회복 시간은 다음 공격까지 기다리는 최소 시간", "조건 비교  ·  정지", "shots")


def closing(grab, i):
    if i < 420:
        return comparison(grab, 180+i, "왼쪽에서 멈칫하는 이유는?", "Unity 자체 실험  ·  1배속  3/3", "approach")
    # Separate the second shot from the third on the cue that describes the hit.
    room = max(0, round(REFERENCE_SECONDS["06"]*60)-690)
    pause = max(0, min(room, cue("06", 6, .61)-536))
    if 504 <= i < 504+pause:
        return comparison(grab, 336, "왼쪽에만 두 번째 탄이 보이죠?", "추가 발사  ·  정지", "slow")
    if i < 600+pause:
        tick = i-420-(pause if i >= 504 else 0)
        n = 294 + tick//2
        title = "왼쪽 두 번째 탄을 따라가 보세요" if n < 352 else "왼쪽은 맞고 멈칫했어요"
        return comparison(grab, n, title, "Unity 자체 실험  ·  0.5배속", "slow")
    end = i >= cue("06", 7, .72)
    return comparison(grab, ARRIVE_LEFT if end else ARRIVE_RIGHT,
                      "결국 둘 다 가까이 갔어요" if end else "오른쪽이 먼저 도착한 순간", "접근 결과  ·  정지", "result" if end else "approach")


def outcomes(grab, i):
    f = Frame("“한 번만 피하면 네 차례야.”", "Unity 자체 실험  ·  동시 비교")
    for j, label in enumerate(("0.3초", "4초")):
        f.text(172, 358+271*j, label, 49, (G,Y)[j])
    focus = 0 if i < cue("07", 3, .31) else 1 if i < cue("07", 5, .60) else 2
    for j, (n, title) in enumerate(((300, "첫발을 피하고"), (378, "추가 공격 비교"), (450, "먼저 다가간 쪽"))):
        x = 317+507*j
        src = grab("duel", n/60)
        f.text(x+233, 190, title, 42, WHITE if j!=focus else Y)
        for row in (0,1):
            panel(f, src, row, x, 246+271*row, 466)
        if j == focus:
            f.d.rectangle((x-7,239,x+473,722), outline=Y, width=5)
    f.text(960, 814, "쏘는 사람이 기다리는 동안, 피한 사람이 파고들어요.", 45, G)
    return f.im


def lost_work(grab, i):
    f = Frame("두 사람을 제자리에 세우면?", "가상의 기획 변경")
    for j, (n, label, cost) in enumerate(((450, "애니메이터", "파고드는 발동작"),
                                          (267, "프로그래머", "거리에 따라 바뀌는 공격"))):
        x = 76 + 902*j
        panel(f, grab("duel", n/60), 1, x, 278, 835)
        f.text(x+418, 213, label, 42, M)
        if i >= cue("08", 4+2*j, .35+.22*j):
            f.text(x+418, 696, cost, 47, (G,Y)[j])
    if i >= cue("08", 7, .74):
        f.text(960, 824, "몇 달간 공들인 작업을 얼마나 살릴 수 있을까요?", 46)
    return f.im


def discovery(grab, i):
    f = Frame("쏜 다음, 저 어깨를 보세요", "Unity  ·  오른쪽 확대"+("  ·  1배속" if i<210 else "  ·  정지"))
    n = min(450, 240+i)
    panel(f, grab("duel", n/60), 1, 82, 250, 1220)
    f.text(692, 830, "첫발을 피한 뒤 좁아진 거리", 43, M)
    if i < 210:
        f.text(1555, 417, "쏘고 난 뒤", 51)
        f.text(1555, 511, "잠깐의 틈", 55, G)
    else:
        f.arrow(149, 474, 297, 445, Y, 9)
        f.text(1570, 336, "다음 연출 제안", 41, M)
        if i >= cue("09", 5, .49):
            f.text(1570, 471, "어깨가 툭", 55, Y)
            f.text(1570, 565, "떨어진다면?", 54, Y)
    return f.im


def playtest(grab, i):
    f = Frame("다음 캐릭터를 만들기 전에", "함께 해 볼 시험")
    pos = min(2, max(0, i//145))
    src = grab("duel", (300, 378, 450)[pos]/60)
    panel(f, src, 1, 89, 255, 1009)
    f.text(592, 762, ("첫발을 피하고", "빈틈을 보고", "가까이 들어갔어요")[pos], 49, G)
    f.text(1480, 269, "지금 들어갈까?", 52, Y)
    f.text(1480, 362, "조금 더 기다릴까?", 51, WHITE)
    if i >= cue("11", 6, .62):
        f.line(1165, 484, 1795, 484)
        f.text(1480, 578, "다음에 바꿔 볼 것", 43, M)
        f.text(1480, 684, "회복 시간과 어깨 동작", 48)
    return f.im


def recap(grab, i):
    f = Frame("한 줄을 적고, 고친 뒤 다시 해 보기", "오늘의 정리")
    for j, (n, label) in enumerate(((300,"첫발을 피한 순간"), (450,"그 틈을 타고 파고든다"))):
        x = 85+921*j
        f.text(x+413, 235, label, 48, (M,G)[j])
        panel(f, grab("duel", n/60), 1, x, 313, 820)
    f.arrow(924, 496, 990, 496, Y, 7)
    f.text(960, 784, "수정한 뒤에도 그 순간이 남아 있나요?", 56, Y)
    return f.im


SCENES = {"03": promise, "04": trial, "05": fire, "06": closing,
          "07": outcomes, "08": lost_work, "09": discovery, "11": playtest, "12": recap}


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene]*60)
    i = min(total-1, round(progress*total))
    if scene in TAKES:
        return battle(grab, scene, i)
    return SCENES[scene](grab, i)
