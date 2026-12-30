"""Motion graphics for the harbor story. All coordinates refer to the 1080p frame."""
from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFont

from edit import REPEAT, SEAL, FRIEND, SKIP, READ, DONE, FEED, DETOUR, NOTE

INK = '#0C262F'
LINE = '#35525A'
PAPER = '#FFF5DA'
FADE = '#ADCCC8'
GOLD = '#FFCF73'
MINT = '#81E6C4'
RED = '#FF8C77'
BLUE = '#91C8FA'

@lru_cache(maxsize=80)
def font(size, bold):
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',size,layout_engine=ImageFont.Layout.BASIC)
    f.set_variation_by_axes([760 if bold else 510])
    return f

def text(d,x,y,s,size=42,col=PAPER,anchor='mm',width=1580,bold=True):
    f=font(size,bold)
    while f.getlength(s)>width and size>23:
        size-=1
        f=font(size,bold)
    if f.getlength(s)>width+1:raise ValueError((s,width))
    d.text((x,y),s,col,font=f,anchor=anchor)

def arrow(d,x,y,x2,y2,col=FADE):
    theta=math.atan2(y2-y,x2-x)
    d.line((x,y,x2,y2),col,6)
    d.polygon([(x2,y2)]+[(x2-24*math.cos(theta+t),y2-24*math.sin(theta+t))
                         for t in (-.48,.48)],col)

def seal(d,x,y,r):
    for offset in (-1,1):
        x1=x+offset*r*.37
        d.polygon([(x1-r*.23,y),(x1+r*.23,y),(x1+offset*r*.32+r*.22,y+r*1.67),
                   (x1+offset*r*.32,y+r*1.47),(x1+offset*r*.32-r*.22,y+r*1.67)],RED)
    for radius,c in [(r,GOLD),(r*.8,'#9D5826'),(r*.68,GOLD)]:
        d.ellipse((x-radius,y-radius,x+radius,y+radius),c)
    d.polygon([(x,y-r*.55),(x+r*.18,y-r*.13),(x+r*.46,y),(x+r*.15,y+r*.13),
               (x,y+r*.54),(x-r*.15,y+r*.13),(x-r*.46,y),(x-r*.18,y-r*.13)],INK)

def gate(d,x,y,r):
    d.pieslice((x-r,y-r,x+r,y+r),180,360,BLUE)
    d.rectangle((x-r,y,x+r,y+r),BLUE)
    d.pieslice((x-.65*r,y-.65*r,x+.65*r,y+.65*r),180,360,INK)
    d.rectangle((x-.65*r,y,x+.65*r,y+r),INK)
    for i in range(-2,3):
        px=x+i*.23*r
        d.line((px,y-r*.64,px,y+r),PAPER,5)
    d.line((x-.75*r,y+.3*r,x+.75*r,y+.3*r),PAPER,8)
    d.rounded_rectangle((x-.2*r,y+.12*r,x+.2*r,y+.5*r),5,GOLD)

def note(d,x,y,r):
    d.rounded_rectangle((x-r*.84,y-r,x+r*.84,y+r),10,PAPER)
    for k in range(4):
        yy=y+r*(.37*k-.42)
        d.line((x-r*.55,yy,x+r*(.55 if k!=3 else .05),yy),INK,6)
    d.ellipse((x-8,y-r+8,x+8,y-r+24),RED)

def talk(d,x,y,r):
    d.rounded_rectangle((x-r*1.2,y-r*.9,x+r*1.2,y+r*.53),20,MINT)
    d.polygon([(x-r*.71,y+r*.45),(x-r*.71,y+r),(x,y+r*.45)],MINT)
    for i in (-1,0,1):
        px=x+i*.55*r
        d.ellipse((px-7,y-r*.16-7,px+7,y-r*.16+7),INK)

def sword(d,x,y,r):
    d.polygon([(x-r*.48,y+r*.22),(x+r*.52,y-r*.86),(x+r,y-r),
               (x+r*.89,y-r*.54),(x-r*.2,y+r*.51)],PAPER)
    d.line((x-r*.88,y+r*.94,x-r*.36,y+r*.37),'#DC8454',18)
    d.line((x-r*.79,y-r*.05,x+r*.05,y+r*.79),GOLD,16)

def heart(d,x,y,r):
    for i in (-1,1):
        xx=x+i*r*.44
        d.ellipse((xx-r*.53,y-r*.68,xx+r*.53,y+r*.38),RED)
    d.polygon([(x-r*.94,y),(x+r*.94,y),(x,y+r)],RED)
    d.line((x-r*.34,y,x+r*.34,y),PAPER,13)
    d.line((x,y-r*.34,x,y+r*.34),PAPER,13)

def pill(d,x,y,s,col=MINT,width=400):
    d.rounded_rectangle((x-width/2,y-46,x+width/2,y+46),15,'#133842',col,3)
    text(d,x,y-2,s,41,col,width=width-36)

def page(tag,headline):
    im=Image.new('RGB',(1920,1080),INK)
    d=ImageDraw.Draw(im)
    text(d,94,67,tag,32,MINT,'lm')
    text(d,1825,67,'얌얌코딩    /    게임 시나리오',29,FADE,'rm',bold=False)
    text(d,90,159,headline,65,PAPER,'lm',1730)
    d.line((92,238,1828,238),LINE,3)
    return im,d

def under(d,s,colour=GOLD):
    text(d,960,805,s,46,colour,width=1690)

def split(n,snap):
    if n<47:
        title='증표의 주인은 그대로, 바뀐 건 딱 하나'
        left,right=(FRIEND,9.8,'동료가 등대에 있을 때'),(FRIEND,20.2,'동료가 곁에 있을 때')
        subtitle='다시 합류하자 보여 줄 수 있는 사람이 생긴다'
        chosen=2
    elif n==78:
        title='도입을 건너뛰면 첫 대답이 바뀐다'
        left,right=(SKIP,4.7,'설명을 건너뜀'),(READ,9.8,'설명을 읽음')
        subtitle='질문할 기회와 바로 출발할 기회를 함께 남긴다'
        chosen=1
    else:
        title='둘 다 빈손인데, 다음 행동은 다르다'
        left,right=(REPEAT,5.2,'증표를 얻기 전'),(DONE,14.0,'증표를 건넨 뒤')
        subtitle='가진 물건만 보면 이미 끝난 일을 다시 시킬 수 있다'
        chosen=1
    im,d=page('같은 장소에서 비교하기',title)
    for side,(take,t,label) in enumerate([left,right]):
        cx=510+side*900
        col=MINT if side else GOLD
        text(d,cx,310,label,43,col)
        # The right panel of the recorded game is enlarged, not retyped.
        crop=snap(take,t).crop((1340,286,1880,595))
        w=676
        tile=crop.resize((w,round(w*crop.height/crop.width)),Image.Resampling.LANCZOS)
        im.paste(tile,(cx-w//2,355))
        y=355+round((342-286+(chosen-1)*81)*w/540)
        d.rounded_rectangle((cx-317,y-5,cx+317,y+92),13,outline=col,width=5)
    under(d,subtitle)
    return im

def path(d,items,active):
    for i,(name,icon,explain) in enumerate(items):
        x=385+575*i
        c=GOLD if active==i else (MINT if i<active else FADE)
        if i:arrow(d,x-365,457,x-208,457,c)
        icon(d,x,452,76)
        text(d,x,613,name,54,c,width=525)
        text(d,x,688,explain,35,PAPER,width=530,bold=False)

def diagram(n,snap):
    if n in (45,46,78,82,83):return split(n,snap)
    if n==2:
        im,d=page('항구의 봉인   /   첫 번째 질문','방금 넘겨줬는데, 내 주머니에 또 있다?')
        seal(d,315,472,85)
        arrow(d,492,475,705,475)
        pill(d,965,475,'동료에게 맡겼다',GOLD,465)
        arrow(d,1228,475,1423,475,RED)
        text(d,1610,457,'내가 꺼낸다?',54,RED,width=440)
        text(d,1610,556,'소유자가 바뀌었다',35,FADE,bold=False)
        under(d,'대사 앞에 빠진 조건을 찾아보자')
    elif n==3:
        im,d=page('영화와 게임','같은 두 장면도 순서를 바꿔 볼 수 있다')
        for y,label,pair in [(392,'첫 번째 경로',('문지기','게시판')),(647,'두 번째 경로',('게시판','문지기'))]:
            text(d,127,y,label,43,MINT if y>400 else GOLD,'lm')
            pill(d,735,y,pair[0],PAPER)
            arrow(d,990,y,1210,y)
            pill(d,1490,y,pair[1],PAPER)
        under(d,'누구를 먼저 만날지 내가 고른다')
    elif 14<=n<=20:
        im,d=page('01    대사의 조건','두 번 만났다고, 두 번 대화한 걸까?')
        for x,head,c,ask,ans,end in [(510,'방문 횟수로 판단',RED,'두 번째 방문인가?','그렇다','“이미 이야기했지요.”'),
                                     (1410,'대화 내용으로 판단',MINT,'규칙을 함께 이야기했나?','아직이다','“증표가 필요합니다.”')]:
            text(d,x,317,head,44,c)
            pill(d,x,445,ask,c,680)
            arrow(d,x,505,x,588,c)
            text(d,x+45,544,ans,31,c,'lm')
            text(d,x,658,end,51,PAPER,width=740)
        if n<=16:d.line((188,722,832,722),RED,7)
        else:d.line((1088,722,1732,722),MINT,7)
        under(d,('질문을 하지 않고 돌아왔다' if n<16 else '처음 묻는 사람에게 두 번째 대사를 주면?' if n==16 else
                 '세 번째 방문이어도 첫 설명이 필요할 수 있다' if n<=18 else '현재 확인할 수 있는 사실을 상태로 기록한다'))
    elif 28<=n<=33:
        im,d=page('02    정보의 주인','누가 어디까지 알고 있을까?')
        known=n==31
        path(d,[('세계',gate,'항구 문이 잠겼다'),('플레이어',note,'통행 규칙을 읽었다'),
                ('문지기',talk,'읽었다는 말을 들었다' if known else '아직 전해 듣지 못했다')],
              2 if known else 1 if n>=30 else 0)
        if n>=32:
            d.rectangle((1160,410,1340,500),INK)
            text(d,1252,453,'×',95,RED)
        under(d,'읽은 사실을 말하는 순간, 상대의 정보가 바뀐다' if known else
              '게시판을 읽는 것과 상대에게 전하는 것은 다른 사건이다')
    elif 47<=n<=52:
        im,d=page('03    소유와 접근','예전에 얻었다는 기록은 계속 남는다')
        path(d,[('획득',seal,'보관함에서 꺼냈다'),('보관',note,'동료가 맡아 두었다'),
                ('지금 보여 주기',talk,'동료와 함께 오거나 돌려받는다')],min(2,max(0,n-48)))
        under(d,'“전에 찾았어.”  →  획득한 적이 있다' if n<50 else
              '“지금 보여 줄게.”  →  가진 사람이 여기에 있다' if n==50 else '동료가 떠날 수 있다면 증표를 돌려받을 길도 만든다')
    elif n in (53,60,64,65,66):
        im,d=page('04    선택과 합류','도착하는 곳이 같아도 첫인사는 달라진다')
        count=2 if n==60 else 3
        for j,(action,details,line,col) in enumerate([
            ('먹이 주기','식량 0개   ·   1분','먹이를 주었군요.',GOLD),
            ('우회하기','식량 1개   ·   3분','우회로로 오셨군요.',BLUE),
            ('물러나게 하기','식량 1개   ·   1분','동물을 물러나게 했군요.',MINT)][:count]):
            y=530+(j-(count-1)/2)*156
            text(d,105,y,action,42,col,'lm',360)
            arrow(d,430,y,530,y,col)
            text(d,756,y,details if n!=53 else '선택의 기록',38,PAPER)
            d.line([(983,y),(1040,y),(1130,530)],col,6)
            text(d,1510,y,line if n!=53 else '문지기의 인사',41,col,width=585)
        gate(d,1130,530,56)
        under(d,'세 길의 끝에 항구는 하나' if n==53 else '남은 식량과 이동 시간, 길에서 한 행동까지 기억한다')
    elif 67<=n<=71:
        im,d=page('응용 예시    전투 뒤의 대사','마을에 도착한 두 사람, 둘 다 이겼을까?')
        for x,col,icon,label,reply in [(505,MINT,sword,'승리한 뒤 귀환','“영웅님 덕분에 살았습니다.”'),
                                      (1415,GOLD,heart,'패배한 뒤 구조','“정신이 드세요?”')]:
            icon(d,x,398,74)
            text(d,x,557,label,49,col)
            if n>=69:text(d,x,674,('“영웅님 덕분에 살았습니다.”' if n==69 else reply),46,
                          RED if n==69 and x>1000 else PAPER,width=819)
        under(d,'공통된 결과는 마을 도착, 다른 조건은 전투의 승패')
    elif n==87:
        im,d=page('05    선택 정보와 필수 정보','이 한 줄을 건너뛰어도 진행할 수 있을까?')
        for x,c,label,desc,icon in [(505,BLUE,'이야기를 풍부하게','어젯밤 폭풍이 불었다',gate),
                                    (1415,GOLD,'다음 행동을 가능하게','증표는 등대 보관함에 있다',seal)]:
            icon(d,x,411,74)
            text(d,x,613,label,42,c)
            text(d,x,697,desc,48,PAPER)
        under(d,'필수 단서는 다시 찾을 길을 둔다')
    elif n==90:
        im,d=page('06    대화 테스트','같은 항구를 네 가지 순서로 방문하기')
        for i,(action,target) in enumerate([('게시판을 읽고 증표를 건넨다','문이 열리는가?'),
                                          ('설명을 넘기고 출발한다','물어볼 수 있는가?'),
                                          ('증표를 맡기고 헤어진다','제시할 수 없는 답이 빠졌는가?'),
                                          ('먹이를 주고 도착한다','사용한 식량이 반영됐는가?')]):
            y=350+i*137
            text(d,127,y,'0'+str(i+1),40,GOLD,'lm')
            text(d,264,y,action,44,PAPER,'lm')
            arrow(d,919,y,1021,y,MINT)
            text(d,1092,y,target,42,MINT,'lm',720)
    elif n in (95,96):
        im,d=page('06    대화 테스트','어느 순간부터 대사가 틀렸을까?')
        path(d,[('누른 답',talk,'동료에게 맡긴다'),('바뀐 사실',seal,'소유자는 동료다'),
                ('다음 대사',note,'동료가 증표를 보여 준다')],1 if n==96 else 2)
        under(d,'문제가 생긴 대사에서 한 단계만 거슬러 올라간다')
    else:
        assert n in (98,99,100),n
        im,d=page('이번 편의 정리','대사 옆에 조건을 한 줄만 더 쓰자')
        seal(d,322,463,99)
        text(d,586,386,'대사',36,FADE,'lm')
        text(d,586,463,'“내가 증표를 보여 준다.”',69,PAPER,'lm',1210)
        text(d,586,584,'조건',36,MINT,'lm')
        text(d,586,666,'지금 내가 증표를 들고 있다.',62,MINT,'lm',1210)
        under(d, '누가 알고, 누가 갖고, 무엇을 선택했는가' if n==99 else '이 말이 참이려면 먼저 무슨 일이 일어나야 할까?')
    return im
