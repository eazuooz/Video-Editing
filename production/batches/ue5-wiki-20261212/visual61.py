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
 5:[(1,'File  →  New Level','새 레벨을 만듭니다'),(2,'Basic','체크무늬 바닥을 선택합니다')],
 6:[(0,'Save Current Level','현재 레벨 저장'),(2,'MyMap4','이 레벨에 연결된 그래프')],
 7:[(1,'MyGameMode1','이 맵에서 쓸 게임 모드'),(2,'GameModeBase','새로 만들 때 선택할 부모'),(4,'Default Pawn  →  None','기본 캐릭터 자동 생성 끄기')],
 8:[(1,'X = 0     Y = 0','바닥에서 기준 위치를 잡고'),(2,'Z = 200 cm','높이를 2 m로 설정합니다')],
 9:[(2,'Auto Activate','위쪽 체크 상자는 그대로'),(3,'Auto Activate for Player','아래의 플레이어 목록 열기'),(4,'Player 0','첫 플레이어의 시점으로')],
 10:[(1,'X = 500     Y = 0','카메라보다 5 m 앞'),(1,'Z = 100 cm','카메라보다 1 m 아래')],
 11:[(1,'Copper','구리 재질을 입힙니다'),(2,'표면 무늬','회전할 때 눈으로 따라갈 기준')],
 12:[(0,'Movable','움직일 수 있는 상태'),(3,'이동 명령','아직 연결하지 않았습니다')],
 13:[(0,'지금 실습','구의 중심과 그림자가 고정'),(2,'도입부 비교 시연','6.2의 이동 명령까지 적용')],
 14:[(1,'Open Level Blueprint','현재 레벨의 그래프 열기'),(2,'MyMap4','위쪽 탭에서 맵 이름 확인'),(3,'Event Graph','왼쪽에서 이벤트 그래프 열기')],
 15:[(0,'BeginPlay','레벨을 시작하는 순간'),(2,'Tick','활성화 시 프레임마다 실행')],
 16:[(0,'Event BeginPlay','빈 곳에서 우클릭 후 검색'),(2,'Execution Pin','다음 동작으로 이어지는 흰 핀')],
 17:[(1,'Print String','문구를 출력할 노드 추가'),(3,'연결 전','출력 명령까지 갈 길이 없습니다')],
 18:[(0,'In String','화면에 띄울 내용'),(2,'Hello','기본 문구를 지웁니다'),(3,'This is Sample Message!','자기 이름을 넣어도 됩니다')],
 19:[(0,'실행선','언제 출력할까요?'),(3,'In String','무슨 내용을 띄울까요?')],
 20:[(1,'Print String','개발 중 값을 빠르게 확인'),(3,'Text  →  Widget','번역이 필요한 게임 속 문구')],
 21:[(0,'Compile','그래프에 오류가 없는지 확인'),(1,'Save','변경한 내용을 저장'),(4,'Play','원하는 순간에 실행되는지 확인')],
 22:[(0,'첫 실행','왼쪽 위에 문구가 뜹니다'),(2,'표시 종료','기다려도 다시 뜨지 않습니다'),(3,'다시 플레이','다음 시작 때 다시 한 번 출력')],
 23:[(1,'Duration = 2.0','문구가 보이는 시간'),(3,'실행 횟수는 한 번','다시 실행하는 간격이 아닙니다')],
 25:[(2,'두 노드를 함께 선택','드래그로 영역을 묶습니다'),(2,'C   ·   Comment','주석으로 역할을 기록합니다'),(4,'시작 시 메시지를 표시한다','다음에 찾기 쉬운 이름으로')],
 26:[(1,'Collapse Nodes','선택한 노드를 접습니다'),(2,'시작 시 처리','접은 그래프에 이름 붙이기'),(3,'더블 클릭','안쪽의 두 노드로 돌아가기')],
 27:[(1,'Print String','오른쪽 클릭으로 메뉴 열기'),(2,'Add Breakpoint','실행 직전에 멈추는 지점'),(4,'출력 직전','아직 문구가 나오기 전입니다')],
 28:[(0,'입력 문장 확인','재개를 눌러 실행합니다'),(2,'Print to Screen','화면 출력이 켜져 있나요?'),(3,'Duration','문구가 남는 시간을 확인합니다')],
 29:[(0,'BeginPlay','언제  ·  레벨을 시작할 때'),(0,'In String','무엇을  ·  입력한 문장'),(0,'Duration','얼마나  ·  화면에 남는 시간')],
 30:[(1,'BeginPlay','시작할 때 한 번'),(3,'Tick','매 프레임 조금씩 이동합니다')]
}
# Follow changing controls only when they are being discussed.
EXTRA={7:[(4,(311,135,154,33))],15:[(2,(21,175,167,128)),(4,(21,22,200,104))],
       19:[(3,(358,112,196,56))],20:[(2,(395,40,252,132))],28:[(0,(394,107,151,45)),(2,(380,166,133,38)),(3,(366,252,132,49))],
       29:[(3,(37,39,169,72)),(4,(388,104,179,44)),(5,(376,251,131,41))],
       30:[(1,(21,22,200,104)),(3,(21,175,167,128))]}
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
