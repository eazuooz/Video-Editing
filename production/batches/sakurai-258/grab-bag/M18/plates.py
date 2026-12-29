from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=23 else 10 for i in range(1,24)}
TITLES=["신작을 발표했는데 디렉터가 모른다?","순서를 한번 맞혀 보세요","객석으로 돌아간 디렉터","발표가 먼저였던 날","그날은 대답할 수 없었던 질문","왜 대전부터 약속했을까?","버튼 하나를 가까이서 보면","아직 대답을 미룰 이유","그럼 제가 거절하면요?","기능을 더하는 일과 새 판을 짜는 일","발판 하나에도 판단이 필요하다","우리 실험에서 선을 그어 보면","같은 한 대가 다른 결과를 낼 때","서로 다른 게임을 한 판에 넣는 일","맡겠다는 말에 따라온 결정","사람은 어디에서 데려올까?","마침 큰일을 끝낸 팀","이 조종기를 얼마나 쓴 거죠?","사무실을 여는 동안 쓴 것","백 명과 칠백 명","다음 작품을 맡는 사람에게","다음 팀도 직접 해 볼 수 있게","다음 팀에 건네고 싶은 한 장"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import pi,cos,sin


def evidence(f,n,k,u,grab):
    def still(x,key,label):
        shot=grab(key,0)
        w,h=shot.size
        f.pic(x-w//2,498-h//2,w,h,shot,(0,0,w,h))
        f.text(x,259,label,41,M)
    if n in (1,6):
        still(487,'wifi','출시판  ·  온라인 메뉴')
        f.text(1300,336,('친구와 대전','멀리서도 한 무대','2005년의 발표','전작 디렉터도 처음 들었다')[k] if n==1 else ('차세대 게임기','인터넷으로 무엇을 할까?','일본과 미국에서 온 요청','온라인으로 대난투를')[k],47,Y)
        f.arrow(710,495,920,495,G)
        for x in (1103,1502):
            f.d.rounded_rectangle((x-120,441,x+120,612),16,outline=G,width=6)
            f.line(x,612,x,657,G,8)
            f.line(x-47,658,x+47,658,G,8)
            f.dot(x,517,G,20)
        f.line(1223,522,1382,522,Y,6)
        f.text(960,819,'Wii  ·  대난투 스매시브라더스 X',41,WHITE)
    elif n in (7,10):
        select=n==7
        still(461,'wifi' if select else 'plan','친구와 대전' if select else '무대 설정')
        if k>=(1 if select else 3):
            f.arrow(742,498,1178,498,Y)
            still(1454,'room' if select else 'edit','친구 목록과 상태' if select else '발판 놓기')
        if select:
            f.dot(371,491,'#155944',86,True)
        elif k in (1,2):
            f.text(1266,502,'무대 크기' if k==1 else '배경  ·  음악',52,Y)
            y=416 if k==1 else 523
            f.d.rectangle((289,y-(25 if k==1 else 65),646,y+(25 if k==1 else 65)),outline='#a9281f',width=4)
        f.text(960,817,('발매판 화면에서 경로 확인' if k<2 else '2005년에는 먼저 통신 대전을 발표') if select else '완성된 게임에서 할 수 있는 일',39,G)
    else:
        still(516,'edit','스테이지 만들기')
        f.arrow(828,453,701,453,Y,8)
        f.line(978,649,1207,649,WHITE,20)
        f.line(1436,649,1677,649,WHITE,20)
        f.text(1346,276,('오른쪽  ·  발판 고르기','어디에 놓을까요?','여유가 있다면?','다른 선수도 뛸 수 있을까?')[k],41,G)
        for j,color in enumerate((G,Y)):
            if j and k<2:break
            def at(a):return 1132+(329+147*j)*a,608-4*a*(1-a)*(142+58*j)
            for i in range(25):f.dot(*at(i/24),color,4)
            f.dot(*at(u),color,19)
        f.text(1343,767,'가정한 두 점프 거리',38,M)


def trial(f,n,k,u,t,grab):
    extended=n==22 and k==3
    if n==12:
        position=9.85+min(3.51,t/117)
    elif n==13:
        position=9.85+min(3.51,t/97)
    elif extended:
        position=9.85+min(3.51,max(0,u-.17)*7.7)
    else:position=13.36
    raw=grab('boost',position)
    rects=((234,399,862,771),(1019,399,1647,771))
    for j,rect in enumerate(rects):
        x=101+920*j
        f.text(x+399,244,('시작 피해 0','시작 피해 30')[j],46,(G,Y)[j])
        f.pic(x,322,798,473,raw,rect)
        if n!=12:
            shift=71*min(1,u/.17) if extended else 0
            edge=x+538+round(shift)
            for y in range(361,696,29):
                f.line(edge,y,edge,y+18,R,6)
            f.d.polygon([(edge-14,324),(edge+14,324),(edge,345)],fill=R)
        if position>=13.05:
            text=('밀린 거리  1.65','밀린 거리  2.15')[j] if n==12 else ('선 앞에서 멈춤' if j==0 or extended else '선 너머까지 밀림')
            f.text(x+399,739,text,37,(G,Y)[j])
    f.text(960,846,'같은 타격  ·  다른 출발 조건' if n==12 else '붉은 선  ·  가상으로 정한 발판의 끝',35,M)


def hand(f,n,k,u):
    if n==18:
        for j,x in enumerate((511,1401)):
            f.dot(x,455,'#3d4746',172)
            f.dot(x,455,'#101c20',148)
            f.dot(x,455,'#7b8889',117)
            if not j:
                for r in (99,82,65):f.dot(x,455,'#e2eada',r,True)
            # Side view of the edge under the player's thumb.
            f.d.rounded_rectangle((x-212,688,x+212,730),12,fill='#7b8889')
            for dx in (-180,-141,-102,102,141,180):
                if not j:
                    f.d.rounded_rectangle((x+dx-12,654,x+dx+12,703),12,fill=Y)
                else:
                    f.line(x+dx-11,688,x+dx+11,688,G,5)
            f.text(x,799,('손끝에 걸리는 돌기','오래 쓰며 닳은 자리')[j],41,WHITE)
        f.arrow(803,455,1115,455,Y,9)
        f.text(960,212,'스틱을 위에서 보면' if k<2 else '전작을 오래 즐긴 팀',43,Y)
        f.text(960,698,'옆에서 본 모양',35,M)
    elif n==20:
        for j in range(7):
            x=148+241*j
            for a in range(100):
                c=G if j==0 else (Y if k>=2 else GRID)
                f.dot(x+a%10*19,365+(a//10)*24,c,6)
        f.text(252,661,'전담 약 100명',33,G)
        if k>=2:f.text(1114,661,'감수와 외부 참여 등',39,Y)
        f.text(960,803,'합쳐서 약 700명' if k==3 else '점 한 개당 한 명  ·  대략적인 규모',42,WHITE)
        f.text(960,235,'엔딩 크레딧에 이름이 오른 사람들' if k>=2 else '전담 개발진',44,M)
    else:
        for i,label in enumerate(('기획서 작성','캐릭터별 제안','개발팀 합류')):
            x=501+465*i
            f.line(x,324,x,659,G if i<=k-1 else GRID,9)
            if i<=k-1:f.text(x,735,label,44,G)
        f.line(207,495,1720,495,WHITE,6)
        f.dot(207,495,Y,24)
        f.dot(1720,495,Y,24)
        f.text(220,254,'5월  ·  발표',42,Y)
        f.text(1623,254,'10월 초  ·  착수',42,Y)
        f.dot(207+round(1513*(k+u)/4),495,G,18)

GROUPS={
 2:('신작 발표','디렉터 섭외','사무실','팀 구성'),
 14:('디렉터의 판단','서로 다른 게임','각자의 매력','한 판의 재미'),
 21:('다음 팀','남길 자료','어디에 놓을까?','왜 거기일까?'),
}
def team(f,n,k,u):
    # Individual staff markers, no portraits. Reuse the gold marker from
    # the audience in the meeting, then in the project office.
    if n in (3,4):
        f.d.rounded_rectangle((466,208,1454,494),12,fill='#172b29',outline=M,width=6)
        f.text(960,348,(('HAL 연구소','독립','프리랜서','객석에서 들은 소식') if n==3 else
                         ('2005년 5월  ·  E3','차세대 게임기','온라인 대전 발표','다음 대난투는 누가?'))[k],51,WHITE)
        for i in range(22):
            x=359+(i%11)*120
            y=610+i//11*116
            c=Y if i==14 else '#597171'
            f.dot(x,y,c,25)
            f.d.rounded_rectangle((x-40,y+30,x+40,y+75),14,fill=c)
        if n==4 or k>=2:f.arrow(608,621,693,692,Y,7)
        f.text(960,849,'노란 자리  ·  전작의 디렉터',37,Y)
    elif n==5:
        for x,title,c in [(395,'전작의 디렉터',Y),(1518,'닌텐도',G)]:
            f.text(x,737,title,40,c)
            f.dot(x,427,c,69)
            f.d.rounded_rectangle((x-93,520,x+93,658),32,fill=c)
        f.line(614,638,1306,638,M,13)
        if k>=2:f.arrow(1312,427,612,427,G)
        f.text(960,260,('누가 만들까?','아직 답할 수 없다','발표 후 면담','참여 제안')[k],50,WHITE)
    elif n in (8,15):
        f.text(396,270,'기존 일정',43,M)
        f.text(1462,270,'새 프로젝트',43,G)
        for i in range(4):
            y=380+i*101
            reserve=(i==0 or n==8)
            f.text(378,y,'진행 중' if not i else '다른 약속',35,WHITE if reserve else M)
            f.line(596,y,985,y,Y if reserve else GRID,38)
            if n==15 or k>=2:f.line(1180,y,1680,y,G,38)
        if n==8:f.text(960,824,('수락하기 전에','먼저 기계를 확인해야 한다','두 일정이 겹친다면?','다른 팀에도 빈자리가 생긴다')[k],43,Y)
        else:f.text(960,824,'진행 중인 무시킹 작업은 계속' if k>=2 else '한 작품을 맡기 위한 시간',43,Y)
    else:
        f.text(960,258,(('디렉터 한 명','이전 팀은 다른 프로젝트 진행 중','도쿄  ·  다카다노바바','프로젝트 전용 사무실') if n==16 else
                         ('미야모토의 소개','그란디아 III 개발을 마친 팀','게임아츠 합류','초기 개발의 중심'))[k],45,WHITE)
        for j in range(8):
            x=443+j%4*347
            y=458+j//4*226
            active=j==0 or n==17 and k>=2 and j<=1+int((k-2+u)*5)
            c=(Y if not j else G) if active else M
            f.d.rounded_rectangle((x-125,y-60,x+125,y+49),13,outline=c,width=5)
            f.line(x-70,y-15,x+70,y-15,c,10)
            f.line(x-22,y+21,x+22,y+21,c,7)
            f.dot(x,y+106,c,32,not active)


def steps(f,n,k,u):
    if n==9:
        f.text(961,240,'만약 제안을 거절했다면?',50,WHITE)
        for i in range(26):
            f.dot(285+(i%13)*56,413+94*(i//13),G if k>1 else M,18)
        f.text(620,657,'전작의 26명',43,G)
        if k>=2:
            f.text(1102,465,'+',76,M)
            f.text(1445,465,'온라인 대전',57,Y)
        f.text(961,810,'당시 떠올렸던 대안',38,M)
        return
    if n==23:
        f.text(960,381,'발표   →   디렉터   →   새로운 팀',61,G)
        if k:f.text(960,654,'다음 팀에 전할 판단과 그 이유는?',58,Y)
        return
    labels=GROUPS[n]
    for j,label in enumerate(labels):
        x=294+444*j
        c=Y if j==k else G if j<k else GRID
        if j<3:f.line(x,479,x+444,479,G if j<k else GRID,7)
        f.dot(x,479,c,21)
        if j<=k or n==2:
            f.text(x,372,label,42,WHITE if j<=k else M)
        if j==k:f.dot(x,479,c,38+round(6*u),True)
    if n==2:
        f.text(960,708,'첫 번째는?' if k<3 else '가장 먼저 알려진 신작 소식',50,Y)
    elif n==14:
        for j in range(3):
            x=707+249*j
            if j==0:f.dot(x,692,G,42)
            if j==1:f.d.rectangle((x-42,650,x+42,734),fill=Y)
            if j==2:f.d.polygon([(x,634),(x-48,734),(x+48,734)],fill=R)
        if k==3:f.d.rounded_rectangle((578,611,1342,802),30,outline=WHITE,width=5)
    else:
        f.text(960,714,'팀에 건넬 자료  ·  얌얌코딩 제안',47,G)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==23 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag=('닌텐도  ·  X 출시판 자료' if n in (1,6,7,10,11) else
         '유니티  ·  독립 실험' if n in (12,13,22) else
         '자체 설명 그림' if n in (18,21) else '대난투 X  ·  개발팀')
    f=Frame(TITLES[n-1],tag)
    if n in (1,6,7,10,11):evidence(f,n,k,u,grab)
    elif n in (12,13,22):trial(f,n,k,u,t,grab)
    elif n in (18,19,20):hand(f,n,k,u)
    elif n in (3,4,5,8,15,16,17):team(f,n,k,u)
    else:steps(f,n,k,u)
    return f.im
