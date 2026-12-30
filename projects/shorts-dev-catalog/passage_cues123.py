"""Bilingual #123 guides. Resolve *local* ticks, not audio times.
Time each mark to a verified whole phrase. Play the intervening ticks in order.
Do not use pilot labels. Use binding_key(*result[:2]) for prep123 bindings.
"""
from functools import lru_cache
import json

from guide123 import font
import prep123
import score123 as score


# Last permissible tick before switching cues. Keep the final tile, 65th
# visited cell, contact and fifth polygon offscreen until their own lines.
END = {8:59,13:59,18:59,22:54,62:19,63:19,64:20}
GATES = {12:(1,),39:(1,),40:(30,),41:(60,),42:(10,11),46:(1,),47:(1,),
         51:(1,),56:(60,),57:(60,),59:(0,53),65:(1,),66:(1,),67:(59,60),68:(1,)}
TOP = {
    1:('청소 로봇의 목표','Robot vacuum task'),
    2:('걸을 수 있는 칸','Walkable tiles'),
    3:('먼저 살필 칸 고르기','Which tile comes first?'),
    4:('칸 중심을 잇는 길','From tile centre to tile centre'),
    5:('충전대까지 직진하면?','A straight line to the dock?'),
    6:('같은 바닥을 다시 나누기','Same floor, different pieces'),
    7:('에이 스타가 살핀 곳','What A* examined'),
    8:('조각과 조각 사이','Between two polygons'),
    9:('노란 선을 문으로 보면?','Each yellow edge is a gate'),
    10:('첫 문에서 가능한 방향','Directions through the first gate'),
    11:('문은 고정하고 단면만 옮겨요','Fixed gates, moving cross-section'),
    12:('두 문을 함께 통과할 수 있을까?','Can one line cross both gates?'),
    13:('점이 가는 길로 몸도 갈까요?','Can the whole body follow a point?'),
    14:('로봇 중심이 지날 수 있는 곳','Room for the robot centre'),
    15:('몸통을 고려해 다시 당긴 길','Tighten the path with room to spare'),
    16:('같은 출발점과 같은 충전대','Same start, same dock'),
    17:('직접 만든 로봇 모형','Our robot model'),
}
TIP = {
    5:('둥근 몸체와 회전 솔','Round body and spinning brush'),
    6:('나무 상자 두 줄을 피해요','Go around both rows of crates'),
    7:('오른쪽 노란 충전대가 목표예요','Aim for the yellow dock on the right'),
    8:('가로 14칸 × 세로 8칸','14 across × 8 down'),
    9:('전체 112칸 − 상자 20칸 = 92칸','112 tiles − 20 blocked = 92 free'),
    10:('출발점에서 여기까지 1칸','From the start · 1 step'),
    11:('온 길 1칸 + 남은 길 추정 15칸','1 step taken + 15 estimated'),
    12:('첫 예시 · 1 + 15 = 16','First example · 1 + 15 = 16'),
    13:('에이 스타 · 노란 칸을 살펴요','A* examines the yellow tile'),
    14:('위와 아래','Up and down'),
    15:('왼쪽과 오른쪽까지 네 방향','Add left and right for four directions'),
    16:('칸의 한가운데를 차례로 밟아요','Visit each tile centre in order'),
    17:('빈 곳에서도 직각으로 꺾여요','Right angles even on open ground'),
    18:('빨간 점선을 따라가 봐요','Follow the red dashed line'),
    19:('첫 상자에서 멈췄어요','Stopped at the first crate'),
    20:('어디까지 곧게 펼 수 있을까요?','How far can we straighten the path?'),
    21:('지날 수 있는 92칸','The same 92 walkable tiles'),
    22:('이웃한 칸을 큰 조각으로 묶어요','Join adjacent tiles into polygons'),
    23:('지도 표현 · 92칸 → 5조각','Map size · 92 tiles → 5 polygons'),
    24:('걸을 수 있는 바닥 지도 · 내비메시','A map of walkable space · NavMesh'),
    25:('첫 조각에서 출발해요','Start in the first polygon'),
    26:('경계를 공유하는 이웃끼리 이어요','Link polygons that share an edge'),
    27:('실제로 꺼내 본 곳은 몇 개일까요?','How many did the search examine?'),
    28:('이번 탐색 · 격자 65칸','This search · 65 grid tiles'),
    29:('이번 탐색 · 65칸 → 5조각','This search · 65 tiles → 5 polygons'),
    30:('조각의 순서부터 골랐어요','We chose the order of polygons'),
    31:('노란 선 어디를 지날까요?','Where on the yellow edge?'),
    32:('흰 점은 같은 선 위를 움직여요','The white dot moves along one edge'),
    33:('한 문을 건너 다음 문으로','From one gate to the next'),
    34:('흰 점은 문 한가운데예요','White dots mark the midpoints'),
    35:('가운데만 이으면 20.64 m','Via the midpoints · 20.64 m'),
    36:('실을 팽팽하게 당긴다면?','What if we pull a string tight?'),
    37:('출발점에서 양끝까지 두 선','Two lines to the ends of the gate'),
    38:('초록 범위 안에서 골라요','Choose within the green wedge'),
    39:('두 번째 문을 향해 가요','Towards the second gate'),
    40:('두 문을 향한 공통 방향만 남겨요','Keep only directions that still fit'),
    41:('초록 범위가 좁아져요','The green wedge narrows'),
    42:('가능한 방향이 하나 남았어요','One direction remains'),
    43:('첫 문의 아래쪽 끝에 실을 걸어요','Hook the lower end of the first gate'),
    44:('그 모서리에서 다시 시작해요','Start again from that corner'),
    45:('실을 팽팽하게 · 퍼널 알고리즘','Pull tight · The funnel algorithm'),
    46:('흰 선을 따라가 볼게요','Follow the white path'),
    47:('왜 또 걸릴까요?','Why are we stuck again?'),
    48:('빗금은 몸통과 상자가 겹친 부분','Hatching shows the overlap'),
    49:('노란 선 · 반지름 30 cm','Yellow · Radius 30 cm'),
    50:('초록 선 · 여유 10 cm','Green · Extra clearance 10 cm'),
    51:('반지름 30 cm + 여유 10 cm = 40 cm','30 cm radius + 10 cm extra = 40 cm'),
    52:('중심은 노란 띠 바깥으로','Keep the centre out of the band'),
    53:('좁아진 문을 통과하는 초록 경로','Green route through narrower gates'),
    54:('가장 가까운 곳에서 재요','Measure at the closest point'),
    55:('중심까지 40 cm · 몸통까지 10 cm','Centre 40 cm away · Body 10 cm away'),
    56:('파란 격자 길 · 22 m','Blue grid route · 22 m'),
    57:('초록 경로 · 약 17.6 m','Green route · About 17.6 m'),
    58:('왼쪽도 오른쪽도 양수로 더해요','Add turn sizes in both directions'),
    59:('격자 길 · 총 450°','Grid route · 450° in total'),
    60:('이 지도에서는 꺾이는 양도 줄었어요','Less turning on this map'),
    62:('게임 속 경로 선택은 어떻게 알까요?','How did the game choose a path?'),
    63:('장면만으로는 알 수 없어요','The footage alone cannot tell us'),
    64:('우리 모형에서 지날 조각을 골라요','Choose a corridor in our model'),
    65:('몸통과 여유 폭을 남겨요','Leave space for the body and margin'),
    66:('남은 통로 안에서 길을 펴요','Tighten the path inside the corridor'),
    67:('모서리에 다가가며 감속해요','Slow down near the corner'),
    68:('제자리에서 방향을 바꿔요','Turn in place'),
}


@lru_cache(1)
def _lesson():
    return json.loads(prep123.read(prep123.P/'drafts/123-lesson-v2.json',prep123.DRAFT))


def marks(i):
    """Ordered (whole Korean phrase, local tick) pairs. Tick 0 gates a cut."""
    if type(i) is not int or i not in TIP:
        raise ValueError('Expected a demonstration cue')
    d = _lesson()
    words = [d['lines'][i-1]['spokenKo'],*d['extraWords'].get(str(i),())]
    if i==67:
        words.append('멈춰서')
    return tuple(zip(words,GATES.get(i,(0,)),strict=True))


def binding_key(native,t):
    """Inverse of prep123.nativeRanges. Returns the editorial cue and local tick."""
    if type(native) is not int or native not in score.VIEWS or type(t) is not int or not 0<=t<=60:
        raise ValueError('Bad native address')
    if native==64:
        i = 62+min(2,t//20)
        return i,t-prep123.SLICES[i][1]
    return native,t


@lru_cache(None)
def _fit(label):
    if font(42).getlength(label)>1038:
        raise ValueError(label)
    return label


def resolve(i,tick,arrived=(),lang='ko'):
    """Return (native id, native tick, (top, bottom)) for the two cameras."""
    seq = marks(i)
    limit = 19 if i in (62,63) else 20 if i==64 else 60
    if lang not in ('ko','en') or type(tick) is not int or not 0<=tick<=limit:
        raise ValueError('Expected ko/en and local progress inside the cue')
    if not isinstance(arrived,(tuple,list)) or tuple(arrived)!=tuple(w for w,t in seq[:len(arrived)]):
        raise ValueError('Expected ordered phrases from this cue')
    n = len(arrived)
    if not n and not seq[0][1] and i not in (5,62,63,64):
        i -= 1
        tick = END.get(i,60)
        seq = marks(i)
        n = len(seq)
    lo = seq[n-1][1] if n else 0
    hi = seq[n][1]-1 if n<len(seq) and seq[n][1] else END.get(i,60)
    t = max(lo,min(hi,tick))
    native,start,_ = prep123.SLICES.get(i,(i,0,60))
    top = TOP[score.VIEWS[native]]
    tip = TIP[i]
    if not n:
        if i in (5,62):
            tip = ('관찰과 모형을 구분해요','Observation and model')
        elif i==42:
            tip = ('아직 두 선 사이에 폭이 남아요','There is still a gap')
        elif i==67:
            tip = ('로봇이 첫 모서리로 가요','Approaching the first corner')
        elif i==51:
            tip = ('중심을 어디까지 띄워야 할까요?','How far should the centre stay?')
        elif i==56:
            tip = ('파란 길의 길이는?','How long is the blue path?')
        else:
            tip = TIP[i-1]
    if i==12 and n:
        top = ('온 길과 추정값의 합이 작은 칸부터','Lowest cost plus estimate first')
    if i==42 and n==2:
        tip = ('공통 방향이 사라졌어요','No common direction remains')
    if i==59 and n==2:
        tip = ('격자 450° → 초록 경로 약 240°','Grid 450° → Green route about 240°')
    if (i==67 and t==60) or (i==68 and not n):
        tip = ('첫 모서리에서 정지','Stopped at the first corner')
    if i==68 and n:
        s = score.motion(score.drive_tick(t))
        if s['speed']>0:
            tip = ('방향을 바꾼 뒤 다시 출발해요','Move again after the turn')
        elif not s['rate']:
            tip = ('충전대 도착','At the dock') if t==60 else ('제자리 정지','At rest')
    return native,start+t,tuple(_fit(pair[int(lang=='en')]) for pair in (top,tip))
