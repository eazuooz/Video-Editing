from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["친구가 패드를 건네줬어요","점프 한 번이 중요한 곳","게임마다 처음부터 바꿔야 할까요?","이름으로 찾기와 손으로 찾기","바꿀 버튼을 먼저 고르기","취소 버튼을 바꾸다가 갇혔어요","점프가 두 군데 생겼습니다","저장하기 전에 직접 한 번","친구와 번갈아 플레이하면","다른 곳에서 이어 하려면","본체에 저장하는 경우","내 손이 먼저 누르는 결정 버튼","놓치기 쉬운 마지막 한 동작","패드를 다시 건네봅시다","손이 기억한 자리에 맞추세요"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#193839'
DEFAULT=('공격','점프','방어','지도')
SWAPPED=('점프','공격','방어','지도')
DOUBLE=('점프','점프','방어','지도')
DIRECTIONS=('아래','오른쪽','왼쪽','위')

def tag(f,x,y,label,c=WHITE,w=486,h=94,back=PANEL):
    f.d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),h//5,fill=back)
    f.text(x,y,label,42,c)

def pad(f,x,mapping,idx=-1):
    for i,(dx,dy) in enumerate(((0,195),(215,0),(-215,0),(0,-195))):
        if i>=len(mapping):continue
        selected=idx==i
        f.dot(x+dx,518+dy,Y if selected else PANEL,105)
        f.text(x+dx,518+dy,mapping[i] or '비어 있음',44 if mapping[i] else 36,BG if selected else WHITE)

def moves(f,x,mapping,highlight=-1):
    for i,label in enumerate(DEFAULT):
        places=[DIRECTIONS[j] for j,action in enumerate(mapping) if action==label]
        y=320+138*i
        f.dot(x-233,y,G if places else R,13)
        f.text(x-180,y,label,47,Y if i==highlight else WHITE,'l')
        f.text(x+313,y,' · '.join(places) or '미지정',39,M if places else R,'r')
        f.line(x-264,y+61,x+335,y+61,GRID,3)

def try_it(f,k,n,u,t,starts,grab):
    if n==1:
        sec=12.6+min(1.5,(t-starts[min(k,1)])/89) if k<=1 else 14.1
        sec=max(sec,12.6)
        layout=DEFAULT
        idx=0
    elif n==14:
        sec=min(3.8,.1+max(0,t-starts[1])/100)
        layout=SWAPPED
        idx=0
    else:
        # Show the landing before the button changes, then the blade during "검을 휘두릅니다".
        start=max(starts[0],starts[1]-60)
        switch=round(starts[1]+.45*(starts[2]-starts[1]))
        idx=int(t>=switch)
        if not idx:
            sec=.1+3.55*max(0,t-start)/max(1,switch-start)
        else:
            sec=12.6+min(1.5,(t-switch)/75)
        layout=SWAPPED
    f.pic(246,213,653,653,grab('knight',round(sec*60)/60),(420,0,1500,1080))
    pad(f,1382,layout,idx)
    title='노을' if n==1 else '여울'
    f.text(1382,201,title+('  ·  저장' if n==8 and k==3 else '  ·  배치'),41,G)

def systems(f,n,k):
    if n==10:
        labels=('내 기기','단축키에 지정한 프로필','다른 지원 기기')
    elif n==11:labels=('본체에 저장','패드만 이동','다른 본체')
    else:labels=('기사 게임','본체에서 변경','경주 게임')
    for x,name in zip((376,1544),(labels[0],labels[2])):
        f.d.rounded_rectangle((x-250,343,x+250,701),24,fill=PANEL)
        f.line(x-212,633,x+212,633,GRID,8)
        f.text(x,241,name,45,Y)
        if n in (10,11):
            if x==376 or k>=2:
                enabled=x==376 or n==10
                f.text(x,474,'내 배치' if enabled else '배치 확인',49,G if enabled else Y)
                f.text(x,567,'아래  ·  점프' if enabled else '이전 안 됨',36,WHITE)
        else:
            f.text(x,510,'결정  ·  '+('아래' if k and (x==376 or k<3) else '오른쪽'),43,G)
    if k:
        f.arrow(700,516,1220,516,G)
        f.text(960,418,'게임 안에서만' if n==12 and k==3 else labels[1],39,G)
    if k>=2:f.text(960,801,('지원 기기에서 단축키로 전환','다른 본체에서 다시 확인','다른 게임의 조작도 확인')[n-10],43,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tagname='얌얌코딩  ·  버튼 배치 예시'
    if n in (1,8,14):tagname='유니티 기사  ·  입력 예시'
    if n==2:tagname='메트로이드 드레드  ·  LongplayArchive'
    if n==10:tagname='듀얼센스 엣지  ·  저장 개념도'
    if n==11:tagname='닌텐도 스위치  ·  저장 개념도'
    f=Frame(TITLES[n-1],tagname)
    if n in (1,8,14):try_it(f,k,n,u,t,starts,grab)
    elif n==2:
        sec=min(24.6,22.8+(t-starts[k//2*2])/(60 if k<2 else 161))
        f.pic(295,175,1330,633,grab('dread',max(22.8,sec)),(0,0,1920,914))
        f.text(960,847,'다시 보기' if k>=2 else '발판 끝에서 도약',35,Y)
    elif n==3:
        for i,(x,name) in enumerate(((533,'기사의 모험'),(1387,'자동차 경주'))):
            f.text(x,211,name,46,Y)
            pad(f,x,DEFAULT if not i else (('가속','감속','시점') if k>=2 else ('가속','감속','시점','지도')),0 if k==1 else -1)
    elif n==4:
        moves(f,481,DEFAULT,1 if k==3 else -1)
        if k>=2:pad(f,1353,DEFAULT,1 if k==3 else -1)
    elif n==5:
        pad(f,592,DEFAULT if k<2 else DOUBLE,0)
        if k:
            for i,label in enumerate(DEFAULT):
                tag(f,1373,309+135*i,label,BG if i==1 and k>=2 else WHITE,back=G if i==1 and k>=2 else PANEL)
    elif n==6:
        if k<2:
            tag(f,561,472,'취소',Y)
            f.arrow(852,472,1080,472,Y)
            if k:tag(f,1387,472,'취소 키 등록',R)
        elif k==2:
            pad(f,535,DEFAULT,0)
            tag(f,1373,490,'결정  ·  바꾸기',G)
            tag(f,1373,630,'취소  ·  돌아가기')
        else:
            tag(f,523,485,'취소',Y)
            f.arrow(820,485,1100,485,Y)
            tag(f,1400,485,'앞 화면',G)
    elif n==7:
        pad(f,535,DOUBLE,0 if k==0 else 1)
        if k>=2:moves(f,1336,DOUBLE)
        else:tag(f,1350,485,'점프  ·  두 곳',G)
    elif n==9:
        tag(f,500,428,'노을',Y if not k else M)
        tag(f,500,569,'여울',Y if k else M)
        pad(f,1340,DEFAULT if not k else SWAPPED,0)
    elif n in (10,11,12):systems(f,n,k)
    elif n==13:
        layout=(*SWAPPED[:3],'') if k<2 else SWAPPED if k==2 else DEFAULT
        moves(f,473,layout)
        pad(f,1370,layout,3 if k!=3 else 0)
        if k==3:f.text(1370,207,'처음 배치로',45,G)
    else:
        pad(f,554,SWAPPED,0)
        moves(f,1355,SWAPPED)
    return f.im
