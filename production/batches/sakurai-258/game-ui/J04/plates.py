"""J04. Use real input waits and matched crops. All duration examples are hypothetical."""
from early import CaptureFrame as Frame,G,M,Y,WHITE,GRID,R,BG
from math import sin,cos,pi

REFERENCE_SECONDS={f'{i:02}':18 if i<12 else 10 for i in range(1,13)}
TITLES=["멈췄나 싶어서 또 눌렀어요","문이 열리는 동안","문틈과 화면 구석","문이 먼저 열려 버리면?","화면이 바뀌고 있다는 신호","기다리는 동안 어디를 봤나요?","반대로 너무 빨라진다면","다 읽었는데도 못 움직여요","가장 늦게 끝나는 일","언제든 꺼내 쓸 표시","이 세계에 있을 법한 불빛","다음 행동까지가 기다리는 시간"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
DARK='#151523'
COPPER='#d17c44'


def audio_windows(scene):
    return ()


def flame(f,x,y,t,z=1):
    for i in range(9):
        r=round((83-5*i+2*sin(t*.12))*z)
        f.d.ellipse((x-r,y-r,x+r,y+r),fill=(41+6*i,31+4*i,19+3*i))
    f.d.arc((x-25*z,y-76*z,x+25*z,y-10*z),180,360,fill=COPPER,width=round(7*z))
    f.d.rectangle((x-37*z,y-39*z,x+37*z,y+44*z),fill='#7e4529',outline=Y,width=round(z*5))
    for h in (-44,44):f.line(x-46*z,y+h*z,x+46*z,y+h*z,COPPER,round(10*z))
    dx=sin(t*.118)*11
    f.d.polygon([(x+u*z,y+v*z) for u,v in [(-28,25),(-24,2),(-10,-12),(dx,-30+6*sin(.19*t)),(21,3),(26,27),(0,39)]],fill='#ffb632')
    f.d.polygon([(x-14*z,y+23*z),(x+2*z,y-z*5),(x+15*z,y+23*z),(x,y+35*z)],fill=WHITE)


def spin(f,x,y,t):
    for i in range(9):
        a=2*pi*(i/9+t/97)
        f.dot(x+round(39*cos(a)),y+round(39*sin(a)),(93+i*19,125+i*13,119+i*13),4+i)


def blackout(f,n,t,k,starts,grab):
    # Identical six-second transition on both passes.
    again=k>=2
    tick=t-(starts[2] if again else 0)
    tick=min(tick,398)
    src=grab('lock',tick/60)
    f.pic(354,169,1212,578,src,(90,318,845,678))
    if 49<=tick<306 and (again or n==10):
        if n==1:
            flame(f,1433,575,t,.96)
            f.text(1162,575,'방을 불러오는 중',36,Y)
        else:spin(f,1450,612,t)
    if n==1:
        f.text(960,809,'표시 추가' if again else '표시 없음',41,G if again else M)
    else:
        f.text(960,787,'작업 중' if k<3 else '실제 진행량을 알 때',44,WHITE)
        if k==3:
            f.line(642,856,1278,856,GRID,13)
            f.line(642,856,1044,856,Y,13)
            f.text(1395,853,'예시',31,M)


def doorway(f,n,t,k,starts,grab):
    wide=n in (8,12)
    if wide:
        j=min(539,60+t)
        if n==8 and k>=2:j=min(539,285+(t-starts[2])//2)
        src=grab('door',j/60)
        for i in range(2):
            x=94+883*i
            a=120+915*i
            f.pic(x,313,850,477,src,(a,380,a+702,774))
            ready=j>=(480,300)[i]
            f.text(x+425,227,('왼쪽   ·   ','오른쪽   ·   ')[i]+('입력 가능' if ready else '입력 대기'),40,G if ready else Y)
            f.line(x+30,822,x+820,822,G if ready else GRID,7)
    else:
        start=starts[2] if n==3 and k>=2 else 0
        j=min(299,30+(t-start)//2)
        src=grab('door',j/60)
        f.pic(398,193,1124,635,src,(126,379,823,773))
        if n==3 and k>=2:
            f.d.rounded_rectangle((1327,629,1481,783),24,fill=BG)
            spin(f,1404,707,t)
            f.text(960,861,'모서리에 표식을 더한 예시',30,M)


def elden(f,n,t,k,starts,grab):
    j=min(455,t)
    if n==5 and k>=2:j=min(345,142+(t-starts[2])//2)
    if n==6 and k<2:j=min(396,96+t//2+max(0,t-197)//3)
    if n==6 and k>=2:j=min(455,328+t-starts[2])
    src=grab('grace',1599.4+j/60)
    if n==5:
        f.pic(355,171,1210,681,src,FULL)
        if k==2:f.d.rounded_rectangle((405,584,957,765),17,outline=G,width=6)
        if k==3:f.d.rounded_rectangle((1222,789,1519,847),9,outline=Y,width=5)
    else:
        f.pic(106,239,1004,565,src,FULL)
        if k<=1:
            f.d.rounded_rectangle((825,755,1074,798),7,outline=Y,width=4)
            f.line(1074,776,1167,549,Y,5)
            f.pic(1167,444,661,161,src,(1360,960,1850,1079))
            f.text(1495,367,'오른쪽 아래 확대',39,Y)
        else:
            f.text(1470,391,'화면이 돌아온 뒤',40,G)
            f.text(1470,534,'글을 다 읽으셨나요?',43)


def timing(f,n,t,k,starts):
    if n==4:
        values=(3 if k<2 else 5,3)
        labels=('방 준비','문 열기')
        c='두 작업이 함께 끝나는 경우' if k<=1 else '문이 열린 뒤 2초 대기'
    else:
        values=(2,3,5)
        labels=('방 준비','문 열기','입력 열림')
        c='마지막에 열리는 입력까지 확인'
    f.text(960,222,c,44,Y)
    left=548
    step=214
    second=min(5,(t-(starts[2] if n==4 and k>=2 else 0))/60)
    for i in range(6):
        x=left+step*i
        f.line(x,324,x,743,GRID,3)
        f.text(x,803,str(i)+'초',35,M)
    for i,v in enumerate(values):
        y=387+i*139
        f.text(363,y,labels[i],44,WHITE)
        color=(G,Y,R)[i]
        f.line(left,y,left+step*v,y,GRID,34)
        f.line(left,y,left+step*min(second,v),y,color,27)
        f.dot(left+step*v,y,color,16,True)
        if second>=v:f.text(left+step*v+37,y,'완료',34,color,'l')
    if n==4 and k>=2:
        f.line(left+step*3,660,left+step*5,660,R,9)
        f.text(left+step*4,613,'2초',38,R)
    f.line(left+step*second,308,left+step*second,750,WHITE,3)


def hint(f,t,k,starts):
    f.text(960,248,'불러오는 시간 예시',42,M)
    for i in (0,1):
        left=710;right=1663; y=414+255*i
        if i and k==0:continue
        elapsed=t-starts[k] if k<3 else 0
        duration=360 if not i else 52
        f.text(415,y,'개발 중' if i==0 else '시간 단축 후',41)
        f.line(left,y+72,right,y+72,GRID,10)
        f.line(left,y+72,left+(right-left)*min(elapsed/duration,1),y+72,G,10)
        if elapsed<duration or k==3:
            f.text(left,y,'문 뒤에 있는 붉은 보석을 챙기세요.',43,WHITE,'l')
        else:f.text(left,y,'다음 방',42,G,'l')
    if k==3:f.text(960,837,'도움말 목록에서 다시 보기',35,Y)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    tag='얌얌코딩  ·  유니티 시연'
    if n in (5,6):tag='엘든 링  ·  Royalty Free Game Clips'
    if n in (4,7,9,11):tag='얌얌코딩  ·  설명용 예시'
    f=Frame(TITLES[n-1],tag)
    if n in (1,10):blackout(f,n,t,k,starts,grab)
    elif n in (2,3,8,12):doorway(f,n,t,k,starts,grab)
    elif n in (5,6):elden(f,n,t,k,starts,grab)
    elif n in (4,9):timing(f,n,t,k,starts)
    elif n==7:hint(f,t,k,starts)
    else:
        f.d.rectangle((275,221,1645,797),fill=DARK)
        if k<2:
            f.line(1420,222,1420,410,COPPER,8)
            flame(f,1420,528,t,1.6)
            f.text(873,517,'다음 방을 불러오는 중',45,Y)
        else:
            f.text(960,503,'다음 방 준비 완료',55,G)
            f.arrow(761,610,1159,610,G,9)
    return f.im
