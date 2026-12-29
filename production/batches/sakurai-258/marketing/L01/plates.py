from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["어느 쪽을 눌러 보고 싶으세요?","방금 잡은 한 마리를 걸면","찾아오는 길도 설계합니다","동작 하나가 소개가 될 때","발표를 본 뒤 어디로 갈까요?","그림 한 장을 두 번 쓰는 요령","출시 공지를 개발팀도 읽어야 할 때","출시 전 누구에게 물어볼까?","왜 더하기보다 곱하기일까요?","한쪽만 고쳤을 때와 둘 다 고쳤을 때","같은 날 다른 게임도 나옵니다","같은 공지를 또 보게 된다면","다시 보게 만드는 한 장면","내일 올릴 장면을 골라 보세요","한 장면과 한 문장"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def focus(f,x,y,w,h,color=G):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=16,outline=color,width=6)

def bank(f,n,k,u,grab):
    if n==1:
        f.pic(390,166,1140,512,grab('river',2.5),(0,118,1920,980))
        for i,name in enumerate(('강에서 즐기는 낚시 게임','잡은 물고기, 미끼로 쓰시겠어요?')):
            x=510+900*i
            c=Y if k==i+2 else WHITE
            focus(f,x-420,719,840,113,c if c==Y else GRID)
            f.text(x,776,name,39,c)
    elif n==2:
        for i,(start,end,name) in enumerate(((12,15,'보관'),(17.6,21.5,'미끼 성공'),(23.1,26.8,'미끼 실패'))):
            x=100+586*i
            if i==1 and k<2:
                sec=17.6+1.3*u if k==0 else 18.9+2.6*min(1,1.32*u)
            elif i==2 and k==2:
                sec=start+(end-start)*min(1,1.28*u)
            else:
                sec=end if i<=k else start
            f.pic(x,334,548,308,grab('river',sec),FULL)
            f.text(x+274,270,name,44,Y if i==(1,1,2,-1)[k] or k==3 else M)
            if i==0 or k>i or (k==i and u>=.78):
                f.text(x+274,733,('1점','3점','0점')[i],73,(WHITE,G,Y)[i])
    elif n==6:
        pic=grab('river',7)
        f.text(454,240,'화면 전체',40,WHITE)
        f.pic(166,350,576,324,pic,FULL)
        if k>=2:
            f.arrow(785,505,897,505,Y)
            f.text(1340,240,'선택의 단서만 확대',40,G)
            f.pic(954,325,356,356,pic,(35,167,510,642))
            f.pic(1325,338,409,329,pic,(602,163,1172,622))
        f.text(960,814,('상점에 넣을 그림','작은 칸에서도 물고기가 보이나요?','잡아 둔 한 마리와 더 큰 그림자','바구니와 물고기 그림을 따로 저장')[k],41,Y)
    else:
        if n==7:
            sec=(17.6,min(20.4,17.6+u*4),18.9,21.5)[k]
            label=('작성 중   잡은 물고기는 모두 쌓입니다','미끼로 쓰는 순간을 보세요','사라진 물고기 한 마리','수정   미끼로 쓰면 더 큰 고기를 노릴 수 있어요')[k]
        elif n==12:
            sec=23 if k<2 else 23+min(3.8,4*u) if k==2 else 26.8
            label=('월요일   출시했습니다','화요일   출시했습니다','빈 바구니가 남았어요','여러분이라면 그냥 챙기셨을까요?')[k]
        else:
            sec=17.6 if k!=0 else 16.9+u*.7
            label=('결과를 알기 전으로 돌아가기','바구니가 비기 직전','친구가 먼저 묻는 말','이 한 마리, 미끼로 쓰시겠어요?')[k]
        f.pic(424,173,1072,603,grab('river',sec),FULL)
        if (n==7 and k==2) or (n==12 and k==3):
            f.dot(615,382,Y,105,True)
        f.text(960,831,label,42,G if k==3 else Y)

def punch(f,n,k,u,grab):
    if n==4:
        sec=(.4,3,min(17,15.3+u*3),15.4+u*1.47)[k]
        title=('선수 소개 영상','11번   캡틴 팔콘','주먹을 내지르는 순간','한 동작 다시 보기')[k]
    elif n==5:
        sec=(.4,3,15.4+u*1.47,3)[k]
        title=('누가 나오지?','캡틴 팔콘','이 기술은 어떻게 쓰지?','기술을 찾아볼 곳   ·   스매시브라더스 도장')[k]
    else:
        sec=(min(17,15.3+3*u),15.81,15.3+.32*min(1,u*1.8),15.3+u*1.57)[k]
        title=('처음부터 보기','불꽃이 보이는 순간','타격 직전 천천히 관찰','주먹을 당긴 뒤 내미는 동작')[k]
    f.pic(403,173,1114,626,grab('falcon',sec),FULL)
    if n==13 and k==2 and u>=.56:
        for r in (63,57,51):
            f.dot(1335,479,Y if r==57 else BG,r,True)
    f.text(960,844,title,38,G)

def numbers(f,n,k):
    f.text(960,210,'가상 체험판   ·   본 사람 수  ×  실행한 비율  =  실행한 사람 수',39,M)
    for row,(count,ratio,color) in enumerate(((100,10,WHITE),(200,10,Y),(200,20,G))):
        y=335+row*169
        if n==9 and (row==2 or row==1 and k<2):continue
        if n==9 and k==0:
            f.text(316,y,'100명',55,WHITE)
            continue
        f.text(316,y,str(count)+'명',55,color)
        f.text(525,y,'×',45,M)
        f.text(711,y,str(ratio)+'%',55,color)
        f.text(892,y,'=',45,M)
        actors=count*ratio//100
        for i in range(actors):
            f.dot(1020+(i%10)*43,y+((i//10)-(actors//10-1)*.5)*35,color,12)
        f.text(1609,y,str(actors)+'명',55,color)
    if n==9:
        line=('한 사람이 한 번씩 본다고 가정','열 명 가운데 한 명','도달한 인원만 두 배','실행 비율까지 두 배가 되면?')[k]
    else:
        line=('200명 가운데 20%','10명에서 40명으로','다음 날에도 돌아올까요?','실행한 다음의 플레이도 중요합니다')[k]
    f.text(960,821,line,46,Y)

def concept(f,n,k,u):
    if n in (9,10):
        numbers(f,n,k)
    elif n==11:
        f.text(960,232,'2021년 스팀 신작   ·   SteamDB 집계',42,M)
        for i in range(365):
            x=129+i%37*46
            y=313+i//37*36
            c=(G if i<int(365*u) else GRID) if k==1 else G if k>1 else GRID
            f.d.rounded_rectangle((x,y,x+35,y+26),radius=5,fill=c)
        f.text(960,701,('한 칸은 하루','한 해에 1만 개 이상','30개  ×  365일  =  10,950개','다음 한 장면에 어떤 선택을 담을까요?')[k],50,Y)
        if k>=2:f.text(960,810,'집계 시점 기준 11,194개',35,M)
    else:
        labels,desc={
          3:(('알게 됨','해 보고 싶음','직접 플레이'),('처음 보는 강','작은 물고기를 걸까?','내가 결정을 내린다')),
          8:(('홍보 담당자','디렉터','제작 일정 담당자'),('보여 줄 장면 선택','현재 버전 재확인','재촬영 일정 반영')),
          15:(('한 장면','한 문장','다음 행동'),('작은 물고기 한 마리','미끼로 쓰시겠어요?','체험판에서 결정하기'))}[n]
        for i,x in enumerate((362,960,1558)):
            color=G if k>=i or (n==15 and k==1) else M
            f.text(x,354,labels[i],49,color)
            f.line(x-206,427,x+206,427,color,6)
            if i<2:f.arrow(x+229,426,x+349,426,Y,7)
            f.text(x,536,desc[i],39,WHITE)
        if k==3 or n==15 and k==1:
            f.text(960,748,{3:'업데이트 뒤에는 소개할 장면도 다시 고르세요.',8:'기능을 고쳤다면 공지도 확인하세요.',15:'게임을 만드는 동안 함께 정할 세 가지'}[n],42,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='유니티   ·   강에서의 선택' if n in (1,2,6,7,12,14) else '대난투 얼티밋   ·   선수 소개' if n in (4,5,13) else '원리도'
    f=Frame(TITLES[n-1],tag)
    if n in (1,2,6,7,12,14):bank(f,n,k,u,grab)
    elif n in (4,5,13):punch(f,n,k,u,grab)
    else:concept(f,n,k,u)
    return f.im
