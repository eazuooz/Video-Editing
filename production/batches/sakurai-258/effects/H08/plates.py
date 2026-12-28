"""FX08 · Two real swings, then measure one instrumented arc and compare seven trail designs."""
from early import CaptureFrame as Frame, BG, G, GRID, M, R, Y, WHITE
from pathlib import Path
import csv

REFERENCE_SECONDS={f'{i:02}': (10 if i==19 else 16) for i in range(1,20)}
CUE_FRAMES={}
TITLE=["칼이 지나간 길","한순간에 읽는 방향","빛이 터진 곳과 지나간 길","칼끝에 점 하나","부채가 펼쳐지는 원리","곡선에 생긴 모서리","옆으로 눕혀 보기","검을 기울이는 이유","중간 자세가 없는 베기","한 장을 붙이는 순간","맞는 순간을 붙잡는 시간","가장 아픈 곳은 어디일까","끌고 가는 무게","한 번에 끊어 치기","두 가지 색을 가진 날","불꽃과 빛","모양을 고르는 순서","다시 실전 속으로","검의 잔상"]
CROP=(292,82,1628,950)
DATA=Path("D:/YamyamProduction/sakurai-258/quality-20261220/captures/H08-full01/shots.csv")
with DATA.open(encoding='utf-8-sig') as table:
    RECORDS={(int(a['k']),int(a['f'])):a for a in csv.DictReader(table)}

def audio_windows(scene):
    return ()

def film(n,t,k,grab):
    peach=n==1
    key='peach' if peach else 'hunter'
    name='프린세스 피치 쇼타임!' if peach else '몬스터 헌터 월드 아이스본'
    start=20.60 if peach else 26.10
    width=105
    slow=t>=3*width
    compare=t>=6*width
    f=Frame(TITLE[n-1],name+'  ·  '+('세 순간 비교' if compare else '1/3배속' if slow else f'기본 속도  {t//width+1} / 3'))
    if compare:
        samples=[20.94,21.08,21.48] if peach else [26.52,26.61,26.89]
        labels=('시작','내려 베기','가로 베기') if peach else ('숫자와 섬광','길게 뻗은 선','빛이 사라진 뒤')
        crop=(439,152,1481,948) if peach else (472,250,1374,939)
        for j,pos in enumerate(samples):
            x=374+586*j
            f.pic(x-271,212,542,414,grab(key,pos),crop)
            f.text(x,698,labels[j],38,(WHITE,Y,G)[j])
        f.note('푸른 띠가 어느 쪽으로 지나갔나요?' if peach else '빛이 지나간 방향과 맞았다는 단서를 나눠 보세요.')
    else:
        pos=start+((t-3*width)/180 if slow else t%width/60)
        f.pic(86,183,1180,664,grab(key,pos),(0,0,1920,1080))
        f.text(1549,367,'두 번의 베기' if peach else '첫 번째 베기',42,Y)
        f.text(1549,497,'머리 위와 허리' if peach else '섬광과 긴 선',38)
        if slow:
            marks=[(20.92,21.18,(896,134,1515,885)),(21.37,21.6,(398,436,979,759))] if peach else [(26.43,26.74,(824,190,1578,805))]
            for a,b,box in marks:
                if a<=pos<b:
                    x,y,u,v=box
                    f.d.rounded_rectangle((86+x*.615,183+y*.615,86+u*.615,183+v*.615),radius=14,outline=R,width=7)
    return f.im


def phase(t):
    # Three natural passes, then expose motion one source frame at a time.
    if t<216:
        return min(112,46+t%72),f'기본 속도  {t//72+1} / 3'
    j=(t-216)%326
    return min(92,62+j//8),'1/8배속' if j<248 else '잔상이 사라진 뒤'

def pair(f,shot,ids,fr,names):
    for j,idx in enumerate(ids):
        x=510+900*j
        f.text(x,203,names[j],40,(Y,G)[j])
        f.pic(x-420,240,840,546,shot(idx,fr),CROP)

def stops(f,shot,idx,at,names):
    for j,fr in enumerate(at):
        x=374+j*586
        f.pic(x-275,215,550,414,shot(idx,fr),(380,60,1540,933))
        f.text(x,697,names[j],38,(WHITE,Y,G)[j])

def group(f,shot,ids,fr,k):
    for j,idx in enumerate(ids):
        x=374+j*586
        f.pic(x-275,215,550,414,shot(idx,fr),(380,60,1540,933))
        f.text(x,697,{4:'방향',6:'보는 각도',9:'검 끝',10:'무게',14:'불꽃'}[idx],43,Y if j==k else WHITE)

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*60*REFERENCE_SECONDS[scene])
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/(3 if n==19 else 5)) for j in range(3 if n==19 else 5)]
    k=sum(t>=m for m in marks[1:])
    dt=t-marks[k]
    if n in (1,3,18):return film(n,t,k,grab)
    def shot(mode,fr):
        return grab('trails',4*mode+fr/60)
    fr,label=phase(t)
    if n in (2,6,7,8,12,13,14,16) and k>=2 and k<4:
        fr,label=79,'같은 순간에 정지'
    if n==15 and k in (1,2,4):fr,label=79,'같은 순간에 정지'
    if n in (4,5):label='날의 두 점  ·  확대'
    if n in (9,10):label='한 프레임씩 관찰' if k<3 or n==9 else '기본 속도'
    if n==11 and t>=216:label='1/13배속'
    if n in (17,19):label='같은 검으로 비교'
    f=Frame(TITLE[n-1],'유니티  ·  '+label)
    if n in (4,5):
        mode=2 if n==4 else [2,16,16,1,1][k]
        fr=(68 if n==4 else 70) if k==0 else 69 if k==1 and n==4 else 76 if k==1 else 67+min(14,dt//11)
        if n==5 and k==4:fr=min(93,76+dt//10)
        if n==4 and k>=3:fr=79
        f.pic(80,176,1140,683,shot(mode,fr),(305,63,1615,848))
        if n==4:
            for i in range(68,fr+1):
                r=RECORDS[mode,i]
                x,y=float(r['x']),float(r['y'])
                if k<3:
                    f.dot(80+int((x-305)*1140/1310),176+int((1080-y-63)*683/785),Y,9)
            words=[('칼끝의 점','첫 위치'),('한 장 뒤','새 위치'),('바깥쪽 곡선','칼끝'),('안쪽 곡선','손잡이 가까이'),('두 곡선 사이','채울 영역')][k]
        else:
            words=[('이전과 현재','두 점씩 연결'),('대각선 하나','삼각형 두 개'),('다음 위치까지','이어 붙이기'),('펼쳐지는 부채','검이 맨 앞'),('오래된 면부터','투명하게')][k]
        for j,s in enumerate(words):f.text(1528,421+108*j,s,43,(Y,WHITE)[j])
    elif n==9:
        stops(f,shot,7,[74,75,76],('베기 직전','도착한 한 장','바로 다음 장'))
        f.note('앞과 뒤의 자세만 보면 어느 쪽으로 돌았을까요?' if k<3 else '가운데 한 장에 경로를 그려 넣었습니다.')
    elif n==10:
        fr=75 if k<2 else (74+min(2,dt//55)) if k==2 else 47+t%60
        idx=7 if k<4 else 8
        f.pic(80,176,1140,683,shot(idx,fr),(305,63,1615,848))
        f.text(1530,411,'미리 그린 곡선' if k<3 else '기본 속도',42,G)
        f.text(1530,519,'한 장만 표시' if k<4 else '12장 유지',38)
    elif n==11:
        if t>=216:
            fr=71+(t-216)//13%20
        pair(f,shot,(7,8),fr,('1프레임','12프레임'))
        for j,life in enumerate((1,12)):
            x=510+j*900
            for i in range(20):
                on=4<=i<4+life
                p=x-350+i*35
                f.line(p,832,p+30,832,(Y,G)[j] if on else GRID,21)
                if fr==i+71:f.line(p+15,805,p+15,858,WHITE,5)
    elif n in (17,19):
        group(f,shot,[9,10,14] if n==17 else [4,6,9],79,min(2,k-1) if n==17 else k)
        f.note('어디에 힘을 실어 보이고 싶은가요?' if n==17 else '방향을 읽고, 각도를 확인하고, 빛을 남길 곳을 고릅니다.')
    else:
        table={
            2:((0,1),('검만','검과 잔상'),'같은 시간  ·  같은 회전'),
            6:((3,4),('4프레임 간격','사이 각도까지 계산'),'바깥쪽 선이 꺾이는 곳을 보세요.'),
            7:((4,5),('펼쳐서 보기','옆에서 보기'),'회전하는 면을 옆에서 보면 어떻게 보이나요?'),
            8:((5,6),('옆으로 눕힌 검','비스듬하게 돌린 검'),''),
            12:((1,9),('고른 빛','바깥쪽 강조'),'어디가 가장 강해 보이나요?'),
            13:((1,10),('매끈한 날','거친 조각'),'같은 속도에서 느끼는 무게 차이'),
            14:((1,11),('길게 끌기','짧게 끊기'),'어디까지 빛이 따라오나요?'),
            15:((12,13),('두 가지 색','규칙적인 간격'),'경계를 나누고 선을 끊어 봅니다.'),
            16:((14,15),('불씨가 튀는 날','빛을 내는 날'),'끝에서 빛이 옅어지는지 관찰해 보세요.')}
        ids,names,note=table[n]
        pair(f,shot,ids,fr,names)
        if n==8:
            a,b=(round(float(RECORDS[m,fr]['span'])) for m in ids)
            note=f'회전축에서 위로 가장 멀리 닿는 거리   ·   왼쪽 {a} px    오른쪽 {b} px'
        f.note(note)
    return f.im
