from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=31 else 10 for i in range(1,32)}
TITLES=["숫자를 고쳤는데 점프는 그대로다","면접장에서 처음 만난 이와타 사토루","답을 하는 사람과 듣는 사람","기록하면서도 웃고 있던 이유","입사하면 같이 일할 줄 알았는데","주인공은 기둥을 어떻게 넘을까?","내일도 이 게임을 만들 수 있을까?","한 팀을 더 빌린다는 것","월급날에 보이는 일","두 사람이 같은 게임을 만들다","휴일에 만들어 본 격투 게임","멀리 날아갈수록 달라지는 싸움","형제라는 단어 하나","제목을 알고 같은 장면을 보면","다른 회사로 떠난 뒤","기획자가 값을 바꿔도","세 칸에서 다섯 칸으로","숫자가 어디에서 사라질까?","다른 사람이 쓴 코드를 읽는 일","달력에 남은 날짜","누구 탓인지 묻기 전에","사람도 궁금했던 프로그래머","사장이 직접 묻는 시간","사장이 묻는다","반년에 한 번씩","내게 온 초대장","공항까지 한 시간 반","다시 맛있게 먹을 수 있게 됐다는 말","다음 약속","무대에 오르던 사람","함께 일한다는 것"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


from math import sin,cos,pi

def rule(f,x,y,length=173):
    f.line(x-length,y,x+length,y,G,4)

def column(f,x,a,b,c,lit=True):
    f.text(x,308,a,41,G if lit else M)
    rule(f,x,399,254)
    f.text(x,512,b,53,Y if lit else WHITE)
    f.text(x,652,c,35,WHITE if lit else M)

def jump(f,n,k,u):
    # Conceptual diagnostic. No claim about the actual Melee bug.
    if n==17:edit,overwrite,target=k>=2,True,5 if k>=1 else 3
    else:edit,overwrite,target=n!=1 or k>0,n!=18 or k<3,5
    height=5 if edit and not overwrite else 3
    f.text(572,220,'점프 높이',41,M)
    for j in range(6):
        y=805-94*j
        f.line(216,y,916,y,GRID,4)
        if j:f.text(166,y,str(j),37,Y if j==target else M)
    cx,cy=612,805-94*target
    pts=[]
    for j in range(10):
        ang=j*pi/5-pi/2
        r=51 if j%2==0 else 22
        pts.append((round(cx+r*cos(ang)),round(cy+r*sin(ang))))
    p=min(1,max(0,(u-.10)/.76))
    if n==18 and k==3:p=min(.5,p)
    altitude=4*p*(1-p)*height
    x=round(359+506*p)
    y=805-round(94*altitude)
    f.d.rounded_rectangle((x-26,y-56,x+26,y),9,fill=G)
    collected=height==target and p>=.5
    if collected:
        f.dot(cx,cy,Y,71,True)
    else:
        f.d.polygon(pts,fill=Y)
    if n in (18,21):
        for i,(key,num) in enumerate([('설정한 높이',5),('다시 쓴 값',3),('점프에 쓴 값',height)]):
            if i==1 and n==18 and k==0:continue
            yy=305+178*i
            col=R if i==1 else G
            f.text(1165,yy,key,40,col,'l')
            f.text(1668,yy,str(num),56,col)
            if not overwrite and i==1:f.line(1122,yy,1737,yy,WHITE,5)
        if collected:f.text(1420,814,'별에 도착',43,Y)
    else:
        f.text(1362,374,'설정',44,M)
        f.text(1362,504,'5칸' if edit else '3칸',83,G)
        f.text(1362,702,'실제로 뛴 높이  ·  3칸',42,Y)

def archive(f,n,k,u,grab):
    if n==6:
        f.pic(142,175,764,668,grab('pillar',[30.0+u*.9,30.9+u*.51,31.41+1.78*u,33.2][k]),(685,0,3155,2160))
        column(f,1387,'별의 커비','기둥 너머로','게임보이판')
    elif n==8:
        f.pic(246,199,685,616,grab('star',0),(0,0,752,676))
        column(f,1403,'별의 커비','꿈의 샘 이야기','다른 팀도 합류')
    elif n==20:
        f.pic(510,405,141,195,grab('dx',0),(0,0,47,65))
        column(f,1170,'대난투 스매시브라더스 DX','2001. 11. 21.','일본 발매')
    elif n==25:
        f.pic(340,181,444,662,grab('iwata',0),(0,0,1200,1789))
        column(f,1344,'HAL 연구소의 면담','반년에 한 번','많을 때는 80~90명' if k>=2 else '한 사람씩')
    else:
        f.pic(222,282,675,405,grab('ask2',0),(0,0,250,150))
        f.text(560,761,'닌텐도 〈사장이 묻는다〉 대담 사진',31,M)
        words={
          2:('이와타 사토루','첫 만남','HAL 연구소 채용 면접'),
          4:('한 지원자의 기억','면접관의 미소','대답을 받아 적을 때도'),
          29:('이와타 사토루','1959 — 2015','동료가 기억한 첫 면접관')
        }
        column(f,1387,*words[n])

def keys(f,n,k,u):
    # A desk and keys, not an animated likeness or a reenacted message.
    f.d.rounded_rectangle((201,282,1071,750),40,fill='#1c3938')
    for i in range(4):
        for j in range(11-i%2):
            x=245+73*j+(i%2)*34
            y=332+i*79
            hot=(i*11+j)==int((k+u)*15)%43 and n==3
            f.d.rounded_rectangle((x,y,x+60,y+57),9,fill=Y if hot else '#42706a')
    f.d.rounded_rectangle((415,652,860,711),12,fill=G)
    if n==3:column(f,1469,'대답을 듣고','바로 기록','빠르고 힘찬 타자 소리')
    else:column(f,1469,'직접 보낸 초대','교토와 도쿄','사무실에서, 식사 자리에서')

def letter(f,n,k):
    if n==13:
        f.text(946,337,'SUPER SMASH',78)
        f.text(946,502,'BROS.' if k>=1 else '…',105,Y)
        if k>=2:
            rule(f,944,636,284)
            f.text(944,753,'형제끼리 티격태격',47,G)
    else:
        f.text(960,396,'Nintendo Direct',95)
        rule(f,960,542,341)
        f.text(960,688,'화면 앞에서 즐겼던 짧은 연기',45,M)

def chronology(f,n,k,u):
    seq={
      7:('별의 커비','재정난과 재건','1993년 3월','HAL 연구소 사장 취임'),
      11:('격투 게임 용왕','시험작','1999년','첫 대난투  ·  닌텐도 64'),
      15:('2000년 6월','닌텐도 이사 취임','2001년','게임큐브판 막바지'),
      23:('2000년 6월','닌텐도 이사','2002년 5월','닌텐도 사장 취임'),
      27:('2015년 1월','차로 약 1시간 반','나리타 공항','미국으로 떠나는 길'),
      28:('차 안에서','나눈 이야기','나리타 공항','마지막 대화')
    }[n]
    f.line(412,530,1488,530,GRID,6)
    advance=min(1,(k+u)/3.5)
    pos=412+round(1076*advance)
    f.line(412,530,pos,530,G,8)
    f.dot(pos,530,G,14)
    for i,x in enumerate([412,1488]):
        f.dot(x,530,G if not i else Y,31,True)
        f.text(x,383,seq[2*i],52,G if not i else Y)
        f.text(x,655,seq[2*i+1],38,WHITE)
    if n==27:f.text(960,823,'대화의 흐름을 그린 선',31,M)

def roles(f,n,k):
    a,b,middle={
      5:(('개발팀','새 게임','놀이와 규칙 결정'),('개발 책임자','여러 팀','문제가 생긴 곳을 지원'),'막힌 곳'),
      9:(('경영진','회사 재건','월급과 상여금'),('개발팀','출근과 작업','게임을 마칠 시간'),'월급날'),
      10:(('규칙과 모양','기획과 동작','어떻게 놀까?'),('이와타','프로그래밍','직접 조작할 수 있도록'),'시험작'),
      16:(('기획자가 조절','설정값','이 숫자를 바꿨다면'),('직접 조작','화면 속 결과','똑같이 움직일 때'),'어디서?'),
      19:(('수치를 조정','기획자','원하는 움직임을 설명'),('코드를 검토','프로그래머','실제 처리 순서를 확인'),'함께'),
      31:(('면접장에서','먼저 듣기','상대의 이야기를'),('개발 현장에서','같이 풀기','일이 막혔을 때'),'이와타')
    }[n]
    column(f,465,*a)
    column(f,1455,*b)
    if k>=1 or n==31:
        f.dot(960,498,G,132,True)
        f.text(960,498,middle,41)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==31 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    source='얌얌코딩  ·  점프 원리 예시' if n in (1,17,18,21) else '닌텐도 대담 사진' if n in (2,4,29) else '후속작  ·  얼티밋' if n in (12,14) else {6:'게임 자료  ·  별의 커비',8:'닌텐도  ·  패미컴 게임 자료',20:'닌텐도 발매 목록',25:'호보니치  ·  공개본'}.get(n,'동료가 기억한 이와타 사토루')
    f=Frame(TITLES[n-1],source)
    if n in (1,17,18,21):jump(f,n,k,u)
    elif n in (2,4,6,8,20,25,29):archive(f,n,k,u,grab)
    elif n==22:
        column(f,486,'기획자가 본 것','높이  5','설정한 숫자')
        column(f,1430,'테스트에서 본 것','높이  3','직접 뛰어 본 결과')
        f.text(960,688,'어디서 달라졌을까?',39,G)
        f.line(487,748,1430,748,GRID,6)
        if k>=1:f.dot(960,748,Y,16)
    elif n==24:
        f.text(960,246,'사장이 묻는다',62,Y)
        f.text(960,353,'대난투 스매시브라더스 X  ·  7회',40,M)
        rule(f,960,466,632)
        f.text(960,583,'첫 시험작을 누가 어떻게 만들었을까?',51,G)
        if k>=2:
            f.text(581,746,'동료  ·  기획과 동작',41)
            f.text(1339,746,'이와타  ·  프로그래밍',41)
    elif n in (3,26):keys(f,n,k,u)
    elif n in (13,30):letter(f,n,k)
    elif n in (7,11,15,23,27,28):chronology(f,n,k,u)
    elif n in (12,14):
        if n==12:sec=min(51,45.57+2*(k+u))
        else:sec=45.57+min(4.45,(k+u)*1.17)
        f.pic(399,174,1122,631,grab('hero',sec),FULL)
        f.text(960,850,'함께 있던 상대가 흩어지는 방향' if n==12 else '브라더스  ·  형제의 다툼',37,Y)
    else:roles(f,n,k)
    return f.im
