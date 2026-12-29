from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=13 else 10 for i in range(1,14)}
TITLES=["로봇은 다 만들었는데","발표 목록에서조차 볼 수 없는 게임","팀 안에서 본 금요일","금요일까지 나간 돈","아깝다고 계속 만들면 될까?","오늘 결정으로 달라지는 돈","예상보다 더 팔릴 수도 있잖아요","남은 작업이 빛 조절 하나라면","완성에 가까워질수록 겹치는 일","다음 게임에도 사람이 필요하다면","처음부터 같이 확인할 한 장면","내 일과 게임의 완성 사이","다음 회의에서 볼 것"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def robot(f,n,k,u,grab):
    def pose(x,y,w,at):
        f.pic(x-w//2,y-w//2,w,w,grab('beacon',at),(420,0,1500,1080))
    if n==1:
        pose(516,520,700,.1+3.47*u if k==0 else 40.1+min(3.55,2.52*(k-1+u)))
        f.text(1346,352,'금요일  ·  출시 회의' if k>=2 else '로봇의 푸른 눈',48,WHITE)
        if k:f.text(1346,536,'개발 중단' if k>=2 else '손발을 감싸는 빛',56,R if k>=2 else G)
        if k==3:f.text(1346,723,'무슨 일이 있었을까요?',43,Y)
    elif n==11:
        pose(526,507,672,40.1+min(3.55,1.71*(k+u)))
        if k:
            pose(1364,507,236,40.1+min(3.55,1.71*(k+u)))
            f.d.rectangle((1198,341,1530,673),outline=M,width=4)
            f.text(1364,754,'작은 화면에서 확인',43,Y)
    else:
        # The distant take occupies 236 pixels across, the close one 556.
        # Match the silhouette before comparing the two lighting passes.
        size=452
        if n==12 and k==0:
            pose(533,486,size,.1+3.47*u)
            f.text(533,812,'기본',43,WHITE)
            return
        at=32.1+min(3.53,(k+u)*1.12) if n==3 else 34.2
        f.pic(533-size//2,486-size//2,size,size,grab('beacon',at),(730,306,1190,766))
        f.text(533,812,'효과 시험' if n==3 and k==0 else '눈 주변이 밝아짐',43,WHITE)
        if k>=(2 if n==3 else 1):
            start=2 if n==3 else 1
            pose(1390,486,size,41.4+min(2.1,(k-start+u)*.82))
            f.text(1390,812,'윤곽을 밝힌 경우',43,G)
            f.arrow(852,493,1068,493,Y)
        if n==3 and k==3:f.text(1390,202,'금요일에 중단',42,R)
        if n==8 and k==3:f.text(1390,202,'다른 장면도 확인',41,Y)

def bar(f,y,label,count,c,total=7):
    f.text(288,y,label,40,WHITE)
    for i in range(total):
        x=517+i*145
        f.d.rounded_rectangle((x,y-42,x+121,y+42),8,fill=c if i<count else BG,outline=c if i<count else GRID,width=4)
    f.text(1670,y,str(count)+'칸',44,c)

def money(f,n,k):
    if n==5:
        f.text(960,288,'계속 만들 때와 그만둘 때',48,WHITE)
        if k:bar(f,458,'계속',6,M)
        if k>=2:bar(f,624,'중단',6,M)
        if k>=3:f.text(960,803,'어느 쪽이든 이미 지출  ·  매몰 비용',45,Y)
    elif n in (6,7):
        bar(f,277,'과거 지출',6,M)
        bar(f,460,'추가 비용',4,R)
        if k or n==7:bar(f,628,'예상 수입',5 if n==7 else 3,G)
        if n==6 and k>=2:f.text(960,803,'계속하면  3 − 4 = −1칸',51,Y)
        if n==7 and k:f.text(960,803,'지금부터 +1칸'+('     전체로는 −5칸' if k>=2 else ''),50,Y)
    elif n==10:
        bar(f,283,'남은 예산',4,Y)
        if k:
            bar(f,455,'로봇 게임',4,WHITE)
            bar(f,616,'두 번째 게임',3,G)
            f.text(960,803,'두 게임에 총 7칸 필요' if k==1 else '한쪽을 먼저 출시',43,G)
    else:
        bar(f,273,'과거 지출',6,M)
        bar(f,457,'남은 비용',4,R)
        bar(f,626,'예상 수입',3,G)
        f.text(960,803,'오늘부터 얼마나 더 들까?' if not k else '가장 불안한 한 장면을 함께 보기',47,Y)

def decisions(f,n,k):
    labels={
      2:('제작 시작','첫 발표','정식 출시'),
      4:('팀원 월급','회사 지출','게임 판매'),
      9:('문제 수정','여러 기기에서 재검사','상점과 홍보 준비')
    }[n]
    for j,label in enumerate(labels):
        a=365+599*j
        if j>k and k<2:continue
        if j:f.arrow(a-311,489,a-231,489,M)
        f.d.rounded_rectangle((a-222,389,a+222,589),16,outline=G if j<=k else M,width=6)
        f.text(a,489,label,39,WHITE)
    if n==2 and k>=2:
        f.line(663,313,663,652,R,9)
        f.text(663,759,'이때 멈추면 제목도 모릅니다',43,R)
    if n==4 and k==3:
        f.line(1376,559,1755,420,R,9)
        f.text(960,769,'출시 취소  ·  판매 수입 0',47,Y)
    if n==9 and k>=2:
        f.line(199,678,1720,678,Y,8)
        f.text(960,768,'같은 시기에 필요한 일',43,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,3,8,11,12):
        f=Frame(TITLES[n-1],'유니티  ·  가상의 로봇 게임')
        robot(f,n,k,u,grab)
    elif n in (5,6,7,10,13):
        f=Frame(TITLES[n-1],'가정한 비용과 수입  ·  단위는 칸')
        money(f,n,k)
    else:
        f=Frame(TITLES[n-1],'가상의 개발팀')
        decisions(f,n,k)
    return f.im
