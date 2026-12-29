from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=32 else 10 for i in range(1,33)}
TITLES=["전원을 켜면 먼저 보게 되는 것","무시킹을 들고 다니게 되기까지","백 엔을 넣고 받은 카드","보를 내면 강한 장수풍뎅이","강한 기술이 수를 들키게 할 때","집에 가져온 다음 날","알을 세 개 보여주는 이유","그 작은 알에서 나온 모습","기다리는 동안 내가 바꾼 것","무엇을 먹이면 좋을까요?","먹이를 놓은 뒤에 할 일","같은 버튼으로 다른 돌봄을","표시가 나와도 참아야 할 때","같은 가위가 다른 뜻을 가집니다","연습과 연승을 나눈 까닭","카드에서 키운 곤충으로","내가 둔 먹이가 걸렸을 때","고개를 돌린 사이","훈련한 결과를 들고 친구에게","어린 곤충도 막히지 않도록","밥을 주는 동작을 둘로 나눠 봅시다","먹이를 둔 사람에게 돌아오는 반응","먹는 일 바깥에도 남는 변화","아이의 아침을 따라가는 시계","이만한 장난감은 어떻게 만들었을까?","손바닥에서 책상 위로","완성품을 손에 쥐기 전에","똑같이 먹였는데 배가 고파요","기다리는 사람의 시간으로 재기","한 번의 귀여움과 하루의 부담","오락실에서 가져온 것과 새로 만든 것","먹이를 준 뒤에 확인할 두 가지"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def still(f,g,key,x,y,w,lim=640,detail=False):
    image=g(key,0)
    sw,sh=image.size
    if detail and key.startswith('lab') and 6<=int(key[3:])<=17:
        left,top=(186,112) if key not in ['lab06','lab07','lab08','lab09','lab10'] else (167,111)
        f.pic(x-w//2,y-round(.36*w),w,round(.72*w),image,(left,top,left+300,top+216))
        return
    w=min(w,round(lim*sw/sh))
    h=round(w*sh/sw)
    f.pic(x-w//2,y-h//2,w,h,image,(0,0,sw,sh))

def photos(f,g,n,k,u):
    if n==8:
        for i,name in enumerate(['애벌레','번데기','성충']):
            x=370+590*i
            key=['lab06','lab07','lab08'][i]
            still(f,g,key,x,464,550,detail=(k>=1))
            active=i==min(k,2) or k==3
            f.line(x-271,691,x+271,691,G if active else GRID,7)
            f.text(x,760,name,46,Y if active else WHITE)
        return
    if n in (2,9,10,27):
        a,b,l,r={
          2:('press10','press11','장수풍뎅이','사슴벌레'),
          9:('lab08','lab10','성충의 뿔','사슴벌레의 큰턱'),
          10:('lab11','lab12','복숭아','푸딩'),
          27:('press20','press21','휴대 기기로 다시 확인','2006년 추가 기종')
        }[n]
        for j,name in enumerate([a,b]):
            x=(515+j*890) if n in (9,10) else (605+j*710)
            still(f,g,name,x,479,818,597,k>=1)
            f.text(x,819,(l,r)[j],39,G if j==k//2 else WHITE)
        return
    key,main,sub={
        1:('lab03','벌써 배고프다고?','한 번의 반응과 하루의 횟수'),
        6:('press23','밖에서도 함께','카드에서 휴대용 육성 게임으로'),
        11:('lab09','내가 준 먹이','먹고 있는지 다시 들여다보기'),
        12:('lab14','돌보기','같은 명령으로 청소와 치료'),
        13:('lab16','이아이  ·  반응 훈련','!  누르기     /     폭탄  기다리기'),
        14:('lab17','즌즌  ·  기호 맞추기','가위가 오면 가위'),
        18:('press24','부르는 소리','돌아봐야 할 때'),
        19:('lab21','적외선 통신','서로 키운 두 마리의 대결'),
        23:('lab10','좋아하는 것과 피로','훈련만큼 필요한 휴식'),
        31:('lab21','오늘의 대결','다음 만남까지 이어지는 돌봄')
    }[n]
    still(f,g,key,548,519,889,653,k>=1)
    f.text(1437,359,main,47,Y)
    f.line(1157,452,1717,452,G if k>=1 else GRID,7)
    if n==12:
        for j,label in enumerate(('더러울 때   →   청소','아플 때   →   치료')):
            if k>j:f.text(1437,552+j*111,label,41,Y if k==j+1 else WHITE)
        return
    if n==14 and k<2:sub='무엇을 눌러야 할까?'
    if n==13 and k<2:sub='느낌표가 보이면 누르기'
    f.text(1437,555,sub,38,WHITE)
    if n in (13,14):
        q=['신호 대기','느낌표','폭탄','손을 멈추기'] if n==13 else ['오른쪽에서','가위','가위 버튼','같은 모양 선택']
        if n==14 and k<2:
            x=round(1700-263*ramp(u,0,.9)) if k==0 else 1437
            f.dot(x,717,G,83,True)
            f.text(x,717,'가위',43,G)
        elif n==13 and k in (1,2):
            if k==1:f.text(1437,696,'!',105,Y)
            else:
                f.dot(1437,696,R,55)
                f.line(1465,663,1497,612,R,12)
            f.text(1437,816,q[k],36,WHITE)
        else:f.text(1437,721,q[k],43,R if n==13 and k>1 else G)

def meal(f,g,n,k,t,u,starts):
    off=4 if n>=28 else 0
    def frame(id):return g('meal',off+id/60)
    if n in (21,28):
        a,b=({21:[(0,35),(35,202),(0,201),(33,82)],
              28:[(0,20),(20,119),(120,142),(142,167)]}[n])[k]
        id=round(a+(b-a)*min(1,u*1.23))
        f.pic(134,178,1652,601,frame(id),(0,209,1920,906))
        for side in range(2):
            x=532+856*side
            mark=(Y,G)[side]
            f.text(x,219,(['한입에','한입씩'] if n==21 else ['기본 시계','2배 빠른 시계'])[side],43,mark)
            if n==21:
                count=0 if id<52 else 4 if side==0 else min(4,1+(id-52)//44)
            else:count=max(0,4-id//(30 if side else 60))
            f.text(x,832,'포만감   %d / 4'%count,34,R if count==0 and off else WHITE)
    elif n==22:
        for j in range(4):
            x=297+j*442
            hit=52+44*j
            sample=hit+round(min(1,u*1.45)*29)-15 if k==j else hit+6
            f.pic(x-205,266,410,476,frame(sample),(1140,140,1795,901))
            f.line(x-198,753,x+198,753,Y if j==k else GRID,7)
            f.text(x,813,['첫입','두 번째','세 번째','마지막 한입'][j],37,WHITE)
    else:
        for i,x in enumerate([511,1409]):
            when=[3,120][i]
            f.pic(x-412,259,824,295,frame(when),(0,210,1920,897))
            f.text(x,625,['나란히 시작','2초 뒤의 포만감'][i],43,Y if k==i else WHITE)
            f.text(x,721,['4칸과 4칸','2칸과 0칸'][i],47,G)
        f.text(960,850,'2배는 이 실험에 쓴 값입니다.',34,M)

def choice(f,n,k,u):
    if n==3:
        x=393
        f.dot(x,484,Y,116,True)
        f.text(x,481,'100엔',51,Y)
        f.arrow(555,484,743,484,G if k>=1 else GRID)
        f.d.rounded_rectangle((809,271,1099,673),20,fill=WHITE)
        for i,w in enumerate([9,5,4,9,3,4,8,8,9,5,8,8,3,6,6]):
            xx=852+15*i
            f.line(xx,532,xx,615,BG,w)
        f.text(955,396,'곤충 카드',44,BG)
        if k>=2:
            h=535+71*u
            f.line(820,h,1088,h,R,6)
        f.arrow(1159,484,1322,484,G if k>=2 else GRID)
        f.text(1493,474,'대결',61,Y if k>=3 else M)
        f.text(959,810,'2003년  ·  오락실의 세 버튼',38,WHITE)
    elif n==7:
        for j in range(3):
            x=448+j*512
            y=479-round(27*ramp(u,0,.55)) if j==1 and k==1 else 479-27*(j==1 and k>1)
            c=G if k>=1 and j==1 else WHITE
            f.d.ellipse((x-110,y-150,x+110,y+127),fill=c)
            f.d.ellipse((x-110,y-85,x+110,y+144),fill=c)
            f.dot(x-43,y-52,BG,18)
            f.dot(x+17,y-64,BG,31)
            f.dot(x+40,y+47,BG,12)
            if k>=1 and j==1:
                f.arrow(x,206,x,273,Y,10)
                f.text(x,743,'내가 선택한 알',43,Y)
    else:
        f.text(470,231,'나',49,WHITE)
        f.text(1450,231,'상대',49,WHITE)
        for i,y in enumerate([360,534,708]):
            a,b,cap=[('보','?','필살기'),('보','가위','상대의 예상'),('바위','가위','예상을 읽은 한 수')][i]
            if i>0 and ((n==4 and (k<3 or i==2)) or (n==5 and k==0 and i==2)):continue
            for x,hand in ((470,a),(1450,b)):
                c=Y if hand=='보' else M if hand=='?' else G
                f.dot(x,y,c,69,True)
                f.text(x,y,hand,40,WHITE)
            f.line(614,y,730,y,GRID,5)
            f.text(960,y,cap,39,Y if i==2 else WHITE)
            f.line(1190,y,1306,y,GRID,5)
        f.text(960,835,'보로 이기면 더 큰 타격을 주는 예시',34,M)
def details(f,n,k,u):
    if n==26:
        x=369
        f.d.rectangle((x,221,x+600,792),fill='#996e45')
        for j in range(4):
            a=x+138+308*(j%2)
            b=364+(j//2)*279
            f.d.rectangle((a-114,b-97,a+114,b+97),fill='#33776d')
            f.d.rectangle((a-52,b-44,a+52,b+44),fill=BG)
            for i in range(5):
                y=b+(i-2)*15
                f.line(a-94,y,a-52,y,Y,6)
                f.line(a+52,y,a+94,y,Y,6)
        if k<2:
            f.text(1378,353,'나이토 칸',51,Y)
            f.text(1378,488,'드래곤 퀘스트 Ⅲ · Ⅳ',41,WHITE)
            f.text(1378,597,'주임 프로그래머',40,G)
            f.text(670,851,'개발 장비 예시',34,M)
            return
        f.text(1378,316,'개발용 보드',48,WHITE)
        f.text(1378,467,'1㎡에 조금 못 미친 크기',40,Y)
        f.text(1378,626,'나무판 위의 회로 기판',39,G)
        f.text(955,851,'크기를 짐작하기 위한 그림',34,M)
    elif n in (24,30):
        f.text(921,228,'기상 시각을 맞추는 예시' if n==24 else '같은 시간을 보내는 동안',44,WHITE)
        for i,y in enumerate((420,643)):
            f.text(265,y,(['사람','곤충'] if n==24 else ['한 번','여러 번'])[i],44,WHITE)
            f.line(474,y,1705,y,GRID,10)
            if n==24:
                d=1 if k<2 else 0 if k==3 else 1-ramp(u,0,.75)
                x=780+402*i*d
                f.line(x,y,1705,y,G,19)
                f.dot(x,y,Y,25)
                f.text(x,y-76,'일어나기',37,Y)
            else:
                for h in range(1 if not i else 5):
                    f.dot(603+226*h,y,Y if h<=k+1 else M,22)
        f.text(960,829,'일어나는 시간이 달라지면?' if n==24 else '호출 한 번마다 하던 일을 멈추게 됩니다.',38,WHITE)
    elif n==20:
        for j,y in enumerate([346,597]):
            f.text(321,y,['막 자란 성충','훈련한 성충'][j],43,WHITE)
            for h in range(8):
                m=h<(2+4*j)
                f.dot(694+h*126,y,G if m else GRID,33)
            f.line(1171,236,1171,712,R,6)
        f.text(1171,784,'같은 상대를 만날 때의 차이',40,Y)
        f.text(1171,847,'점은 상대적인 힘을 나타낸 예시입니다.',32,M)
    else:
        points={
            15:[('도전','여러 상대와 연습'),('연승','더 강한 상대'),('기록','지난번과 비교')],
            16:[('가위','기술 하나'),('바위','기술 하나'),('보','기술 하나')],
            17:[('먹이','내가 놓은 것'),('다른 곤충','가로채는 순간'),('대결','먹이 지키기')],
            25:[('휴대용 게임','작은 팀'),('대난투 X','겹치는 일정'),('온라인','멀리서 협업')],
            32:[('밥을 주면','손을 뗀 뒤의 반응'),('다시 부르면','호출 사이의 시간')]
        }[n]
        for j,(a,b) in enumerate(points):
            x=960+(j-(len(points)-1)*.5)*(815 if n==32 else 574)
            active={15:[0,0,1,2],16:[-1,2,-1,-1],25:[0,1,1,2]}.get(n)
            c=Y if (j==min(k,len(points)-1) if active is None else active[k] in (-1,j)) else G
            f.dot(x,451,c,144,True)
            f.text(x,451,a,44,WHITE)
            f.text(x,723,b,45,c)
            if j<len(points)-1 and n not in (16,32):f.arrow(x+202,451,x+369,451,M,7)
        if n==16:f.text(960,823,'훈련과 대전에서 얻은 기술을 붙입니다.',34,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==32 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (21,22,28,29):
        f=Frame(TITLES[n-1],'유니티  ·  무당벌레 실험')
        meal(f,grab,n,k,t,u,starts)
    elif n in (3,4,5,7):
        f=Frame(TITLES[n-1],'선택의 원리')
        choice(f,n,k,u)
    elif n in (15,16,17,20,24,25,26,30,32):
        f=Frame(TITLES[n-1],'제작 배경' if n in (25,26) else '원리 도식')
        details(f,n,k,u)
    else:
        f=Frame(TITLES[n-1],'제품 사진  ·  전격 온라인' if n in (2,6,18,27) else '실기 사진  ·  GAME Watch')
        photos(f,grab,n,k,u)
    return f.im
