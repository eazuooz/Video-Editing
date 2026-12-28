"""FX10 · Study a single gradual light change, keeping the game excerpts still."""
from math import cos, sin, radians
from functools import lru_cache
from PIL import Image
import numpy as np
from early import CaptureFrame as Frame, BG, G, GRID, M, R, Y, WHITE

REFERENCE_SECONDS={f'{i:02}':10 if i==16 else 18 for i in range(1,17)}
CUE_FRAMES={}
TITLE=["체력이 줄어든 순간","빛이 닿는 범위","점멸을 한 장씩 보면","흰빛을 더하면","두 칸의 밝기","눈밭에서 사라진 이유","어두운 띠 하나","빛이 닿지 않은 쪽","얼마나 크게 보일까","작아져도 보이는 부분","흰색일 때와 노란색일 때","누구의 상태일까","얼굴을 살리는 빛","어느 면을 밝힐까","한순간에 읽히려면","어디를 밝힐지 정하는 순서"]
PARTS=[5,6,5,5,6,5,5,5,5,5,6,5,5,5,5,3]
FULL=(0,0,1920,1080)
ROBOT=(264,93,1656,987)

def audio_windows(scene):
    return ()

@lru_cache(maxsize=1)
def still(n,k,grab):
    f=Frame(TITLE[n-1],{1:'컵헤드',2:'메트로이드 드레드',12:'ARMS'}[n]+'  ·  정지 화면')
    if n==1:
        for i,s in enumerate([11.12,11.46]):
            x=102+875*i
            p=grab('forest',s)
            f.pic(x,223,840,472,p,FULL)
            f.text(x+420,184,('착지','충돌 직후')[i],38,[Y,G][i])
            if k>=3:
                f.pic(x+302,702,236,86,p,(0,980,274,1080))
            else:
                f.d.rectangle((x,641,x+123,695),fill=BG,outline=Y,width=3)
                f.text(x+62,668,'HP  ?',33,Y)
            if k==2 and i:f.dot(x+417,482,G,125,True)
        f.note('어디에서 맞았나요?' if k<3 else '왼쪽 아래 체력  ·  3에서 2로')
    elif n==2:
        a=grab('kraid',2.21)
        for i,p in enumerate([a,bright(a)]):
            x=98+882*i
            f.pic(x,274,840,472,p,FULL)
            f.text(x+420,209,['작은 부위의 빛','사진 전체 밝게  ·  편집 예시'][i],38,(G,Y)[i])
            if k>=1:
                f.arrow(x+217,573,x+475,473,G,6)
            if k>=2:f.dot(x+505,478,G,57,True)
        f.note('어느 쪽에서 목표를 찾기 쉽나요?')
    else:
        pair=[(5.32,(0,0,1920,1080)),(5.56,(453,0,1167,402))]
        for i,(pos,crop) in enumerate(pair):
            x=98+882*i
            f.pic(x,266,840,473,grab('fight',pos),crop)
            f.text(x+420,212,['팔이 뻗는 방향','상대 쪽 확대'][i],40,[Y,G][i])
        if k>=1:f.arrow(1130,669,1294,491,G)
        f.note('푸른 테두리의 위치를 봅니다.')
    return f.im

@lru_cache(maxsize=1)
def wash(pixels):
    original=np.frombuffer(pixels,dtype=np.uint8).reshape(1080,1920,3).astype(np.float32)/255
    return Image.fromarray(np.round((.30+.70*original)*255).astype(np.uint8))

def bright(img):
    return wash(img.convert('RGB').tobytes())

def levels(k):
    f=Frame(TITLE[4],'선형 밝기 예시  ·  한계 10칸')
    end=k>=3
    for j,low in enumerate((1,8)):
        y=351+j*207
        f.text(262,y,['검은 유리','머리 덮개'][j],44)
        for i in range(10):
            x=456+i*111
            color=(G if i<low else Y if k>=2 and i<low+5 else GRID)
            f.d.rounded_rectangle((x,y-57,x+98,y+57),radius=7,fill=color)
        total=low+5 if k>=2 else low
        f.text(1674,y,str(min(10,total)),58)
    f.text(1016,202,'처음 밝기' if k<2 else '밝기 5칸 더하기',43,Y)
    if end:f.text(1016,711,'8 + 5 = 13    →    표시할 수 있는 밝기 10',46,G)
    f.note('보이는 차이  ·  '+('10 − 6 = 4' if end else '8 − 1 = 7' if k<=1 else '밝은 쪽이 먼저 한계에 닿습니다.'))
    return f.im

def ball(f,k):
    x,y,r=522,480,236
    for i in range(88):
        a=round(r*(88-i)/88)
        color='#'+''.join('%02x'%int(l+(h-l)*i/87) for l,h in zip((26,72,102),(130,229,221)))
        b=x-round(72*i/87);d=y-round(82*i/87)
        f.d.ellipse((b-a,d-a,b+a,d+a),fill=color)
    if k>=1:
        f.line(310,y,776,y,M,3)
        f.text(520,198,'구의 단면  ·  카메라는 아래쪽',31)
    if k>=2:
        for theta in (0,32,65):
            u=radians(theta)
            dx,dy=sin(u),cos(u)
            a,b=x+r*dx,y+r*dy
            f.dot(a,b,Y,8)
            f.arrow(a,b,x+(r+77)*dx,y+(r+77)*dy,Y,6)
        f.text(862,547,'법선',39,Y)
    if k>=3:
        f.d.arc((x-r+7,y-r+7,x+r-7,y+r-7),0,33,fill='#6bf5ff',width=23)

def render(scene,progress,grab):
    n=int(scene)
    t=round(60*REFERENCE_SECONDS[scene]*progress)
    parts=PARTS[n-1]
    marks=CUE_FRAMES.get(scene) or [round(60*REFERENCE_SECONDS[scene]*j/parts) for j in range(parts)]
    k=sum(t>=m for m in marks[1:])
    if n in (1,2,12):return still(n,k,grab)
    if n==5:return levels(k)
    def shot(i,fr=154):return grab('beacon',4*i+fr/60)
    f=Frame(TITLE[n-1],'유니티  ·  정찰 로봇')
    if n in (3,16):
        ids=[(1,0),(1,80),(1,154)] if n==3 else [(9,154),(3,154),(8,154)]
        for j,(idx,fr) in enumerate(ids):
            x=380+580*j
            label=(['평소 모습','빛이 들어올 때','가장 밝을 때'] if n==3 else ['상태','배경과 대비','플레이 거리'])[j]
            f.text(x,225,label,40,Y if k==j else WHITE)
            f.pic(x-273,278,546,458,shot(idx,fr),(420,87,1500,993))
        f.note('한 번의 변화  ·  세 시점' if n==3 else '작은 화면에서도 누구에게 무슨 일이 생겼는지 확인합니다.')
    elif n==14:
        ball(f,k)
        f.pic(1004,220,823,540,shot(10),(279,93,1641,987))
        f.note('표면이 옆으로 돌아갈수록 강해지는 빛' if k>=3 else '가운데 면은 카메라를 똑바로 향합니다.')
    elif n==15:
        f.pic(117,191,832,584,shot(10),(315,87,1605,993))
        for j in range(60):
            a,b=1070+(j%10)*68,293+(j//10)*56
            f.d.rounded_rectangle((a,b,a+60,b+49),radius=6,fill=Y if k>=2 and j==23 else GRID)
        f.text(1406,213,'1초  ·  60프레임',41)
        if k>=2:f.text(1406,704,'1초 ÷ 60 ≈ 16.7밀리초',44,Y)
        f.note('실제 게임을 조작할 거리에서 확인하세요.')
    else:
        ids,labels,caption={
          4:((0,1),('원래 모습','흰빛 더하기'),'검은 유리와 하얀 덮개의 경계를 보세요.'),
          6:((1,2),('밤하늘','눈밭'),'안테나의 둥근 끝을 찾을 수 있나요?'),
          7:((3,5),('밝은 배경','어두운 배경'),'어두운 띠와 밝은 면이 함께 남습니다.'),
          8:((2,4),('균일하게 밝히기','그늘 남기기'),'주먹 아래를 보세요.'),
          9:((1,7),('가까운 화면','먼 화면'),'같은 빛  ·  변한 면적을 비교합니다.'),
          10:((7,8),('균일한 빛','그늘이 있는 빛'),'실제 플레이 크기를 가정한 비교'),
          11:((1,9),('잠시 무적','다시 잡기만 제한'),'상태를 나눈 예  ·  두 경우 모두 일시적입니다.'),
          13:((0,10),('원래 모습','림 라이트'),'푸른 테두리 안쪽의 눈과 장갑을 보세요.')}[n]
        for j,idx in enumerate(ids):
            x=520+880*j
            f.text(x,207,labels[j],39,(Y,G)[j])
            fr=154
            if n==4 and j:fr=max(0,min(155,t-marks[2]+25))
            if n==13 and j:fr=max(0,min(155,t-marks[1]+25))
            if n==9 and k>=2:caption='밝기가 변한 면적  ·  가까이서 보면 5배 이상'
            f.pic(x-421,243,842,541,shot(idx,fr),ROBOT)
            if n==11:
                a,b=x-288,369
                if not j:
                    f.d.polygon([(a-43,b-44),(a+43,b-44),(a+37,b+19),(a,b+52),(a-37,b+19)],outline=WHITE,width=8)
                else:
                    f.dot(a,b,Y,47,True)
                    f.line(a-30,b+30,a+30,b-30,Y,8)
        f.note(caption)
    return f.im
