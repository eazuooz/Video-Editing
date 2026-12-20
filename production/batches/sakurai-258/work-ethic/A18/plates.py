"""WE18. One evening, two existing games, and a path created after playing."""
from early import Frame, BG, G, GRID, M, WHITE, Y, R, clamp

REFERENCE_SECONDS = {f'{n:02d}': sec for n, sec in enumerate(
    (16, 19, 18, 21, 18, 21, 17, 21, 20, 20, 22, 17, 10), 1)}
CUE_FRAMES = {}
# Input video, audio, source bounds (exclusive end), narration cue, nominal lead.
CUTS = {
    '02': ('ages', 'ages', 83, 92, 1, 0),
    '03': ('sifu', 'sifuAudio', 1.5, 6.5, 2, 2.8),
    '06': ('ages', 'ages', 94.6, 100.7, 2, 4.5),
    '07': ('ages', 'ages', 109, 117.7, 1, 0),
    '08': ('sifu', 'sifuAudio', 16.3, 25.5, 2, 3),
    '09': ('route', None, 2, 11.5, 2, 4),
    '11': ('route', None, 12.2, 26.8, 1, 0),
}
# These preserve the native 10:9, 16:9 and cropped 3:1 views respectively.
SOURCES = {'ages': (0, 0, 1200, 1080), 'sifu': (0, 0, 1920, 1080),
           'route': (265, 281, 1855, 811)}
CREDIT = {'ages': '젤다의 전설 · 시공의 장    /    LongplayArchive',
          'sifu': 'Sifu    /    AAAndThisGuy',
          'route': '얌얌코딩    /    Unity 시연'}


def cue(s, n, fallback):
    c = CUE_FRAMES.get(s, ())
    return c[n-1]/60 if len(c) >= n else fallback


def lead(s):
    _, _, a, b, n, estimate = CUTS[s]
    return max(0., min(cue(s, n, estimate), REFERENCE_SECONDS[s]-(b-a)-1))


def audio_windows(s):
    if s not in CUTS or CUTS[s][1] is None:
        return ()
    _, k, a, b, _, _ = CUTS[s]
    t, sec = lead(s), REFERENCE_SECONDS[s]
    return ((k, t/sec, (t+b-a)/sec, a, b),)


def still(f, grab, key, sec, cx, cy, width, crop=None):
    box = crop or SOURCES[key]
    height = round(width*(box[3]-box[1])/(box[2]-box[0]))
    f.pic(round(cx-width/2), round(cy-height/2), width, height, grab(key, sec), box)


def circle(f, x, y, r, color):
    f.dot(x, y, BG, r+5, True)
    f.dot(x, y, color, r, True)


def chest(f, grab, sec, cx, cy, w, link=False):
    still(f, grab, 'ages', sec, cx, cy, w)
    # Measured in the two 1200 x 1080 frames, at 86.2 and 117.2 s.
    circle(f, cx-.35*w, cy+.20*w, w*.078, Y)
    if link:
        dx, dy = (.316, -.164) if sec < 90 else (.07, .232)
        circle(f, cx+dx*w, cy+dy*w, w*.07, G)


def split(f, grab, s):
    if s == '07':
        for x, a, label in [(487, 86.2, '처음  ·  나무 위쪽 길'),
                            (1433, 117.2, '31초 뒤  ·  나무 아래쪽 길')]:
            chest(f, grab, a, x, 472, 666, True)
            f.text(x, 827, label, 42, WHITE)
    elif s == '03':
        for x, a, label in [(510, 1.7, '양쪽에서 오는 두 사람'), (1410, 4.6, '남은 쪽으로 몸을 돌린다')]:
            still(f, grab, 'sifu', a, x, 465, 860)
            f.text(x, 782, label, 46, WHITE)
    else:
        chest(f, grab, 117.2, 460, 470, 600)
        still(f, grab, 'sifu', 18.5, 1310, 470, 960)
        f.text(460, 810, '상자로 가는 길', 45, G)
        f.text(1310, 810, '문 너머의 골목', 45, Y)


def game(s, t, grab):
    k, _, a, b, _, _ = CUTS[s]
    dt = max(0., t-lead(s))
    done = dt >= b-a
    title = {'02': '어젯밤 놓고 온 것', '03': '한 번 더 도전하고 싶다면',
             '06': '언제 나온 게임일까?', '07': '아까 그 상자, 기억나세요?',
             '08': '오늘은 어떤 기분인가요?', '09': '이번엔 상자로 가는 길을 만들어 봅니다',
             '11': '굽은 길에서도 이어질까?'}[s]
    credit = 'LongplayArchive    /    AAAndThisGuy' if s == '08' and done else CREDIT[k]
    f = Frame(title, credit)
    if done and s in ('03', '07', '08'):
        split(f, grab, s)
    elif s in ('02','06'):
        if done and s == '02':
            chest(f, grab, 86.2, 504, 518, 800, True)
        else:
            still(f, grab, k, 98.4 if done else a+dt, 504, 518, 800)
        if s == '02':
            f.text(1026, 334, '왼쪽 아래를 보세요', 52, WHITE, 'l')
            if t >= cue(s, 3, 6):
                f.text(1026, 497, '잠깐 보인 빨간 상자', 47, Y, 'l')
            if done:
                f.text(1026, 682, '어떻게 저기까지 가지?', 54, G, 'l')
        else:
            f.text(1014, 269, '2001년', 63, Y, 'l')
            f.text(1014, 376, '게임보이 컬러로 출시', 48, WHITE, 'l')
            if t >= cue(s, 2, 4.5):
                f.arrow(1048, 447, 1048, 531, M)
                f.text(1014, 628, '2023년 7월', 63, G, 'l')
                f.text(1014, 742, '닌텐도 스위치 온라인에 추가', 45, WHITE, 'l')
    elif s == '07':
        still(f, grab, k, a+dt, 504, 518, 800)
        f.text(1026, 391, '이번에는 나무 아래로', 51, G, 'l')
        if dt > 7.45:
            f.text(1026, 559, '같은 상자가 보입니다', 49, WHITE, 'l')
    elif k == 'sifu':
        still(f, grab, k, a+dt, 960, 518, 1280)
    else:
        sec = (b - 1/60) if done else a+dt
        still(f, grab, k, sec, 960, 479, 1728)
        if s == '09':
            label = '전체 지도를 열면 이동이 멈춘다' if 292 <= round(sec*60) < 503 else '흰 점은 현재 위치, 노란 사각형은 목적지'
        else:
            label = '방향을 꺾은 뒤 다시 펼친 지도' if 811 <= round(sec*60) < 1021 else '닫은 자리에서 남은 길을 따라갑니다' if sec >= 17 else '길이 꺾이는 지점'
            if sec >= 26.15:
                label = '상자 앞에 도착했습니다'
        f.text(960, 822, label, 44, WHITE)
    return f

def opening(t, grab):
    f = Frame('오늘 밤, 딱 20분이 남았다면?', '가상의 선택')
    # Close detail views to avoid stretching the original pixels.
    still(f, grab, 'route', 4.5, 481, 488, 760, (350, 315, 1445, 765))
    chest(f, grab, 86.2, 1420, 469, 648)
    f.text(485, 808, '오늘 출시한 내 게임', 46, WHITE)
    f.text(1420, 808, '어제 지나친 빨간 상자', 46, Y)
    f.text(967, 483, '또는', 42, M)
    return f


def makers(t, grab):
    f = Frame('게임이 모이는 곳은 한 사람의 화면', '창작자와 플레이어')
    f.text(472, 255, '퇴근 후 조금씩', 52, G)
    f.text(1448, 255, '팀으로 매일', 52, Y)
    u = clamp((t-cue('04', 2, 3.5))/1.2)
    for x, color in ((472,G), (1448,Y)):
        f.line(x, 326, x+(960-x)*u, 326+90*u, color, 7)
    if u >= 1:
        f.arrow(960, 419, 960, 487, WHITE)
    if t >= cue('04', 3, 8):
        still(f, grab, 'route', 9.2, 382, 627, 498, (385, 300, 1361, 796))
        still(f, grab, 'ages', 98.4, 960, 627, 284)
        still(f, grab, 'sifu', 4.7, 1538, 627, 450)
        f.text(960, 825, '오늘 저녁, 뭘 하지?', 47, WHITE)
    return f


def budget(t, grab):
    f = Frame('게임은 세 편, 저녁은 한 번', '예시  ·  20분')
    still(f, grab, 'sifu', 3.2, 374, 335, 538)
    still(f, grab, 'ages', 117.2, 960, 335, 338)
    still(f, grab, 'route', 4.5, 1546, 335, 538, (430,277,1390,817))
    for x, name in ((374,'시푸'),(960,'시공의 장'),(1546,'내 게임')):
        f.text(x, 554, name, 44, WHITE)
    t0 = cue('05', 2, 3.)
    t1 = max(.5, cue('05', 3, 8.) - t0)
    fraction = clamp((t-t0)/t1)
    count = 20*clamp(fraction/.94)
    for n in range(20):
        x = 112+n*85
        f.d.rectangle((x, 624, x+76, 697), fill=(G if n < 8 else Y) if count>n else GRID)
    if fraction > .1:
        f.text(448, 786, '싸움 8분', 46, G)
    if fraction > .45:
        f.text(1220, 786, '탐험 12분', 46, Y)
    if fraction >= 1:
        f.text(1674, 550, '0분', 44, R)
    return f


def pause(t, grab):
    f = Frame('지도를 보는 동안 어디까지 걸을까?', CREDIT['route'])
    still(f, grab, 'route', 4.5 if t < cue('10', 2, 3) else 6.3, 960, 306, 888)
    opened = t >= cue('10', 2, 3)
    resumed = t >= cue('10', 5, 14)
    # The shirt and the foot are visible through Unity's own map panel.
    # The stop frames are the first and last of 211 consecutive map-open frames.
    for i, (x, sec, label) in enumerate([(372, 292/60, '펼친 순간'),
                                        (960, 502/60, '약 3.5초 뒤'),
                                        (1548, 9.2, '닫고 다시 걷기')]):
        if (i == 1 and t < cue('10', 3, 6.)) or (i == 2 and not resumed):
            continue
        # Matching horizontal and vertical scale in every inset.
        still(f, grab, 'route', sec, x, 624, 504, (393,420,897,716))
        if opened:
            f.line(x, 680, x, 762, Y, 8)
            circle(f, x+78 if i == 2 else x+13, 560, 41, G)
        f.text(x, 822, label, 40, WHITE)
    return f


def close(t, grab):
    f = Frame('다시 켜고 싶은 이유를 묻는다면', '어제의 플레이와 오늘의 제작')
    chest(f, grab, 86.2, 457, 455, 610)
    still(f, grab, 'route', 26.5, 1444, 455, 700, (918,282,1758,750))
    f.arrow(848, 455, 1038, 455, M)
    f.text(457, 810, '다시 와 보고 싶은 길', 45, Y)
    f.text(1444, 810, '직접 만들어 본 길', 45, G)
    return f


def recap(t, grab):
    f = Frame('같은 저녁을 바라보는 두 시선', '오늘의 정리')
    still(f, grab, 'sifu', 18.5, 367, 382, 556)
    chest(f, grab, 117.2, 959, 382, 351)
    still(f, grab, 'route', 4.5, 1553, 382, 556, (430,277,1390,817))
    f.text(960, 646, '개발자에게는 경쟁, 플레이어에게는 선택의 즐거움', 46, WHITE)
    if t >= cue('13', 2, 5):
        f.text(960, 795, '내 게임엔 내일도 궁금할 무엇이 남을까?', 52, Y)
    return f


def render(scene, progress, grab):
    length = REFERENCE_SECONDS[scene]
    t = min(round(progress*length*60)/60, length-1/60)
    if scene in CUTS:
        return game(scene, t, grab).im
    return {'01':opening, '04':makers, '05':budget, '10':pause,
            '12':close, '13':recap}[scene](t, grab).im
