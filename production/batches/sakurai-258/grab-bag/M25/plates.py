from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["저 위에 뭐가 있을까요?","눈 위에 난 길 하나","발자국 대신 제목 한 줄","똑같은 언덕을 다시 보면","예고편을 볼까 말까","정말 막혔을 때는","무엇을 남겨 둘까요?","처음 보는 사람의 눈","내가 먼저 본 것과 남이 본 것","딱 한 장면만 남겨 두기","다시 오지 않는 한 번"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def field(f,n,k,u):
    f.d.rounded_rectangle((337,183,1583,822),26,fill='#e5eff6')
    for x,y,r in [(450,270,40),(1484,290,47),(524,703,61),(1420,690,42),(637,385,28),(1207,312,41),(796,247,42)]:
        f.d.ellipse((x-r,y-r,x+r,y+r),fill='#bbd3dc')
        f.d.ellipse((x-r,y-r-10,x+r,y+r-10),fill=WHITE)
    for x in (645,1280):
        f.d.polygon([(x-55,183),(x+55,183),(x+85,221),(x-73,221)],fill='#9fbcc6')
    if n==2 and k<2:
        if k:f.text(960,500,'어디부터 걸을까요?',56,'#28505c')
    else:
        count=round(u*13) if n==2 and k==2 else 13
        for i in range(count):
            x=945+int(338*(i/12)**1.45)+15*(-1)**i
            y=751-41*i
            f.d.rounded_rectangle((x-9,y-17,x+9,y+8),9,fill='#658693')
            f.d.ellipse((x-9,y+12,x+9,y+21),fill='#658693')
        if n==3 and k:
            f.text(673,461,'오른쪽을 보세요',49,'#24465d')
            if k>=2:f.arrow(523,550,818,550,'#24465d',10)

def room(f,n,k,u):
    # The same three marks stay visible before and after the hint.
    for c in range(9):
        for j in range(6):
            x,y=212+c*98,207+j*98
            side=c in (0,8) or j in (0,5)
            f.d.rectangle((x,y,x+94,y+94),fill='#54605e' if side else '#263738')
            if side:
                f.d.rectangle((x,y+76,x+94,y+94),fill='#404f4e')
            if j==0 and c in (2,4,6) and not (c==4 and n==7 and k==3):
                order={2:3,4:1,6:2}[c]
                lit=n==7 and k>=2 and order<=int((k-2+u)*3)+1
                f.dot(x+47,y+40,Y if lit else '#3c4948',19)
                if lit:f.text(x+47,y+38,str(order),26,BG)
    leave=ramp(u,.1,.7) if n==7 and k==3 else 0
    py=round(575-319*leave)
    if n==7:
        f.line(309,189,993,189,G,9)
        if k==2:f.dot((651,847,455)[min(2,int(u*3))],247,Y,34,True)
        if k==3:
            f.d.rectangle((603,188,699,307),fill='#293a38')
    f.dot(652,py,Y,25)
    f.dot(652,py,BG,10)
    if n==8:
        if k==1:f.dot(651,247,Y,34,True)
        if k>=2:
            for i in range(6):
                f.dot(652-min(i,3)*55,575-max(i-3,0)*53,G,9)
    if n==11:
        for sign,col in ((-1,G),(1,Y)):
            if sign>0 and not k:continue
            for i in range(1,7):
                f.dot(652+sign*min(i,3)*55,575-max(i-3,0)*53,col,9)
    msgs={6:['출구는 어디지?','출구는 어디지?','힌트 하나만!','어느 벽일까?'],
          7:['위쪽 벽','어느 단추부터?','가운데부터','정답까지 본 뒤'],
          8:['방에 들어서자마자','미리 본 단서','발이 향한 곳','첫 기록'],
          10:['오늘 해 볼 일','게임 하나','처음 들어간 방','어디로 갔나요?'],
          11:['내가 처음 본 것','그다음에 볼 것']}
    f.text(1432,390,msgs[n][k],50,Y)
    second={6:'돌아갈까, 더 찾아볼까?',7:'단서 하나를 보고 찾기' if k<2 else '가운데 → 오른쪽 → 왼쪽',
            8:'친구의 플레이를 보기 전' if k<2 else '“왼쪽으로 먼저 갔다.”',
            10:'첫 선택을 남겨 두세요',11:'내가 남긴 한 줄' if not k else '친구가 고른 길'}
    f.text(1432,541,second[n],38,G)

def ridge(f,n,k,u,grab):
    if n==1:sec=(.1+u,1.1+2.95*u,4.05,4.05)[k]
    if n==4:sec=(4.05,4.05+1.57*u,5.62,5.62)[k]
    if n==9:sec=4.05
    f.pic(384,163,1152,648,grab('snow',sec),FULL)
    if n==4 and k>=2:
        f.d.rounded_rectangle((1018,364,1134,471),15,outline=Y,width=6)
        f.arrow(1278,311,1148,386,Y,8)
    if n==9 and k<2:
        f.dot(911,435,Y,35,True)
        f.arrow(731,526,864,462,Y,8)
    if n==9 and k>=2:
        f.d.line([(468,310),(570,306),(653,337),(810,319),(903,311),(1002,281),(1093,261)],fill=Y,width=7,joint='curve')
    if n==1 and k>=2:f.text(961,854,'첫 시선을 정해 두세요',40,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    f=Frame(TITLES[n-1],'야생의 숨결  ·  등반 장면' if n in (1,4,9) else '얌얌코딩  ·  첫 선택 실험')
    if n in (1,4,9):ridge(f,n,k,u,grab)
    elif n in (2,3):field(f,n,k,u)
    elif n==5:
        f.d.rounded_rectangle((380,201,1540,684),24,fill='#243739')
        if k<2:
            f.d.polygon([(885,311),(885,568),(1100,439)],fill=G)
            f.text(960,772,'일단 해 보고 나중에 볼까?' if k else '예고편',49,WHITE)
        else:
            for x in (749,1171):
                f.d.arc((x-137,376,x+137,497),0,180,fill=Y,width=14)
            f.text(960,772,'눈을 감고 기다리기',49,WHITE)
    else:room(f,n,k,u)
    return f.im
