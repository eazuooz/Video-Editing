from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=31 else 10 for i in range(1,32)}
TITLES=["다 맞췄는데 왜 떨어질까요?","한 가지 아이디어가 필요한 순간","조언만 하던 사람이 받은 부탁","색이 많아지면 어디를 볼까요?","위로 한 칸 더 쌓으면","위험을 보상으로 바꾸는 순간","터뜨린 다음에 할 일이 남을까?","발밑에서 불이 붙는 규칙","처음 한 번으로 부족할 때","두 번째 추진이 없을 때","두 번째 불을 붙이는 위치","공중에 남아 있는 짐을 받치는 법","기획안에서 먼저 보여줄 세 순간","보드 바깥에서는 무슨 일이 벌어질까?","아래에서 쏜 게 위로 갑니다","손가락이 가야 할 곳","지금 보고 있는 곳에 펜을 대면","행성을 고른다는 것","같은 힘으로 출발해도","한 번 더 띄울까, 기다릴까?","어느 방향으로 맞출까요?","남겨 둘 시간이 다른 세 행성","쏘아 올린 다음에도 남는 것","직접 찾아가야 하는 이유","한 판 더 손이 가는 이유","마지막에 속도를 바꾸면","손이 따라갈 수 있는지 다시 보기","손을 옮기는 시간을 재 보세요","다른 기기로 옮겨 간 발사","퍼즐에서 바꾼 동사 하나","내 게임에서 한 수를 더 만드는 법"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def photo(f,g,key,x,y,w):
    h=3*w//4
    f.pic(x-w//2,y-h//2,w,h,g(key,0),(0,0,256,192))

def source(f,g,n,k,u):
    if n in (1,8,17,30):
        # Keep the layout whole. Locate the launch on the same lower-screen photo.
        photo(f,g,'ss02b',540,523,944)
        tile=g('ss02b',0)
        focus={
            1:['맞춘 세 칸','함께 뜨는 짐','다시 내려오면?','다음 한 수'],
            8:['아래로 뻗은 불꽃','가로로 맞춘 세 칸','밑에서 밀어 올리기','위에 실린 돌'],
            17:['보고 고른 자리','위아래로 이동','떠 있는 동안','한 번 더 조작'],
            30:['높이 쌓인 돌','자리를 비우기','공중에서 찾을 줄','한 번 더 조작']
        }[n][k]
        y1,y2=[(73,91),(29,72),(90,152),(26,151)][
            {1:[0,1,3,3],8:[2,0,0,1],17:[1,1,3,3],30:[1,3,1,3]}[n][k]]
        def y(i):return 169+round(i*944/256)
        a,b=y(y1),y(y2)
        f.d.rectangle((260,a-4,470,b+4),outline=BG,width=15)
        f.d.rectangle((264,a,466,b),outline=Y,width=7)
        f.pic(1183,204,540,540,tile,(32,20,164,152))
        top=204+round((y1-20)*540/132)
        bot=203+round((y2-20)*540/132)
        f.d.rectangle((1270,top-4,1499,bot+4),outline=BG,width=14)
        f.d.rectangle((1274,top,1495,bot),outline=Y,width=6)
        if n==17 and k==1:
            f.arrow(1543,367,1543,267,G,10)
            f.arrow(1543,367,1543,467,G,10)
        f.text(1452,807,focus,43,Y)
        return
    if n==23:
        photo(f,g,'ss05a',611,512,904)
        f.d.rectangle((168,283,262,653),outline=G,width=7)
        f.text(1442,286,'발사에 성공한 돌',44,G)
        for i,label in enumerate(['종류별로 모아 두기','새 행성 열기']):
            c=Y if k>=i+2 else M
            f.arrow(1442,353+i*212,1442,443+i*212,c)
            f.text(1442,502+i*212,label,45,c)
        return
    a,b,one,two={
        2:('01a','01b','메테오스  ·  2005','터치로 시작'),
        14:('02a','02b','위 화면  ·  행성','아래 화면  ·  쌓이는 돌'),
        15:('03a','03b','위 화면  ·  대전 상대','아래 화면  ·  조작'),
        18:('03b','04b','행성에 따라','모양과 배경이 바뀐다'),
        24:('05a','05b','모은 재료','서로 다른 참가자')
    }[n]
    for j,key in enumerate((a,b)):
        x=(390+j*1140) if n==18 else (510+j*900)
        photo(f,g,'ss'+key,x,487,666 if n==18 else 810)
        f.text(x,838,(one,two)[j],40,Y if k//2==j else WHITE)
    if n==18:
        f.pic(781,350,358,269,g('ss04a',0),(0,0,256,192))
        f.text(960,672,'위 화면',34,G)

def flight(f,g,n,k,t,u,starts):
    def pic(i):return g('lift',(240*(n==19)+i)/60)
    if n==11 and k==2:
        i=round(86+46*min(1,u*1.4))
        f.pic(328,153,1264,711,pic(i),FULL)
        f.text(284,398,'하강',49,Y)
        f.arrow(284,462,284,625,Y,11)
        f.text(1640,604,'상승' if i<107 else '선 통과',49,G)
        f.arrow(1640,539,1640,376,G,11)
        return
    if n==11:
        for col,(lo,hi,cap) in enumerate([(25,81,'처음 밀기'),(82,101,'추가 추진'),(102,133,'선 통과')]):
            i=round(lo+(hi-lo)*min(1,u*1.45)) if k==col else hi
            x=375+585*col
            f.pic(x-267,178,534,610,pic(i),(860,0,1805,1080))
            f.text(x,838,cap,42,G if k==col or k==3 else M)
        return
    idx=t
    if t>=240:
        marks={10:[(25,81),(25,82),(60,88),(85,135)],
               19:[(0,68),(27,113),(110,153),(131,205)],
               28:[(25,145),(52,83),(81,149),(25,151)]}[n]
        a,b=marks[k]
        if starts[k]<240:u=max(0,(t-240)/max(1,(starts+[t+1])[k+1]-240))
        idx=round(a+(b-a)*min(1,u*1.35))
    f.pic(328,153,1264,711,pic(idx),FULL)
    labels={10:['처음 한 번','한 번 더'],19:['더 빨리','더 천천히'],28:['그대로','추가 추진']}[n]
    for j,x in enumerate((277,1643)):
        c=(Y,G)[j]
        f.text(x,377,labels[j],42,c)
        f.line(x-120,435,x+120,435,c,6)
        note='출발 전'
        if idx>=25:
            if n==19:
                note='착지' if idx>=(120,205)[j] else '공중'
            elif j==0:
                note='상승' if idx<86 else '하강' if idx<147 else '착지'
            else:
                note='첫 추진' if idx<82 else '다시 상승' if idx<107 else '목표 도달'
        f.text(x,502,note,38,WHITE)
    if n==28:
        f.text(1643,612,'노란 점에서',33,M)
        f.text(1643,666,'두 번째 입력',33,M)
        if k in (1,2):
            f.text(269,614,'발견 예시  52F',34,WHITE)
            f.text(269,670,'다시 입력  82F',34,Y if idx>=82 else M)
            if idx>=82:f.text(269,748,'30프레임 · 0.5초',35,Y)

def height(f,n,k,u):
    if n in (4,5,6,7):
        f.line(215,238,1022,238,R,5)
        f.text(205,210,'한계',30,R)
        f.line(215,779,1022,779,WHITE,5)
        for i,h in enumerate((4,5,3,7,8,6,6,5)):
            for row in range(h):
                x=268+i*100
                y=746-row*63
                c=(G,Y,R,WHITE)[(row*row+i+row*i)%4] if n==4 and k<3 else GRID
                if n==5 and i==4 and row==h-1:c=R
                if n==6 and k>0 and i in (3,4,5):c=G
                if n==7 and k>0:continue
                f.d.rounded_rectangle((x-42,y-26,x+42,y+26),9,fill=c)
        if n==5:
            f.d.rectangle((623,216,713,267),outline=Y,width=5)
            if k>=2:f.arrow(961,372,772,378,G,10)
        if n==7 and k==1:
            from math import cos,sin,pi
            for a in range(16):
                ang=a*pi/8
                r=70+u*193
                f.line(617+r*cos(ang),498+r*sin(ang),617+(r+48)*cos(ang),498+(r+48)*sin(ang),Y,13)
        if n==7 and k==3:
            y=739-321*ramp(u,0,.78)
            for row,color in enumerate((G,Y,WHITE)):
                for i in range(3):
                    x=517+i*100
                    f.d.rounded_rectangle((x-42,y-26-row*63,x+42,y+26-row*63),9,fill=color if row<2 or i==1 else GRID)
            if y<675:f.arrow(617,746,617,y+48,Y,9)
        a,b={
            4:('어디에 놓을까?','색을 빼고 높이만 보기'),
            5:('한 칸만 더 쌓여도 위험','옆줄도 준비해 두면?'),
            6:('쌓아 두는 위험','한 번에 걷어 내는 보상'),
            7:('한꺼번에 터뜨리면','떠 있는 동안 한 번 더')
        }[n]
        f.text(1434,350,a,41,WHITE)
        f.arrow(1434,425,1434,548,G if k>=2 else GRID)
        f.text(1434,645,b,43,Y if k>=2 else M)
        return
    for col,cap in enumerate(['지금 출발','공중에서','한 번 더']):
        x=389+col*570
        f.line(x-182,717,x+182,717,M,6)
        h1=518 if col==0 else 395 if col==1 else 275
        if n==12:
            h1=345 if col<2 else 300
            rise=ramp(u,0,.78) if k==1 else int(k>1)
            y=664 if col==0 else 620-110*rise if col==1 else 361
            f.line(x-119,y,x+119,y,G,60)
            if col==1:f.arrow(x,y-44,x,h1+54,G)
            cap=['위에서 대기','아래쪽도 발사','도킹'][col]
        else:
            f.arrow(x,675,x,h1+64,G if col!=1 else M,9)
            if col==2:
                f.line(x-120,473,x+120,473,Y,37)
                if k>=2:f.dot(x,473,G,22)
            if n==9 and col==1:f.arrow(x+145,h1+51,x+145,635,R,9)
        f.line(x-120,h1,x+120,h1,Y,60)
        f.text(x,810,cap,40,WHITE if col!=min(k,2) else G)
        if col<2:f.arrow(x+201,492,x+350,492,G if col<k else GRID)

def path(f,n,k,u):
    if n==16:
        for row,label in enumerate(('방향 버튼 예시','터치펜')):
            y=371+row*314
            f.text(133,y,label,42,WHITE,'l')
            for i in range(8):
                x=610+i*155
                f.dot(x,y,GRID,47)
                f.dot(x,y,Y if i==7 else M,35,True)
            step=min(7,int(8*u)) if k==2 else 0 if k<2 else 7
            a=step if not row else 7
            f.dot(610+a*155,y,G,28)
            if row:f.arrow(1695,y-143,1695,y-58,G,11)
            else:f.arrow(614,y-92,1687,y-92,G,7)
        f.text(960,836,'가로로 떨어진 두 위치를 고르는 과정',35,M)
    elif n==27:
        for i,h in enumerate((880,440)):
            y=351+i*286
            f.text(165,y,['1초 동안','0.5초 동안'][i],46,WHITE,'l')
            f.line(525,y,1405,y,GRID,36)
            f.line(525,y,525+h,y,G if not i else Y,36)
            f.line(965,y-54,965,y+54,WHITE,7)
            f.text(967,y+111,'손이 닿는 때',37,WHITE)
            f.text(1514,y,['여유 0.5초','여유 0초'][i],39,G if not i else Y,'l')
        f.text(962,842,'이해를 돕기 위한 가정',32,M)
    elif n in (20,21,22):
        lab={20:[('Geolyte','느긋한 출발'),('Boggob','다음 발사는 더 높게'),('Megadom','긴 체공 시간')],
             21:[('Mekks','고른 상승 속도'),('Forte','세로 점화에 유리')],
             22:[('Hevendor','즉시 사라짐'),('Jeljel','추진력의 상한'),('Brabbit','느린 이동')]}[n]
        for j,(name,cap) in enumerate(lab):
            x=960+(j-(len(lab)-1)*.5)*571
            active=j==(min(k,2) if n!=21 else k//2)
            c=G if active else M
            f.text(x,239,name,46,WHITE)
            f.line(x-195,695,x+195,695,GRID,7)
            if name=='Hevendor':
                for i in range(3):f.dot(x+(i-1)*84,580,Y if k==0 and u<.3 else GRID,29,u>=.3 or k!=0)
                if u>=.3 or k!=0:f.text(x,467,'빈 자리',39,c)
            elif name=='Forte':
                for i in range(3):f.dot(x,641-i*74,Y,28)
                f.arrow(x,442,x,323,c,10)
            elif name in ('Boggob','Jeljel'):
                if name=='Jeljel':f.line(x-178,377,x+178,377,Y,7)
                for i,h in enumerate((121,207,315) if name=='Boggob' else (164,306,306)):
                    b=x+(i-1)*112
                    f.arrow(b,683,b,690-h,c,9)
            else:
                for i in range(6):
                    y={'Geolyte':630-44*i,'Megadom':389+9*(i-2)**2,'Mekks':634-59*i,'Brabbit':631-18*i}[name]
                    f.dot(x+(-2.5+i)*46,y,c,14)
            f.text(x,775,cap,39,Y if active else WHITE)
        f.text(960,866,'행성마다 달라지는 느낌을 나타낸 그림',30,M)
    else:
        items={
          3:[('여러 팀','기획 검토'),('새 의뢰','퍼즐 기획'),('장르','낙하형 퍼즐')],
          25:[('익숙한 별','재료 한 개 더'),('새로운 별','다른 발사 감각'),('다음 판','새 점화 시도')],
          26:[('행성별 조정','각자 다른 타이밍'),('막바지 변경','처리 속도 변화'),('출시 후','남은 버그')],
          29:[('DS 초기작','상하 이동'),('다른 기기','Xbox · 휴대폰'),('디즈니 버전','상하좌우 이동')],
          31:[('더미','쌓이는 위험'),('발사','공중에 뜬 시간'),('다음 수','2차 점화')]}[n]
        for j,(a,b) in enumerate(items):
            x=382+j*578
            c=Y if j==([0,2][k] if n==31 else [1,2,2,2][k] if n==29 else [0,0,1,2][k] if n==26 else min(2,max(0,k-int(n==3)))) else G
            f.dot(x,465,c,76,True)
            if n==29 and j!=1:
                f.arrow(x,468,x,412,c,6)
                f.arrow(x,467,x,521,c,6)
                if j==2:
                    f.arrow(x,465,x-53,465,c,6)
                    f.arrow(x,465,x+53,465,c,6)
            else:
                f.text(x,465,str(j+1),61,c)
            f.text(x,298,a,49,WHITE)
            f.text(x,640,b,44,c)
            if j<2:f.arrow(x+128,465,x+442,465,M)
        if n==25:
            f.line(1538,738,1538,808,G,6)
            f.line(1538,808,382,808,G,6)
            f.arrow(382,808,382,709,G,6)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==31 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,2,8,14,15,17,18,23,24,30):
        f=Frame(TITLES[n-1],'닌텐도 공개 자료  ·  메테오스')
        source(f,grab,n,k,u)
    elif n in (10,11,19,28):
        f=Frame(TITLES[n-1],'유니티  ·  비교 실험')
        flight(f,grab,n,k,t,u,starts)
    elif n in (4,5,6,7,9,12,13):
        f=Frame(TITLES[n-1],'원리 도식')
        height(f,n,k,u)
    else:
        f=Frame(TITLES[n-1],'기획 배경' if n in (3,26,29) else '원리 도식')
        path(f,n,k,u)
    return f.im
