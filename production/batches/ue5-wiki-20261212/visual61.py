"""Taught actions for the first Blueprint lab. Positions refer to the wiki captures."""
from opening import (header, ivory, yellow, cool, bg, mint, red, muted, card, ink, tx, box,
                     ln,circle,font,ramp,snap,lab,elevator,node,openframe,BASE,HERE)
from PIL import Image, ImageDraw
from functools import lru_cache
from math import sin,cos,pi,atan2
import json

def read(n):
    return json.loads((HERE/'episodes'/('6.1'+n+'.json')).read_text(encoding='utf8'))

SCENES=read('')['scenes']
FOCUS=read('-focus')
CUES=read('-cues')
# Each instruction is revealed by its own spoken cue. Coordinates in the image,
# illustrated relationships and the summary point all refer to the same control.
DATA={
 5:[(1,'File  →  New Level','결과를 관찰할 새 레벨을 만듭니다'),(2,'New Level 창  →  Basic  →  Create','지금 보이는 화면이 Basic으로 연 레벨'),(3,'Basic 레벨의 바닥','네모난 무늬가 깔려 있습니다')],
 6:[(0,'Save Current Level','현재 레벨 저장'),(2,'MyMap4','이 레벨에 연결된 그래프')],
 7:[(0,'Window  →  World Settings','게임 모드를 정하는 창을 엽니다'),(1,'GameMode Override  →  MyGameMode1','이 맵에서 쓸 게임 모드'),(2,'Content Drawer  →  Add  →  Blueprint Class','없다면 부모를 Game Mode Base로'),(4,'Default Pawn Class  →  None','조종할 캐릭터가 자동으로 생기지 않습니다')],
 8:[(0,'툴바의 추가(+) 버튼에서 Camera Actor 선택','아웃라이너에 CameraActor가 생깁니다'),(1,'Location   X 0.0   Y 0.0','바닥의 기준 위치'),(2,'Location   Z 200.0','높이만 2 m로 올립니다'),(3,'Rotation   0.0   0.0   0.0','카메라가 X가 커지는 쪽을 봅니다')],
 9:[(0,'Auto Activate for Player','플레이 시점이 엉뚱하면 이 항목부터 확인'),(2,'위쪽 체크 상자 Auto Activate','이름만 비슷한 다른 설정입니다'),(3,'아래 Auto Activate for Player','Disabled  →  Player 0')],
 10:[(0,'툴바의 추가(+) 버튼  →  Shapes  →  Sphere','레벨에 구를 하나 놓습니다'),(1,'Location   X 500.0   Y 0.0   Z 100.0','구의 위치'),(2,'X 500.0','카메라보다 5 m 앞'),(3,'Z 100.0','중심이 카메라보다 1 m 아래')],
 11:[(1,'Copper','구리 재질을 입힙니다'),(2,'표면 무늬','회전할 때 눈으로 따라갈 기준')],
 12:[(0,'Mobility  →  Movable','실행 중에 구를 옮길 수 있게 허용합니다'),(3,'이동 명령은 아직 없음','그래서 구는 저절로 움직이지 않습니다')],
 13:[(0,'Play','구와 그림자가 보이는지 확인합니다'),(1,'지금은 정지 상태','구가 멈춰 있는 게 맞습니다'),(2,'처음에 본 움직임','다음 시간 6.2의 예제를 미리 본 것'),(4,'정지 Stop','이제 이 방에 첫 동작을 넣습니다')],
 14:[(1,'Blueprint 아이콘  →  Open Level Blueprint','레벨 에디터 툴바에서 엽니다'),(2,'MyMap4','새로 열린 창 위쪽에서 맵 이름 확인'),(3,'My Blueprint  →  EventGraph','왼쪽 목록에서 이벤트 그래프를 엽니다'),(4,'가운데 격자','노드를 놓을 작업 공간입니다')],
 15:[(0,'BeginPlay','레벨을 시작하는 순간'),(2,'Tick','활성화 시 프레임마다 실행')],
 16:[(0,'Event BeginPlay','그래프에 이 노드가 있는지 봅니다'),(1,'빈 곳 우클릭  →  BeginPlay 검색','목록에서 Event BeginPlay를 고릅니다'),(2,'Execution Pin','노드 오른쪽의 흰색 화살촉'),(3,'실행 핀','다음에 할 일로 이어지는 출구')],
 17:[(1,'Print String','문구를 출력할 노드 추가'),(3,'연결 전','출력 명령까지 갈 길이 없습니다')],
 18:[(0,'In String','화면에 띄울 내용'),(2,'Hello','기본 문구를 지웁니다'),(3,'This is Sample Message!','자기 이름을 넣어도 됩니다')],
 19:[(0,'실행선','언제 출력할까요?'),(3,'In String','무슨 내용을 띄울까요?')],
 20:[(1,'Print String','개발 중 값을 빠르게 확인'),(3,'Text  →  Widget','번역이 필요한 게임 속 문구')],
 21:[(0,'Compile','오류가 없는지 확인합니다'),(1,'Save','바뀐 내용을 저장합니다'),(2,'Compile의 초록색 체크','그래프를 실행할 준비가 됐다는 뜻'),(4,'Play','원한 순간에 실행되는지 직접 확인')],
 22:[(0,'Play','왼쪽 위를 보세요'),(1,'This is Sample Message!','아래 회색 줄은 엔진 안내라 무시해도 됩니다'),(2,'표시 종료','기다려도 다시 뜨지 않습니다'),(3,'정지  →  다시 Play','같은 문구가 한 번 더 나타납니다')],
 23:[(0,'Print String 아래쪽 화살표','눌러서 숨은 입력을 펼칩니다'),(1,'Duration  2.0','문구를 2초 동안 보여 줍니다'),(3,'실행은 한 번','2초마다 다시 출력한다는 뜻이 아닙니다')],
 25:[(0,'그래프가 커지면','이 두 노드를 어떻게 다시 찾을까요?'),(2,'두 노드를 드래그로 선택  →  C 키','Comment 상자가 두 노드를 감쌉니다'),(3,'Comment 상자의 제목','언제 무엇을 하는지 한 문장으로 적습니다'),(4,'시작 시 메시지를 표시한다','다음에 찾기 쉬운 제목이 됩니다')],
 26:[(0,'드래그로 주석과 두 노드 모두 선택','주석만 누르면 안쪽 노드가 빠집니다'),(1,'선택한 곳 우클릭  →  Collapse Nodes','세 개가 노드 하나로 접힙니다'),(2,'이름  →  시작 시 처리','접힌 노드에 이름을 붙입니다'),(3,'시작 시 처리 더블 클릭','안쪽의 주석과 두 노드를 다시 봅니다')],
 27:[(0,'시작 시 처리 더블 클릭  →  Print String','접어 둔 그래프 안에서 찾습니다'),(1,'Print String 우클릭  →  Add Breakpoint','이 노드를 실행하기 직전에 멈춥니다'),(3,'빨간 팔각형 = 중단점','속이 꽉 차 있으면 Play를 누릅니다'),(4,'중단점에서 멈춘 순간','Print String은 아직 실행하기 전입니다')],
 28:[(0,'중단점에서 멈췄다면','BeginPlay의 신호가 여기까지 온 것입니다'),(1,'In String 확인  →  Resume','문장을 읽은 뒤 툴바의 재개 버튼을 누릅니다'),(2,'Print to Screen','체크가 켜져 있어야 화면에 나옵니다'),(3,'Duration','문구가 남는 시간도 확인합니다'),(4,'Stop  →  Print String 우클릭  →  Remove Breakpoint','빨간 팔각형이 사라집니다')],
 29:[(0,'Duration만 늘리기','예: 2.0  →  5.0, In String은 그대로'),(2,'실행 횟수는 그대로','문구가 더 오래 보일 뿐입니다'),(3,'Event BeginPlay','언제  ·  레벨을 시작할 때'),(4,'In String','무엇을  ·  입력한 문장'),(5,'Duration','얼마나  ·  화면에 남는 시간')],
 30:[(1,'BeginPlay','시작할 때 한 번'),(3,'Tick','매 프레임 조금씩 이동합니다')]
}
# Follow changing controls only when they are being discussed.
EXTRA={7:[(4,(311,135,154,33))],15:[(2,(21,175,167,128)),(4,(21,22,200,104))],
       19:[(3,(358,112,196,56))],20:[(2,(395,40,252,132))],28:[(0,(394,107,151,45)),(2,(380,166,133,38)),(3,(366,252,132,49))],
       29:[(3,(37,39,169,72)),(4,(388,104,179,44)),(5,(376,251,131,41))],
       30:[(1,(21,22,200,104)),(3,(21,175,167,128))]}
# The tables below are read by the follow-along cut (walk_frames), not by body().
# Another real capture of this lesson for one step, so the picture shows the state the
# voice is asking for: (scene, step) -> (capture, place). 'editor' fills the frame from
# the top with the menus visible, 'level' is the level editor behind the Details inset,
# (scale, x, y) puts a graph capture in the graph dock. The rect of such a step is
# measured in that capture. Only captures listed in sources.json.
G=(1.62,393,193)
PICTURES={(7,0):(2,'editor'),(8,0):(2,'level'),(10,0):(2,'level'),(14,0):(2,'editor'),
          (16,0):(13,G),(16,1):(13,G),(23,0):(19,(1.62,442,193)),
          (25,0):(19,(1.95,298,301)),(25,1):(19,(1.95,298,301)),
          (26,0):(27,(1.95,224,174)),(26,1):(27,(1.95,224,174)),
          (27,0):(19,G),(27,1):(19,G),
          (28,0):(34,G),(28,1):(34,G),(28,2):(23,(1.62,344,193)),(28,3):(23,(1.62,344,193)),(28,4):(34,G)}
# Rows of a Details capture that only a later lesson or scene sets are cut off.
CROP={7:(0,0,788,172),10:(0,0,788,168)}
# A step that starts inside a caption cue: (scene, step) -> start as a share of the scene.
LATE={(21,1):.222,(21,2):.318,(29,3):.636,(29,4):.771}
# Where the pointer rests when 68 % across the rect would cover text: frame pixels.
REST={(7,0):(306,32),(19,1):(1271,413),(20,0):(701,285),(20,1):(1300,285),
      (21,0):(286,128),(21,1):(58,136),(21,2):(286,128),(21,3):(1262,134),
      (22,0):(492,256),(22,1):(492,256),(22,2):(492,256),(22,3):(492,256),
      (25,0):(824,574),(25,1):(1490,720),(25,2):(988,318),(25,3):(988,318),
      (26,0):(1585,800),(26,1):(1062,303),(26,2):(745,440),(26,3):(765,583),
      (27,2):(879,293),(27,3):(1154,355),(28,1):(1271,413),(28,4):(879,293),(29,3):(1320,413),
      (14,2):(226,296),(23,1):(1190,630),(28,3):(1141,630),(29,0):(1190,630),(29,1):(1190,630),(29,4):(1190,630)}
# Drawn gestures that need every second frame: scene -> (step, from, to) in seconds
# after the step starts.
MOTION={4:[(2,.1,1.6)],25:[(1,.1,2.4)],26:[(0,.1,2.4)]}
def fit(im,xy,s,px,color=ivory,room=469):
    while font(px).getlength(s)>room:px-=1
    assert px>=23,(s,px)
    tx(im,xy,s,px,color)
def arrow(im,start,end,clr,width=5):
    u,v=start;x,y=end; a=atan2(y-v,x-u)
    if (u-x)**2+(v-y)**2<5:return
    ln(im,[(u,v),(x,y)],clr,width)
    ImageDraw.Draw(im).polygon([(x+2*cos(a),y+2*sin(a))]+[(x-17*cos(a+j),y-17*sin(a+j)) for j in (-.49,.49)],fill=clr)
def ticks(im,n,t,duration,highlight):
    # A time diagram. BeginPlay is a single impulse, not a two-second period.
    x=1368;end=1802;y=755
    ln(im,[(x,y),(end,y)],'#41545A',5)
    for u in range(x,end+1,72):ln(im,[(u,y-11),(u,y+10)],muted,2)
    if n in (15,30):
        ln(im,[(x,y),(x,y-88)],yellow,8)
        circle(im,x,y-88,9,yellow)
        if highlight:
            for u in range(x+24,x+round(425*ramp(t,.12,1.92)),24):ln(im,[(u,y),(u,y-43)],mint,6)
        tx(im,(x,810),'시작',25,yellow)
        if highlight:tx(im,(end,810),'매 프레임',25,mint,'rm')
    else:
        stop=x+265
        frac=min(1,t/3.2)
        pos=x+int((end-x)*frac)
        ln(im,[(x,y-51),(min(pos,stop),y-51)],mint,16)
        if pos>=stop:ln(im,[(stop,y-80),(stop,y+15)],muted,3)
        ln(im,[(x,y),(x,y-103)],yellow,7)
        circle(im,x,y-103,11,yellow);circle(im,pos,y,9,ivory)
        tx(im,(x,805),'0초',24,yellow);tx(im,(stop,805),'2초',24,mint,'mm')
        tx(im,(x+30,y-105),'한 번 실행',25,yellow)
def diagram(im,n,t,k):
    y=780;x=1367;z=1545;end=1792
    if n in (8,10):
        ln(im,[(x-21,y),(end+29,y)],muted,3)
        arrow(im,(x,y),(x,613),cool)
        tx(im,(x+25,610),'Z',24,cool)
        u=x+63;v=y-116
        box(im,(u-36,v-20,u+11,v+19),cool,5)
        ImageDraw.Draw(im).polygon([(u+10,v),(u+34,v-18),(u+34,v+18)],fill=cool)
        tx(im,(u+66,v-33),'2 m',24,cool)
        arrow(im,(u+55,v),(end,v),yellow)
        tx(im,(end+9,v-32),'+X',25,yellow,'rm')
        if n==10:
            ln(im,[(end,v),(end,y-60)],muted,2)
            tx(im,(z+55,v+28),'5 m',25,yellow,'mm')
            circle(im,end,y-58,20,mint)
            tx(im,(end-34,y-52),'1 m',24,mint,'rm')
        tx(im,(x,830),'옆에서 본 배치',24,muted)
    elif n==11:
        q=ramp(t,.2,2.4)
        for cx,a in [(1440,0),(1728,1.9*q)]:
            circle(im,cx,738,64,'#99593A',yellow,3)
            circle(im,cx+37*sin(a),738-37*cos(a),11,ivory)
        arrow(im,(1530,738),(1630,738),yellow)
    elif n in (15,22,23,30):ticks(im,n,t,3,k>=2)
    elif n in (16,17,19,27):
        box(im,(1362,684,1503,770),'#723432',8)
        box(im,(1653,684,1804,770),'#265E84',8)
        tx(im,(1432,725),'시작',31,ivory,'mm')
        tx(im,(1727,725),'출력',31,ivory,'mm')
        for p in (1503,1653):circle(im,p,728,9,ivory)
        if n==17: tx(im,(1578,727),'?',39,yellow,'mm')
        if n==16:arrow(im,(1510,728),(1525+int(95*ramp(t,0,1)),728),ivory)
        if n==19:
            pos=1503+int(150*ramp(t,0,1.2))
            ln(im,[(1503,728),(pos,728)],ivory,6);circle(im,pos,728,11,yellow)
    elif n==5:
        for j in range(2):
            for i in range(7):
                px=1365+i*62;py=655+j*62
                box(im,(px,py,px+61,py+61),'#56666A' if (i+j)%2 else '#354248',0)
        arrow(im,(1396,716),(1396+round(ramp(t,.1,1.5)*249),716),yellow)
        circle(im,1396,716,12,yellow)

@lru_cache(10)
def static(n):
    s=SCENES[n-1]; f=FOCUS[str(n)]
    chapter='레벨과 카메라' if n<14 else '이벤트와 실행선' if n<21 else '실행 결과 확인' if n<25 else '정리와 디버깅' if n<29 else '정리와 다음 실습'
    im=header(n,s['label'],chapter+'     /     '+str(n).zfill(2)+'   ·   30')
    raw=snap(s['asset']); scale=min(1200/raw.width,680/raw.height,3)
    iw,ih=round(raw.width*scale),round(raw.height*scale)
    px,py=664-iw//2,535-ih//2
    box(im,(64,184,1265,885),'#10181F',10)
    im.paste(raw.resize((iw,ih),Image.Resampling.LANCZOS),(px,py))
    box(im,(1300,184,1856,885),card,12)
    fit(im,(1342,246),f['caption'],34,yellow,472)
    ln(im,[(1342,299),(1816,299)],'#344953',3)
    return im,px,py,scale
def pointer(im,r,t,clr):
    x,y,w,h=r
    q=ramp(t,.1,.65)
    if not q:return
    m=round(14*(1-q))
    x-=m;y-=m;w+=2*m;h+=2*m
    for u,i in [(x,1),(x+w,-1)]:
        for v,j in [(y,1),(y+h,-1)]:
            points=[(u+i*int(min(42,w*.4)*q),v),(u,v),(u,v+j*int(min(36,h*.4)*q))]
            ln(im,points,ink,10);ln(im,points,clr,6)
    if q<.2:return
    mid=y+h//2; sign=1 if (x+w/2)<670 else -1
    target=(x+w+7 if sign==1 else x-7)
    start=target+int(sign*(72+(1-q)*44))
    arrow(im,(start,mid),(target,mid),clr,6)
def body(n,k,t,cues):
    base,px,py,sc=static(n)
    im=base.copy()
    target=FOCUS[str(n)]['rect']
    sw=0
    for j,a in EXTRA.get(n,[]):
        if k>=j:
            sw=j;target=a
    x,y,w,h=target
    xy=[round(px+x*sc)-6,round(py+y*sc)-6,round(w*sc)+12,round(h*sc)+12]
    if n==22 and k in (2,3):
        box(im,(64,184,1265,885),card,10)
        tx(im,(152,291),'화면 표시 시간',35,muted)
        tx(im,(152,413),'다시 시작해야 한 번 더 실행됩니다',46,ivory)
        v=t-cues[2][0]/60
        ln(im,[(157,652),(1160,652)],'#536569',6)
        for x in (157,939):
            if x==939 and k==2:break
            ln(im,[(x,652),(x,543)],yellow,7)
            circle(im,x,543,10,yellow)
            tx(im,(x,720),'시작' if x==157 else '다시 시작',33,yellow)
            ln(im,[(x,608),(x+212,608)],mint,18)
        tx(im,(266,555),'2초',28,mint)
        tx(im,(558,562),'문구 없음',29,muted)
        circle(im,157+int(782*ramp(v,0,(cues[3][0]-cues[2][0])/60)),652,12,ivory)
    else:
        pointer(im,xy,t-cues[sw][0]/60,mint if n==28 else yellow)
    if n==19 and k<3:
        a=px+int(182*sc)
        b=px+int(369*sc)
        v=py+int(88*sc)
        q=ramp(t,.15,cues[2][0]/60)
        ln(im,[(a,v),(a+int((b-a)*q),v)],yellow,5)
        circle(im,a+int((b-a)*q),v,10,yellow,ink,2)
    entries=DATA[n]; last=max([i for i,(j,*_) in enumerate(entries) if j<=k] or [0])
    t0=cues[min(k,entries[last][0])][0]/60
    for i,(j,s,small) in enumerate(entries):
        if i>last:break
        top=374+i*(158 if len(entries)==3 else 135)
        hot=[2,2,2,0,1,2][k] if n==29 else last
        col=mint if i==hot else muted
        circle(im,1349,top,7,col)
        fit(im,(1375,top),s,35,col,445)
        fit(im,(1375,top+52),small,28,ivory,439)
    if n==23:
        # The display lasts two seconds. Keep the cursor at the right end
        # through the counterexample so the explanation never looks periodic.
        if k>=1:ticks(im,n,t-cues[1][0]/60,3,False)
    elif len(entries)<3:diagram(im,n,t-t0,k)
    if n in (5,8,10,11,15,30):tx(im,(1800,855),'설명도',22,muted,'rm')
    if n==22:tx(im,(1800,855),'표시 시간 설명도' if k in (2,3) else '시작 순간의 정지 화면',23,muted,'rm')
    if n==29:
        col=[2,2,2,0,1,2][k]
        cy=374+158*col
        arrow(im,(1290,cy),(1328,cy),yellow)
    return im
def screen(n,k,t,cues,src=None):
    if n in (1,24):
        im=header(n,'문구가 사라지면 게임도 멈출까?' if n==1 else '표시는 끝났지만 구는 계속 움직입니다','실습 비교   /   UE 5.8  ·  C++ 재현')
        openframe(im,t,src)
    elif n in (2,3,4):
        from opening import heads
        im=heads[n-1].copy()
        {2:lab,3:elevator,4:node}[n](im,t)
    else:
        im=body(n,k,t,cues)
    return im
def subtitle(im,line):
    w=round(font(48).getlength(line))
    assert 0<w<1610, line
    x=960-w//2
    box(im,(x-8,942,x+w+36,1026),'#073C32',0)
    box(im,(x-22,928,x+w+22,1012),'white',0,'#161B18',3)
    tx(im,(x,968),line,48,'#080b09')
    for term in ('BeginPlay','Print String','MyGameMode1','MyMap4','Player 0','Basic','Movable','2초','실행 핀','안내 문구','중단점','한 번','Duration','In String','블루프린트','Tick','Text','얌얌코딩','멈춰','카메라','컴파일'):
        i=line.find(term)
        if i<0:continue
        left=round(font(48).getlength(line[:i])); right=round(font(48).getlength(line[:i+len(term)]))
        box(im,(x+left,938,x+right,1003),'white',0)
        tx(im,(x+left,968),term,48,'#09624F')
        break
    return im
def proof():
    out=BASE/'review'
    ids=list(DATA)
    for part in range(3):
        sheet=Image.new('RGB',(1440,3*270),bg)
        for i,n in enumerate(ids[part*9:part*9+9]):
            captions=CUES[str(n)]
            fake=[[120*k,ko,en] for k,(ko,en) in enumerate(captions)]
            for k,(_,ko,en) in enumerate(fake):
                im=subtitle(screen(n,k,2*k+1.36,fake),ko)
            sheet.paste(im.resize((480,270)),((i%3)*480,(i//3)*270))
            if n in (7,10,22,23,29):im.save(out/f'61-proof-{n}.jpg',quality=93)
        sheet.save(out/f'61-layout-{part}.jpg',quality=90)
    print('Checked',len(ids),'screens,',sum(len(CUES[str(n)]) for n in ids),'subtitle cues')
if __name__=='__main__':proof()
