from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=22 else 10 for i in range(1,23)}
TITLES=["방금 얻은 힘은 어디에?","두 번째 모험에서 생긴 선택","흑백 화면에서 거실로","왜 새 기종으로 가지 않았을까","기다리고 있는 사람도 달라졌다","동생이 하던 대로","방향키 아래를 눌렀다면","어떤 힘을 챙겨 갈까","선택을 숙제로 만들면","다음에 나오는 적이 궁금해진다","하나를 더 넣을 때 드는 일","화면을 바꿔 보면","도트는 같은데 작아 보인다","머리 위로 길이 생긴다","비행을 남겨 두는 방법","같은 자리에 새겨 두는 정보","날아서 피해도 다시 만나는 상대","버튼 하나로도 달라지는 놀이","누르는 순간과 떼는 순간","하고 싶을 때 들어가는 문","선택은 어디에서 시작될까","처음 익힌 기술을 끝까지"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def button(f,x,y,words,c=G,width=338):
    f.d.rounded_rectangle((x-width//2,y-55,x+width//2,y+55),18,outline=c,width=5)
    f.text(x,y,words,40,c)

def choice(f,n,k,u):
    if n==22:
        f.text(960,245,'똑같은 곳에 다시 온다면?',39,M)
        for i,(label,key,result) in enumerate([('첫 번째','별 한 발','다음 구간으로'),('두 번째','능력 복사','새로운 방법으로')]):
            y=427+243*i
            c=Y if i==k else M
            f.text(253,y,label,39,c)
            button(f,746,y,key,c,451)
            f.arrow(1034,y,1221,y,c)
            f.text(1513,y,result,43,c)
        return
    if n==9:
        f.text(960,224,'망치로 여는 문을 둔다면?   ·   가상의 두 길',39,M)
        for i,y in enumerate([421,678]):
            if i==1 and k<2:continue
            f.text(260,y,'꼭 지나가는 길' if i==0 else '옆길을 추가',36,WHITE)
            f.dot(571,y,G,24)
            f.arrow(612,y,1619,y,G,7)
            f.text(1714,y,'출구',39,G)
            gate=y if i==0 else y-116
            if i==1:
                f.line(800,y,931,gate,Y,7)
                f.line(931,gate,1292,gate,Y,7)
                f.line(1292,gate,1423,y,Y,7)
            f.d.rectangle((1082,gate-36,1141,gate+36),fill=R if not i else Y)
            if i==0:f.text(1110,gate-74,'망치',32,R)
            else:f.text(1193,gate+52,'망치',30,Y)
            if i==0 and k>0:f.arrow(1025,y+49,677,y+49,R)
            if i==1 and k>1:
                f.dot(633+int(942*min(1,(k-2+u)*.6)),y,G,18)
                if k==3:
                    progress=round(246*min(1,1.5*u))
                    f.dot(800+progress,y-round(116*min(1,progress/131)),Y,19)
        return
    f.text(968,219,'특별한 기술을 가진 상대',38,M)
    button(f,304,510,'빨아들이기',G,368)
    f.arrow(495,510,682,510,G)
    button(f,883,510,'머금기',G)
    for i,y in enumerate([351,673]):
        col=(Y,G)[i] if k>1 or n==21 else M
        if n==21 and k in (1,2) and i!=k-1:col=M
        f.arrow(1059,510,1333,y,col,7)
        button(f,1556,y,['별 한 발','능력 복사'][i],col,386)
        f.text(1556,y+105,['공격 버튼  ·  뱉기','방향키 아래  ·  삼키기'][i],33,WHITE)
    f.note(('검을 쓰는 적이라면 어떤 길을 고를까요?' if n==1 else '기본 동작으로 통과  ·  새 능력으로 다시 도전'))

def setup_steps(f,n,k,u):
    if n==4:
        f.text(960,239,'개발 환경을 준비하는 시간  ·  개념 비교',36,M)
        for i,(name,wait) in enumerate([('패미컴',0),('슈퍼 패미컴',410)]):
            y=411+i*232
            f.text(268,y,name,43,WHITE)
            if wait:
                f.line(539,y,539+wait,y,Y,14)
                f.text(739,y-61,'도구 준비',37,Y)
            f.line(539+wait,y,1125+wait,y,G,14)
            f.text(824+wait,y-61,'게임 제작',39,G)
            f.dot(1125+wait,y,WHITE,18)
            f.text(1214+wait,y,'발매',38,WHITE)
        f.note('당시의 결정 이유를 설명하는 그림  ·  실제 소요 기간은 미표시')
    elif n==5:
        for i,(name,days) in enumerate([('오래 해 온 사람',16),('오늘 처음 하는 사람',1)]):
            y=376+i*271
            f.text(311,y,name,38,WHITE)
            for j in range(16):
                f.dot(628+j*70,y,G if j<days else GRID,21)
        f.text(1142,227,'익숙해질 기회  ·  가상의 예',37,M)
        if k>=2:f.note('같은 패드를 건네면 무슨 차이가 날까요?')
    else:
        f.text(960,229,'검을 쓰는 기술 하나를 더한다면?',41,M)
        for i,s in enumerate(['얼마나 멀리?','뛰는 중에는?','어디에 표시할까?']):
            x=402+558*i
            c=Y if k>=min(i+1,3) else M
            f.text(x,715,s,39,c)
            if i==0:
                f.dot(x-173,511,G,21)
                f.arrow(x-137,511,x+157,511,c)
                f.line(x+158,432,x+158,602,c)
            if i==1:
                pts=[(x-174+12*j,round(614-j*(29-j)*1.05)) for j in range(30)]
                f.d.line(pts,fill=c,width=6)
                f.dot(*pts[14],G,20)
            if i==2:
                f.d.rectangle((x-189,365,x+189,616),outline=c,width=5)
                f.line(x-189,552,x+189,552,c)
                f.d.rectangle((x-37,560,x+37,607),fill=G)


def layout(f,n,k,u,grab):
    if n==12:
        f.pic(176,246,600,540,grab('pillar',30.5+2.27*(k+u)/4),(720,0,3120,2160))
        f.pic(1136,246,600,540,grab('power',0),(0,0,752,676))
        for x,word,size in [(176,'게임보이',160),(1136,'패미컴',256)]:
            f.text(x+300,200,word,37,M)
            if k>=2:
                f.line(x,827,x+600,827,GRID,16)
                f.line(x,827,x+round(600*16/size),827,Y,16)
        if k>=2:f.text(954,827,'각 16픽셀',33,Y)
    if n==13:
        f.text(966,230,'가로 해상도에 16픽셀을 몇 번 놓을 수 있을까?',40,WHITE)
        for i,(name,count) in enumerate([('게임보이',10),('패미컴',16)]):
            y=395+i*250
            f.text(293,y,name,43,G)
            if i==1 and k<2:continue
            w=1200//count
            seen=count if k>2*i+1 else max(1,round(count*min(1,1.42*u))) if k==2*i+1 else 1
            for j in range(count):
                x=498+w*j
                f.d.rectangle((x,y-32,x+w-4,y+32),fill=Y if j==0 else '#18635d' if j<seen else GRID)
                f.text(x+w/2,y,str(j+1),29,BG if j==0 else WHITE)
            if seen==count:f.text(1098,y+97,f'16 × {count} = {16*count} 픽셀',37,Y)
    if n==14:
        f.text(960,225,'같은 높이의 장애물  ·  남는 공간 비교 모형',37,M)
        for i,x in enumerate([475,1430]):
            ceiling=[471,289][i]
            f.d.rectangle((x-357,ceiling,x+357,730),outline=GRID,width=6)
            f.d.rectangle((x-65,544,x+65,730),fill=M)
            stage=max(0,min(1,k-2+u))
            crossed=max(0,min(1,1.65*(k-3+u))) if i else 0
            travel=round(486*crossed)
            f.dot(x-243+travel,678-round((144,213)[i]*stage),G,41)
            f.line(x,ceiling+10,x,534,Y,7)
            f.text(x+143,506 if not i else 365,'남는 높이',33,Y)
            if i==1 and k>=2:f.arrow(x-200,465,x+286,465,G,5)
            f.text(x,811,['공간이 적을 때','공간이 늘어났을 때'][i],37,WHITE)

def game(f,n,k,u,t,grab):
    if n in [3,6,17]:
        if n==3:
            pos=2.1+7.8*(k+u)/4
            title=['게임보이판  ·  컬러 표시','개발사의 자금난','개발진의 회고','사무실 컴퓨터'][k]
        elif n==6:
            end=round(REFERENCE_SECONDS["06"]*60)
            pos=22.66+t%98/60 if t<294 else 22.66+1.62*(t-294)/max(1,end-294)
            title=f'기본 속도  {t//98+1} / 3' if t<294 else '머금고 뱉기  ·  느리게'
        else:
            pos=30.5+3.06*u if k==0 else 69.55+(k-1+u)*3.1/3
            title=['오른쪽으로 통과','한 화면 안에서','초대작도 같은 방식','후속작은 비행도 느리게'][k]
        f.pic(145,190,740,666,grab('pillar',pos),(720,0,3120,2160))
        f.text(1370,322,'비교 자료  ·  첫 게임보이판',35,M)
        f.text(1370,470,title,47,Y)
        if n==6:
            for i,label in enumerate(['상대','흡입','별 한 발']):
                x=1094+i*255
                if i:f.arrow(x-167,672,x-96,672,GRID)
                focus=0 if pos<23.21 else 1 if pos<23.75 else 2
                f.text(x,672,label,38,Y if i==focus else M)
                if i==focus:f.line(x-67,725,x+67,725,Y,6)
        elif n==17:
            if k==0:f.arrow(1113,665,1609,665,G)
            else:
                for x in [1102,1630]:f.line(x,608,x,732,Y,7)
                f.arrow(1370,672,1150,672,G)
                f.arrow(1370,672,1582,672,G)
        return
    src='power' if n in (2,16) else 'star'
    f.pic(122,178,752,676,grab(src,0),(0,0,752,676))
    if n in (2,15,16):
        x1,y1,x2,y2=(146,672,850,818) if n==15 or (n==16 and k>=2) else (551,672,674,807)
        if k>0:
            f.d.rectangle((x1,y1,x2,y2),outline=Y,width=5)
            f.line(x2,y2,946,y2,Y,4)
        if n==16:
            f.pic(939,319,867,164,grab('guide20',0),(53,627,1019,810))
            f.text(1372,264,'설명서 18쪽  ·  상태창',34,M)
            f.text(1372,599,['아래쪽 한 칸','사용 중인 능력','체력과 남은 목숨','이동 공간의 경계'][k],45,Y)
            for i,s in enumerate(['체력','기술','목숨']):
                x=[1159,1502,1716][i]
                col=Y if (k<2 and i==1) or (k==2 and i!=1) else M
                f.text(x,743,s,35,col)
                if col==Y:
                    bounds=[(1174,349,1345,417),(1427,324,1582,480),(1590,407,1776,471)][i]
                    f.d.rectangle(bounds,outline='#802327',width=7)
        else:
            for x,h,label in [(1165,400,'좁은 칸'),(1570,293,'넓은 칸')]:
                f.d.rectangle((x-150,277,x+150,760),outline=M,width=4)
                f.d.rectangle((x-144,277+h,x+144,754),fill=GRID)
                f.line(x-144,277+h,x+144,277+h,Y,7)
                f.arrow(x,263+h,x,301,G)
                f.text(x,811,label,33,WHITE)
            f.text(1368,208,'상태창과 남는 공간  ·  비교 모형',35,G)
    elif n==10:
        f.text(1360,247,'만날 때마다 달라지는 질문',40,Y)
        for i,text in enumerate(['피할까?','별로 쓸까?','무슨 힘이 있을까?']):
            button(f,1360,397+i*170,text,Y if i==min(k,2) else M,609)

def manual(f,n,k,u,grab):
    if n in (7,8):
        f.pic(100,181,758,676,grab('guide18',0),(20,442,1080,1387))
        texts=['잠깐 머금은 상태','능력이 있는 상대','아래를 눌러 삼키기','공격 버튼으로 사용'] if n==7 else ['설명서의 예시 두 가지','위는 빔  ·  아래는 망치','상대가 있는 자리','공격 버튼은 그대로']
        f.text(1342,271,texts[k],42,Y)
        if n==8 and k>0:
            row=0 if k==1 and u<.5 else 1 if k==1 else int(u>=.5)
            left,top,right,bottom=[(546,422,828,589),(610,624,843,849)][row]
            f.d.rounded_rectangle((left,top,right,bottom),13,outline='#6D2433',width=12)
            f.d.rounded_rectangle((left+3,top+3,right-3,bottom-3),11,outline=Y,width=5)
        button(f,1114,519,'아래',Y if n==7 and k==2 else G,249)
        f.arrow(1258,519,1440,519,G)
        button(f,1610,519,'공격',Y if k==3 else G,259)
        f.text(1114,658,'삼키기',36,M)
        f.text(1610,658,'새 기술',36,M)
        f.text(1348,801,'패미컴 설명서 16쪽  ·  일부',30,M)
    elif n==20:
        f.pic(87,218,914,542,grab('guide10',0),(60,238,1036,817))
        f.text(1406,254,'월드 지도',43,Y)
        f.text(1406,420,'1   →   2   →   3   →   4',43,WHITE)
        if k>=1:
            f.line(1159,463,1159,643,G,6)
            f.arrow(1159,643,1254,643,G)
            button(f,1476,643,'보너스 입구',G,401)
        if k>0:f.dot(380,589,Y,39,True)
        f.text(539,816,'패미컴 설명서 8쪽  ·  일부',30,M)
    elif n in (18,19):
        game=0 if n==18 else 1 if k==0 else 2
        key=['guide22','guide23','guide23'][game]
        crop=[(601,568,1017,883),(627,154,1045,470),(626,812,1042,1125)][game]
        f.pic(141,292,615,466,grab(key,0),crop)
        f.text(448,225,['빨리 쏘기','달걀 받기','인형 뽑기'][game],42,Y)
        f.text(450,822,'패미컴 설명서 '+('20' if game==0 else '21')+'쪽  ·  일부',31,M)
        for i,label in enumerate(['신호에 한 번','달걀에만 누르기','누르다가 떼기']):
            y=315+i*197
            col=G if game==i else M
            f.text(1032,y,label,35,col)
            f.line(1242,y+31,1770,y+31,GRID,6)
            for a,b in [[(.75,.83)],[(.07,.21),(.53,.72)],[(.04,.54)]][i]:
                x1,x2=1242+round(a*528),1242+round(b*528)
                f.d.line([(x1,y+31),(x1,y-31),(x2,y-31),(x2,y+31)],fill=col,width=8)
            if game==i:
                elapsed=((k+u)/4 if not i else u if i==1 else (k-1+u)/3)
                px=1242+int(528*elapsed)
                f.line(px,y-62,px,y+61,Y,4)
        f.text(1505,191,'위로 올라간 동안 누름  ·  예시',30,M)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==22 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='첫 작품  ·  비교 실황' if n in (3,6,17) else '두 기종 비교' if n in (12,13,14) else '패미컴판  ·  정지 자료' if n in (2,7,8,10,15,16,18,19,20) else '원리 도식'
    f=Frame(TITLES[n-1],tag)
    if n in (1,9,21,22):choice(f,n,k,u)
    elif n in (4,5,11):setup_steps(f,n,k,u)
    elif n in (12,13,14):layout(f,n,k,u,grab)
    elif n in (2,3,6,10,15,16,17):game(f,n,k,u,t,grab)
    else:manual(f,n,k,u,grab)
    return f.im
