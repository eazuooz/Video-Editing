from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["처음 보는 글자로 게임을 켰어요","글자를 가리고 다시 봅시다","그림 하나에 뜻이 둘이라면","글을 다 읽기 전에 보이는 것","움직임으로 보여줄 수도 있어요","이번에는 방향키를 내려놓으세요","중간에 길이 막히는 곳","처음 한 판까지 곧장 연결하면","첫 시도에서 막히면","결정만 눌러도 좋은 곳과 위험한 곳","처음 보는 사람에게 패드를 건네세요","말을 몰라도 한 판까지"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#1b3835'
COLS=(418,960,1502)

def sign(f,x,i,c):
    if i==0:
        f.dot(x-48,319,c,31)
        for a,b,d,e in ((-38,356,-54,424),(-46,383,19,351),(-51,425,14,411),(12,412,31,461),(-54,421,-122,468)):
            f.line(x+a,b,x+d,e,c,20)
        f.d.rectangle((x+48,414,x+121,498),fill=c)
    elif i==1:
        f.d.polygon([(x-129,370),(x-86,370),(x-16,311),(x-16,493),(x-86,433),(x-129,433)],fill=c)
        for r in (65,114):f.d.arc((x-r,402-r,x+r,402+r),305,415,fill=c,width=13)
    else:
        for side in (-1,1):
            f.d.polygon([(x,342),(x+122*side,312),(x+122*side,461),(x,488)],fill=c)
        f.line(x,342,x,488,BG,7)

def menu(f,n,k):
    for i,x in enumerate(COLS):
        f.d.rounded_rectangle((x-230,213,x+230,682),24,fill=PANEL,outline=Y if n in (6,11) and not i else GRID,width=6)
        if n!=1 or k>=2:sign(f,x,i,(G,Y,WHITE)[i])
        if n==3 and k>=2 and i==2:
            f.dot(x+96,321,Y,58)
            f.text(x+96,321,'?',74,BG)
        if n==2 and k==3 or n==3:
            f.text(x,595,('놀기','소리','도움말')[i],47,WHITE)
        else:
            for j in range((3,2,4)[i]):
                start=x-37*(2,1,3)[i] + 74*j
                f.d.rounded_rectangle((start-29,583,start+29,601),9,fill=M)
    if n in (6,11):
        f.text(960,802,'결정',48,Y)
        if k>=3:
            f.d.rounded_rectangle((551,315,1369,630),33,fill=BG,outline=Y,width=6)
            f.text(960,468,'첫 번째 모험',64,WHITE)

def name(f,k):
    if k==0:
        f.text(959,253,'모자 고르기',54,M)
        for i,x in enumerate(COLS):
            c=(Y,G,R)[i]
            f.d.pieslice((x-130,421,x+130,687),180,360,fill=c)
            f.line(x-143,554,x+195,554,c,28)
    elif k<3:
        f.text(960,265,'이름을 입력하세요',49,WHITE)
        f.line(593,421,1327,421,M)
        if k==2:
            for i,letter in enumerate('ΔΣΞΩΛΨΓΦΘΑΧΖΠΡΒΗ'):
                x=488+135*(i%8)
                y=558+145*(i//8)
                f.d.rounded_rectangle((x-53,y-53,x+53,y+53),10,fill=PANEL)
                f.text(x,y,letter,45,WHITE)
    else:
        f.text(960,421,'이름은 나중에',50,Y)
        f.text(960,607,'기본 모습으로 시작',64,G)

def footage(f,n,k,u,t,starts,grab):
    if n==4:
        sec=min(8,5.1+u*3) if k==3 else .8
        f.pic(591,170,738,691,grab('nes',sec),(383,0,1536,1080))
        if k in (1,2):f.dot(810,597,Y,40,True)
    else:
        sec=[3+.97*u,3.97+.45*u,4.42+1.58*u,6+2*u][k]
        f.pic(578,174,764,688,grab('puff',sec),(0,0,1200,1080))
        if k==1:f.d.rounded_rectangle((1099,585,1204,708),17,outline='#e1442c',width=8)
        if k==3 and u<.43:f.d.rounded_rectangle((614,418,739,557),17,outline='#e1442c',width=8)

def lane(f,n,t,k,u,grab):
    if n==8:
        frame=int(140*min(1,(k+u)/3))
    else:
        frame=round([166+101*u,301+123*u,424+176*u,600+52*u][k])
    f.pic(404,184,1112,664,grab('retry',frame/60),(1050,314,1666,682))
    if n==9 and k in (1,2):
        f.line(861,806,961,806,Y,10)
        f.text(903,865,'도약 지점  ·  제안',34,Y)
    if n==8 and k==0:f.text(960,299,'기본 모습으로 시작',44,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  메뉴 실험'
    if n==4:tag='슈퍼 마리오브라더스  ·  Gameplay Project'
    if n==5:tag='별의 커비  ·  Terua / LongplayArchive'
    if n in (8,9):tag='유니티  ·  발판 연습'
    f=Frame(TITLES[n-1],tag)
    if n in (1,2,3,6,11):menu(f,n,k)
    elif n in (4,5):footage(f,n,k,u,t,starts,grab)
    elif n==7:name(f,k)
    elif n in (8,9):lane(f,n,t,k,u,grab)
    elif n==10:
        f.text(960,320,'이 기록을 지울까요?',61,WHITE)
        for j,txt in enumerate(('취소','지우기')):
            x=650+j*620
            f.d.rounded_rectangle((x-245,489,x+245,648),22,fill=PANEL,outline=Y if j==0 else GRID,width=6)
            f.text(x,567,txt,51,WHITE if not j else R)
        if k>=2:f.arrow(911,564,1009,564,M)
    else:
        for i,title in enumerate(('놀기','첫 번째 모험','연습 시작')):
            x=COLS[i]
            f.d.rounded_rectangle((x-202,382,x+202,580),30,fill=PANEL,outline=Y,width=5)
            f.text(x,480,title,47,G)
            if i<2:f.arrow(x+216,480,x+318,480)
    return f.im
