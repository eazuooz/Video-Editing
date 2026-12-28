"""FX01. Contact is frame 38 of each two-second attack, unchanged across material passes."""
from early import Frame,G,M,Y,R,WHITE,clamp

REFERENCE_SECONDS={f"{i:02}":v for i,v in enumerate([15,15,15,17,16,16,15,15,16,15,15,15,10],1)}
CUE_FRAMES={}
HEAD=["맞은 곳이 보이세요?","불꽃이 알려 주는 순간","어느 쪽 하늘이 더 밝아질까?","한 점에서 일어나는 덧셈","반투명 필름을 포개면","같은 불꽃, 다른 하늘","더 밝게 하면 될까?","밤에만 잘 보이면","한 겹의 짙은 색","명중한 순간을 나눠 보면","어느 쪽으로 날아왔을까?","첫 한 발을 다시 보세요","불꽃을 만들 때 볼 세 가지"]
COUNTS=[5,5,5,5,5,5,5,4,5,5,5,5,3]
O=(0,0,1920,1080)
L,RX=515,1405
CONTACT=38

def audio_windows(scene):
    return ()

def current(s,t):
    starts=CUE_FRAMES.get(s) or [round(REFERENCE_SECONDS[s]*60*j/COUNTS[int(s)-1]) for j in range(COUNTS[int(s)-1])]
    i=sum(t>=x for x in starts[1:])
    return i,t-starts[i]

def playback(t):
    if t<360:
        return t%120, '기본 속도  ·  '+str(t//120+1)+' / 3'
    return ((t-360)//4)%120, '느리게  ·  ¼배속'

def pair(f,shot,left,right,labels,notes,k,fr):
    for j,(x,take,title) in enumerate(zip((L,RX),(left,right),labels)):
        f.text(x,201,title,39,Y if not j else G)
        f.pic(x-427,251,854,480,shot(take,fr),O)
        if k==3 and left==2 and take==3 and fr in range(39,60):
            f.arrow(x-121,331,x-21,466,R,7)
    f.note(notes[k] if isinstance(notes,list) else notes)

def number_study(f,k,dt,shot):
    x=L
    f.text(x,200,'겹치는 한 점  ·  빨강 성분만 표시',34,G)
    f.pic(x-421,250,842,474,shot(11,46),O)
    f.dot(x,487,'#1d3445',23,True)
    f.line(x+23,487,x+419,487,'#244158',6)
    f.line(x+419,487,973,487,G,6)
    f.text(1390,205,'계산 예시  ·  불꽃의 세기 50%',35,Y)
    for j,(word,count,base,col) in enumerate([('배경',4,4,WHITE),('한 겹',5,4,Y),('두 겹',6,4,G)]):
        if k<j+1:continue
        y=340+j*137
        f.text(1053,y,word,36,col)
        for i in range(count):
            xx=1144+i*82
            f.d.rectangle((xx,y-36,xx+68,y+36),fill=('#849eaf' if i<base else '#ffc563' if i==4 else '#55ddbc'))
        f.text(1720,y,str(count),51,col)
    if k>=2:f.text(1393,716,'4  +  2 × 0.5  =  5' if k==2 else '5  +  2 × 0.5  =  6',48,Y)
    f.note(['빛의 양을 비교하기 위한 가상의 단위입니다.','배경 4   ·   불꽃 2','배경은 그대로 두고 불꽃의 절반을 더합니다.','같은 양을 한 번 더 더합니다.','빨강, 초록, 파랑을 따로 계산합니다.'][k])

def stages(f,shot,t,k):
    frames=[33,38,48,76]
    labels=['발사','접촉','퍼짐','잔광']
    comments=['화살 끝','처음 닿는 곳','밀려나는 수정','고리의 끝']
    for i,(fr,word) in enumerate(zip(frames,labels)):
        x=288+448*i
        col=Y if k==i+1 else WHITE
        f.text(x,245,word,41,col)
        # Keep identical field of view and center in all four columns.
        f.pic(x-207,305,414,340,shot(7,fr),(363,54,1557,1034))
        f.text(x,706,comments[i],35,col)
        if k==i+1:f.d.rectangle((x-212,300,x+212,650),outline=Y,width=6)
    f.note('한 발을 쏜 장면에서 네 순간을 골랐습니다.')

def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    k,dt=current(scene,t)
    fr,speed=playback(t)
    def shot(take,i):
        return grab("impact",4*take+min(119,max(0,i))/60)
    still=(n==6 and k>=3 and t>=360) or (n==3 and t>=360) or (n==5 and t>=360)
    if still:
        fr=47
        speed="같은 순간  ·  정지"
    label="유니티  ·  "+speed
    if n==4:label="원리 도식  ·  한 가지 색"
    if n==10:label="유니티  ·  연속 장면"
    if n==13:label="오늘의 정리"
    f=Frame(HEAD[n-1],label)
    if n in (1,12):
        pair(f,shot,3,6,("첫 번째 화살","두 번째 화살") if n==1 else ("빛을 더한 모습","경계를 살린 모습"),
             "화살 끝이 닿는 곳을 눈으로 짚어 보세요." if n==1 else "처음 닿은 곳과 그 뒤에 밀려가는 방향을 함께 보세요.",k,fr)
    elif n==2:
        pair(f,shot,0,2,("불꽃 없이","불꽃을 더하면"),"수정이 밀리는 거리는 두 쪽 모두 같습니다.",k,fr)
    elif n in (3,5):
        pair(f,shot,11,10,("가산 혼합","알파 혼합"),
             "같은 주황색 원 세 개를 겹쳤습니다." if n==3 else
             ["오른쪽에서 원이 겹칠 때의 색을 보세요.","한 성분을 절반씩 섞어 봅시다.","배경  4 × 0.5       불꽃  2 × 0.5","알파 혼합  2 + 1 = 3","가산 혼합  4 + 1 = 5      알파 혼합  2 + 1 = 3"],k,fr)
    elif n==4:
        number_study(f,k,dt,shot)
    elif n==6:
        pair(f,shot,1,2,("밤하늘","낮 하늘"),"두 배경에서 노란 고리를 따라가 보세요.",k,fr)
    elif n==7:
        pair(f,shot,2,3,("기본 불빛","불빛을 다섯 겹 더하면"),"하얀빛이 수정의 왼쪽 끝을 덮습니다.",k,fr)
    elif n==8:
        pair(f,shot,2,5,("빛만 더했을 때","주황색 면을 그리면"),"하늘과 빛의 밝기는 그대로입니다.",k,fr)
    elif n==9:
        pair(f,shot,5 if k<3 else 7,6,("주황색 조각" if k<3 else "같은 불꽃  ·  밤","짙은 날  ·  낮"),
             "가장 바깥의 짙은 자주색을 보세요." if k<3 else "밤에는 안쪽이, 낮에는 바깥쪽이 눈에 들어옵니다.",k,fr)
    elif n==10:
        stages(f,shot,t,k)
    elif n==11:
        pair(f,shot,8,9,("둥근 고리","한쪽으로 뻗는 쐐기"),"같은 중심에서 어느 쪽으로 힘이 이어질까요?",k,fr)
    else:
        for j,(take,title,tip) in enumerate([(1,"배경","밤과 낮을 바꿔 보기"),(6,"접점","밝은 면과 짙은 가장자리"),(9,"방향","고리 위로 뻗은 직선")]):
            x=376+584*j
            color=Y if j==k else WHITE
            f.text(x,250,title,45,color)
            f.pic(x-274,326,548,309,shot(take,47),O)
            if j==k:f.d.rectangle((x-279,321,x+279,640),outline=color,width=6)
            f.text(x,708,tip,35,color)
        f.note("플레이어가 한 번에 읽어야 하는 모양부터 남깁니다.")
    return f.im
