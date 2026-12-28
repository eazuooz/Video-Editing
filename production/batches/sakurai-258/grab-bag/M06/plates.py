from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["어디서 뛰어야 하죠?","귀에 들리는 것까지","처음 보는 게 많던 시절","친구 하나가 알려 준 비밀","한번 알면 달라집니다","이번에는 반대로 해 봅시다","위에서 다시 본 길","같은 언덕, 다른 저녁","하늘에 감춘 것과 보여 준 것","처음 알려 준 사람","오늘 처음이라면","오늘의 비밀 하나"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


NES=(384,0,1536,1080)

def classic(f,n,k,u,grab):
    if n==2:
        moment=(5.3+1.6*u,6.9+.5*u,7.4+2*u,9.4+2.58*u)[k]
    elif n==1:
        moment=(22.4,22.4,22.4+.22*u,22.62+1.65*min(1,u*1.4))[k]
    else:
        moment=(22+.4*u,22.4,22.4,22.4+1.83*min(1,1.5*u))[k]
    f.pic(578,161,768,720,grab('nes',moment),NES)
    if n==4 and k==2:
        f.dot(951,758,Y,64,True)
        f.text(1571,670,'여기서 점프',44,Y)
        f.arrow(1475,705,1030,756,Y,6)
    if n==2:
        f.text(305,508,'게임 소리 끔',42,Y)

def cliff(f,n,k,u,grab):
    if n==6: moment=(1702+.3*u,1702.3+.5*u,1702.8,1702.8+.33*u)[k]
    elif n==7:moment=(1719.5+.62*u,1720.12+1.88*u,1722+2.85*u,1724.85)[k]
    elif n==8:moment=(1724.9+.64*u,1725.54+.84*u,1726.38+2.25*u,1728.64)[k]
    else: moment=1841.8+(k+u)*1.55
    f.pic(352,171,1216,684,grab('ship',moment),FULL)
    if n==6 and k==2:
        f.dot(974,305,Y,53,True)
        f.text(1740,391,'파워문',44,Y)
        f.arrow(1650,391,1048,314,Y,5)
    if n==7 and not k:
        f.text(1733,484,'잠시 뒤',36,M)

def two(f,n,k,u,grab):
    reveal=n==12 or k>0
    old=22.4+min(1,u*1.3)*1.83 if k==(0 if n==12 else 1) else (24 if reveal else 22.4)
    right=1726.4+2.25*u if k==(0 if n==12 else 2) else (1728.65 if k==3 or (n==12 and k==1) else 1702.8)
    f.pic(124,237,608,570,grab('nes',old),NES)
    f.pic(818,237,1013,570,grab('ship',right),FULL)
    f.text(428,191,'슈퍼 마리오브라더스',33,M)
    f.text(1324,191,'슈퍼 마리오 오디세이',33,M)
    if reveal:f.text(428,857,'어디서 뛸까?',42,G)
    if k>=2 or n==12:f.text(1324,857,'어떻게 저기까지 갈까?',42,Y)

def draw_choices(f,n,k,u):
    if n==3:
        f.text(960,231,'어떤 기대가 먼저 떠오르세요?',47,WHITE)
        for i,line in enumerate(('처음 만나는 규칙','새 기계에서 펼쳐질 풍경','기다렸던 다음 편')):
            if k<=i:break
            x=410+i*550
            if i==0:
                f.d.rounded_rectangle((x-157,410,x+157,598),14,outline=G,width=7)
                f.text(x,496,'?',99,G)
            elif i==1:
                f.d.rounded_rectangle((x-158,384,x+158,600),9,outline=G,width=7)
                f.d.polygon([(x-147,585),(x-28,450),(x+88,585)],fill=GRID)
                f.dot(x+82,462,Y,30)
                f.line(x,601,x,628,G,9)
                f.line(x-50,628,x+50,628,G,9)
            else:
                for j in range(2):
                    f.d.rounded_rectangle((x-149+j*157,414,x-11+j*157,603),13,outline=Y,width=6)
                    f.text(x-79+j*157,503,str(j+1),59,Y)
            f.text(x,726,line,39,WHITE)
        return
    if n==10:
        f.text(960,228,'같이 기억나는 것',48,M)
        for j,line in enumerate(('초록 버섯','텅 빈 하늘에서 점프','친구의 표정')):
            if j>k:break
            x=454+j*506
            f.dot(x,517,(G,G,Y)[j],194,True)
            if j:f.line(x-310,517,x-195,517,M,4)
            f.text(x,517,line,36,WHITE)
        if k==3:f.text(960,817,'처음 해 본 그날까지',52,Y)
        return
    for i,words in enumerate((('공략을 먼저 보면','위치를 안다','바로 뛴다'),('혼자 찾아보면','여기저기 뛴다','위치를 안다'))):
        if i>k:break
        y=317+i*260
        f.text(382,y,words[0],42,WHITE)
        for j in (1,2):
            x=529+470*j
            f.arrow(x-(353 if j==1 else 263),y,x-210,y,M,5)
            f.d.rounded_rectangle((x-200,y-71,x+200,y+71),20,outline=G if i==0 else Y,width=6)
            f.text(x,y,words[j],40,WHITE)
    if k>=2:f.text(960,803,('어느 쪽 기억이 남아 있나요?' if k==2 else '그 기억으로 새 게임을 고른다면?'),48,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,4):
        f=Frame(TITLES[n-1],'슈퍼 마리오브라더스')
        classic(f,n,k,u,grab)
    elif n in (6,7,8,11):
        f=Frame(TITLES[n-1],'슈퍼 마리오 오디세이')
        cliff(f,n,k,u,grab)
    elif n in (9,12):
        f=Frame(TITLES[n-1],'발견의 차이' if n==9 else '정리')
        two(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'플레이 경험')
        draw_choices(f,n,k,u)
    return f.im
