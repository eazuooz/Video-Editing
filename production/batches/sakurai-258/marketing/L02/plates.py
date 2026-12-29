from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=13 else 10 for i in range(1,14)}
TITLES=["이 거위는 뭘 하러 왔을까요?","제목과 사진으로 고르는 순간","해 볼 수 없을 때 무엇을 보나요?","정원 산책을 기대한 사람","둘 다 놓치는 이유","깜짝 놀랄 일은 남겨 두세요","친구에게는 뭐라고 부를까요?","화려한 게임이 나무 상자에 든 이유","담긴 것과 담는 방식","표지에 하나 더 붙이면","상점에 걸린 두 장을 비교해 볼까요?","첫 화면을 고를 때 하는 질문","어디까지 보여 줄까요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def panel(f,x,y,w,h,c):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=18,outline=c,width=5)

def cover(f,n,k,grab):
    # Critique the official still at its published pixel size. Keep the illustration separate.
    f.pic(323,211,276,498,grab('box',0),(0,0,276,498))
    f.text(461,777,'일본판 표지   ·   1996',33,M)
    f.text(461,832,'©1995 HAL Laboratory, Inc. / Nintendo.',24,M)
    if n==8:
        f.text(1196,285,'별의 커비 슈퍼 디럭스',54,WHITE)
        if k>=2:
            f.line(630,379,768,379,G,5)
            f.text(1000,379,'결이 보이는 배경',41,G)
            f.line(630,478,768,478,Y,5)
            f.text(1026,478,'도장처럼 찍힌 그림',41,Y)
        if k==3:f.text(1247,687,'게임을 몇 가지나 담았을까요?',46,WHITE)
    elif n==9:
        f.text(1249,235,'서로 다른 모드 6가지',46,G)
        for i in range(6):
            x=872+(i%3)*259
            y=337+(i//3)*190
            panel(f,x,y,230,165,G)
            f.text(x+115,y+85,f'{i+1}',59,WHITE)
        if k>=1:panel(f,833,308,825,414,Y)
        if k>=2:f.text(1246,799,'나무 상자 아이디어   ·   이토이 시게사토',36,Y)
    else:
        f.text(1212,226,'상점 표시 실험   ·   가상 예시',38,M)
        for i in range(2):
            x=837+441*i
            panel(f,x,309,321,368,M)
            f.text(x+161,500,'선물 상자',39,WHITE)
            if k>0 and i:
                f.dot(x+251,361,Y,93)
                f.text(x+251,361,'할인',49,BG)
        f.text(1218,789,'어디에 먼저 눈이 가나요?',43,G)

def video(f,n,k,u,grab):
    if n==11:
        for i,(name,t,crop) in enumerate((('산책로 위 거위',16,(640,305,1576,923)),
                                           ('정원사 뒤로 접근',22.25,(492,105,1620,850)))):
            x=109+i*885
            f.pic(x,207,810,535,grab('goose',t),crop)
            if k==3 and i:panel(f,x-9,198,827,553,Y)
            f.text(x+405,810,name,39,Y if k==3 and i else WHITE)
        return
    if n==1:
        sec=(16,16,16,min(23.3,21.9+u*2.8))[k]
        txt=('산책로에 선 거위','가상 제목   ·   평화로운 정원 산책','뭘 하는 게임일까요?','허리에서 떨어지는 열쇠')[k]
    elif n==2:
        sec=(24+min(3.8,4*u),27.8+min(2.1,u*3),29.5,16)[k]
        txt=('물고 달아나는 거위','아래쪽에 나타난 할 일','정원사의 열쇠 훔치기','사기 전에 확인할 수 있는 것')[k]
    elif n==4:
        sec=(16,17+u*2.9,22.4+u*.8,16)[k]
        txt=('정원 산책이 하고 싶다','사람을 놀라게 하는 거위','이런 장난이 재밌겠다','가상 제목   ·   평화로운 정원 산책')[k]
    elif n==6:
        sec=(20.6+min(1.65,u*2.6),22.25,22.25,22.25)[k]
        txt=('등 뒤로 다가갑니다','허리의 열쇠','무슨 장난을 칠까요?','결과가 나오기 전까지만')[k]
    else:
        sec=(22.25,22.25,22.25+min(4,4.6*u),26.5)[k]
        txt=('보기 전에 설명하지 않기','어떤 행동을 할 것 같아?','짐작한 행동과 실제 행동','다르면 한 가지만 바꾸고 다시 질문')[k]
    f.pic(405,175,1110,624,grab('goose',sec),FULL)
    if n==1 and k==3 and u>=.5:
        f.dot(1034,606,BG,53,True)
        f.dot(1034,606,Y,48,True)
    if n==6 and k in (1,2):
        f.dot(917,422,Y,48,True)
        f.arrow(694,337,862,402,Y,6)
    f.text(960,844,txt,39,G if k==3 else Y)

def promise(f,n,k):
    names={
     3:('체험판','마칠 지점 고르기','따로 시험하기','제목    ·    표지    ·    화면 사진    ·    소개 영상'),
     5:('바나나를 골랐는데','사과 맛이 난다면?','기대와 다른 경험','원하는 사람도 지나칩니다'),
     7:('친구에게 알려 주려는데','어떻게 줄여 부를까요?','슈퍼 스매시브라더스','대난투'),
     13:('약속할 재미','장난꾸러기 거위','남겨 둘 질문','열쇠를 가져올 수 있을까?')}[n]
    if n==13:
        for i in range(k+1):
            x=500+920*i
            f.text(x,319,names[2*i],42,M)
            f.line(x-322,414,x+322,414,G if i==0 else Y,5)
            f.text(x,534,names[2*i+1],52,WHITE)
        return
    if n==5:
        # Draw the two flavors as simple silhouettes, without any game sprites.
        f.d.chord((305,208,801,587),start=355,end=179,fill=Y)
        f.d.chord((293,172,822,499),start=355,end=179,fill=BG)
        if k>=1:
            f.arrow(878,461,1050,461,Y)
            f.dot(1290,463,R,119)
            f.dot(1430,463,R,119)
            f.line(1358,383,1374,277,G,12)
            f.d.ellipse((1369,254,1479,307),fill=G)
        f.text(960,751,names[k],53,WHITE)
    else:
        for i,name in enumerate(names):
            if i>k:break
            y=250+i*172
            if i>0:f.arrow(960,y-112,960,y-63,M,5)
            f.text(960,y,name,51 if i==k else 40,Y if i==k else M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==13 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'언타이틀드 구스 게임' if n in (1,2,4,6,11,12) else '일본판 패키지 분석' if n in (8,9,10) else '원리도')
    if n in (8,9,10):cover(f,n,k,grab)
    elif n in (1,2,4,6,11,12):video(f,n,k,u,grab)
    else:promise(f,n,k)
    return f.im
