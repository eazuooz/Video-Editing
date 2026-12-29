from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=33 else 10 for i in range(1,34)}
TITLES=["방향키를 놨는데 물건을 받았어요","게임기에 키보드를 꽂던 날","작은 가방에 챙길 세 가지","내 프로그램에 남은 자리","켜자마자 이름부터 묻습니다","계산기 옆의 게임 작업실","글자를 쳤더니 움직이는 그림이","여섯 줄로 줄여 보면","매번 명령을 새로 쓸까요?","번호는 영부터 방향은 하나부터","움직이기 전에 정할 것","모양 한 군데만 바꾸기","같은 그림의 다른 색","그림이 미리 들어 있다는 이점","속도를 바꿀 때","거리를 바꿀 때","움직이는 방향에 어울리는 자세","딱 저 별을 향하려면","이제 매번 위치를 직접 정합니다","같은 순간에 손을 떼도","남은 속도까지 기억하면","목표가 달라지면 느낌도 달라집니다","하늘 아래 발판을 깔아 보죠","같은 타일을 반복하는 이유","램프를 놓았더니 풀이 파래졌어요","열여섯 픽셀의 경계","한 줄 올리면 해결됩니다","전원을 끄면 어떻게 될까요?","테이프에 담아 두는 방법","처음 장면의 비밀","거실에서 시작하는 실험","다음 실험은 여러분 차례입니다","한 번 더 실행하기"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from PIL import Image
from math import sin,cos,pi
PANEL='#203638'
PALE='#fff3ca'
SLOTS=[[10],[],[],[],[],[],[0],[],[0],[0],[],[0,1],[1,2],[],[0,4],[0,3],[],[0],[],[6,5],[],[6,5],[7],[7],[7,8],[8],[8,9],[],[],[10],[],[5],[]]

def chip(f,x,y,s,c=G,width=512,sz=43):
    f.d.rounded_rectangle((x-width//2,y-47,x+width//2,y+47),14,fill=PANEL,outline=c,width=3)
    f.text(x,y,s,sz,c)

def layer(f,grab,mode,t,x,y,w,h,clip):
    frame=grab('courier',mode*4+min(239,max(t,0))/60)
    region=tuple(v*6 for v in clip)
    f.im.paste(frame.crop(region).resize((w,h),Image.Resampling.NEAREST),(x,y))

def run_again(t,k,starts):
    return min(239,t-(starts[2] if k>=2 else 0))

def coast(t,k,starts,release):
    # Match the first pass to the spoken release. Show one full-speed replay.
    if k==3:
        return t-starts[3]
    if t<=release:
        return max(0,90+(t-release)//2)
    return min(239,90+max(0,t-starts[2])//2)

def deliveries(f,n,k,t,starts,grab):
    if n==32:
        tick=min(239,max(0,t-144)) if k<2 else min(239,t-starts[2])
    else:
        tick=coast(t,k,starts,307 if n==1 else 185)
    layer(f,grab,5 if n==32 else 10,tick,136,188,1648,616,(32,45,268,133))
    if n==32:
        x=136+round((176-32)*1648/236)
        f.line(x,312,x,743,Y,5)
        chip(f,x,260,'목표',Y,251,36)
    if tick<90:chip(f,397,693,'입력   →',G,344)
    else:chip(f,397,693,'손을 뗌',Y,344)
    if tick>=145 and n!=32:chip(f,1433,683,'수령 완료',Y,357)
    caption='목표선에 멈추기' if n==32 else '버튼을 놓은 뒤의 거리'
    if n!=32:caption+= '   ·   원래 속도로 다시 보기' if k==3 else '   ·   느리게 보기'
    f.text(960,849,caption,38,WHITE)

def fan(f,n,k,t,starts,grab):
    tick=run_again(t,k,starts)
    layer(f,grab,0,tick,138,179,882,686,(70,7,259,154))
    cx,cy=558,524
    if n==18:
        for i in (0,1):
            a=i*pi/4
            f.line(cx,cy,cx+round(280*sin(a)),cy-round(280*cos(a)),G,4)
        f.text(655,287,'★',66,Y)
        for i,st in enumerate(('위','오른쪽 위','두 방향 사이')):
            chip(f,1409,310+162*i,st,Y if i==2 else G)
    elif n in (9,10):
        f.text(1390,232,'그림 번호      방향 번호',36,M)
        for i in range(8):
            c=Y if k==3 or i==k else G
            y=306+i*67
            f.text(1252,y,i,39,c)
            if n==10 or k>=2:
                f.arrow(1350,y,1430,y,c,4)
                f.text(1540,y,i+1,39,c)
    else:
        f.text(1384,288,'로봇 한 종류',45,WHITE)
        f.arrow(1384,360,1384,487,Y)
        chip(f,1384,579,'8개 방향으로',Y)
        if k>=2:f.text(1384,746,'배경은 같은 자리',42,G)

def double(f,n,k,t,starts,grab):
    labels={12:('불꽃','날개'),13:('주황 팔레트','민트 팔레트'),
            15:('기본 속도','더 빠르게'),16:('긴 거리','짧은 거리'),
            20:('빠르게 멈춤','천천히 멈춤'),22:('바로 서기','더 미끄러지기'),
            25:('풀만 놓기','파란 램프 추가'),27:('같은 구역','한 타일 위로')}
    tick=run_again(t,k,starts)
    if n==20:
        tick=coast(t,k,starts,218)
        f.text(960,215,'원래 속도' if k==3 else '느리게',31,M)
    for i,mode in enumerate(SLOTS[n-1]):
        x=96+i*892
        col=(G,Y)[i]
        f.text(x+417,220,labels[n][i],43,col)
        if n in (12,13):
            # At full separation keep the upper robot at the same center in each panel.
            tick=175+t%56
            top=20
            layer(f,grab,mode,tick,x,294,836,500,(138,top-12,182,top+14))
        elif n in (15,16):
            if k<2:tick=min(239,t//2)
            f.text(960,215,'느리게' if k<2 else '원래 속도',31,M)
            layer(f,grab,mode,tick,x,285,836,534,(34,0,286,161))
            if k in (1,3):
                f.line(x+249,351,x+330,351,PALE,4)
                f.line(x+502,351,x+583,351,PALE,4)
        elif n in (20,22):
            layer(f,grab,mode,tick,x,302,836,449,(25,27,267,157))
            if tick>=90:
                xx=x+round((164-25)*836/242)
                f.line(xx,335,xx,440,WHITE,3)
                f.line(xx,563,xx,694,WHITE,3)
                chip(f,x+219,649,'손을 뗌',Y,296,34)
            else:chip(f,x+219,649,'입력    →',G,296,34)
            if n==22:
                xx=x+round((176-25)*836/242)
                f.line(xx,349,xx,440,Y,4)
                f.line(xx,563,xx,709,Y,4)
            if tick>=165:f.text(x+418,813,'12칸 더 이동' if i==0 else '50칸 더 이동',39,col)
        else:
            layer(f,grab,mode,tick,x,296,836,513,(136,120,201,160))
            if n==27 or k>=2:
                f.d.rectangle((x+309,604,x+514,809),outline=Y,width=4)
            if n==27 and i:f.arrow(x+263,656,x+263,525,WHITE)

def ground(f,n,k,t,grab):
    if n==23:
        layer(f,grab,7,t,121,165,1678,676,(0,51,320,180))
        if k>=2:f.d.rectangle((711,692,1213,733),outline=Y,width=5)
    elif n==24:
        layer(f,grab,7,t,144,268,1632,408,(96,138,224,170))
        for i in range(16):
            x=144+102*i
            f.d.rectangle((x,447,x+102,549),outline=Y if k>=1 else M,width=3)
        f.text(960,777,'8 × 8픽셀 배경 타일',44,G)
    else:
        layer(f,grab,8,t,220,209,624,624,(152,136,184,168))
        f.d.rectangle((376,365,688,677),outline=Y,width=6)
        f.line(532,368,532,674,WHITE,2)
        f.line(379,521,685,521,WHITE,2)
        f.text(1345,315,'16 × 16픽셀',59,Y)
        f.text(1345,456,'배경 타일  2 × 2장',41,WHITE)
        if k>=2:
            chip(f,1345,623,'같은 팔레트',G)
            f.arrow(1051,621,729,621,G)

def keyboard(f,k):
    f.d.rounded_rectangle((132,290,1282,747),30,fill='#e9dcc0')
    for j in range(5):
        for i in range(12):
            x=161+i*92
            y=331+j*78
            if j==4 and 3<i<9:continue
            f.d.rounded_rectangle((x,y,x+(524 if j==4 and i==3 else 72),y+59),8,fill='#ad4435' if i==11 or j==0 else '#3a3d46')
    f.text(700,810,'전용 키보드',40,G)
    if k>=1:
        f.d.rounded_rectangle((1370,282,1730,485),18,fill='#b05247')
        f.d.rectangle((1400,393,1700,453),fill=BG)
        f.text(1550,347,'카트리지',38,WHITE)
    if k>=2:
        f.d.rectangle((1391,539,1706,778),fill=PALE)
        f.d.rectangle((1391,539,1418,778),fill='#e49b4a')
        f.text(1560,660,'프로그래밍 교재',33,BG)
def techniques(f,n,k):
    if n==4:
        for row in range(50):
            for col in range(40):
                x=208+18*col
                y=188+13*row
                color=G if k>=2 or k==1 and row==0 else GRID
                f.d.rectangle((x,y,x+12,y+8),color)
        f.text(1370,294,'약 2KB',73,Y)
        f.text(1370,466,'40자 × 50줄',54,WHITE)
        f.text(1370,603,'영문 1자당 1바이트 가정',36,M)
        f.text(1370,699,'용량을 비교하는 예시',36,M)
    elif n in (5,6):
        f.d.rounded_rectangle((298,203,1622,811),39,fill=PANEL,outline=GRID,width=6)
        f.text(960,326,'이름을 입력해 주세요' if n==5 else '어떤 도구를 쓸까요?',42,G)
        if n==5:
            f.text(960,491,('▏','날개 달린 배달부','안녕하세요, 배달부!','오늘의 운세를 볼까요?')[k],54,WHITE)
            if k==3:chip(f,960,688,'메뉴로 가기',Y)
        else:
            for i,text in enumerate(('계산기','음악','GAME BASIC')):
                chip(f,542+i*418,547,text,Y if i==2 and k else M,395,39)
            if k>=2:f.text(960,698,'한 줄 쓰고 실행해 보기',43,G)
    elif n==8:
        for j,st in enumerate(('그림 사용 켜기','로봇 모양 고르기','0번부터 7번까지 반복','    방향을 번호 + 1로 지정','반복 끝','이동 시작')):
            y=232+j*97
            c=Y if (1,1,2,2,2,3)[j]==k else WHITE
            f.text(472,y,(j+1)*10,40,M)
            f.text(615,y,st,46,c,'l')
        f.text(960,826,'역할을 설명하는 의사코드',34,G)
    elif n==14:
        for row,line in enumerate(["..#.....#..","..##...##..","..#######..",".#########.",".#..#..#.#.",".#.......#.","..#######..","....###...."]):
            for col,c in enumerate(line):
                x=223+49*col
                y=309+49*row
                f.d.rectangle((x,y,x+43,y+43),fill=Y if c=='#' else PANEL)
        f.arrow(844,512,1069,512)
        chip(f,1420,512,'그림 번호   0',G,578,50)
        f.text(960,805,'도안을 한 번 넣어 두고 다시 사용',41,WHITE)
    elif n==17:
        for i,x in enumerate((553,1354)):
            f.dot(x,407,Y,48)
            f.line(x,452,x,603,WHITE,21)
            sign=1 if k%2 else -1
            for j in (-1,1):
                f.line(x,489,x+j*95,497+j*sign*60-i*91,G,17)
                f.line(x,603,x+(104-i*46)*j,725-i*38*j*sign,WHITE,18)
            if i:
                for x1 in (x-120,x+120):f.line(x1,288,x1,735,GRID,6)
            f.text(x,810,('옆으로 걷기','위로 오르기')[i],41,G)
    elif n in (28,29):
        f.d.rounded_rectangle((348,264,1572,713),38,fill=PANEL,outline=WHITE,width=5)
        for i,x in enumerate((694,1226)):
            if n==28:
                f.d.rectangle((x-59,348,x+59,633),fill=Y if i else G)
                f.d.rectangle((x-25,331,x+25,349),fill=WHITE)
                f.text(x,422,'+',51,BG)
            else:
                f.dot(x,477,WHITE,128,True)
                f.dot(x,477,G,43,True)
        if n==29:f.line(694,605,1226,605,Y,6)
        f.text(960,803,'건전지 두 개  ·  메모리에 전원 공급' if n==28 else '데이터 레코더  ·  카세트테이프에 기록',44,G)
    else:
        rows={
          2:['거실의 게임기','키보드 연결','1984년 6월  ·  패밀리 베이식'],
          11:['DEF MOVE    모양과 방향','속도와 거리','MOVE    이동 시작'],
          19:['입력 확인   →','가로 위치를 바꿉니다','SPRITE    새 위치에 표시'],
          21:['버튼에서 손을 뗌','속도를 조금씩 줄이기','위치에 남아 있는 속도 더하기'],
          31:['게임을 해 본다','작은 규칙 하나를 고친다','다시 해 본다'],
          33:['그림 하나','숫자 하나','실행해 보기']}[n]
        for i,text in enumerate(rows):
            chip(f,960,286+216*i,text,G if i<=k or n==33 else M,1150,51)
            if i<2:f.arrow(960,348+216*i,960,436+216*i,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==33 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    live=n in (1,7,9,10,12,13,15,16,18,20,22,23,24,25,26,27,30,32)
    f=Frame(TITLES[n-1],'유니티  ·  달빛 배달 실험' if live else '패밀리 베이식  ·  원리도')
    if n in (1,30,32):deliveries(f,n,k,t,starts,grab)
    elif n in (7,9,10,18):fan(f,n,k,t,starts,grab)
    elif n in (12,13,15,16,20,22,25,27):double(f,n,k,t,starts,grab)
    elif n in (23,24,26):ground(f,n,k,t,grab)
    elif n==3:keyboard(f,k)
    else:techniques(f,n,k)
    return f.im
