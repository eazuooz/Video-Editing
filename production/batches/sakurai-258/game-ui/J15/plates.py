from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=15 else 10 for i in range(1,16)}
TITLES=["지금 속도가 얼마였죠?","앞을 보면서 읽기","늘 같은 자리와 따라가는 자리","어디까지 보이게 둘까요?","바뀔 때만 나오는 정보","작은 선수와 큰 얼굴","작은 칸을 살짝 움직이면","표시가 내 비행기를 가렸어요","어느 쪽이 내 캐릭터였지?","잃어버리기 쉬운 순간만","장비가 달라지면 막대도 달라집니다","화면 밖에서 맞았을 때","조작하는 맛을 보태는 표시","첫 질문으로 돌아갑니다","지금 뭘 보고 싶은가요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()

from PIL import Image, ImageDraw
from math import cos,sin,pi
PANEL='#1e373d'
LENS='#92ebe6'

def box(f,x,y,s,w=400):
    f.d.rounded_rectangle((x-w//2,y-53,x+w//2,y+53),17,fill=BG)
    f.text(x,y,s,41,G)

def car(f,n,k,u,t,grab):
    sec=min(43.89,39.9+t/60) if not k else 41.9
    f.pic(340,165,1240,697,grab('rally',sec),FULL)
    if n==1 and k==2 or n==14 and k==3:
        f.d.rounded_rectangle((369,702,513,851),22,outline=Y,width=7)
    if n==1 and k>=2 or n==14 and k in (1,2):
        f.d.rounded_rectangle((1426,709,1561,851),22,outline=Y,width=7)
    if n==14 and k==2:
        box(f,1245,639,'155',181)
        f.arrow(1352,654,1462,751,Y)

def fight(f,n,k,u,t,grab):
    if n==6 and k>=2:
        f.pic(170,304,1580,321,grab('smash',64.9),(325,850,1515,1080))
        f.text(960,757,'얼굴 옆에서 읽는 남은 체력',43,G)
        return
    sec=min(67.45,60+t/106) if n==3 else 64.9 if k else 63+1.9*u
    if n==3 and k==2:sec=64.9
    f.pic(340,165,1240,697,grab('smash',sec),FULL)
    if n==3 and k==1:
        for x in (630,1114):f.dot(x,785,Y,64,True)
    if n==3 and k==2 or n==9 and k in (1,2):
        f.dot(1146,275,Y,43,True)
        f.arrow(1305,352,1194,295,Y)

def tank(f,x,y,value,alpha=1):
    layer=Image.new('RGB',(379,145),BG)
    d=ImageDraw.Draw(layer)
    d.rounded_rectangle((27,87,351,109),9,fill=GRID)
    d.rounded_rectangle((27,87,27+round(value*3.24),109),9,fill=G if value>20 else R)
    c=ink('연료    '+str(value)+'%',38,WHITE)
    layer.paste(c,(28,22),c)
    if alpha<1:layer=Image.blend(f.im.crop((x,y,x+379,y+145)),layer,alpha)
    f.im.paste(layer,(x,y))

def flight(f,n,k,u,t,grab):
    sec=min(3.79,.05+t/72) if n==4 else .42
    f.pic(340,165,1240,697,grab('blast',sec),FULL)
    if n==4:
        if k<=1:tank(f,387,193,76)
        if k==1:
            box(f,1328,318,'목표   340 m')
            box(f,632,761,'속도   84')
            box(f,1256,761,'임무   능선 통과')
    elif n==5:
        if k==0:
            f.line(400,225,705,225,GRID,22)
            f.line(400,225,638,225,G,18)
        else:
            tank(f,387,193,16)
            box(f,581,425,'연료 부족')
            if k==3:box(f,600,751,'항상 표시')
    elif n==8:
        x=round(919-514*min(1,u*1.43)) if k==0 else (405 if k<3 else round(405+514*min(1,u*1.4)))
        overlap=x<640
        tank(f,x,441,76,.35 if k>=2 and overlap else 1)
        box(f,962,759,'겹친 곳만 반투명' if k>=2 and overlap else '불투명')
    else:
        if k<=1:
            for i in range(5):f.dot(438+59*i,268,G if i<3 else GRID,18)
            box(f,579,732,'남은 탄환')
        elif k==2:
            f.line(427,268,775,268,GRID,39)
            f.line(427,268,427+round(348*u),268,Y,39)
            box(f,587,732,'충전 중')
        else:
            for i in range(6):
                y=268+round((i%3-1)*min(u*2,1)*34)
                x=432+i*59
                f.line(x,y,x+43,y+(1 if i%2 else -1)*24,R,31)
            box(f,587,732,'무기 손상')

def pilot(f,x,shift):
    tex=Image.new('RGB',(604,272),'#123635')
    d=ImageDraw.Draw(tex)
    for offset in range(-192,580,95):
        y=offset-shift%95
        d.line((0,y,604,y-160),'#20605a',34)
    f.im.paste(tex,(x-302,385))
    f.dot(x-169,517,Y,101)
    f.dot(x-169,515,BG,81)
    f.d.rounded_rectangle((x-227,487,x-111,531),20,fill=LENS)
    f.text(x+106,507,'86',107,WHITE)
    f.text(x+104,607,'체력',34,G)

def dots(f,n,k,u,t,starts):
    if n==10:
        far=min(1,u*2) if k==1 else (1-min(1,u*2) if k==2 else 0)
        r=round(103-64*far)
        gap=round(304+190*far) if k<3 else round(304-258*min(1,2*u))
        x=960-gap
        f.dot(x,508,G,r)
        f.dot(960+gap,508,Y,r)
        if far>.5 or gap<144:
            f.d.polygon([(x-38,351),(x+38,351),(x,393)],fill=R)
            f.text(x,302,'나',49,WHITE)
    elif n==12:
        f.d.polygon([(959,603),(541,220),(1377,220)],fill=PANEL)
        f.dot(959,603,G,27)
        for x,y in ((966,325),(395,428),(1430,366)):
            f.dot(x,y,Y,32,True)
            f.dot(x,y,Y,10)
        f.text(958,461,'시야',39,M)
        for i in range(0 if k<2 else int(3*u)+1 if k==2 else 3):
            f.dot(755+i*206,765,R,39,True)
            f.dot(755+i*206,765,R,16)
    else:
        fast=k in (1,2)
        # Integrate the change in angular speed without resetting the rotor.
        begin,end=starts[1],starts[3]
        angle=(t*.013+max(0,min(end,t)-begin)*.047)
        for i in range(3):
            a=angle+i*2*pi/3
            f.line(632,522,632+248*cos(a),522+248*sin(a),G,46)
        f.dot(632,522,Y,63)
        f.text(1327,457,'가속' if fast else '기본 속도',44,G)
        f.text(1327,597,'120' if fast else '60',97,WHITE)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==15 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    label='얌얌코딩  ·  표시 원리'
    if n in (1,14):label='포르자 호라이즌 5  ·  C Δ I O'
    if n in (3,6,9):label='대난투  ·  Spazbo4 / LongplayArchive'
    if n in (4,5,8,11):label='유니티  ·  비행 계기 시안'
    f=Frame(TITLES[n-1],label)
    if n in (1,14):car(f,n,k,u,t,grab)
    elif n==2:
        f.d.polygon([(844,339),(1076,339),(1710,847),(210,847)],fill=PANEL)
        f.line(322,398,1598,398,M,5)
        for i in range(4):
            y=429+round(90*((i+t/60)%4))
            f.line(960,y,960,y+54,M,10)
        if k>=2:f.text(1158,514,'84',95,LENS)
        f.text(960,237,'Heads-Up Display   ·   HUD',54,WHITE)
    elif n in (3,6,9):fight(f,n,k,u,t,grab)
    elif n in (4,5,8,11):flight(f,n,k,u,t,grab)
    elif n==7:
        for i,x in enumerate((536,1384)):
            pilot(f,x,round(max(0,t-starts[1])*.77)*i)
            f.text(x,753,('고정','배경만 이동')[i],47,M)
    elif n in (10,12,13):
        dots(f,n,k,u,t,starts)
    else:
        for i,x in enumerate((491,1429)):
            f.text(x,287,('늘 보는 정보','움직이는 대상')[i],50,Y)
            if not i:tank(f,x-190,471,76)
            else:
                x+=round(154*sin(t*.019))
                f.dot(x,601,G,79)
                f.arrow(x,375,x,473,R)
    return f.im
