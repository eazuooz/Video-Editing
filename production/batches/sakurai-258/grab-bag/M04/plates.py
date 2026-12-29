from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=11 else 10 for i in range(1,12)}
TITLES=["다음 요리는 얼마일까요?","똑같이 6만 원을 냈는데","한 시간으로 나눠 보면","같은 돈으로 하루를 보낸다면","처음 지갑을 여는 순간","선택 하나에 몇 명의 손이 갈까요?","메뉴 하나에도 할 일이 쌓입니다","출시까지 드는 비용","구독 목록에 들어간다면","돈을 받은 뒤에도 남는 경쟁","다음에 다시 켜고 싶은 게임"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
def audio_windows(scene):return ()


def dish(f,n,k,u,grab):
    if n==1:
        # Show the result by the end of the line about resisting cold.
        sec=(11.5+1.15*u,12.65+5.65*u,18.3+.5*u,18.8+.5*u)[k]
        crop=(640,362,1440,812) if k==0 else (401,224,1553,872)
    else:
        sec=(10.5,11.2+2.6*u,13.8+3.8*u,17.6+1.7*u)[k]
        crop=FULL
    f.pic(368,179,1184,666,grab('cook',sec),crop)
    if n==1 and k>=2:
        f.d.rounded_rectangle((681,712,1239,803),10,fill=BG)
        f.text(960,758,'추위를 견디는 요리   ·   5분',43,Y)

def scroll(f,n,k,u,grab):
    sec=(24.5+2.55*u,27.2,27.2+.99*u,28.2)[k] if n==6 else (27.2,27.2,27.2+.82*u,28.2)[k]
    im=grab('cells',sec)
    if n==6 or k<2:
        crop=FULL
        if n==6 and k==0:
            crop=(698,159,1850,807)
        elif k==1 or n==7:
            crop=(291,9,1627,761)
        f.pic(368,179,1184,666,im,crop)
        if n==6 and k==3:
            f.d.rounded_rectangle((383,787,433,842),8,outline=Y,width=5)
            f.arrow(535,699,441,782,Y,6)
        return
    f.pic(68,222,1104,621,im,FULL)
    f.d.rounded_rectangle((74,780,248,841),9,outline=Y,width=6)
    f.arrow(264,789,1236,549,Y,5)
    f.pic(1250,425,592,204,im,(0,971,313,1079))
    f.text(1546,315,'왼쪽 아래 첫 숫자',41,M)
    f.text(1546,730,'1   →   2',59,Y)

def price(f,n,k):
    for j,hours in enumerate((2,30)):
        x=512+896*j
        f.d.rounded_rectangle((x-277,199,x+277,408),26,outline=GRID,width=5)
        f.text(x,253,'가상 게임 '+('B' if j else 'A'),34,M)
        if n==3 or k>=1:f.text(x,341,'60,000원',54,WHITE)
        if n==2 and k<j+2:continue
        f.text(x,505,f'{hours}시간',46,G)
        for i in range(hours):
            left=x-295+40*(i%15)
            top=570+(i//15)*40
            f.d.rectangle((left,top,left+31,top+31),fill=G)
        if n==3 and k>=j:
            f.text(x,722,f'시간당  {60000//hours:,}원',54,Y)
            if k>=2 and not j:f.text(x,830,'오래 기억나는 결말이라면?',37,WHITE)

def subscribe(f,n,k,u):
    f.text(960,238,'구독으로 플레이할 수 있는 목록',42,M)
    for j,(name,col) in enumerate((('오늘 나온 게임',G),('예전에 즐긴 명작',Y))):
        x=560+800*j
        f.d.rounded_rectangle((x-303,322,x+303,617),20,outline=col,width=5)
        if j:
            for b in (-1,0,1):
                f.d.ellipse((x-68+b*92,361,x+68+b*92,497),outline=col,width=8)
        else:
            f.d.polygon([(x,348),(x+92,419),(x,494),(x-92,419)],fill=col)
        f.text(x,558,name,43,WHITE)
    if n==9 and k>1:
        x=560 if k==2 else 1360
        f.d.polygon([(x,640),(x-29,684),(x+29,684)],fill=Y)
    if n==9:f.text(960,789,('한 달 이용료','한 화면에서 만나는 두 게임','일단 해 볼까?','무엇부터 켤까요?')[k],46,WHITE)
    elif k<2:f.text(960,766,'제작비에 보탬이 되는 계약도 있어요' if not k else '같은 목록에서 경쟁합니다',47,Y)
    else:
        f.line(455,724,1465,724,G,13)
        f.text(960,819,'오늘 내가 쓸 수 있는 시간',41,Y)

def explain(f,n,k):
    if n==11:
        f.text(960,348,'오늘 저녁에 해 보고 싶은 일',55,WHITE)
        if k:
            f.arrow(960,424,960,569,G,7)
            f.text(960,702,'재료를 하나 바꿔 다시 요리하기',56,Y)
        return
    if n==5:
        f.text(960,255,'처음 살 때의 선택',51,WHITE)
        for j,label in enumerate(('한 편 구입','여러 편 구입','무료로 시작')):
            if k<1+int(j==2):continue
            x=429+531*j
            for d in range(3 if j==1 else 1):
                f.d.rounded_rectangle((x-112+d*26,350+d*23,x+112+d*26,535+d*23),16,fill=BG,outline=G,width=6)
            f.text(x,673,label,43,WHITE)
        if k>=3:f.text(960,812,'나중에 결제한 금액도 더합니다',44,Y)
    else:
        f.text(960,283,'가상의 제작 과정',45,M)
        for j,name in enumerate(('기획','그림과 조작','확인','출시와 홍보')):
            if j>k+1:break
            x=350+j*406
            if j:f.arrow(x-256,491,x-150,491,M,6)
            f.d.rounded_rectangle((x-133,411,x+133,571),20,outline=G,width=5)
            f.text(x,491,name,36,WHITE)
        f.text(960,728,('장면마다','함께 작업하는 사람들','출시할 때까지','가격표 뒤의 작업')[k],48,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==11 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    if n in (1,4):
        f=Frame(TITLES[n-1],'젤다의 전설   ·   브레스 오브 더 와일드')
        dish(f,n,k,u,grab)
    elif n in (6,7):
        f=Frame(TITLES[n-1],'데드 셀   ·   능력 선택')
        scroll(f,n,k,u,grab)
    else:
        f=Frame(TITLES[n-1],'가상 사례' if n!=11 else '정리')
        if n in (2,3):price(f,n,k)
        elif n in (9,10):subscribe(f,n,k,u)
        else:explain(f,n,k)
    return f.im
