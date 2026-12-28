from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["여긴 어느 메뉴였지?","파란 버튼을 따라가 보세요","다음 화면에 남은 단서","우리 방에도 두 갈래 길을 만들면","어디까지 같은 색으로 칠해야 할까?","새벽의 방에 어울리는 색","한 화면에 색이 여섯 개라면","색이 많아도 얼굴을 찾는 이유","그림은 무엇을 그려야 할까?","도중에 전화를 받고 돌아오면","색은 길을 기억하게 해요"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

BLUE='#81cffa'
PEACH='#ffb486'
GREY='#dadeda'
DARK='#14262c'

def icon(f,x,y,rain,c):
    if rain:
        for a,b,r in ((-30,0,20),(28,0,20),(0,-15,30)):
            f.dot(x+a,y+b-8,c,r)
        f.d.rectangle((x-31,y-13,x+32,y+11),fill=c)
        for dx in [-24,0,24]:
            f.line(x+dx+5,y+26,x+dx-2,y+44,c,7)
    else:
        f.dot(x,y,c,48,True)
        f.dot(x,y,c,23,True)
        f.dot(x,y,c,6)
        f.line(x+26,y-3,x+34,y-9,c,4)

def panel(f,x,y,rain,color,label,bright=False):
    c=DARK if bright else color
    f.d.rounded_rectangle((x-255,y-94,x+255,y+94),18,fill=color if bright else DARK,outline=color,width=3)
    icon(f,x-137,y,rain,c)
    if label:f.text(x+40,y,label,49,DARK if bright else WHITE)
    else:f.line(x-21,y,x+147,y,GRID,10)

def slider(f,x,y,c,tag,value=.68,tint=False):
    f.d.rounded_rectangle((x-350,y-151,x+350,y+151),25,fill=DARK)
    f.d.rounded_rectangle((x-301,y-110,x-283,y-34),7,fill=c)
    if tag:
        icon(f,x-202,y-70,tag=='빗소리',c)
        f.text(x+48,y-69,tag+'   /   음량',46,WHITE)
    else:f.text(x,y-69,'음량',51,WHITE)
    f.line(x-268,y+52,x+268,y+52,c if tint else '#45606a',17)
    knob=round(x-268+536*value)
    f.line(x-268,y+52,knob,y+52,c if tint else WHITE,17)
    for i in range(11):
        pos=x-268+round(i*53.6)
        f.line(pos,y+75,pos,y+91,c if tint else M,4)
    f.dot(knob,y+52,c if tint else WHITE,22)

def smash(f,n,k,u,t,grab):
    if n==2:
        f.pic(342,168,1236,695,grab('hero',.1 if k<2 else .9),FULL)
        if k:
            for area,col in ([((345,239,805,550),R),((345,568,891,786),G)] if k==1 else [((971,173,1453,387),Y)]):
                f.d.rounded_rectangle(area,radius=17,outline=col,width=8)
    elif n==3:
        if k<2:
            f.pic(342,168,1236,695,grab('hero',min(2.1,.8+t/118)),FULL)
        else:
            for x,sec,title in [(90,.9,'처음 고른 파란 칸'),(1014,2,'그 안에 들어오면')]:
                f.pic(x,255,816,459,grab('hero',sec),FULL)
                f.text(x+408,791,title,40,BLUE)
            f.arrow(922,474,998,474)
    else:
        f.pic(342,168,1236,695,grab('hero',6.8+min(2.1,t/89)),FULL)
        if k>1:f.d.rectangle((352,219,1567,600),outline=Y,width=7)

def room(f,n,k,u,grab):
    f.pic(335,162,1250,703,grab('lofi',15),FULL)
    if n==4 and k>=2:
        if k==2:panel(f,630,511,False,PEACH,'음량',True)
        else:slider(f,710,538,PEACH,'음악')
    elif n==4 or k>0:
        lite=n==6 and k==1
        panel(f,630,390,True,BLUE,'빗소리',lite or n==4 and k==0)
        if n==6 or k:panel(f,630,628,False,PEACH,'음악',lite or n==4 and k==1)

def groups(f,k):
    for i,(name,c) in enumerate(zip(['빗소리','바람','파도','레코드','피아노','기타'],[Y,G,R,BLUE,'#cea4e8',PEACH])):
        x=536+848*(i//3)
        y=348+175*(i%3)
        if k>=2:c=BLUE if i<3 else PEACH
        f.d.rounded_rectangle((x-318,y-68,x+318,y+68),14,fill=DARK)
        f.d.rectangle((x-315,y-61,x-289,y+61),fill=c)
        f.text(x,y,name,52,WHITE)
    if k>=2:
        f.text(536,211,'창밖',38,BLUE)
        f.text(1384,211,'음악',38,PEACH)
    if k==3:f.d.rounded_rectangle((203,268,868,430),18,outline=Y,width=6)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    tag='얌얌코딩  ·  소리 설정 시안'
    if n in (2,3,8):tag='대난투  ·  SpectreBull / LongplayArchive'
    if n in (4,6):tag='유니티 로파이 방  ·  메뉴 합성'
    f=Frame(TITLES[n-1],tag)
    if n in (2,3,8):smash(f,n,k,u,t,grab)
    elif n in (4,6):room(f,n,k,u,grab)
    elif n==1:
        slider(f,960,431,BLUE if k==3 else GRID,'')
        if k>=2:
            panel(f,661,729,True,BLUE if k==3 else GREY,'빗소리')
            panel(f,1259,729,False,PEACH if k==3 else GREY,'음악')
    elif n==5:
        slider(f,530,501,PEACH,'음악',tint=True)
        f.text(530,735,'눈금까지 같은 색',39,M)
        if k>=2:
            slider(f,1390,501,PEACH,'음악')
            f.text(1390,735,'메뉴 표시에만 색',39,Y)
            f.arrow(903,506,1017,506)
    elif n==7:groups(f,k)
    elif n==9:
        for x,side in [(620,0),(1300,1)]:
            panel(f,x,513,k>=2 and not side,GREY,('음악' if side else '빗소리') if k==3 else '')
    elif n==10:
        slider(f,960,516,BLUE if k==0 else GREY,'빗소리',.68-.4*min(1,u*2) if k==3 else .68)
    else:
        for i,name in enumerate(('빗소리','음악')):
            clr=(BLUE,PEACH)[i] if k==0 else GREY
            y=352+334*i
            panel(f,453,y,not i,clr,name)
            f.arrow(774,y,1033,y,clr)
            slider(f,1430,y,clr,name)
    return f.im
