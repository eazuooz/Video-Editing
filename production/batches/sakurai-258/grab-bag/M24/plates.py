from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=9 else 10 for i in range(1,10)}
TITLES=["모니터 한 대를 셋이 원한다면","같은 게임이 두 장씩 생긴 이유","갖고 싶은 것부터 고르기","모니터를 두고 한 판","누가 먼저 눌렀을까?","이름 옆에 적힌 시간","왜 나중에 알려 줬을까?","이번에는 반대쪽에서","세 사람이 함께 가져가는 것"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def monitor(f,x,y):
    f.d.rounded_rectangle((x-224,y-151,x+224,y+132),16,outline=G,width=12)
    f.d.rectangle((x-198,y-124,x+198,y+88),fill=GRID)
    f.line(x,y+132,x,y+196,M,17)
    f.line(x-99,y+194,x+98,y+194,M,13)
    f.dot(x,y+108,G,6)
    f.line(x-115,y-3,x-30,y-86,M,7)
    f.line(x-83,y+8,x-29,y-45,M,7)


def gift(f,x,y,c):
    f.d.rectangle((x-84,y-39,x+84,y+74),fill=c)
    f.d.rectangle((x-96,y-67,x+96,y-27),fill=c,outline=BG,width=4)
    for s in (-1,1):
        cx=x+26*s
        f.d.ellipse((cx-29,y-115,cx+29,y-59),outline=WHITE,width=7)
    f.line(x,y-65,x,y+74,WHITE,13)


def heads(f,x,y,total,highlight,smile=False):
    for j in range(total):
        xx=x+j*255
        color=(G,Y,WHITE)[j] if j==highlight or smile else M
        f.dot(xx,y,color,76)
        for s in [-1,1]:f.dot(xx+26*s,y-12,BG,7)
        if smile or j==highlight:f.d.arc((xx-36,y-24,xx+36,y+42),15,165,fill=BG,width=7)
        else:f.line(xx-17,y+25,xx+17,y+25,BG,6)
        f.d.arc((xx-94,y+91,xx+94,y+230),180,360,fill=color,width=16)
        if not smile:
            f.line(xx+84,y+132,xx+117,y+13,color,15)
            f.dot(xx+117,y+5,color,18)


def names(f,n,k):
    monitor(f,450,472)
    f.text(450,754,'모니터 1대',47,G)
    f.line(801,249,801,755,GRID,4)
    f.text(1049,257,'신청자',39,M)
    f.text(1441,257,'신청 시각',39,M)
    for j,(name,clock) in enumerate(zip(['봄','여름','가을'],['10:11:17','10:12:03','10:13:42'])):
        y=385+j*151
        show=(n==6 and k==3) or n==7
        c=Y if show and j==1 else WHITE
        f.line(902,y+68,1699,y+68,GRID,4)
        if n==3 and (k==0 or k==1 and j>0): continue
        f.text(1049,y,name,49,c)
        f.text(1441,y,clock,55,c)
        if show and j==1:f.d.rectangle((904,y-64,1700,y+64),outline=Y,width=6)
    if n==6 and k>=2 or n==7:
        f.text(1301,827,'0초에 가장 가까운 사람',38,Y)


def games(f,n,k,u,t,grab,starts):
    if n==4:
        if k==0:sec=64.93+t/60%4.99
        elif k==1:
            for i,(name,label) in enumerate(zip(('봄','여름','가을'),('가위','보','보'))):
                x=414+546*i
                f.text(x,319,name,46,M)
                f.dot(x,552,G if i==0 else GRID,123)
                f.text(x,552,label,68,BG if i==0 else WHITE)
            f.note('가위바위보 한 판  ·  예시')
            return
        elif k==2:sec=69.97-min(5.0,(starts[3]-t)/60)
        else:sec=67.49+1.77*u
        f.pic(384,165,1152,648,grab('smash',sec),FULL)
        f.text(960,856,'기울어진 무대의 공방' if k!=3 else '느리게  ·  노란 불꽃을 따라가 보세요',33,G)
    else:
        if k==0:
            go=u>=0.45
            f.text(961,264,'신호를 기다리는 게임',40,G)
            f.dot(961,499,Y if go else GRID,126)
            f.text(961,499,'지금!' if go else '대기',57,BG if go else M)
            f.text(961,774,'첫 번째 입력' if u>=0.68 else '손가락을 준비하세요',41)
        elif k==1:
            f.text(960,237,'먼저 기술을 완성하면 승리',46,G)
            for j,(name,delay) in enumerate(zip(('봄','여름','가을'),(0.19,0,0.28))):
                y=378+153*j
                f.text(474,y,name,46)
                for i,key in enumerate(('↓','→','A')):
                    x=757+211*i
                    down=min(u,0.72)>=delay+0.16+0.23*i
                    f.d.rounded_rectangle((x-76,y-52,x+76,y+52),12,fill=G if down else GRID)
                    f.text(x,y,key,58,BG if down else M)
                if j==1 and u>=0.63:f.text(1459,y,'성공',51,Y)
            f.note('입력 순서 예시')
        else:
            heads(f,706,427,3,-1)
            f.text(962,757,'이미 정해진 승자' if k==2 else '이름을 적은 그때',52,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==9 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    label='대난투  ·  Spazbo4의 경기 예시' if n==4 and k!=1 else '얌얌코딩  ·  가상의 신청 예시'
    f=Frame(TITLES[n-1],label)
    if n in (3,6) or n==7 and k<2:names(f,n,k)
    elif n in (4,5):games(f,n,k,u,t,grab,starts)
    elif n==2:
        for i in range(2):
            x=462+310*i
            f.d.rectangle((x-98,325,x+98,630),outline=WHITE,width=9)
            f.text(x,489,'게임',51,G)
        f.text(462,708,'구입',37)
        f.text(772,708,'선물',37)
        if k>=2:
            f.d.rounded_rectangle((1125,330,1615,600),20,outline=G,width=9)
            for x in (1265,1475):
                f.dot(x,465,G,89,True)
                f.dot(x,465,G,34)
            f.text(1369,708,'그래픽 카드',39)
    elif n==8:
        f.text(405,285,'선물을 가져온 동료',38,Y)
        f.text(1476,285,'팀원들',38,G)
        heads(f,405,497,1,0,True)
        heads(f,1219,497,3,-1,True)
        right=k==0
        x=611+346*(u if right else 1-u if k==1 else 0)
        gift(f,x,482,G if right else Y)
        f.arrow(603 if right else 991,655,991 if right else 603,655,Y,9)
        if not right:f.text(810,777,'생일 선물',39,Y)
    else:
        monitor(f,491,483)
        heads(f,1030,443,3,1 if n==7 else -1,n!=1)
        f.text(1289,737,'손을 든 세 사람' if n==1 else '함께 웃은 세 사람',48,Y)
        if n==1 and k==3:f.text(490,785,'누가 가져갈까요?',43,G)
    return f.im
