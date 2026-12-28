from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=14 else 10 for i in range(1,15)}
TITLES=["공격력이 둘 올랐을 뿐인데","한 곳만 바꿔서 다시 해 보기","처음 결과는 같습니다","동작은 그대로 숫자만","공격 하나에 필요한 숫자는 몇 개일까요?","오늘 만질 칸만 남깁니다","보조탄은 항상 절반","한 칸 고치면 두 칸이 변합니다","표를 고쳤는데 왜 세 발이죠?","수정한 값이 게임에 닿기까지","고치는 시간보다 긴 기다림","버튼 한 번으로 여러 기기에","한 발의 차이를 다시 보세요","숫자 하나를 바꾼 뒤 할 일"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#1c3638'

def shot(power,tick):
    launch=max(0,tick)
    cap=1+23//power
    hits=min(cap,(launch+112)//150)
    health=max(0,24-power*hits)
    frame=launch%150 if launch<cap*150 else 149
    return frame,hits,health

def field(f,x,y,w,txt,hue=G,sz=45):
    f.d.rounded_rectangle((x-w//2,y-54,x+w//2,y+54),18,fill=PANEL,outline=hue,width=4)
    f.text(x,y,txt,sz,hue)

def range_test(f,n,k,t,starts,grab):
    for i,x in enumerate((100,996)):
        power=(10,12)[i]
        start=starts[1] if n==4 else 70 if n==13 else starts[1+i] if n==1 else starts[0]
        elapsed=max(0,t-start)
        # Let viewers inspect the two-hit result until the line about the extra shot.
        if n==13:
            elapsed=min(elapsed,294) if k<2 else min(294,starts[2]-70)+max(0,t-starts[2]-70)
        if n==4:elapsed=min(145,elapsed)
        if n==1 and not i or n==9:elapsed=min(295,elapsed)
        frame,hits,hp=shot(power,elapsed)
        color=G if not i else Y
        if n==9 and i:
            f.text(x+413,224,'표에 저장한 값',49,Y)
            field(f,x+413,428,641,'기본탄    12',Y,55)
            field(f,x+413,622,641,'보조탄      6',WHITE,49)
            if k>=2:f.text(x+413,800,'게임에 반영하기 전',40,R)
            continue
        if n==1 and i and k<2:
            f.text(x+413,482,'두 발에 끝내려면?',50,Y)
            continue
        f.text(x+413,224,('게임에서 읽은 값    ' if n==9 else '한 발의 위력    ')+str(power),48,color)
        f.pic(x,285,825,464,grab('blast',frame/60),FULL)
        f.d.rectangle((x+37,336,x+787,359),fill=GRID)
        if hp:f.d.rectangle((x+37,336,x+37+round(hp*750/24),359),fill=color)
        info='완료' if not hp else f'남은 체력   {hp}'
        f.text(x+405,815,f'{hits}발 명중     ·     {info}',42,color)

def sheet(f,n,k):
    if n==6:
        heads=['공격','위력','발사 간격','속도']
        data=[['기본탄','10','2.5초','14'],['보조탄','5','2.5초','14']]
        count=4 if k<2 else 2
        for i in range(count):
            x=960+(2*i-count+1)*207
            f.text(x,310,heads[i],43,M)
            for j,row in enumerate(data):
                field(f,x,480+j*156,392,row[i],Y if i==1 else WHITE)
        f.text(960,803,'조정표 예시  ·  열 모두 보기' if count==4 else '간격과 속도 열 접기',41,G)
        return
    p=(10,12,12,12)[k] if n==7 else (12,12,16,12)[k]
    linked=n==8 or k==3
    for x,label,value,c in ((543,'기본탄',p,G),(1376,'보조탄',p//2 if linked else 5,Y)):
        f.text(x,302,label,47,c)
        hide=n==8 and k==2 and x==1376
        field(f,x,481,580,'?' if hide else str(value),c,62)
        for i in range(16):
            f.d.rectangle((x-279+35*i,612,x-249+35*i,656),fill=GRID if hide or i>=value else c)
    if linked:
        f.arrow(868,482,1051,482,Y)
        f.text(960,793,'보조탄  =  기본탄 ÷ 2' if not (n==8 and k==3) else '16 ÷ 2 = 8     →     12 ÷ 2 = 6',49,Y)
    elif k>0:f.text(960,793,'그대로 둔 5    <    절반인 6',47,R)

def convert(f,n,k):
    if n==10 or n==14:
        for i,(name,txt) in enumerate(zip(('조정표','변환한 데이터','실행 중인 게임'),('12','12','12'))):
            x=374+586*i
            current=k>=i or n==14
            f.text(x,342,name,42,WHITE)
            field(f,x,518,430,txt if current else '10',G if current else M,59)
            if i<2:f.arrow(x+243,518,x+339,518,Y if current else GRID)
        f.text(960,769,'같은 조건에서 다시 플레이하기' if k>=2 or n==14 else '게임에서 읽은 값 확인',50,Y)
    else:
        field(f,434,470,495,'변환   ·   12',Y)
        for i in range(3):
            y=295+175*i
            f.arrow(736,470,1141,y,Y if k>0 else GRID)
            field(f,1444,y,523,'기기 '+str(i+1)+'     '+('12' if k else '10'),G if k else M)
        if k>=3:f.text(960,824,'조건 기록    ·    체력 24    /    기본탄 12    /    보조탄 6',40,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==14 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='유니티  ·  체력 계산 합성' if n in (1,4,9,13) else '대난투 Wii U  ·  실황' if n in (5,11) else '조정 방법  ·  자체 예시'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,9,13):range_test(f,n,k,t,starts,grab)
    elif n in (2,3):
        for x,name,line,c in ((528,'코드에 숫자 고정','24 − 10',M),(1392,'매개변수로 조절','24 − 공격력',G)):
            f.text(x,292,name,46,c)
            field(f,x,457,651,line,c,56)
            if k>=2:f.text(x,691,'남은 체력   14',47,WHITE)
        if k>=1:field(f,1392,813,514,'공격력    10',Y)
    elif n in (5,11):
        f.pic(90,254,1008,567,grab('stock',216+min(t/60,5.2)),FULL)
        if n==5:
            f.text(1459,310,'조절할 값의 예',41,M)
            for i,label in enumerate(('피해량','날아가는 거리','…')):
                if k>i:field(f,1461,447+138*i,560,label,Y if i==1 else G)
        else:
            f.text(1458,274,'초기 두 작품  ·  변환 예시',38,WHITE)
            for i in range(3 if k>=2 else 1):
                field(f,1458,410+124*i,486,f'{i+1}회차    약 10분',G)
            if k>=2:f.text(1458,805,'합계   약 30분',49,Y)
    elif n in (6,7,8):sheet(f,n,k)
    else:convert(f,n,k)
    return f.im
