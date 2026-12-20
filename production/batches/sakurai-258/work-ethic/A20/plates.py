"""WE20. The two attempts are uncensored parts of one Unity capture, not survey data."""
from PIL import Image
from early import Frame, BG, WHITE, M, G, Y, R, GRID

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 14)),
                             (20, 23, 22, 21, 17, 20, 19, 22, 19, 24, 20, 23, 10)))
CUE_FRAMES = {}
TAKES = {"01": (4260, 705), "02": (3450, 630), "10": (8880, 780)}
JUMP, BLOCKED, RESET, RETRY, SUCCESS = 166, 267, 301, 424, 600
# Right-hand run. The bottom edge excludes the original control prompt.
LANE = (1050, 314, 1666, 682)
CREDIT = "LongplayArchive"


def cue(scene, n, proportion):
    marks = CUE_FRAMES.get(scene, ())
    return marks[n-1] if len(marks) >= n else round(REFERENCE_SECONDS[scene]*60*proportion)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    start, frames = TAKES[scene]
    return (("target", 0., frames/(REFERENCE_SECONDS[scene]*60), start/60, (start+frames)/60),)


def target(f, grab, t, x, y, w):
    still = grab("target", t)
    f.im.paste(still.resize((w, round(.75*w)), Image.Resampling.BILINEAR), (x, y))


def runner(f, grab, frame, x, y, w):
    src = grab("retry", frame/60)
    f.pic(x, y, w, round(w*368/616), src, LANE)


def game(grab, scene, i):
    start, frames = TAKES[scene]
    if i >= frames:
        return takeaway(grab, scene, i)
    f = Frame("", "")
    f.d.rectangle((0,0,1919,889), fill=BG)
    target(f, grab, (start+i)/60, 66, 44, 1064)
    f.text(1510, 138, "대난투 64", 51, Y)
    f.text(1510, 224, "표적을 부숴라  ·  1배속", 40, M)
    a, b = {"01": ("동키콩", "남은 표적은 몇 개?"),
            "02": ("같은 도전의 시작", "이번엔 시간을 보세요"),
            "10": ("사무스", "어디부터 노릴까?")}[scene]
    f.text(1510, 443, a, 54, G)
    f.text(1510, 546, b, 54, WHITE)
    f.line(1245, 692, 1775, 692)
    f.text(1510, 772, CREDIT, 39, M)
    return f.im


def takeaway(grab, scene, i):
    if scene == "10":
        f = Frame("어디부터 노릴지 내 손으로 찾는 재미", "대난투 64  ·  정지")
        target(f, grab, 154, 90, 192, 848)
        f.text(1404, 328, "남기고 싶은 것", 44, M)
        f.text(1404, 447, "직접 고르는 순서", 56, G)
        if i >= cue(scene, 7, .73):
            f.text(1404, 660, "그럼 무엇을 바꿀까?", 51, Y)
        return f.im
    first = scene == "01"
    f = Frame("성공한 기록만 공유하는 방", "가상 게시판  ·  예시")
    target(f, grab, 82 if first else 62, 98, 197, 840)
    f.text(1401, 293, "내가 올린 글" if first else "같은 기록방의 답글", 43, M)
    f.text(1401, 455, "“이거 너무 쉬운 거 아냐?”", 54, Y)
    if not first and i >= cue("02", 8, .84):
        f.arrow(1401, 523, 1401, 602, G)
        f.text(1401, 704, "“발판 하나 빼도 되겠는데?”", 48, G)
    return f.im


def echo(grab, i):
    f = Frame("돌아온 링크를 눌러 보니", "가상의 대화")
    target(f, grab, 73, 90, 233, 683)
    f.text(1234, 227, "내 글   “여기 너무 쉬운데?”", 48, Y)
    f.arrow(1223, 298, 1223, 365, M)
    f.text(1223, 433, "다른 곳에서 인용", 47)
    f.arrow(1223, 502, 1223, 570, M)
    f.text(1223, 642, "친구가 보낸 링크", 48, G)
    if i >= cue("03", 4, .36):
        f.line(1452, 645, 1696, 645, G, 7)
        f.line(1696, 645, 1696, 227, G, 7)
        f.arrow(1696, 227, 1548, 227, G, 7)
        f.text(1710, 435, "같은 글", 37, G, "l")
    if i >= cue("03", 7, .71):
        f.text(960, 826, "반향실 효과   ·   내 생각이 되돌아오며 확신이 커져요", 44, Y)
    return f.im


def missing(grab, i):
    f = Frame("아직 성공하지 못한 친구는?", "가상 기록방  ·  예시")
    for j, (t, label) in enumerate(((82, "완료한 기록"), (61, "아직 연습 중이라면"))):
        x = 188+j*872
        target(f, grab, t, x, 173, 672)
        f.text(x+336, 730, label, 46, (G,Y)[j])
    if i >= cue("04", 5, .51):
        f.text(960, 832, "성공한 영상만 받으면 두 번째 이야기는 빠져요.", 47)
    return f.im


def run(grab, scene, i):
    excerpt = scene == "05"
    first = RESET if excerpt else 0
    if i >= 660-first and not excerpt:
        return pair(grab, 276, 615, "앞부분을 돌려 보니", "한 녹화  ·  정지",
                    "첫 번째  ·  앞이 막혔어요", "두 번째  ·  보석에 닿았어요")
    n = min(659, first+i)
    f = Frame("보석까지 가는 길, 쉬워 보이나요?" if excerpt else "같은 영상을 처음부터 보면",
              "Unity 시연  ·  "+("정지" if i >= 660-first else "1배속"))
    runner(f, grab, n, 84, 172, 1042)
    if excerpt:
        f.text(1491, 321, "영상을 본 뒤", 42, M)
        f.text(1491, 426, "벽을 더 높일까요?", 56, Y)
        if i >= cue(scene, 7, .81):
            f.line(1225, 637, 1474, 637, R, 17)
            f.line(1474, 637, 1768, 637, G, 17)
            f.text(1348, 717, "빠진 앞부분", 37, R)
            f.text(1624, 717, "방금 본 부분", 37, G)
    else:
        second = n >= RESET
        f.text(1494, 340, "두 번째 시도" if second else "첫 번째 시도", 53, G if second else Y)
        label = ("보석 도착" if n >= SUCCESS else "가까이 가서 점프" if n >= RETRY
                 else "다시 출발" if second else "벽에 막힘" if n >= BLOCKED
                 else "멀리서 점프" if n >= JUMP else "출발 준비")
        f.text(1494, 472, label, 51, WHITE)
        f.line(1214, 645, 1774, 645, GRID, 11)
        f.line(1214, 645, 1214+round(n/659*560), 645, G, 11)
        f.line(1470, 615, 1470, 675, WHITE, 5)
        f.text(1470, 738, "앞서 본 영상의 시작점", 39, M)
    return f.im


def pair(grab, a, b, title, tag, left, right, feet=False):
    f = Frame(title, tag)
    for j, (n, label) in enumerate(((a,left), (b,right))):
        x = 77 + 902*j
        runner(f, grab, n, x, 202, 850)
        color = (Y,G)[j]
        if feet:
            sx = x + round((174 if j==0 else 271)*850/616)
            f.arrow(sx, 755, sx, 685, color, 9)
        f.text(x+425, 813, label, 48, color)
    return f.im


def compare(grab, i):
    if i < 180:
        return pair(grab, 121+i, 301+i, "발을 보세요", "각 시도의 출발 맞춤  ·  1배속",
                    "처음 시도", "두 번째 시도")
    if i < cue("07", 3, .29):
        return pair(grab, 300, 480, "먼저 뛴 쪽은 어디까지 갔을까?", "같은 경과 시간  ·  정지",
                    "벽 바로 앞", "벽 위")
    return pair(grab, JUMP, RETRY, "어디에서 발을 뗐을까?", "각 도약 순간  ·  정지",
                "벽에서 멀리", "벽에 더 가까이", True)



def interpretations(grab, i):
    f = Frame("이 영상의 한 장면만 가져간다면?", "가상의 요약")
    runner(f, grab, 276, 77, 203, 849)
    f.text(501, 788, "“얌얌코딩도 어렵대.”", 45, Y)
    if i >= cue("08", 5, .5):
        runner(f, grab, 615, 980, 203, 849)
        f.text(1404, 788, "“얌얌코딩도 쉽대.”", 45, G)
    return f.im


def selection(grab, i):
    f = Frame("팀으로 전달한 리뷰만 읽는다면?", "가상 리뷰  ·  예시")
    for j, (n, title, note) in enumerate(((RETRY, "“드디어 넘었다!”", "팀에 보낸 글"),
                                          (JUMP, "“왜 실패했는지 모르겠어요.”", "지나친 글"))):
        x = 100 + 913*j
        if j==0 or i >= cue("09", 5, .49):
            runner(f, grab, n, x, 192, 809)
            f.text(x+404, 734, title, 47, WHITE)
            f.text(x+404, 828, note, 43, (G,Y)[j])
    return f.im


def idea(grab, i):
    visible = i >= cue("11", 5, .52)
    f = Frame("다시 뛴다면 어디서 뛸래요?", "영상에 그린 제안" if visible else "첫 시도의 마지막  ·  정지")
    runner(f, grab, 276, 85, 173, 1080)
    f.text(1504, 318, "벽 높이는 그대로", 48, M)
    f.text(1504, 455, "방금 뛴 자리를", 53, WHITE)
    f.text(1504, 540, "보여 준다면?", 53, WHITE)
    if visible:
        # At frame 166 the foot is at x=174 in the extracted lane.
        x = 85 + round(174*1080/616)
        f.line(x-53, 782, x+53, 782, G, 13)
        f.arrow(x, 573, x, 754, G, 9)
        f.text(x, 517, "방금 뛴 곳", 44, G)
    return f.im


def testing(grab, i):
    f = Frame("여기서 ‘다들’은 누구였을까?", "다음 테스트")
    target(f, grab, 82, 153, 177, 693)
    runner(f, grab, 276, 986, 205, 824)
    f.text(500, 761, "기록을 자주 올리는 친구", 44, G)
    f.text(1398, 761, "처음 게임을 켜는 친구", 44, Y)
    if i >= cue("12", 4, .38):
        f.text(960, 841, "각자 플레이를 보고, 다시 시도한 곳과 멈춘 곳을 물어보기", 40)
    return f.im


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene]*60)
    i = min(total-1, round(progress*total))
    if scene in TAKES:
        return game(grab, scene, i)
    if scene in ("05", "06"):
        return run(grab, scene, i)
    if scene == "13":
        return pair(grab, 276, 615, "같은 말이 되돌아올 때, 누구 얘기가 빠졌을까?", "오늘의 정리",
                    "앞에서 막혔던 시도", "기록에 남은 성공")
    return {"03":echo, "04":missing, "07":compare, "08":interpretations,
            "09":selection, "11":idea, "12":testing}[scene](grab, i)
