"""J01. Watch one bend twice. Compare the Unity cursor with a label-side marker."""
from early import CaptureFrame as Frame,G,M,Y,WHITE,GRID,R,ink
from kit import ramp
from PIL import Image, ImageEnhance

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [17,19,18,18,18,18,19,18,18,19,19,20,18,10],1)}
TITLES=["코인을 주웠는데 몇 등이죠?","두 숫자는 왜 멀리 떨어져 있을까?","회복을 고른 게 맞을까?","눈이 왕복하는 거리","다 읽히면 좋은 메뉴일까?","메뉴를 열어도 밤거리가 이어진다면","급할 때 가장 먼저 찾는 것","서랍이 늘어나면","상자가 메뉴가 되는 순간","주문을 열면 무엇이 남을까?","다시 돌아갈 자리를 남깁니다","간판은 남기고 숫자는 모아서","이번엔 순위만 보세요","메뉴를 열자마자 하고 싶은 일"]
CUE_FRAMES={}
PINK='#ff87b0'
BLUE='#7edbff'
PAPER='#fcf0ca'
NIGHT='#121527'
LIGHT='#28283c'
INK='#201f35'
SHOPS=('달빛 꽃집','새벽 빵집','별빛 서점')
TIMES=('23:40','23:10','23:25')
COLORS=(PINK,Y,BLUE)
# Clock in the Unity capture starts at 08.00. First frame of each move measured in source.
STEPS=((0,370),(180,514),(270,442))


def race(f,n,t,k,starts,grab):
    if n==2:
        index=0 if k==0 and t<84 else 270 if k<2 else min(359,(t-starts[2])//2)
    else:
        index=min(359,t) if k<3 or n==13 else min(359,132+t-starts[3])
    src=grab('kart',35+index/60)
    f.pic(115,202,1140,641,src,(0,0,1920,1080))
    focus=0 if n==1 and k<2 else 1 if (n==13 and k<2) or (n==1 and k==3) else -1
    if n==13 and k==2:focus=0
    if n==2 and k<2:focus=k
    if n==1 and k==2:focus=-2
    for i,(label,box,loc) in enumerate((('코인',(5,916,228,1065),(118,743,252,838)),
                                        ('순위',(1580,849,1910,1070),(1053,697,1242,840)))):
        x,y=1536,314+i*331
        color=(G,Y)[i]
        if i==focus:
            f.d.rounded_rectangle(loc,radius=16,outline=color,width=7)
            f.line(x-195,y+178,x+195,y+178,color,5)
        f.text(x,y-91,label,37,color if focus==i else M)
        if focus in (i,-1):
            f.pic(x-171,y-45,342,229,src,box)
        else:f.text(x,y+70,'?',82,M)


def choice(f,n,t,k,starts,grab):
    # Land on Heal when the third cue starts. Hold on the last selection after six seconds.
    offset=t-max(0,starts[2]-180)
    tick=max(0,min(359,offset))
    sy=next(y for a,y in reversed(STEPS) if tick>=a)
    y=round(253+(sy-324)*1.48)
    left=327
    f.pic(left,253,1265,592,grab('choice',8+tick/60),(979,324,1834,724))
    if n==4:
        x=left+round((1292-979)*1.48)
        f.d.polygon([(x-33,y-18),(x,y),(x-33,y+18)],fill=Y)
    if k>=2:
        a=403 if n==3 else 782
        b=925
        f.line(a,196,b,196,G,4)
        for x in (a,b):f.line(x,180,x,212,G,5)
        f.text(1285,199,'막대에서 글자까지' if n==3 else '표시에서 글자까지',35,G)
    elif n==4:f.text(960,196,'노란 삼각형을 추가한 비교 화면',33,Y)


def sign(f,x,y,i,s=1):
    c=COLORS[i]
    d=f.d
    def line(a,b,z,v):f.line(x+a*s,y+b*s,x+z*s,y+v*s,c,max(3,int(6*s)))
    def oval(a,b,z,v):d.ellipse((x+a*s,y+b*s,x+z*s,y+v*s),outline=c,width=max(3,int(s*5)))
    if i==0:
        for u,v in ((0,-30),(-23,-10),(23,-10),(-15,16),(15,16)):
            oval(u-15,v-15,u+15,v+15)
        line(0,23,0,48);line(0,43,19,30)
    if i==1:
        d.rounded_rectangle((x-49*s,y-24*s,x+49*s,y+32*s),int(26*s),outline=c,width=max(3,int(6*s)))
        for a in (-24,0,24):line(a,-22,a+8,-7)
    if i==2:
        for direction in (-1,1):
            for a,b,z,v in ((0,-22,43,-35),(43,-35,43,23),(43,23,0,35),(0,35,0,-22)):
                line(direction*a,b,direction*z,v)


def clock(f,x,y,c):
    f.dot(x,y,c,28,True)
    f.line(x,y,x,y-17,c,5)
    f.line(x,y,x+13,y+7,c,5)


def table(f,styled=False,sorted_=False,focal=False):
    f.d.rounded_rectangle((370,218,1550,798),18,fill=NIGHT if styled else PAPER)
    fg=WHITE if styled else INK
    f.text(550,286,'오늘의 주문',42,fg,'l')
    f.text(1366,286,'마감',37,fg)
    for j,i in enumerate((1,2,0) if sorted_ else (0,1,2)):
        y=411+148*j
        hot=focal and i==1
        if hot:
            f.d.rounded_rectangle((404,y-62,1514,y+62),16,fill=LIGHT,outline=Y,width=4)
            clock(f,1156,y,Y)
        else:f.line(431,y-72,1489,y-72,'#393953' if styled else '#c4bba8',3)
        if styled:sign(f,494,y,i,.94)
        f.text(576,y,SHOPS[i],49,COLORS[i] if styled else fg,'l')
        for col,num in enumerate(TIMES[i]):
            f.text(1366+(col-2)*42,y,num,55,Y if hot else fg)


def street(f,k,n):
    f.d.rectangle((183,212,1737,825),fill=NIGHT)
    for j in range(17):
        x=207+89*j
        h=(j*53)%200
        f.d.rectangle((x,510-h,x+76,820),fill=LIGHT)
        for y in range(524-h,765,46):
            if (y*j)%4:f.line(x+12,y,x+26,y,'#585477',5)
    for i in range(3):
        x=476+i*486;y=(485,587,434)[i]
        c=COLORS[i]
        f.line(x,212,x,y-145,c,5)
        f.d.rounded_rectangle((x-206,y-146,x+206,y+146),25,fill=INK,outline=c,width=7)
        sign(f,x,y-67,i)
        f.text(x,y+28,SHOPS[i],59,c)
        f.text(x,y+98,TIMES[i],32,WHITE)
        if n==7 and k>=2 and i==1:
            f.d.rounded_rectangle((x-99,y+66,x+99,y+130),14,outline=Y,width=4)
    f.line(195,825,1725,825,BLUE,4)


def drawers(f,k,t):
    f.text(407,211,'주문서 30장',40)
    for col in range(6):
        for row in range(5):
            x=134+97*col;y=298+103*row
            c=COLORS[(col*2+row)%3]
            f.d.rectangle((x,y,x+74,y+90),fill=PAPER)
            f.d.rectangle((x+6,y+7,x+68,y+26),fill=c)
            for v in (43,57,71):f.line(x+9,y+v,x+61,y+v,INK,3)
    f.arrow(751,529,965,529,G,7)
    f.text(1385,211,'마감별' if k==3 else '동네별' if k==2 else '어떻게 나눌까요?',40,G)
    for i in range(3):
        active=k>=2 and i==0
        x=1048-(64 if active else 0);y=296+i*166
        f.d.rounded_rectangle((x,y,1710,y+146),12,fill='#795741' if active else '#573f33',outline='#c79b70',width=4)
        text=(('강변','언덕','시장')[i] if k==2 else ('23:00 ~ 23:19','23:20 ~ 23:39','23:40 ~ 23:59')[i] if k==3 else '?')
        f.text(x+145,y+73,text,45,Y if active else WHITE,'l')
        f.line(1535,y+73,1615,y+73,PAPER,12)


def chest(f,k,t,starts):
    def item(x,y,what):
        if what=='막대기':
            f.line(x-34,y+46,x+33,y-45,'#ac7444',24)
            f.line(x-28,y+46,x+39,y-45,Y,7)
        if what=='석탄':
            pts=[(x+a,y+b) for a,b in ((-48,26),(-37,-23),(-4,-48),(39,-21),(45,31),(4,43))]
            f.d.polygon(pts,fill='#2a3140',outline='#8596ae',width=6)
            f.line(x-18,y-18,x+13,y-27,WHITE,7)
        if what in ('나무','돌'):
            c='#b27e51' if what=='나무' else '#738193'
            f.d.rectangle((x-36,y-40,x+36,y+40),fill=c)
            if what=='나무':
                for u in range(-30,28,18):f.line(x+u,y-34,x+u,y+34,'#e1af80',5)
            else:f.line(x-22,y+17,x+21,y-15,M,7)
    for i,(banner,thing,material) in enumerate((('목재','나무','막대기'),('광물','돌','석탄'))):
        x=546+i*828
        f.text(x,237,banner,44)
        f.d.rounded_rectangle((x-282,296,x+282,577),24,fill='#634835',outline='#cd9e65',width=6)
        f.d.rectangle((x-257,322,x+257,556),fill='#241e1b')
        f.line(x,322,x,556,'#cd9e65',5)
        item(x-128,422,thing)
        f.text(x-128,511,thing,33)
        p=ramp(t,starts[-1],40)
        xx=round((x+128)*(1-p)+(854+212*i)*p)
        yy=round(422+p*278)
        item(xx,yy,material)
        f.text(xx,yy+88,material,33,Y if k>=2 else WHITE)
    if k>=2:
        f.d.rounded_rectangle((731,600,1189,854),19,outline=Y,width=5)
        f.text(513,731,'횃불 재료',51,Y)
        f.arrow(657,730,716,730,Y,6)


def layers(f,n,k):
    level=((0,2,2,2) if n==10 else (2,1,0,0))[k]
    table(f,True,True,level==0)
    if not level:return
    def dim():
        f.im.paste(ImageEnhance.Brightness(f.im.crop((350,187,1570,837))).enhance(.34),(350,187))
    if n==11 or k==3:dim()
    f.d.rounded_rectangle((484,295,1368,680),16,fill='#3c394c',outline=BLUE,width=4)
    sign(f,598,386,1)
    f.text(705,386,'새벽 빵집',54,Y,'l')
    f.text(570,487,'강변길 12번지',45,WHITE,'l')
    f.text(570,592,'마감   23:10',45,WHITE,'l')
    if level==1:return
    if n==11 or k==3:dim()
    f.d.rounded_rectangle((807,453,1513,758),19,fill=INK,outline=PINK,width=4)
    f.text(1160,539,'이 주문을 맡을까요?',48)
    if k==3 or n==11:f.d.rounded_rectangle((900,612,1120,712),16,outline=Y,width=6)
    f.text(1010,661,'취소',42,Y)
    f.text(1315,661,'수락',42)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=2 if n==14 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  심야 배달표'
    if n in (1,2,13):tag='마리오 카트 8 디럭스  ·  LongplayArchive'
    if n in (3,4):tag='얌얌코딩  ·  유니티 시연'
    if n==9:tag='제작 재료  ·  분류 예시'
    f=Frame(TITLES[n-1],tag)
    if n in (1,2,13):race(f,n,t,k,starts,grab)
    elif n in (3,4):choice(f,n,t,k,starts,grab)
    elif n==5:table(f)
    elif n==6 or (n==7 and k<3):street(f,k,n)
    elif n==7:table(f,True,False,True)
    elif n==8:drawers(f,k,t)
    elif n==9:chest(f,k,t,starts)
    elif n in (10,11):layers(f,n,k)
    elif n==12 and k<2:street(f,k,n)
    elif n==12 and k==3:
        table(f,True,True,True)
        f.im.paste(f.im.crop((363,215,1555,806)).convert('L').convert('RGB'),(363,215))
    else:table(f,True,True,True)
    return f.im


def audio_windows(scene):
    return ()
