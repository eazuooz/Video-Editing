from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["닿았는데 왜 돌아가지?","손끝으로 먼저 익히는 규칙","어제는 됐는데 오늘은 안 된다면","다음 조각을 읽는 습관","떨어지기 전에 보이는 답","눈으로 읽고 손으로 옮긴다","출시 전에는 누가 무엇을 볼까?","같이 놀 수 있다는 한마디","친구는 어디에 있을까?","동전 하나로 얼마나 오래 할 수 있을까?","무엇을 지키고 싶은가"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def mark(f,x,y,w,h,c):
    f.d.rounded_rectangle((x,y,x+w,y+h),9,outline=c,width=5)


def bar(f,n,t,k,u,starts,grab):
    a,b=354.40,356.93
    length=b-a
    sec=t/60
    if n==1:
        hold=sec>=3*length
        pos=a+sec%length if not hold else [a,354.65][int(sec/1.75)%2]
        item='보통 속도  ·  '+str(min(3,int(sec/length)+1))+' / 3' if not hold else ('처음 닿을 때' if pos==a else '회전한 뒤')
    elif n==2:
        pos=min(b,a+sec/4)
        item='¼ 속도' if pos<b else '손을 쓸 수 있는 시간'
    elif n==3:
        pos=a if k==1 else min(a+u*1.4,b)
        item='다른 기계라면?  ·  가정'
    else:
        pos=a+sec%length
        item='오락실이라면?  ·  가정'
    im=grab('tetris',pos)
    f.pic(115,161,784,660,im,(545,290,1329,950))
    if n!=1 or hold:
        mark(f,575,300,267,245,Y)
    f.text(1365,228,item,40,Y)
    if n==2:
        f.pic(1067,268,596,433,im,(916,383,1332,685))
        detail='처음 닿을 때' if pos<354.57 else '회전할 수 있다'
        f.text(1365,749,detail if k<2 else ('접촉  →  고정' if k==2 else '고정 지연  ·  Lock Delay'),47,G)
    elif n==10:
        for j in range(4):
            x=1095+180*j
            c=Y if j==0 else G if k>=2 else GRID
            f.dot(x,417,c,37)
            f.d.rounded_rectangle((x-52,469,x+52,584),23,fill=c)
        f.text(1095,652,'플레이 중',33,Y)
        if k>=2:f.text(1455,652,'대기 중',33,G)
        f.text(1365,766,['동전 한 개','계속 돌릴 수 있다면','다음 사람은 언제?','한 판의 길이도 중요하다'][k],43)
    else:
        for j,s in enumerate([a,354.65]):
            x=1045+343*j
            f.pic(x,306,300,240,grab('tetris',s),(970,406,1270,646))
            label=('닿음','회전')[j]
            f.text(x+150,597,label,37,(G,Y)[j])
        f.text(1365,743,('이 순간에 이미 굳는다면?' if k<2 else '달라지는 조작 타이밍') if n==3 else ('회전할 틈이 남았다' if hold else '오른쪽 끝에 주목하세요'),44)


def ahead(f,n,t,k,u,grab):
    if n==4:
        pos=214.20 if k<3 else 217.67+min(2.77,3.5*u)
    elif n==5:
        pos=(220.42,220.42,220.42,220.42+min(.86,1.14*u))[k]
    else:
        pos=min(222.25,221.12+t/120) if k==0 else 220.42+min(1.83,2.05*u) if k in (1,2) else 222.2
    im=grab('tetris',pos)
    f.pic(100,181,1088,612,im,FULL)
    x=1504
    if n==4:
        mark(f,883,238,198,288,Y)
        f.text(x,234,'2002년  ·  첫 가이드라인',35,G)
        f.pic(1350,297,308,354,im,(1400,198,1708,552))
        f.text(x,740,['예고 창','순서와 색','맨 아래 막대','오른쪽 한 칸을 비워 두기'][k],41,Y)
    elif n==5:
        if k<3:
            mark(f,566,326,157,44,G)
            f.pic(1252,316,504,345,im,(798,162,1134,392))
        else:
            f.pic(1311,224,386,508,grab('tetris',221.15),(1080,495,1273,1003))
            mark(f,1554,529,118,177,Y)
        f.text(x,776,['하늘색 막대','착지할 자리','고스트 피스','오른쪽 끝으로'][k],42,Y)
    else:
        for j,s in enumerate((221.15,222.20)):
            y=226+j*297
            f.pic(1308,y,392,144,grab('tetris',s),(216,820,531,936))
        f.arrow(x,435,x,500,Y,7)
        f.text(x,783,'48줄  →  52줄',47,G)


def pad(f,x,y,c):
    f.d.rounded_rectangle((x-69,y-37,x+69,y+37),31,fill=c)
    f.line(x-50,y,x-20,y,BG,7)
    f.line(x-35,y-15,x-35,y+15,BG,7)
    f.dot(x+25,y+7,BG,7)
    f.dot(x+43,y-6,BG,7)


def promise(f,n,k):
    if n==7:
        f.text(960,244,'둘이 하는 퍼즐을 출시한다면',49,Y)
        for i,label in enumerate(['연령 등급','기기','온라인 서비스','회사 원칙']):
            x=333+418*i
            c=G if k>=[1,2,2,3][i] else GRID
            f.line(x,391,x,603,c,6)
            f.dot(x,497,c,20)
            f.text(x,345,label,44,WHITE if c==G else M)
            if c==G:f.text(x,660,['표현 수위','조작 방식','접속 조건','내부 확인'][i],40,G)
        if not k:
            for x in [752,1168]:pad(f,x,735,Y)
        return
    if n==11:
        for i,x in enumerate([535,1385]):
            c=G if not i else Y
            f.dot(x,340,c,58)
            f.d.rounded_rectangle((x-92,413,x+92,570),38,fill=c)
            f.text(x,691,('한 번 더 돌릴 기회','기다리는 사람의 차례')[i],48,c)
        if k:
            f.arrow(716,435,1204,435,WHITE,8)
            f.arrow(1204,506,716,506,WHITE,8)
        return
    f.d.rounded_rectangle((210,265,840,687),35,fill='#183739')
    f.text(525,369,'상점 소개',41,M)
    f.text(525,481,'친구와 함께!' if n==8 or k==0 else '한 기기에서 둘이',56,Y)
    if n==9 and k>=1:f.text(525,596,'컨트롤러 두 개 필요',40,WHITE)
    f.arrow(897,478,1044,478,G,9)
    mark(f,1153,213,505,238,G)
    f.text(1405,332,'게임 실행',42)
    for j in range(2):
        if n==9 or not j or k>=2:pad(f,1276+254*j,512,[G,Y][j])
    if n==9:
        f.d.rounded_rectangle((1153,613,1658,742),22,fill='#33554D')
        for x in (1113,1610):
            f.d.rounded_rectangle((x,637,x+91,778),18,fill=G)
        f.line(1207,703,1604,703,M,5)
        for j,x in enumerate((1276,1530)):
            c=(G,Y)[j]
            f.dot(x,610,c,40)
            f.d.rounded_rectangle((x-51,658,x+51,731),17,fill=c)
            for knee in (x-32,x+32):f.line(knee,723,knee,766,c,24)
    else:f.text(1405,673,['실행 파일도 검토','어떻게 같이 하지?','패드 한 대 더','온라인으로 될 줄 알았는데'][k],40,G)
    f.note('친구가 어디에 있어야 할까요?' if n==8 else '게임을 켜기 전에 알 수 있는 조건')

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='테트리스  ·  TDC Lost' if n<=6 or n==10 else '가상의 퍼즐 게임' if n!=11 else '기준을 정하는 이유'
    f=Frame(TITLES[n-1],tag)
    if n in (1,2,3,10):bar(f,n,t,k,u,starts,grab)
    elif n in (4,5,6):ahead(f,n,t,k,u,grab)
    else:promise(f,n,k)
    return f.im
