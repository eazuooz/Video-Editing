from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=12 else 10 for i in range(1,13)}
TITLES=["모퉁이를 한 번 더 돌고 싶다면","같은 크기일 때 먼저 보이는 것","그림이 커지면 누르는 곳도 커질까?","어느 순간에 버튼을 찾게 될까?","눈을 떼지 않고 찾는 단서","네 방향을 번갈아 누른다면","큰 칸 하나가 차지한 자리","번역하면 남는 자리가 다릅니다","경기를 마친 다음엔 뭐가 먼저일까?","손이 먼저 기억하는 자리","처음 한 번과 열 번째를 나눠 보세요","누르는 이유부터 봅니다"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from PIL import Image

PANEL='#193437'
BOX='#314b51'
ITEMS=('기록 보기','설정','다시 도전','나가기')

def box(f,b,label,focus=False,size=47):
    f.d.rounded_rectangle(b,23,fill=G if focus else PANEL)
    if label:
        f.text((b[0]+b[2])//2,(b[1]+b[3])//2,label,size,BG if focus else WHITE)

def tap(f,x,y,u,c):
    f.dot(x,y,c,29+round(22*(u*3%1)),True)
    f.dot(x,y,c,12)

def tiles(f,x,y,recs=False,right=330,stage=-1):
    a=x+930-right
    box(f,(x,y,a-20,y+510),'기록 보기' if recs else '다시 도전',True,64)
    for i,txt in enumerate(['다시 도전' if recs else '기록 보기','설정','나가기']):
        b=y+i*176
        box(f,(a,b,x+930,b+158),txt if i or stage<0 else '')
    if stage>=0:
        layer=Image.new('RGB',(right-12,123),PANEL)
        lines=('View race','records') if stage>=2 and right<450 else ('View race records',)
        for i,label in enumerate(lines):
            p=ink(label,29 if stage==1 else 46,WHITE)
            layer.paste(p,(max(10,(layer.width-p.width)//2),62-p.height//2+(i*60-30 if len(lines)==2 else 0)),p)
        f.im.paste(layer,(a+6,y+18))

def listmenu(f,x,y,selected):
    for i,txt in enumerate(ITEMS):
        top=y+i*133
        box(f,(x,top,x+500,top+114),txt,selected==i)

def inputs(f,n,k,u):
    d=f.d
    if n==5:
        f.text(492,218,'손끝에 닿는 모양',43,M)
        f.dot(452,555,G,126)
        f.text(452,555,'A',85,BG)
        f.dot(241,702,R,68)
        f.text(241,702,'B',48,BG)
        for x,y,x1,y1,l in [(300,287,514,395,'Y'),(613,423,730,651,'X')]:
            d.rounded_rectangle((x,y,x1,y1),54,fill=WHITE)
            f.text((x+x1)//2,(y+y1)//2,l,49,BG)
        if k>=2:
            f.line(876,231,876,798)
            f.text(1350,218,'우리 경주에 배치하면',43,Y)
            f.dot(1268,520,G,151)
            f.text(1268,520,'가속',57,BG)
            f.dot(1587,641,Y,94)
            f.text(1587,641,'부스트',40,BG)
            if k==3:
                f.arrow(1352,580,1518,634,WHITE,9)
                tap(f,1582,708,u,WHITE)
    else:
        for i,(x,y,label) in enumerate(((954,280,'위'),(1189,507,'오른쪽'),(954,739,'아래'),(712,507,'왼쪽'))):
            size=152 if i==1 and k<3 else 101
            active=k==1 and int(u*4)%4==i
            f.dot(x,y,Y if active else PANEL,size)
            f.text(x,y,label,43,BG if active else WHITE)
            if active:f.dot(x,y,Y,size+15,True)

def hit_test(f,k,u):
    outer=(434,265,1486,711)
    area=outer if k==3 else (739,321,1181,672)
    box(f,outer,'')
    f.d.arc((860,353,1060,553),218,513,fill=G,width=20)
    f.d.polygon([(853,350),(853,442),(941,442)],fill=G)
    f.text(960,610,'다시 도전',52,WHITE)
    if k>=2:f.d.rounded_rectangle(area,23,width=8,outline=G if k==3 else R)
    if k>=1 or u>.26:
        x,y=1355,512
        hit=area[0]<=x<area[2] and area[1]<=y<area[3]
        tap(f,x,y,u,G if hit else R)
        if k:f.text(960,804,'같은 위치  ·  입력 성공' if hit else '가장자리  ·  입력 실패',48,G if hit else R)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==12 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  조작 설계 시안'
    if n in (1,11):tag='트랙매니아  ·  Royalty Free Gameplay'
    if n==4:tag='얌얌코딩  ·  유니티 추격 시연'
    f=Frame(TITLES[n-1],tag)
    if n in (1,11):
        sec=2+15*progress if n==1 else 6+11*progress
        f.pic(340,168,1240,697,grab('speed',sec),FULL)
        if n==11 and k==3:
            for x,txt in [(610,'찾는 시간'),(1310,'잘못 누른 횟수')]:
                box(f,(x-222,215,x+222,326),txt,False,40)
    elif n==2:
        listmenu(f,125,265,2 if k==3 else None)
        if k==3:
            f.arrow(689,536,829,536)
            tiles(f,886,264)
    elif n==3:hit_test(f,k,u)
    elif n==4:
        sec=5 if not k else min(10,5+(t-starts[1])/96)
        f.pic(198,290,1524,516,grab('race',sec),(973,480,1713,731))
        if k>=1:
            f.text(960,225,'한 번만 쓸 수 있는 부스트',46,Y)
    elif n in (5,6):inputs(f,n,k,u)
    elif n==7:
        if not k:tiles(f,495,264)
        else:
            box(f,(334,249,1586,737),'기록 보기',False,146)
            if k==3:f.text(960,825,'View race records',49,Y)
    elif n==8:
        tiles(f,495,264,right=489 if k==3 else 330,stage=k)
        f.text(960,823,('오른쪽 잘림','글씨만 작게','두 줄로','옆 칸을 넓게')[k],42,Y)
    elif n==9:
        tiles(f,495,264,k>=2)
        if k==3:tap(f,592,637,u,BG)
    elif n==10:
        if not k:
            tiles(f,495,264,True)
            tap(f,592,637,u,BG)
        else:
            for x,idx,title in [(327,2,'연습 중'),(1093,0,'기록을 깬 직후')]:
                listmenu(f,x,293,idx)
                f.text(x+250,220,title,41,M)
            if k>=2:
                f.arrow(849,613,1067,613)
                tap(f,1547,622,u,Y)
    else:
        tiles(f,495,264,right=489 if k else 330,stage=3 if k else -1)
        if not k:tap(f,556,478,u,Y)
    return f.im
