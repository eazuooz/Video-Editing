from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=20 else 10 for i in range(1,21)}
TITLES=["칸이 사라지면 어떤 색이 남을까?","옛날 텔레비전이 두꺼웠던 이유","유리에 어떻게 그림을 그릴까?","하얀 점 하나를 확대하면","빛 한 줄의 여행","책상 한쪽을 다 쓰던 화면","누른 순간과 보이는 순간","한 장을 기다린다면","밝은 곳이 더 커 보인다","총이 화면을 바라본다","지금 빛이 들어왔나요?","같은 자리를 겨눴는데 빗나간 이유","줄 번호를 붙여 보면","홀수 줄 다음은 짝수 줄","두 번 그리는 동안 움직이면","게임기에서는 같은 줄로 돌아왔다","점수가 화면 밖으로 나간다면","화면 끝에 뭘 둘까?","다시 처음의 두 색으로","빛과 시간, 화면 가장자리"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def panel(f,x,y,w,h,c=GRID):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=16,outline=c,width=5)

def dual(f,a,b):
    f.text(497,237,a,43,G)
    f.text(1418,237,b,43,Y)

def checker(f,k,n):
    dual(f,'확대해서 보면','한 걸음 물러나면')
    f.text(960,843,'같은 두 색' if n==1 else '디더링  ·  Dithering',39)
    # Enlarge the spatially blended swatch, with identical mean RGB on both sides.
    for side in (0,1):
        amount=([0,.56,.86,.98] if n==1 else [0,.47,.82,.95])[k]*side
        x=145+921*side
        for i in range(12):
            for j in range(8):
                col=(61,116,228) if (i+j)%2==0 else (251,209,74)
                out=tuple(round(c+(v-c)*amount) for c,v in zip(col,(156,162.5,151)))
                f.d.rectangle((x+i*59,315+j*59,x+i*59+58,373+j*59),fill=out)

def tube(f,n,k,u):
    f.d.polygon([(184,423),(580,423),(1130,227),(1190,227),(1190,737),(1130,737),(580,541),(184,541)],fill='#142D34',outline=G,width=6)
    f.line(1161,259,1161,704,WHITE,10)
    f.d.rectangle((240,459,367,505),fill=Y)
    f.text(319,371,'전자총',39,Y)
    f.text(891,569,'진공',42,M)
    if n==2:
        f.text(1506,384,'브라운관',63)
        if k>=2:f.text(1506,521,'Cathode Ray Tube',37,G)
        if k>=3:f.text(1506,644,'CRT',52,Y)
    else:
        target=round(366+793*min(k+u,1))
        f.arrow(367,482,max(388,target),482,Y,8)
        if k>=1:f.dot(1161,482,Y,28)
        if k>=2:
            f.line(1214,482,1398,482,M,6)
            f.text(1542,482,'형광체',51,Y)
            f.text(1542,596,'빛이 나는 자리',36)
        f.text(960,836,'브라운관 단면  ·  경로를 단순화한 그림',33,M)

def sweep(f,k,u):
    # Stretch the first blanking interval into the sentence about retrace.
    pos=[u,1+max(0,(u-.32)/.68)*2,3+2*u,5+min(1,u/.78)*3][k]
    returning=k==1 and u<.32
    for i in range(8):
        y=266+72*i
        f.line(240,y,1350,y,GRID,14)
        fraction=max(0,min(1,(pos-i)/.87))
        if fraction:
            end=240+round(fraction*1110)
            f.line(240,y,end,y,G if pos<i+1 else '#408778',14)
            if fraction<1:f.dot(end,y,Y,23)
    f.text(1572,408,'잠깐 꺼짐' if returning else ('주사선' if k>=2 else '빛나는 점'),46,Y)
    f.text(1572,505,'한 줄씩',37)
    f.text(1572,596,'느리게 보기',31,M)

def desk(f,k):
    f.line(210,720,1710,720,Y,14)
    f.d.polygon([(495,383),(1034,284),(1124,284),(1124,634),(1034,634),(495,531)],fill='#17303b',outline=G,width=6)
    f.line(892,637,892,698,G,15)
    f.line(761,700,1034,700,G,13)
    f.line(1242,691,1583,691,WHITE,30)
    f.text(1416,594,'키보드',45)
    for x in [495,1124]:f.line(x,764,x,801,Y,5)
    f.line(495,784,1124,784,Y,6)
    f.text(804,846,'모니터 깊이',36,Y)
    if k==3:
        f.dot(1068,204,Y,32)
        f.d.rounded_rectangle((1038,234,1098,282),8,fill=Y)

def signal(f,n,k,u):
    for i in (0,1):
        y=380+302*i
        f.text(315,y,(['바로 표시','한 장 기다림'] if n==8 else ['제때 표시','늦게 표시'])[i],44,G if not i else Y)
        f.line(618,y,1698,y,GRID,9)
        if n==8:
            f.line(850,y-75,850,y+70,M,4)
            if i:f.line(850,y,1360,y,Y,14)
            if k>=i:f.dot(850+510*i,y,G if not i else Y,25)
        else:
            f.d.rectangle((838,y-35,1157,y+35),fill='#2a5e59')
            if k>i:f.dot(988+i*391,y,WHITE,23)
            if k>i:f.text(988+i*391,y-92,'빛 감지' if not i else '기다림이 끝난 뒤',38,G if not i else R)
    if n==8:
        f.text(850,218,'신호 도착',38)
        if k>=2:f.text(1104,555,'한 장  ≈  17밀리초',43,Y)
    else:f.text(997,190,'빛을 확인하는 시간',37)
    f.text(967,843,'시간 차이를 늘려 그린 예시',32,M)

def gun(f,k):
    for i in range(3):
        x=148+569*i
        f.d.rectangle((x,307,x+489,659),fill='#020606',outline=GRID,width=6)
        if i==0:
            f.dot(x+311,457,Y,68,True)
            f.dot(x+311,457,Y,20)
        if i==2 and k>=1:
            f.d.rectangle((x+244,390,x+378,524),fill=WHITE)
        f.text(x+245,748,['겨눈 자리','어두운 화면','표적만 밝게'][i],44,[M,G,Y][i])
    f.text(959,212,'광선총 재퍼  ·  순서를 나눠 본 그림',38)

def field(f,n,k,u):
    f.text(603,219,'줄을 8개로 줄인 예시',36,M)
    for j in range(8):
        y=316+j*68
        even=(j%2)==1
        f.text(196,y,str(j+1),39,M)
        f.line(272,y,979,y,GRID,27)
        if n==13:
            f.line(272,y,979,y,G,18)
        elif n==14:
            h=4*(k+u-int(even))
            if h>=j//2:f.line(272,y,979,y,Y if even else G,19)
        elif n==15 and (not even or k>=2):
            r=round(max(0,247**2-((j-3.5)*68)**2)**.5)
            x=539+153*int(even)
            f.line(x-r,y,x+r,y,Y if even else G,57)
        elif n==16 and not even:
            x=444+int(320*min(1,max(0,k-2+u)))
            f.line(x-83,y,x+83,y,G,43)
    for i,msg in enumerate({13:['컬러 NTSC','전체 525줄','화면 밖 신호 포함'],14:['홀수 줄  ·  첫 필드','짝수 줄  ·  다음 필드','비월 주사'],15:['1초에 약 60필드','두 필드씩 약 30쌍','움직인 거리'],16:['북미판 NES','같은 줄에 새 그림','240p']}[n]):
        if k>=i or n==13:f.text(1426,370+i*154,msg,44,[G,Y,WHITE][i])
    if n==15 and k>=2:f.arrow(1295,756,1548,756,Y,8)

def game(f,n,k,u,t,grab):
    if n==7:
        # Replay the same take, then isolate the airborne frame for the signal diagram.
        sec=[14+min(2.42,t/60),15.43+u*.48,15.91,15.91][k]
        f.pic(402,184,1112,625,grab('sonic',sec),FULL)
        if k>=2:
            f.dot(978,381,Y,65,True)
        if k==3:
            f.line(1043,381,1426,381,Y,6)
            f.arrow(1426,381,1592,381,Y,6)
            f.text(1710,381,'신호 도착',39,Y)
        f.text(960,851,'소닉 오리진스   ·   '+['점프 동작','같은 점프를 느리게','공중에 뜬 순간','이 한 장이 보이기까지'][k],37,M)
        return
    f.text(942,851,'소닉 오리진스   ·   테두리 가림을 가정한 비교',37,M)
    # Freeze for an identical A/B. No fake score drawn into the footage.
    im=grab('sonic',31.5)
    for i in (0,1):
        x=114+871*i
        f.pic(x,315,816,459,im,FULL)
        f.text(x+408,237,['그림 전체','테두리에 가려진 부분'][i],44,G if not i else Y)
        if i and k>=1:
            f.d.rectangle((x,315,x+815,773),outline=BG,width=46)
            f.d.rectangle((x+46,361,x+769,727),outline=Y,width=3)
        if not i:f.d.rectangle((x+18,329,x+222,434),outline=Y,width=5)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==20 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'얌얌코딩  ·  원리 도식' if n not in (7,17) else '게임 화면  ·  해설용 비교')
    if n in (1,19):checker(f,k,n)
    elif n in (2,3):tube(f,n,k,u)
    elif n==4:
        for i,c in enumerate(['#FF635D','#48DC87','#518AEC']):
            x=356+i*236
            f.d.rounded_rectangle((x-86,285,x+86,698),43,fill=c)
            f.text(x,776,['빨강','초록','파랑'][i],40,c)
        if k>=2:
            f.arrow(1022,493,1240,493,G,10)
            f.dot(1516,493,WHITE,178)
            f.text(1516,773,'멀리서 본 흰 점',41)
    elif n==5:sweep(f,k,u)
    elif n==6:desk(f,k)
    elif n in (7,17):game(f,n,k,u,t,grab)
    elif n in (8,12):signal(f,n,k,u)
    elif n==9:
        dual(f,'흰 점','주위에 번지는 빛')
        if k>=1:
            for i in range(212,47,-6):
                level=int(224*((212-i)/165)**2)
                f.dot(1418,544,(level+12,level+24,level+24),i)
        for x in (497,1418):f.dot(x,544,WHITE,50)
        f.text(960,838,'밝기 차이를 설명하기 위한 그림',35,M)
    elif n==10:
        panel(f,227,262,643,498,G)
        f.dot(506,504,Y,97,True)
        f.dot(506,504,Y,27)
        f.text(511,828,'화면',41,G)
        f.d.polygon([(1315,428),(1660,428),(1660,526),(1602,526),(1660,705),(1542,705),(1480,526),(1315,526)],fill='#364d54')
        f.dot(1315,476,G,25)
        f.text(1309,341,'빛 센서',45,G)
        if k>=2:
            f.arrow(559,502,1261,477,Y,8)
            f.text(1071,586,'화면의 빛',39,Y)
    elif n==11:gun(f,k)
    elif n in (13,14,15,16):field(f,n,k,u)
    elif n==18:
        dual(f,'그림 전체','보이는 영역')
        for i in (0,1):
            x=137+925*i
            f.d.rectangle((x,309,x+716,777),fill='#1b3540')
            for j in range(11):
                f.d.rectangle((x+j*65,628,x+j*65+63,677),fill=R if j in (0,10) else G)
            f.text(x+257,459,'점수  1200',42)
            if i:f.d.rectangle((x,309,x+716,777),outline=BG,width=70)
            if k>=1:f.d.rectangle((x+87,395,x+629,696),outline=Y,width=4)
        f.text(960,840,'노란 선 안쪽에 중요한 정보를 놓습니다.',37,Y)
    else:
        for i,word in enumerate(['한 줄씩','빛을 읽는 순간','보이는 영역']):
            x=402+553*i
            f.dot(x,493,Y if i==1 else G,201,True)
            f.text(x,493,word,43)
            if i:f.arrow(x-337,493,x-215,493,G,9)
    return f.im
