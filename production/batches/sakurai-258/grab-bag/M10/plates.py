from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["새로 나온 영화가 진짜로 이겨야 할 상대","새로 들어온 영화 한 편","오늘 밤 아홉 시부터 열한 시까지","여기서 잠깐, 어디에 둘까요?","조금만 하려다 한 판 더","게임마다 달라지는 한 판의 길이","내가 지웠는데 누구 판이 바뀔까?","한 판 더 하고 싶은 이유가 달라집니다","내 게임 옆에 무엇을 놓을까?","이 영상도 마찬가지예요","오늘 고를 이유 한 가지"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


PUYO=(0,0,1620,1080)

def film(f,n,k,u):
    if n==3:
        for j,word in enumerate(('방금 나온 영화','다시 보는 영화')):
            if k<j:continue
            y=333+256*j
            f.text(320,y,word,49,WHITE)
            f.line(689,y,1598,y,GRID,32)
            f.line(689,y,689+round(909*(min(1,u*1.5) if k==j else 1)),y,G if not j else Y,32)
            for x,label in ((689,'밤 9시'),(1598,'밤 11시')):
                f.text(x,y-81,label,40,M)
                f.dot(x,y,WHITE,16,True)
        if k>=2:f.text(945,800,'오늘 저녁   ·   2시간',52,Y)
        return
    if n in (1,2,10):
        f.text(960,236,'오늘 저녁에 볼 수 있는 시간   ·   2시간' if n!=10 else '지금 무엇을 눌러 볼까?',44,M)
        if n==1 and k==0:
            f.dot(960,549,Y,199,True)
            f.line(960,549,805,549,WHITE,10)
            f.line(960,549,960,413,Y,9)
            f.dot(960,549,G,14)
            return
        for j,label in enumerate((('신작 영화','좋아했던 영화','새로 들어온 영화') if n!=10 else ('인기 영상','새 영상','지금 보고 있는 영상'))):
            if n==1 and j==2:continue
            if n!=1 and k<j:continue
            x=475+491*j if n!=1 else 636+648*j
            color=(Y,G,WHITE)[j]
            f.d.rounded_rectangle((x-208,378,x+208,647),26,outline=color,width=6)
            f.d.polygon([(x-28,474),(x-28,552),(x+45,513)],fill=color)
            f.text(x,735,label,39,color)
        if n==2 and k>=1:f.text(966,427,'10년 전',32,WHITE)
    elif n==6:
        f.text(960,221,'같은 게임을 다시 켜도',47,WHITE)
        for j,words in enumerate((('조작이 낯설다','손이 기억한다'),('잠깐 한 판','긴 모험'))):
            y=401+j*228
            if j and k<2:continue
            for i,word in enumerate(words):
                if i and not k:continue
                x=549+i*822
                f.d.rounded_rectangle((x-296,y-76,x+296,y+76),21,outline=GRID,width=6)
                f.text(x,y,word,52,G if not i else Y)
        if k==3:f.text(960,820,'한 판에 쓰는 시간이 달라집니다',41,WHITE)
    else:
        f.text(966,254,'같은 퍼즐을 소개하는 두 문장',48,M)
        if k>=1:f.text(960,405,'색을 맞추는 퍼즐입니다',57,WHITE)
        if k>=2:
            f.arrow(960,508,960,592,G,7)
            f.text(960,701,'내가 잘할수록 친구 화면에 짐이 쌓입니다',55,Y)

def blocks(f,n,k,u,grab):
    if n==4:at=(46.31,46.31+.42*u,46.73,46.73+.52*min(1,u*1.8))[k]
    else:at=(47.23,71.86+u*3.75,75.61+u*3.25,78.86+u*3.14)[k]
    f.pic(368,171,1184,666,grab('tetris',at),FULL)
    if n==4 and k==2:
        f.d.rounded_rectangle((1093,628,1153,786),10,outline=Y,width=7)
        f.arrow(1539,629,1165,709,BG,12)
        f.arrow(1539,629,1165,709,Y,5)
    elif n==5 and k==2:
        f.d.rounded_rectangle((1209,221,1441,553),14,outline=G,width=6)

def combo(f,n,k,u,grab):
    if n==7:at=(55.82+.21*u,56.03+1.09*u,57.12+.67*u,57.79)[k]
    else:at=(67.5+1.26*min(1,u*1.5),68.76,68.76+.64*u,69.4)[k]
    raw=grab('puyo',at)
    f.pic(120,166,1044,696,raw,PUYO)
    if n==7:
        if k<2:
            f.text(1508,310,'왼쪽 판',44,M)
            f.pic(1220,388,576,350,raw,(97,747,635,1074))
        else:
            f.d.rounded_rectangle((775,195,1006,270),12,outline=BG,width=11)
            f.d.rounded_rectangle((775,195,1006,270),12,outline=Y,width=5)
            f.arrow(1012,224,1234,405,Y,7)
            f.text(1526,340,'오른쪽 판 위',42,M)
            f.pic(1235,427,554,182,raw,(1005,48,1364,166))
            if k==3:f.text(1512,727,'방해 뿌요 예고',45,Y)
    else:
        f.pic(1220,377,576,264,raw if k<2 else grab('puyo',68.7),(92,645,608,882))
        f.text(1508,302,'왼쪽에서 터진 횟수' if k<2 else '연쇄 순간 다시 보기',39,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (4,5):
        f=Frame(TITLES[n-1],'테트리스')
        blocks(f,n,k,u,grab)
    elif n in (7,8):
        f=Frame(TITLES[n-1],'뿌요뿌요 피버')
        combo(f,n,k,u,grab)
    elif n==11 or (n==10 and k==3):
        f=Frame(TITLES[n-1],'정리' if n==11 else '테트리스 · 뿌요뿌요 피버')
        if n==10:k,u=0,0.
        f.pic(83,266,834,486,grab('tetris',46.31+.91*min(1,u*1.5) if not k else 47.22),(48,0,1901,1080))
        f.pic(1050,266,729,486,grab('puyo',67.5+1.2*u if not k else 68.7),PUYO)
        f.text(500,811,'내 판에서 네 줄 지우기',40,G)
        f.text(1415,811,'연쇄로 상대 압박하기',40,Y)
    else:
        f=Frame(TITLES[n-1],'가상 사례')
        film(f,n,k,u)
    return f.im
