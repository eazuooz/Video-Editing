from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=14 else 10 for i in range(1,15)}
TITLES=["버튼을 눌러 봐야 아는 것","체험판은 왜 다들 안 만들까요?","첫 방만 잘라서 주면 될까요?","문을 막아도 두 번째 방은 남습니다","그림 하나를 두 방이 같이 쓴다면","끝내는 동작도 새로 만듭니다","고칠 곳이 두 군데로 늘어납니다","같은 문을 두 번 열어 보는 이유","처음 한 번의 난이도가 남기는 인상","언제 내놓을까요?","행사장에서만 하는 체험이라면","다운로드 버튼 뒤의 일","시간을 어디에 쓸지 고르기","한 번의 체험을 완성하려면"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

ROOM=(324,318,810,770)
LANE=(1050,314,1666,682)

def slot(f,x,y,name,c=G,w=406):
    f.d.rounded_rectangle((x-w//2,y-61,x+w//2,y+61),radius=18,outline=c,width=5)
    f.text(x,y,name,42,c)

def lock(f,x,y,c,missing):
    if missing:
        for j in range(4):
            for dy in (-62,62):
                f.line(x-56+j*32,y+dy,x-40+j*32,y+dy,c,5)
            for dx in (-60,60):
                f.line(x+dx,y-59+j*32,x+dx,y-42+j*32,c,5)
        f.text(x,y,'?',59,c)
        return
    f.d.rounded_rectangle((x-35,y-62,x+35,y+23),radius=34,outline=c,width=12)
    f.d.rounded_rectangle((x-56,y-16,x+56,y+61),radius=10,fill=c)
    f.dot(x,y+11,BG,12)
    f.line(x,y+12,x,y+39,BG,12)

def trial(f,n,k,u):
    if n in (4,5):
        slot(f,450,272,'첫 방')
        slot(f,1470,272,'두 번째 방',M if n==5 and k>=1 else Y)
        if n==4:
            f.line(657,272,1263,272,GRID,8)
            f.line(924,235,996,308,R,13)
            f.line(924,308,996,235,R,13)
            f.text(960,388,'이동 차단',39,R)
            f.d.rounded_rectangle((227,475,1693,798),22,outline=GRID,width=5)
            f.text(960,535,'배포할 파일',39,WHITE)
            for j,word in enumerate(('첫 방','두 번째 방','마지막 대사')):
                if k==0 and j:continue
                if k==3 and j:continue
                slot(f,483+j*477,672,word,G if not j else R if k>1 else Y,383)
            if k==3:f.text(1176,671,'미공개 자료 제외',46,G)
        else:
            c=R if k==2 else G
            lock(f,450,423,c,k==2)
            if k<=1:lock(f,1470,423,Y,False)
            if k==2:lock(f,1470,423,GRID,True)
            f.line(450,513,1470 if k<2 else 960,513,c,6)
            f.line(960,518,960,594,c,6)
            slot(f,960,662,'자물쇠 그림' if k!=2 else '그림 없음',c)
            f.text(960,808,('두 방이 같은 그림을 씁니다','첫 방에서도 필요해요','한꺼번에 빼면 두 곳에서 사라져요','공통 자료는 남겨 둡니다')[k],41,WHITE)
    elif n==7:
        slot(f,960,302,'공통 열쇠 위치',Y,526)
        for i,x in enumerate((492,1428)):
            if i>k:continue
            f.arrow(960,392,x,550,G,6)
            slot(f,x,657,('제품판','체험판')[i]+('   확인' if k==3 else ''),G,510)
        f.text(960,823,('제품판의 열쇠를 옮겼어요','체험판도 바뀌었나요?','공통 자료 한 곳에서 수정','시험은 두 버전에서 각각')[k],40,Y)
    elif n==11:
        for i,x in enumerate((509,1411)):
            f.text(x,280,('행사장','집')[i],50,(Y,G)[i])
            tasks=(('직원이 조작 설명','차례가 끝나면 초기화'),('게임 안의 안내','플레이어가 다시 시작'))[i]
            for j,task in enumerate(tasks):
                if k>=2*i+j:slot(f,x,476+202*j,task,(Y,G)[i],688)
    else:
        slot(f,960,250,'체험판 전용 앱 번호',Y,680)
        f.text(960,365,'Steamworks   ·   Demo App ID',33,M)
        for i,name in enumerate(('상점에서 찾기','설치할 파일','첫 화면 열기')):
            x=380+i*582
            if i<2:f.arrow(x+221,582,x+358,582,M,6)
            slot(f,x,582,name,G if k>=(2,1,3)[i] else M)
        f.text(960,801,('제품판과 연결','배포할 파일과 실행 설정','상점에서 내려받기','첫 화면 도착')[k],45,Y)

def doors(f,n,k,u,grab):
    if n==3:
        a=(2.6,min(11.2,4.8+u*7),18+6*u,10.9)[k]
        f.pic(210,208,620,577,grab('gate',a),ROOM)
        f.arrow(884,484,1124,484,Y)
        slot(f,1453,484,('첫 방','열쇠로 열기','다음 방','체험 종료?')[k],G,546)
        f.text(1453,674,'가상의 던전',38,M)
    elif n==6:
        a=(4.8+u*6.2,12.9,2.6,2.6)[k]
        f.pic(232,218,618,575,grab('gate',a),ROOM)
        f.arrow(901,478,1091,478,Y)
        slot(f,1442,389,'여기까지입니다',WHITE if k>0 else M,604)
        slot(f,1442,615,'다시 하기',G if k>=2 else M,604)
        f.text(1442,775,'종료 화면 예시',35,M)
    else:
        for i,x in enumerate((262,1076)):
            if n==8:
                a=(min(11,2.6+10*u) if k==0 else 10.9) if not i else (16 if k<2 else 17.1+min(8,(k-2+u)*4))
                crop=ROOM if not i else (1109,318,1595,770)
                title=('처음부터   ·   열쇠 획득','이어 하기   ·   열린 문')[i]
            else:
                a=(2.6,10.9 if k==0 or u<.41 else 2.6)[i]
                crop=ROOM
                title=('시작하기','열고 나가기' if u<.41 or k==0 else '다시 시작하기')[i]
            f.pic(x,220,580,539,grab('gate',a),crop)
            f.text(x+290,825,title,42,(G,Y)[i])

def jumps(f,n,k,u,grab):
    if n==9:
        a=(50,61+min(206,round(u*240)),301+round(299*u),267)[k]
        f.pic(444,179,1032,617,grab('retry',a/60),LANE)
        f.text(960,840,('처음 만나는 발판','일찍 뛴 첫 시도','다시 뛰면 넘어갑니다','첫 시도에서 껐다면?')[k],38,Y)
    else:
        for i,x in enumerate((104,1004)):
            a=(166,424)[i]+(round(180*u) if k==0 else 0)
            f.pic(x,283,804,480,grab('retry',a/60),LANE)
            if k>0:
                # Follow the takeoff foot on frames 166 and 424 in the same 616px crop.
                toe=x+round((176,272)[i]*804/616)
                edge=x+round(320*804/616)
                color=(Y,G)[i]
                f.dot(toe,706,color,38,True)
                f.line(toe,746,edge,746,color,5)
                f.line(edge,636,edge,752,color,5)
            f.text(x+402,219,('첫 시도','다시 시도')[i],43,(Y,G)[i])
        f.text(960,837,('어느 쪽이 넘을까요?','도약할 때의 발 위치','다듬을 시간 확보','출시 전 체험 기회와 비교')[k],39,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==14 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,13):
        f=Frame(TITLES[n-1],'피크민 4   ·   조작 예시')
        if n==1:
            a=(12.6,5+u*3.8,8.8,min(11.5,8.8+u*3))[k]
            txt=('흰 입김을 뿜는 상대','와치에 타고 접근','어디서 돌진할까요?','직접 느껴 보는 거리')[k]
        elif n==2:
            a=1.1+min(14,(k+u)*3.5)
            txt=('스위치 체험판   ·   이야기의 처음부터','저장 데이터 이어받기','직접 해 볼 기회','제작에 드는 시간은?')[k]
        else:
            a=(6+3.4*u,9.4,12.6,8.8)[k]
            txt=('돌진하는 순간','거리를 가늠하는 재미','개발팀과 퍼블리셔','어디까지 시험할까요?')[k]
        f.pic(400,173,1120,630,grab('pikmin',a),FULL)
        f.text(960,846,txt,38,Y)
    elif n in (3,6,8,14):
        f=Frame(TITLES[n-1],'유니티   ·   열쇠와 문')
        doors(f,n,k,u,grab)
    elif n in (9,10):
        f=Frame(TITLES[n-1],'유니티   ·   점프와 재도전')
        jumps(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'원리도')
        trial(f,n,k,u)
    return f.im
