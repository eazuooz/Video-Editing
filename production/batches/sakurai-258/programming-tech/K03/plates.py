from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["어느 속도를 줄여야 할까?","같은 규칙에 다른 숫자","걷기와 돌진을 나누는 순간","부탁이 한 바퀴 돌아옵니다","고치고 싶은 곳이 어딘가요?","세 가지 약속으로 읽기","한 칸에 한 가지 질문","동그라미 두 개를 채워 봅시다","덜 줄이면 얼마나 더 멀리 갈까요?","문장을 조정표로 옮기는 방법","가로 속도만 적으면 생기는 일","고칠 칸을 골라 보세요","여럿이 같이 쓰는 수치는요?","처음의 부탁을 고쳐 봅시다","대괄호를 읽는 동료에게"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#203838'

def label(f,x,y,msg,w=590,c=G,sz=48):
    f.d.rounded_rectangle((x-w//2,y-54,x+w//2,y+54),18,fill=PANEL,outline=c,width=4)
    f.text(x,y,msg,sz,c)

def watch(f,n,k,t,u,grab):
    sec=min(.6+t/60,9.2)
    if n==3:
        sec=(.6+1.67*u,2.3+.4*u,2.7+3.7*u,6.4)[k]
    f.pic(154,236,1612,425,grab('stick',sec),(0,216,1920,722))
    if n==3 and k==1:
        f.dot(1408,328,Y,26,True)
    f.text(556,756,'천천히 밀기  ·  걷기',44,G)
    f.text(1362,756,'돌진의 첫 이동량만 줄이기' if n==14 and k else '빠르게 밀기  ·  돌진',44,Y)

def travel(drop):
    step=6
    steps=[]
    while step>0:
        steps.append(step)
        step=max(0,step-drop)
    return steps

def track(f,drop,y,size,u):
    steps=travel(drop)
    x=199
    for i in range(22):
        f.line(x+67*i,y-17,x+67*i,y+17,GRID,4)
        f.text(x+67*i,y+47,i,25,M)
    f.line(x,y,x+67*21,y,GRID,4)
    d=0
    for j,h in enumerate(steps[:size]):
        color=(Y,G)[j%2]
        length=round(h*67*(min(1,u*2.4) if j==size-1 else 1))
        f.line(x+d*67,y,x+d*67+length,y,color,13)
        f.dot(x+d*67+length,y,color,12)
        f.text(x+d*67+h*33,y-43,'+'+str(h),34,color)
        d+=h
    if size>=len(steps) and u>.44:f.text(1752,y,str(d)+'칸',44,WHITE)

def compare(f,n,k,u):
    if n==8:
        f.text(946,311,'처음 6칸    ·    매번 2칸씩 덜 이동',47,Y)
        track(f,2,537,k+1,u)
        if k==3:f.text(960,764,'6 + 4 + 2 = 12',61,G)
    else:
        f.text(908,240,'매번 2칸씩 줄일 때',42,G)
        track(f,2,368,4,1)
        f.text(908,544,'매번 1칸씩 줄일 때',42,Y)
        size=1 if k==0 else min(4,2+int(u*3)) if k==1 else min(6,5+int(u*2)) if k==2 else 7
        track(f,1,670,size,(u*3)%1 if k==1 else (u*2)%1 if k==2 else u if k==0 else 1)
        if k==3:f.text(960,833,'21 − 12 = 9칸',45,Y)

def brackets(f,n,k,u):
    if n==6:
        word=['돌진 첫 프레임에 몇 칸 이동할까?','[ 돌진 첫 프레임의 이동량 ]','[ 돌진 첫 프레임에 ○칸 이동 ]','[ 돌진 첫 프레임에 ○칸 이동 ]'][k]
        label(f,960,381,word,1320,Y,56)
        for i,st in enumerate(('말로 적기','대괄호로 감싸기','숫자 자리 남기기')):
            if k>=i:f.text(407+552*i,655,st,45,G)
        if k>=2:f.text(960,799,'○  여기에 실제 값을 넣습니다',38,M)
        return
    for i,item in enumerate(('돌진 첫 프레임에 ○칸 이동','다음 프레임부터 매번 ○칸씩 덜 이동')):
        y=337+193*i
        if n==7 and i==1 and k<2:continue
        label(f,826,y,'[ '+item+' ]',1180,G if not i else Y)
        if n==10 and k>0:
            f.arrow(1464,y,1550,y)
            label(f,1666,y,('6','2')[i],151,WHITE)
    if n==7 and k==3:track(f,2,790,4,1)
    if n==10:f.text(960,775,'명세서의 문장과 조정표의 항목을 같게',45,M)

def design(f,n,k):
    if n==4:
        for i,(title,act) in enumerate([('기획','명세서'),('구현','실행하기'),('기획','수치 조정')]):
            x=380+580*i
            f.text(x,325,title,43,M)
            label(f,x,472,act,410,G if k>=i else M)
            if i<2:f.arrow(x+220,472,x+344,472)
        if k==3:
            f.line(1540,552,1540,678,Y)
            f.arrow(1540,678,960,678)
            f.text(1170,791,'빠진 칸이 있으면 구현으로 돌아갑니다',41,Y)
        return
    if n==13:
        for i,(name,v) in enumerate((('기사',11),('궁수',9),('마법사',8))):
            y=300+i*176
            f.text(541,y,name,51,WHITE)
            label(f,1134,y,'기본 공격력      '+str(v),775,Y if k==3 else G)
        f.text(960,808,'공통 속성은 한 열에서 비교',42,M)
        return
    a,b=('돌진 첫 이동량','프레임마다 줄이는 양')
    if n==2:a,b='현재 위치  +  이동량','이동량   6칸'
    if n==5 and k<2:a,b='앞으로 튀어 나간다','천천히 멈춘다'
    if n==11:a,b=('가로 속도','가로 속도') if k<3 else ('걷는 동안의 속도','돌진 첫 프레임의 속도')
    if n==12:a,b='돌진 첫 이동량     6칸','매번 덜 가는 양     '+('2칸' if k==3 else '1칸')
    if n==15:a,b='[ 돌진 첫 프레임에 ○칸 이동 ]','[ 매번 ○칸씩 덜 이동 ]'
    label(f,960,342,a,1325,G,53)
    label(f,960,552,b,1325,Y,53)
    if n==12 and k==3:f.text(960,779,'이동한 프레임 수     6  →  3',46,Y)
    if n==11 and k<3:f.text(960,779,'걷기일까, 돌진일까?',46,Y)
    if n==2:f.text(960,779,'명령과 조절할 숫자',46,M)
    if n==5 and k==3:f.text(960,779,'멈추는 위치를 비교해 봅시다',46,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='유니티  ·  밀기 속도 비교' if n in (1,3,14) else '거리 계산  ·  프레임별 관찰' if n in (8,9) else '기획 문서  ·  작성 예시'
    f=Frame(TITLES[n-1],tag)
    if n in (1,3,14):watch(f,n,k,t,u,grab)
    elif n in (6,7,10):brackets(f,n,k,u)
    elif n in (8,9):compare(f,n,k,u)
    else:design(f,n,k)
    return f.im
