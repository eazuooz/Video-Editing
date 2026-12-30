"""Word gates and geometry for the independent #124 rail experiment.

Use resolve and masks with the SAME editorial cue, local progress and verified
Korean phrases. Fetch prep124.bindings[native][t] and use score.pose(native,t),
not the reused PNG's cue. Cover the native clock BEFORE adding the returned
title and note. Do not use guide124.annotate or its pre-labelled pilot sheets.
"""
from functools import lru_cache
import json

import prep124
import score124 as score
from guide124 import font


# Local progress 0..60. A zero gate holds the preceding cut until the word.
# Integer photos round to nearest even. 10.5 rounds to 10, 17.5 to 18.
GATES = {8:(15,), 12:(31,), 13:(49,), 14:(6,), 16:(30,), 18:(30,), 19:(55,),
         24:(14,), 26:(40,), 38:(45,46), 39:(0,60), 41:(15,), 55:(30,)}
END = {4:24, 16:45, 26:49, 36:59, 46:14, 47:14, 55:44, 59:29}
TOP = {
    1:('자체 실험 · 주먹과 표적','Our test · Fist and target'),
    2:('두 원의 크기','Size of each disc'),
    3:('한 동작을 나눠 보면?','One move in pictures'),
    4:('겹쳐 보이는 장면','Pictures with contact'),
    5:('닿기만 하면 맞을까요?','Should every touch count?'),
    6:('공격 스위치','Attack switch'),
    7:('겹침과 시간','Contact and timing'),
    8:('표적이 더 멀다면?','A more distant target'),
    9:('자체 실험 · 속도 바꾸기','Our test · Change the speed'),
    10:('두 장을 나란히 보면?','Compare two snapshots'),
    11:('두 장 사이 확대','Between two snapshots'),
    12:('한 장씩 확인하면?','One check per snapshot'),
    13:('선 하나로 충분할까요?','Is a thin line enough?'),
    14:('주먹의 너비','Width of the fist'),
    15:('같은 속도 · 다른 위치','Same speed, different positions'),
    16:('왼쪽은 전체 · 오른쪽은 켠 동안','Left · Full move    Right · Active only'),
    17:('언제, 어디까지 검사할까요?','When and how far should we test?'),
}
TIP = {
    4:('보이지 않는 판정을 살펴봐요','Make the hidden checks visible'),
    5:('두 원을 위에서도 살펴봐요','See both discs from above'),
    6:('노란 공격 범위 · 반지름 3 cm','Yellow attack · Radius 3 cm'),
    7:('파란 표적 · 반지름 2 cm','Blue target · Radius 2 cm'),
    8:('중심 사이가 5 cm 이하면 겹침등이 켜져요','Contact lights up at 5 cm or less'),
    9:('한 동작을 30장으로','30 snapshots of one move'),
    10:('0번부터 29번까지','Numbered 0 through 29'),
    11:('한 장마다 오른쪽으로 1 cm','Move right 1 cm per frame'),
    12:('찍힌 장 중 첫 겹침은 11번','First sampled contact · Frame 11'),
    13:('11~18번 · 겹친 장면 8장','Frames 11 to 18 · 8 in contact'),
    14:('겹침등을 판정등에 바로 연결해요','Connect contact directly to the hit light'),
    15:('닿아 있는 내내 판정등이 켜져요','The hit light stays on during contact'),
    16:('18번에도 판정등이 켜져 있어요','Still registering at frame 18'),
    17:('언제 공격할 수 있을까요?','When is the attack active?'),
    18:('12번에 스위치를 켜요','Switch on at frame 12'),
    19:('18번에는 겹쳐도 꺼져요','Off at 18 despite contact'),
    20:('노란 겹침과 초록 시간이 만나는 곳은?','Where do yellow and green line up?'),
    21:('두 조건을 모두 만족하는 12~17번','Both conditions hold from 12 to 17'),
    22:('맞을 수 있는 장면 6장','6 eligible frames'),
    23:('그럼 몇 번 맞을까요?','How many hits does that mean?'),
    24:('통과 1건 · 다음 동작에서 초기화','Count 1 pass · Reset on the next move'),
    25:('표적을 오른쪽으로 8 cm','Move blue 8 cm to the right'),
    26:('18번에 꺼져요 · 아직 안 닿았어요','Off at 18 · Still apart'),
    27:('첫 접촉 18.5 · 이미 꺼진 뒤예요','First contact at 18.5 · Too late'),
    30:('표적을 원래 자리로','Return blue to the centre'),
    31:('한 장 사이에 1 cm → 16 cm','From 1 cm to 16 cm per frame'),
    32:('14번과 15번 모두 켜져 있어요','Active at both 14 and 15'),
    33:('14번 · 중심에서 왼쪽 8 cm','Frame 14 · 8 cm left of centre'),
    34:('15번 · 중심에서 오른쪽 8 cm','Frame 15 · 8 cm right of centre'),
    35:('두 장 모두 중심 거리 8.54 cm > 5 cm','Both centre distances · 8.54 cm > 5 cm'),
    36:('천천히 다가가 볼게요','Slow down the approach'),
    37:('14.25~14.75 · 양끝에서도 닿아요','Contact from 14.25 to 14.75 inclusive'),
    38:('반 장 뒤, 이제 떨어졌어요','Apart just after half a frame'),
    39:('0.5 ÷ 60초 = 1/120초 ≈ 8.33 ms','0.5 / 60 s = 1/120 s ≈ 8.33 ms'),
    40:('14번과 15번만 검사해요','Test only at 14 and 15'),
    41:('두 장에서 찾은 접촉 0건','0 contacts in the two snapshots'),
    42:('노란 원의 중심을 이어요','Join the yellow centre positions'),
    43:('높이 차 3 cm · 파란 반지름 2 cm','Height difference 3 cm · Blue radius 2 cm'),
    44:('선과 파란 원 사이에 1 cm가 남아요','The line misses blue by 1 cm'),
    45:('노란 원의 반지름은 3 cm','Yellow has a radius of 3 cm'),
    46:('원 전체를 움직여요','Move the entire disc'),
    47:('지나온 자리에 색을 남겨요','Shade the area it sweeps'),
    48:('좌우 4 cm 이내에서 닿고 기록은 남아요','Within 4 cm sideways · Hit recorded'),
    49:('표적 사이 간격은 1.6 cm','Targets spaced 1.6 cm apart'),
    50:('표적을 옮겨 가며 열 번 시험해요','Try all 10 positions'),
    51:('한 장씩 5회 · 가는 선 0회','Snapshots 5 · Thin line 0'),
    52:('원 전체의 경로로 10회 모두 검출','Full disc sweep · 10 out of 10'),
    53:('빈 원은 놓침 · 초록 점과 켜진 판정등은 검출','Hollow = miss · Green dot or red light = hit'),
    54:('스위치가 꺼진 뒤까지 훑는다면?','Keep sweeping after switch-off?'),
    55:('18번에 꺼져도 왼쪽은 계속 검사해요','Left keeps testing past 18'),
    56:('18.5에 닿아요 · 왼쪽만 검출','Contact at 18.5 · Only the left counts it'),
    57:('먼저 스위치가 켜진 때를 찾아요','Find the active interval first'),
    58:('12번부터 18번 직전까지만','From 12 up to but excluding 18'),
    59:('그 안에서 지나가는 길을 봐요','Check the path in that interval'),
    60:('두께까지 검사 · 14.25~14.75 접촉 1건','Full width · 1 pass at 14.25 to 14.75'),
}


@lru_cache(1)
def _lesson():
    return json.loads(prep124.read(prep124.P/'drafts/124-lesson-v2.json',prep124.DRAFT))


def marks(i):
    """Ordered whole phrases from prep124.wordRanges, never guessed ASR times."""
    if type(i) is not int or i not in score.VIEWS:
        raise ValueError('Expected a rail demonstration cue')
    d = _lesson()
    words = [*d['extraWords'].get(str(i),()),d['lines'][i-1]['spokenKo']]
    return tuple(zip(words,GATES.get(i,(0,)),strict=True))


def _state(i,tick,arrived):
    seq = marks(i)
    if type(tick) is not int or not 0<=tick<=60:
        raise ValueError('Expected local progress 0..60')
    if not isinstance(arrived,(tuple,list)) or tuple(arrived)!=tuple(w for w,_ in seq[:len(arrived)]):
        raise ValueError('Expected ordered whole phrases')
    n = len(arrived)
    if not n and not seq[0][1] and i not in (4,30):
        i -= 1
        seq = marks(i)
        tick,n = END.get(i,60),len(seq)
    lo = seq[n-1][1] if n else 0
    hi = END.get(i,60)
    if n<len(seq):
        hi = min(hi,max(0,seq[n][1]-1))
    return i,max(lo,min(hi,tick)),n


def _native(i,t):
    # Only the recorded integer endpoints are inspected in the fast question.
    if i in (31,32,40):
        return i,0 if t<30 else 60
    if i==5:
        return 4,24
    # Continue across neighbouring clocks at the first actual contact, never
    # an interpolated pose. The slot at 60 in either pair is the shared seam.
    if i==47:
        return 46,15+t
    if i in (27,48,56,60):
        start = {27:50,48:30,56:45,60:30}[i]
        a = i-2 if i==48 else i-1
        k = start+(120-start)*t//60
        return (a,k) if k<60 else (a+1,k-60)
    return i,t


@lru_cache(None)
def _fit(s):
    if font(42).getlength(s)>1028:
        raise ValueError(s)
    return s


def resolve(i,tick,arrived=(),lang='ko'):
    """Native id, native tick, (title, note). Pair with masks on the same inputs."""
    if lang not in ('ko','en'):
        raise ValueError('Expected ko or en')
    i,t,n = _state(i,tick,arrived)
    native,k = _native(i,t)
    tip = TIP[i]
    if not n:
        tip = {
            4:('두 원을 살펴봐요','Watch the two discs'),
            8:('거리가 줄어들어요','The gap is closing'),
            12:('지금은 10번이에요','Now at frame 10'),
            13:('겹치는 장을 세어 봐요','Count the frames in contact'),
            14:('두 등을 연결해 볼게요','Connect the two lights'),
            16:TIP[15],18:TIP[17],19:TIP[18],24:TIP[23],
            26:('스위치가 아직 켜져 있어요','The switch is still on'),
            30:('우리 모형으로 돌아와요','Back to our model'),
            38:('두 장 사이를 다시 봐요','Replay the gap between frames'),
            41:TIP[40],55:TIP[54],
        }[i]
    elif i==38 and n==1:
        tip = ('반 장 · 끝에서도 아직 닿아요','Half a frame · Still touching at the edge')
    elif i==39 and n==1:
        tip = ('초당 60장이라면 몇 초일까요?','How long is that at 60 fps?')
    elif i==50:
        trial = score.pose(native,k)['trial']+1
        tip = (f'{trial}번째 표적 / 10곳 · 간격 1.6 cm',f'Target {trial} of 10 · Spacing 1.6 cm')
    return native,k,tuple(_fit(pair[int(lang=='en')]) for pair in (TOP[score.VIEWS[i]],tip))


def masks(i,tick,arrived=()):
    """Cover these half-open boxes on the unlabelled 1080² rail PNG with ink.

    Positions follow Bench124.Clock and Circuit. Hiding text alone would leave
    future coloured samples, the miniature results table or an empty band.
    """
    i,t,n = _state(i,tick,arrived)
    native,k = _native(i,t)
    boxes = []
    if i<=8:
        boxes.append((0,730,1080,908))
    elif i<=13:
        last = score.pose(native,k)['timeMilli']//1000
        boxes.append((201+28*(last+1),730,1080,908))
    elif 17<=i<=20:
        boxes.append((0,848,1080,908))
        if i<19 or not n:
            last = score.pose(native,k)['timeMilli']//1000
            x = 201+28*(last+1) if last>=12 else 0
            boxes.append((x,808,1080,848))
    elif 25<=i<=27 or 54<=i<=56:
        boxes.append((0,730,1080,810))
        boxes.append((0,848,1080,908))
    elif 30<=i<=36 or native in (57,58,59):
        boxes.append((0,819,1080,900))
    elif 49<=i<=50:
        boxes.append((0,730,1080,908))
    elif i==51:
        boxes.append((0,860,1080,908))
    if 30<=i<=40 or (i==41 and not n) or 49<=i<=51:
        boxes.append((866,296,1080,365))
    return tuple(boxes)
