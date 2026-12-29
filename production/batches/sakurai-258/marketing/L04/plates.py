from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=18 else 10 for i in range(1,19)}
TITLES=["어제 본 그 장면, 다시 찾을 수 있나요?","지나간 소식을 찾는 두 가지 길","선택 화면을 처음 보는 사람","이름을 알면 어디로 갈까요?","이름보다 규칙이 궁금하다면","무대 이름을 모를 때","갑자기 나타난 조력자는 어디서 찾을까요?","들었던 곡과 봤던 영상을 찾아가는 길","오늘만 중요한 소식도 있습니다","작은 게임도 메뉴를 다 만들어야 할까요?","처음 보는 게임을 설명해야 했을 때","상대와 거리를 뒀다가 붙는 까닭","잡지에 보내려고 정리한 설명","자료의 독자를 바꾸면","한 번 보고 다시 찾아오는 이유","짧은 영상을 보고 들어왔다면","새 소식이 올라온 다음 날","첫 화면에 남길 질문"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

def pill(f,x,y,text,c=G,w=394):
    f.d.rounded_rectangle((x-w//2,y-55,x+w//2,y+55),17,outline=c,width=4)
    f.text(x,y,text,39,c)

def directory(f,n,k):
    if n in (2,9,13,17):
        heading,lines,conclusion={
          2:('흘러가는 소식',('대회 공지','업데이트','파이터 소개','무비'),'공식 홈페이지에서 다시 찾기'),
          9:('오늘의 소식',('대회 일정','사진 응모','새 소식 알림','이벤트 안내'),'정정할 곳을 먼저 정합니다'),
          13:('게임 해설 자료',('조작법','수 싸움','잡지에 전달','첫 판을 마친 사람'),'자료를 읽을 수 있는 다른 길'),
          17:('기술 변경',('바뀐 동작','기존 설명','영상과 글 확인','안내 페이지'),'달라진 답이 없는지 확인하기')}[n]
        f.text(491,246,heading,49,WHITE)
        for j,line in enumerate(lines[:min(3,k+1)]):
            y=411+155*(min(2,k)-j)
            pill(f,490,y,line,Y if j==min(2,k) else M,554)
        f.arrow(873,564,1087,564,G if k>=2 else GRID)
        pill(f,1449,564,lines[3],G if k>=2 else M,594)
        if k==3:f.text(1430,750,conclusion,38,G)
    elif n in (7,8):
        title,rows={
         7:('어디서 나타난 조력자일까?',(('파이터','선택 가능한 선수'),('아이템','어시스트 피규어'),('아이템','몬스터볼'))),
         8:('다시 찾고 싶은 것은?',(('사운드','미리 듣기'),('무비','참전 무비'),('무비','소개 영상')))}[n]
        f.text(960,233,title,46,WHITE)
        for i,(a,b) in enumerate(rows):
            y=401+165*i
            c=Y if i==0 and k<=1 else G if i>0 and k>1 else M
            pill(f,555,y,a,c,488)
            f.arrow(851,y,1058,y,c,6)
            pill(f,1402,y,b,c,568)
    elif n==10:
        if k==0:
            for j,w in enumerate(('파이터','즐길 거리','스테이지','아이템','사운드','무비')):
                pill(f,392+(j%3)*564,392+228*(j//3),w,M,470)
        else:
            f.text(960,246,'낚시 게임   ·   작은 팀의 첫 화면',44,WHITE)
            for j,(q,answer) in enumerate((('어디서 해요?','체험판 받기'),('미끼는 어떻게 써요?','낚시 방법'))):
                x=546+828*j
                if k>=2:f.text(x,419,q,45,Y)
                if k==3:
                    f.arrow(x,486,x,612)
                    pill(f,x,728,answer,G,543)
    else:
        f.text(960,280,'잉크를 칠하는 기술을 다시 보고 싶어요.',56,WHITE)
        route=('새 소식','잉클링 소개','기술 영상')
        for j,label in enumerate(route):
            x=408+j*552
            if j<2:f.arrow(x+221,532,x+335,532,Y if k else GRID)
            pill(f,x,532,label,G if k else M)
        if k:f.text(960,757,'어제 본 롤러까지 가는 길',45,G)

def find(f,n,k,u,grab):
    route,sec={
     1:(('어제 본 장면','다음 날','게시물 제목은?','잉크가 단서'),(11.25+1.3*u,11.8,11.25,11.8)),
     3:(('선택 화면','한 명 고르기','이 기술은 뭘까?','파이터 목록으로'),(2.5+1.5*u,4+1.5*u,5,3.5)),
     4:(('파이터 목록','잉클링','잉크통 표시','선수 소개 영상'),(7.5,7.5+u*.8,8.3,7.5+u*.8)),
     5:(('피해율','약 21% → 40%','기본 · 테크닉','모드 · 네트워크 · 아미보'),(28.2,28.2+.8*u,29.5,30.1)),
     6:(('가운데 무대','윗발판','100개 넘는 무대','스테이지 목록'),(23,23+1.5*u,26,23)),
     16:(('기억한 롤러','짧은 글','메인에서 다시 찾기','잉클링으로 바로 가기'),(11.25+1.3*u,11.8,11.8,11.25+1.3*u))}[n]
    media='smash' if n==3 else 'peach' if n in (5,6) else 'ink'
    f.pic(112,205,1096,616,grab(media,sec[k]),FULL)
    if n==5 and k<=2:f.dot(676,749,Y,61,True)
    if n==6 and k<2:
        x0,x1,y=(242,996,625) if k==0 else (653,922,382)
        f.line(x0,y+2,x1,y+2,BG,12)
        f.line(x0,y,x1,y,Y,6)
    if n==4 and k==2:f.dot(466,588,Y,81,True)
    f.text(1516,275,'찾아가는 길' if n>1 else '기억을 더듬기',36,M)
    for i,label in enumerate(route):
        y=397+124*i
        col=Y if i==k else G if i<k else M
        f.dot(1298,y,col,11,i>k)
        if i<3:f.line(1298,y+18,1298,y+104,GRID,5)
        if i<=k:f.text(1335,y,label,37 if len(label)<12 else 31,col,'l')

def earlier(f,n,k,u,grab):
    if n==12:
        a=(23,23+1.35*u,24.35+2*u,26.35+2.15*u)[k]
        f.pic(363,174,1194,672,grab('peach',a),FULL)
        if k==1:
            if u<.42:f.arrow(1450,307,1343,428,Y)
            else:f.arrow(798,322,620,433,Y)
    else:
        times={
         11:(57.5,57.5+u*4,61.5+u*3.5,65+u*3),
         14:(62,62+3*u,67.2,73),
         15:(73+u*2,75,75+u*4,79+u*3.5)}
        a=times[n][k]
        f.pic(184,181,864,648,grab('target',a),(0,0,1440,1080))
        labels={
          11:('닌텐도 64','친숙한 얼굴','단순해 보인다?','표적을 부수는 연습'),
          14:('플레이어용 공략','스매시브라더스 도장','직접 쓴 웹 문서','궁금할 때 다시 보기'),
          15:('남은 표적 찾기','어디로 뛰어야 할까?','점프 하나의 설명','질문 하나에 답 하나')}
        f.text(1445,384,'초대작   ·   표적 연습',36,M)
        f.line(1166,463,1724,463,GRID,6)
        f.text(1445,561,labels[n][k],48,Y)
        if n==15 and k==1:f.dot(759,384,Y,45,True)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==18 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,3,4,5,6,16):
        f=Frame(TITLES[n-1],'얼티밋   ·   탐색 경로 예시')
        find(f,n,k,u,grab)
    elif n in (11,12,14,15):
        f=Frame(TITLES[n-1],'얼티밋   ·   대전' if n==12 else '닌텐도 64   ·   표적 격파')
        earlier(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'원리도   ·   메뉴와 정보')
        directory(f,n,k)
    return f.im
