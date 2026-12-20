"""WE21. Two recorded landing targets, with proposals drawn as separate diagrams."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': t for i, t in enumerate(
    (18, 19, 18, 22, 16, 19, 19, 20, 19, 19, 21, 10), 1)}
CUE_FRAMES = {}
# Local recording time in seconds. Endpoints are exclusive.
PLAY = {
    '01': (3., 12.8, 1, 0),
    '04': (3.5, 7.75, 3, 6.5),
    '06': (77., 81.5, 2, 3.6),
    '08': (7.5, 12.5, 2, 3.2),
    '09': (11.5, 19.5, 1, 0),
}
SKETCH = '아이디어 스케치'
WATER = '#77cde3'
DEEP = '#20536a'


def cue(s, n, estimate):
    frames = CUE_FRAMES.get(s, ())
    return frames[n-1]/60 if len(frames) >= n else estimate


def clock(s):
    a, b, n, estimate = PLAY[s]
    return max(0., min(cue(s,n,estimate), REFERENCE_SECONDS[s]-(b-a)-1))


def play_time(s, t, held):
    a, b, _, _ = PLAY[s]
    now = a + max(0., t-clock(s))
    return now if now < b-1e-6 else held


def audio_windows(s):
    if s not in ('04','06'):
        return ()
    a, b, _, _ = PLAY[s]
    lead, total = clock(s), REFERENCE_SECONDS[s]
    return (('ray', lead/total, (lead+b-a)/total, a, b),)


def ring(f, x, y, r, color=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,color,r,True)


def panel(f, grab, sec, lane, cx, top=211, w=616):
    # Symmetric 616 x 530 windows exclude the original instructional labels.
    # The source is orthographic, so compare the two actors at the same scale.
    x = (320, 984)[lane]
    f.pic(cx-w//2, top, w, round(w*530/616), grab('landing',sec), (x,252,x+616,782))


def intro(t, grab):
    f = Frame('기술이 끝나면 어디에 내려놓을까요?', '우리 방  ·  Unity 시연')
    sec = play_time('01', t, 12.5)
    panel(f, grab, sec, 0, 498)
    f.text(1016, 301, '원래 규칙', 44, M, 'l')
    f.text(1016, 396, '출발한 곳으로 돌아온다', 55, WHITE, 'l')
    if 7.0 <= sec < 9.7:
        ring(f, 498, 704, 29)
    if sec >= 9.0:
        f.line(1016, 490, 1778, 490, GRID, 4)
        f.text(1016, 578, '그사이에 물이 차면?', 52, Y, 'l')
    if t >= cue('01', 4, 11):
        f.text(1016, 686, '출발점이 물에 잠긴다', 48, R, 'l')
    return f


def question(t, grab):
    f = Frame('일단 한 줄만 적어 봅니다', '조건 찾기  ·  Unity')
    for i, (sec, label) in enumerate(((7.5,'출발점이 보일 때'), (12.5,'물이 차오른 뒤'))):
        cx = (489,1431)[i]
        panel(f, grab, sec, 0, cx, 172, 494)
        f.text(cx, 644, label, 42, M)
    f.arrow(816,390,1104,390, M, 6)
    if t >= cue('02',5,11.5):
        f.text(960, 793, '물이 차올라도 발을 디딜 곳을 어떻게 남길까?', 55, Y)
    elif t >= cue('02',3,6):
        f.text(960, 793, '재미있는 기술을 만들자', 55, WHITE)
    return f


def pool(f, x, top, w=396, bottom=631):
    f.d.rectangle((x-w//2,top,x+w//2,bottom), fill=DEEP)
    f.line(x-w//2,top,x+w//2,top,WATER,7)


def water_ideas(t, grab):
    f = Frame('물을 어떻게 바꿔 볼까?', SKETCH)
    more = t >= cue('03',5,12)
    pool(f,333,395)
    if t >= cue('03',2,2.6):
        u = clamp((t-cue('03',2,2.6))/2.)
        f.d.rectangle((277, 534, 389, 650), fill=BG)
        f.arrow(333,466,333,611+41*u,WATER,11)
        f.text(333,741,'빼 버린다',46)
        pool(f,945,395)
        f.d.rectangle((747,368,1143,422), fill=WHITE)
        for x in (792,913,1029):
            f.line(x,368,x+19,418,WATER,7)
        f.text(945,741,'얼린다',46)
    if t >= cue('03',3,5.3):
        # A cup and a bent straw, then a jet from underneath the cup.
        x = 1562
        lift = 120*clamp((t-cue('03',5,12))/1.2)
        y = 496 - lift
        f.d.polygon([(x-107,y-78),(x+107,y-78),(x+76,y+99),(x-76,y+99)],fill=WHITE)
        f.d.polygon([(x-82,y-35),(x+82,y-35),(x+65,y+80),(x-65,y+80)],fill=WATER)
        if more:
            for dx in (-52, 0, 52):
                f.arrow(x+dx,y+114,x+dx*1.65,y+236,WATER,8)
        else:
            f.line(x,y-12,x+58,y-163,Y,14)
            f.line(x+58,y-162,x+139,y-162,Y,14)
        f.text(x,741,'뿜어서 뜬다' if more else '다 마신다?',46,Y)
    return f


def rayman(s, t, grab):
    cage = s == '04'
    a,b,_,_ = PLAY[s]
    f = Frame('나무판이 하나 더 있다면?' if cage else '서 있는 대신 튕겨 나간다면?',
              '레이맨 레전드  ·  NoCopyrightGameplays')
    dt = max(0.,t-clock(s))
    if a+dt < b-1e-6:
        f.pic(320,158,1280,720,grab('ray',a+dt),(0,0,1920,1080))
        return f
    if cage:
        frames = ((5.875, .45, .58, .095,'나무판에서 한 번 더'),
                  (157/24, .53, .30, .108,'위쪽 철창에 닿는다'))
    else:
        frames = ((78.25, .723, .582, .067, '가까이 다가간 순간'),
                  (79.375, .674, .751, .116, '커지며 멀리 튕긴다'))
    for i, (sec, px, py, r, label) in enumerate(frames):
        x = (88,1000)[i]
        f.pic(x,225,832,468,grab('ray',sec),(0,0,1920,1080))
        ring(f, x+832*px, 225+468*py, 832*r)
        f.text(x+416,783,label,45,WHITE)
    f.arrow(926,455,994,455,M)
    return f


def platforms(t, grab, beyond=False):
    s = '11' if beyond else '05'
    f = Frame('다음 방에서 물이 더 높아진다면?' if beyond else '판자 한 장에서 세 가지 안으로', SKETCH)
    # Shared water height. None of these drawings are a physics capture.
    level = clamp((t-cue(s,2,3))/4.2)
    water = round(586 - (293 if beyond else 153)*level)
    positions = (537,1383) if beyond else (348,960,1572)
    choices = ('높이 고정','물에 띄우기') if beyond else ('낮게 고정','높이 고정','물에 띄우기')
    for i,(x,label) in enumerate(zip(positions,choices)):
        if not beyond and i and t < cue('05', i+2, i*3.8+2.):
            continue
        deck = round(water-17) if label=='물에 띄우기' else 384 if label=='높이 고정' else 525
        if label!='물에 띄우기':
            for dx in (-98,98):
                f.line(x+dx,deck,x+dx,660,GRID,26)
        pool(f,x,water,462 if not beyond else 618,660)
        if deck > water:
            f.d.rectangle((x-154,deck,x+154,deck+30),outline=R,width=5)
            f.text(x,deck+80,'잠김',38,R)
        else:
            f.d.rectangle((x-154,deck,x+154,deck+30), fill=Y)
            if label=='물에 띄우기':
                for dx in (-92,92):
                    f.dot(x+dx,deck+27,G,21)
        f.text(x,739,label,44)
    if beyond and t >= cue('11',5,16):
        f.text(960,842,'여기서 뭘 할 수 있어야 하지?',44,Y)
    return f

def branches(t, grab):
    f = Frame('처음 떠오른 답을 지우지 않으면', '아이디어 메모')
    f.text(337,307,'물을 마신다',52,WHITE)
    if t>=cue('07',2,4.8):
        f.arrow(633,307,914,307,G)
        f.text(1294,307,'뿜어서 몸을 띄운다',54,G)
    f.line(103,440,1817,440,GRID,4)
    f.text(337,643,'판자를 놓는다',52,WHITE)
    if t>=cue('07',3,8.):
        for y,label in ((525,'더 높이 둔다'),(644,'물에 띄운다'),(763,'튕기게 만든다')):
            f.arrow(633,643,914,y,Y)
            f.text(1294,y,label,47,Y)
    return f


def choose(t, grab):
    f = Frame('이 방에서는 무엇이 먼저일까?', '우리 방  ·  Unity 시연')
    sec = play_time('08', t, 12.5)
    panel(f,grab,sec,1,459)
    f.text(911,264,'조건 1',39,M,'l')
    f.text(911,346,'물이 더 올라오지 않는다',50,WHITE,'l')
    if t>=cue('08',2,3.2):
        f.text(911,471,'조건 2',39,M,'l')
        f.text(911,553,'착지 후 바로 걸어야 한다',50,WHITE,'l')
    if t>=cue('08',4,10.4):
        f.arrow(663,454,549,558,Y)
        f.text(911,708,'이미 있는 발판부터 시험',51,Y,'l')
    return f


def together(t, grab):
    f = Frame('돌아올 곳만 다르게 정하면?', '같은 수면 높이  ·  Unity 시연')
    sec = play_time('09',t,18.5)
    for i,x in enumerate((491,1429)):
        panel(f,grab,sec,i,x)
        if sec >= 18:
            ring(f, x, (613,553)[i], 77, (R,G)[i])
            label = ('출발점은 물속에','발판은 물 위에')[i]
        else:
            label = ('원래 자리로','뒤쪽 발판으로')[i]
        f.text(x,817,label,49,(R,G)[i] if sec>=18 else WHITE)
    return f


def measure(t, grab):
    f = Frame('발판 위와 수면의 높이 차는?', 'Unity 기록  ·  단위는 유닛')
    panel(f,grab,18.5,1,441)
    # Orthographic side elevation drawn separately; gameplay camera is tilted.
    f.text(1330,220,'옆에서 본 높이',38,M)
    f.line(934,275,934,712,M,5)
    f.line(889,711,1791,711,M,5)
    f.text(1190,762,'출발한 바닥  0',39,WHITE)
    if t>=cue('10',2,3.2):
        pool(f,1318,459,766,706)
        f.text(1087,524,'수면  0.90',42,WHITE)
    if t>=cue('10',3,8):
        f.d.rectangle((1251,333,1691,375), fill=Y)
        f.text(1471,290,'발판  1.35',40,Y)
    if t>=cue('10',4,11.6):
        f.line(1156,333,1156,459,G,9)
        f.line(1132,333,1180,333,G,7)
        f.line(1132,459,1180,459,G,7)
        f.text(1040,395,'0.45',50,G)
        f.text(436,811,'1.35 − 0.90 = 0.45',48,G)
    return f


def recap(t, grab):
    f = Frame('아이디어가 막히면', '오늘의 정리')
    panel(f,grab,12.5,0,339,242,484)
    panel(f,grab,18.5,1,1581,242,484)
    f.text(339,758,'막힌 장면 하나',47,WHITE)
    f.text(1581,758,'먼저 해 볼 실험',47,G)
    for y,label in ((317,'높이를 바꿀까?'),(461,'띄워 볼까?'),(605,'튕기게 할까?')):
        f.arrow(616,461,755,y,M,6)
        f.text(969,y,label,44,Y)
    f.arrow(1154,317,1304,451,G,8)
    f.text(969,758,'떠오른 답마다 한 번 더',42,WHITE)
    return f


def render(scene, progress, grab):
    full = REFERENCE_SECONDS[scene]
    t = min(round(full*progress*60)/60, full-1/60)
    if scene in ('04','06'):
        return rayman(scene,t,grab).im
    if scene in ('05','11'):
        return platforms(t,grab,scene=='11').im
    return {'01':intro,'02':question,'03':water_ideas,'07':branches,'08':choose,
            '09':together,'10':measure,'12':recap}[scene](t,grab).im
