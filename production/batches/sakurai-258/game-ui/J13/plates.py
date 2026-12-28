from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["이걸 누르면 뭐가 바뀔까요?","한 줄 더 쓸 수 있다면","이름을 가려 보면 보입니다","열어 볼 이유를 써 주세요","실제 장비 화면에서 찾아볼게요","당장 만들 수 있을까요?","긴 설명을 한 줄로 줄이기","이름부터 고쳐도 됩니다","기술 용어는 동작으로 보여 주세요","설명이 꼭 같은 자리에 있어야 할까?","처음 보는 친구에게 딱 하나만 물어보세요","누르기 전에 알 수 있도록"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

PANEL='#193638'
NAMES=('탐험','정비','일지')
HELP=('다음 마을까지 걸어갑니다.','배터리를 갈고 도구를 바꿉니다.','지난 여정을 다시 읽습니다.')

def bar(f,x,y,text,wide=510,c=PANEL):
    f.d.rounded_rectangle((x-wide//2,y-54,x+wide//2,y+54),18,fill=c)
    f.text(x,y,text,42,BG if c==G else WHITE)

def menu(f,x,y,idx,labels=NAMES):
    for j,s in enumerate(labels):bar(f,x,y+151*j,s,487,G if idx==j else PANEL)

def robot(f,n,k,u,grab):
    f.pic(164,194,629,629,grab('beacon',.2+u*2.57),(420,0,1500,1080))
    i=2 if n==4 and k==3 else 1
    label=HELP[i]
    if n==1:label=('정비','정비','수리할까?   장비를 바꿀까?','열기 전에 알려 준다면?')[k]
    if n==11 and k<2:label='배터리는 어디에서 바꿀까요?'
    for j,name in enumerate(NAMES):
        bar(f,1018+286*j,456,name,260,G if i==j else PANEL)
    if n!=1 or k>=2:bar(f,1303,695,label,883)

def upgrade(f,n,k,u,grab):
    if n==5:
        sec=24.5+2.9*min(1,(k+u)/2)
        f.pic(338,164,1244,700,grab('slime',sec),FULL)
        if k>=1:
            y1,y2=(276,334) if k==1 else (381,467)
            f.d.rounded_rectangle((883,y1,1277,y2),11,outline=Y,width=6)
    else:
        shot=grab('slime',25.6)
        f.pic(153,301,922,280,shot,(824,489,1424,671))
        f.pic(1222,301,499,274,shot,(1575,45,1857,200))
        f.text(611,229,'재료와 비용',43,M)
        f.text(1471,229,'가진 돈',43,M)
        if k:f.text(604,673,'보유 0개   /   필요 10개',52,Y)
        if k>=2:f.text(960,791,'비용 450   ·   가진 돈 250   ·   200 부족',51,G)

def helptext(f,n,k,u):
    if n==2:
        menu(f,960,265,1)
        bar(f,960,776,'정비 화면으로 갑니다.',1100)
    if n==3:
        bar(f,960,314,'정비',522,G)
        f.text(960,537,'정비 화면으로 갑니다.',62,WHITE)
        if k:
            f.d.rectangle((663,455,792,604),fill=BG)
            f.line(673,579,776,579,R,7)
        if k==3:f.text(960,749,HELP[1],53,G)
    if n==7:
        f.text(960,308,'흡입 장치에 부품을 더해서 자원을 얻을 수 있게 한다.',55,M)
        if k>=2:
            f.text(960,493,'어디에서?    무엇을?',57,Y)
            f.arrow(960,562,960,653)
        if k==3:bar(f,960,748,'바위에서 광석을 빨아들입니다.',1005,G)
    if n==8:
        for j,txt in enumerate(('1인용','2인용')):
            x=591+738*j
            if k>=j:bar(f,x,335,txt)
            if k>=2:f.arrow(x,434,x,578,Y)
            if k==3:bar(f,x,693,('혼자 고치기','함께 고치기')[j],551,G)
    if n==9:
        f.text(553,277,'키 반복',52,Y)
        hold=k>=1
        f.d.rounded_rectangle((432,398,674,606),21,fill=G if hold else GRID)
        clr=BG if hold else WHITE
        f.line(553,440,553,521,clr,18)
        f.d.polygon(((504,507),(602,507),(553,562)),fill=clr)
        if hold:f.text(553,726,'누르고 있어요',43,M)
        menu(f,1330,319,int(u*3)%3 if k==2 else 2 if k==3 else 0)
    if n==10:
        i=int(u*3) if k==3 else 1
        i=min(2,i)
        x=530
        menu(f,x,275,i)
        y=275+i*151
        if k==0:bar(f,1017,807,HELP[i],1090)
        elif k==2:
            f.d.rounded_rectangle((516,376,1218,643),17,fill='#62372e')
            f.text(914,453,'배터리를 갈고',42)
            f.text(914,560,'도구를 바꿉니다.',42)
        else:bar(f,1286,y,HELP[i],873)
    if n==12:
        bar(f,960,324,'정비',505)
        f.arrow(960,458,960,569)
        bar(f,960,703,HELP[1],987,G)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  도움말 시안'
    if n in (1,4,11):tag='유니티 로봇  ·  메뉴 합성'
    if n in (5,6):tag='슬라임 랜처 2  ·  Marie Moonflower'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,11):robot(f,n,k,u,grab)
    elif n in (5,6):upgrade(f,n,k,u,grab)
    else:helptext(f,n,k,u)
    return f.im
