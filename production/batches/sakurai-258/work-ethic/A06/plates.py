"""WE06. Keep the proposed game and the two credited gameplay clips separate.

Needs the real RiverChoice capture under media['river'] (1620 frames, 1080p60).
Numbers below are zero-based local frames. The clock binds the VO cue starts.
"""
from PIL import Image

from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 13)),
                             (14, 17, 13, 17, 16, 20, 16, 16, 18, 15, 16, 10)))
CUE_FRAMES = {}
WATER = (88, 155, 1832, 629)
NET = (128, 182, 562, 596)
HOLD, WIN, LOSS = 930, 1234, 1534


def audio_windows(scene):
    # The longplay, commentary, and silent test recordings do not supply audio.
    return ()


def cue(scene, number, position):
    starts = CUE_FRAMES.get(scene, ())
    if len(starts) >= number:
        return starts[number - 1]
    return round(position * REFERENCE_SECONDS[scene] * 60)


def slide(i, start, frames=30):
    u = clamp((i - start) / frames)
    return u * u * (3 - 2 * u)


def native(grab, n):
    if not 0 <= n < 1620:
        raise ValueError(f"RiverChoice frame {n}")
    return grab("river", n / 60)


def full_river(grab, n):
    im = Image.new("RGB", (1920, 1080), BG)
    im.paste(native(grab, n).crop((0, 0, 1920, 890)))
    return im


def net(f, grab, n, x, y, w=318):
    h = round(w * 414 / 434)
    f.pic(x - w // 2, y - h // 2, w, h, native(grab, n), NET)


def gameplay(grab, game, n, speed, label=""):
    # Preserve the facecam, credit, HUD and the full 16:9 view.
    f = Frame("", "")
    f.d.rectangle((0, 0, 1919, 889), fill=BG)
    f.im.paste(grab(game, n / 60).resize((1568, 882), Image.Resampling.BILINEAR),
               (176, 4))
    fish = game == "fish"
    for j, part in enumerate(("모여봐요", "동물의 숲") if fish else ("몬스터", "헌터", "월드")):
        f.text(88, 95 + 48 * j, part, 33, Y)
    f.text(88, 808, "Longplay" if fish else "Annex", 27, M)
    if fish:
        f.text(88, 844, "Archive", 27, M)
    f.text(1832, 104, speed, 32, G)
    if label:
        for j, row in enumerate(label.splitlines()):
            f.text(1832, 437 + 51*j, row, 33, Y)
    return f.im


def branch(f, x, y, span, left=True, right=True):
    f.dot(x, y, WHITE, 9)
    for sign, text, color, visible in ((-1, "어망에 보관", G, left),
                                       (1, "미끼로 사용", Y, right)):
        if visible:
            f.arrow(x + sign * 14, y + 4, x + sign * span, y + 72, color, 6)
            f.text(x + sign * span, y + 131, text, 49, color)


def outcomes(f, grab, keep=True, success=True, fail=True):
    for x, n, label, color, show in ((442, HOLD, "한 마리  ·  1점", G, keep),
                                     (1172, WIN, "성공  ·  3점", Y, success),
                                     (1608, LOSS, "실패  ·  0점", R, fail)):
        if show:
            net(f, grab, n, x, 631, 273)
            f.text(x, 817, label, 43, color)


def proposal(grab, i):
    f = Frame("잡은 한 마리, 그냥 가져갈까요?", "우리 낚시 게임  ·  기획안")
    keep = i >= cue("02", 2, .19)
    bait = i >= cue("02", 3, .37)
    miss = i >= cue("02", 4, .57)
    net(f, grab, HOLD, 916, 222, 145)
    branch(f, 916, 311, 474, keep, bait)
    if keep:
        net(f, grab, HOLD, 442, 631, 273)
        f.text(442, 817, "그대로 1점", 43, G)
    if bait:
        begin = cue("02", 3, .37)
        # Show the cast before revealing the second possible outcome.
        elapsed = i - begin
        if elapsed < 80 and not miss:
            f.pic(991, 536, 798, 217, native(grab, 1110 + elapsed), WATER)
        else:
            outcomes(f, grab, keep=False, fail=miss)
    return f.im


def notebook(grab, i):
    empty = i >= cue("03", 4, .48)
    paper = i >= cue("03", 6, .79)
    f = Frame("왜 이 생각에 신이 났을까?", "첫 문장" if paper else "어젯밤  ·  메모")
    f.d.rounded_rectangle((170, 197, 652, 838), radius=52, outline=M, width=5)
    f.line(359, 235, 465, 235, M, 8)
    f.text(411, 375, "낚시 게임", 58)
    for y in range(445, 765, 95):
        f.line(225, y, 597, y, GRID, 3)
    if paper:
        f.d.rectangle((804, 197, 1803, 838), outline=G, width=4)
        f.arrow(676, 517, 780, 517, G)
    if empty:
        net(f, grab, HOLD, 1038, 400, 254)
        net(f, grab, LOSS, 1568, 400, 254)
        f.arrow(1195, 400, 1411, 400, Y)
        f.text(1038, 593, "잡은 한 마리", 42, G)
        f.text(1568, 593, "빈 어망", 42, R)
        f.text(1303, 757, "놓치면 이 한 마리도 잃는다.", 46, R)
    else:
        net(f, grab, HOLD, 1303, 368, 270)
        branch(f, 1303, 520, 233)
    return f.im


def notes(grab, i):
    final = i >= cue("04", 6, .74)
    f = Frame("무엇을 먼저 보여 줄까?" if not final else "기획안 첫 장", "메모 정리")
    if final:
        net(f, grab, HOLD, 482, 520, 525)
        f.text(1253, 514, "이 한 마리를 걸겠어요?", 75, WHITE)
        return f.im
    grouped = i >= cue("04", 3, .3)
    if grouped:
        for y, title in ((337, "무엇을 고르나?"), (699, "그 뒤에는?")):
            f.text(113, y, title, 51, M, "l")
    for j, (text, target, color) in enumerate((("어망에 넣기", (898, 337), G),
                                              ("미끼로 쓰기", (1493, 337), Y),
                                              ("놓치면 빈손", (1493, 699), R))):
        begin = cue("04", 4 if j < 2 else 5, .46 if j < 2 else .61)
        # Clear the bottom row before the bait note moves above the loss.
        vertical = slide(i, begin, 18)
        across = slide(i, begin + 18, 19)
        x = round((1 - across) * (711 + j * 436) + across * target[0])
        y = round((1 - vertical) * 519 + vertical * target[1])
        if j == 2 and i >= begin + 37:
            f.arrow(1493, 446, 1493, 590, R, 7)
        f.d.rectangle((x-191, y-87, x+191, y+87), fill=GRID)
        f.line(x-191, y-87, x+191, y-87, color, 7)
        f.text(x, y, text, 44, color)
    return f.im


def appendix(grab, i):
    clear = cue("05", 6, .76)
    f = Frame("이 한 마리를 걸겠어요?", "첫 장과 부록")
    net(f, grab, HOLD, 747, 391, 391)
    branch(f, 747, 617, 314)
    if i >= clear:
        f.text(1570, 239, "부록", 51, M)
    for j, (label, start) in enumerate((("바다의 세계관", cue("05", 2, .12)),
                                        ("시장 조사", cue("05", 3, .27)),
                                        ("수족관 대안", cue("05", 4, .42)))):
        if i < start:
            continue
        u = slide(i, clear + 8 * j, 35)
        x = round(510 + 195*j + u * (1060 - 195*j))
        y = round(340 + j * 125 + u * (32 + j * 24))
        f.d.rectangle((x-220, y-56, x+220, y+56), fill=GRID, outline=M, width=2)
        f.text(x, y, label, 46)
    return f.im


def page_turn(grab, i, total):
    start = min(total - 360, max(cue("06", 3, .25) + 60, cue("06", 5, .49) - 90))
    if start <= i < start + 300:
        return full_river(grab, 1320 + i - start)
    if i >= start + 300:
        f = Frame("두 번째 장  ·  놓치면 빈손", "우리 낚시 게임")
        net(f, grab, HOLD, 480, 462, 444)
        net(f, grab, LOSS, 1440, 462, 444)
        f.arrow(781, 462, 1139, 462, Y)
        f.text(480, 773, "잡은 물고기", 53, G)
        f.text(1440, 773, "빈 어망  ·  0점", 53, R)
        return f.im
    if i < cue("06", 2, .14):
        f = Frame("선택과 결과를 한 장에 담으면?", "우리 낚시 게임")
        branch(f, 916, 211, 474)
        f.line(442, 389, 442, 462, G, 5)
        for x in (1172, 1608):
            f.line(1390, 389, x, 462, Y, 5)
        outcomes(f, grab)
    else:
        f = Frame("첫 번째 장  ·  이 한 마리를 걸겠어요?", "우리 낚시 게임")
        net(f, grab, HOLD, 960, 376, 405)
        branch(f, 960, 631, 440)
    return f.im


def hunt(grab, i, total):
    start = min(cue("07", 3, .36), total - 618)
    if i >= start:
        n = i - start
        if n < 618:
            summary = "사냥\n↓\n장비 제작" if cue("07", 4, .55) <= i < cue("07", 5, .79) else ""
            return gameplay(grab, "lance", 480 + n, "1배속", summary)
        return gameplay(grab, "lance", 1097, "정지", "기억나요?")
    f = Frame("어떤 선택을 경험하게 할까?", "첫 제안")
    amount = slide(i, start // 3, max(20, start // 3))
    for j, (n, label) in enumerate(((LOSS, "둘째 장  ·  결과"), (HOLD, "첫 장  ·  선택"))):
        x = round(960 + (1 - 2*j) * (390 - 360*amount))
        y = round(512 - (1 - 2*j) * 21*amount)
        f.d.rectangle((x-302, y-276, x+302, y+276), fill=BG, outline=GRID, width=6)
        net(f, grab, n, x, y - 66, 370)
        f.text(x, y + 187, "첫 제안" if j and amount > .89 else label, 46, G if j else Y)
    return f.im


def lance_replay(grab, i):
    if i < 228:
        return gameplay(grab, "lance", 42 + i, "1배속")
    if i < 684:
        return gameplay(grab, "lance", 42 + (i - 228) // 2, "0.5배속", "다시 보기")
    f = Frame("어느 순간에 찌를까요?", "몬스터 헌터 월드  ·  Annex  ·  정지 비교")
    for x, shot, text, color, px, py, radius in (
            (90, 127, "방패를 보세요", G, 789, 746, 74),
            (990, 171, "랜스 끝을 보세요", Y, 511, 660, 44)):
        f.text(x+420, 236, text, 49, color)
        f.im.paste(grab("lance", shot/60).resize((840, 473), Image.Resampling.LANCZOS), (x, 291))
        cx, cy = x + round(px*840/1920), 291 + round(py*473/1080)
        f.dot(cx, cy, BG, radius+3, True)
        f.dot(cx, cy, color, radius, True)
    f.note("조금 더 버틸까, 지금 찌를까?")
    return f.im


def compare(grab, i, total):
    # Look for the silhouette before trying either version. Keep both full passes.
    lead = 90 if total >= 960 else 0
    if i < lead:
        f = Frame("물속에 무엇이 지나가나요?", "우리 낚시 게임  ·  관찰")
        f.pic(88, 205, 1744, 474, native(grab, 414+i), WATER)
        f.text(960, 783, "이 그림자를 언제 보여 줄까요?", 54, Y)
        return f.im
    i -= lead
    if i < 720:
        f = Frame("", "")
        f.im.paste(full_river(grab, i))
        # The Unity plate already says "해설용 시연" in this area.
        f.d.rectangle((1260, 14, 1919, 135), fill=f.im.getpixel((1270, 17)))
        phase = "첫 번째  ·  던진 뒤" if i < 360 else "두 번째  ·  던지기 전"
        f.text(1833, 76, phase, 43, G, "r")
        return f.im
    f = Frame("던지기 1초 전, 무엇이 보이나요?", "우리 낚시 게임  ·  같은 시점")
    for x, n, title, start in ((88, 120, "던진 뒤에야 보이는 판", 216),
                              (984, 480, "미리 보고 고르는 판", 54)):
        f.text(x+424, 222, title, 46, WHITE)
        f.pic(x, 283, 848, 350, native(grab, n), (88, 155, 1832, 875))
        # Each strip spans six seconds. Cyan marks just the 90 visible frames.
        left = x+64
        f.line(left, 742, left+720, 742, GRID, 12)
        f.line(left+2*start, 742, left+2*(start+90), 742, G, 20)
        f.text(left+2*start+90, 809, "그림자", 40, G)
        f.line(left+360, 696, left+360, 760, Y, 7)
        f.text(left+360, 809, "투척", 40, Y)
        f.arrow(left+240, 655, left+240, 723, WHITE, 6)
    return f.im


def ask(grab, i):
    pitch = i >= cue("10", 3, .34)
    f = Frame("무엇부터 같이 시험해 볼까요?", "첫 장에서 시연까지")
    net(f, grab, HOLD, 443, 369, 370)
    branch(f, 443, 583, 201)
    f.arrow(796, 479, 911, 479, G)
    f.text(1398, 258, "작은 물고기와 큰 그림자" if pitch else "강 전체 제작", 46, G if pitch else M)
    f.pic(963, 348, 871, 237, native(grab, 472), WATER)
    if i >= cue("10", 4, .54):
        f.text(1398, 718, "왜 그렇게 골랐나요?", 52, Y)
    return f.im


def desk_test(grab, i):
    f = Frame("", "가상의 대화  ·  동료의 반응")
    f.d.rounded_rectangle((88, 21, 850, 123), radius=25, fill=GRID)
    f.d.polygon(((133, 114), (133, 139), (176, 114)), fill=GRID)
    f.text(469, 73, "그냥 한 마리 챙길래요.", 53, Y)
    start = cue("11", 3, .29)
    n = 360 + min(max(i - start, 0), 179)
    if i >= start + 180:
        n = 472
    f.pic(88, 202, 1744, 474, native(grab, n), WATER)
    if i >= cue("11", 4, .43):
        f.text(960, 788, "무엇을 보고 정했어요?", 53, G)
    if i >= cue("11", 5, .58) and 414 <= n <= 503:
        x = round(780 + 860 * (n-414) / 89)
        # Bracket the water, never draw over the fish.
        f.line(x-184, 495, x+184, 495, Y, 7)
        f.line(x-184, 495, x-184, 461, Y, 7)
        f.line(x+184, 495, x+184, 461, Y, 7)
    return f.im


def render(scene, progress, grab):
    total = round(REFERENCE_SECONDS[scene] * 60)
    i = min(total-1, round(progress * total))
    if scene == "01":
        # Align the first splash (~462) to the spoken cue without retiming the catch.
        start = min(max(0, total - 490), max(0, cue("01", 4, .47) - 246))
        if i < start:
            return gameplay(grab, "fish", 216, "정지", "찌 옆을\n보세요")
        if i < start + 445:
            return gameplay(grab, "fish", 216 + i - start, "1배속")
        return gameplay(grab, "fish", 660, "정지", "그다음은?")
    if scene == "02":
        return proposal(grab, i)
    if scene == "03":
        return notebook(grab, i)
    if scene == "04":
        return notes(grab, i)
    if scene == "05":
        return appendix(grab, i)
    if scene == "06":
        return page_turn(grab, i, total)
    if scene == "07":
        return hunt(grab, i, total)
    if scene == "08":
        return lance_replay(grab, i)
    if scene == "09":
        return compare(grab, i, total)
    if scene == "10":
        return ask(grab, i)
    if scene == "11":
        return desk_test(grab, i)
    if scene == "12":
        ask_now = i >= cue("12", 4, .78)
        f = Frame("이 한 마리, 걸어 볼래요?" if ask_now else "망설였던 순간부터 한 장에", "오늘의 정리")
        f.pic(88, 184, 1744, 474, native(grab, min(472, 414 + i)), WATER)
        branch(f, 960, 694, 436)
        return f.im
    raise KeyError(scene)
