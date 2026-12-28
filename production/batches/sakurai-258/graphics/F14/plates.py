"""GR14 · Blur illustrated with measured Unity frames and gameplay details."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageColor
from early import Frame, G, GRID, M, WHITE, Y

REFERENCE_SECONDS={f"{i:02d}":n for i,n in enumerate(
    [19,17,18,18,19,19,20,16,19,18,18,18,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CAR='포르자 호라이즌 5  ·  C Δ I O'
DISK='얌얌코딩  ·  Unity 회전 실험'
SWORD='몬스터 헌터 월드 아이스본  ·  RayNoS'


def audio_windows(scene):
    return ()


def cue(s,j):
    starts=CUE_FRAMES.get(s)
    if starts:
        return starts[j]/60
    return REFERENCE_SECONDS[s]*j/(2 if s=='13' else 4)


def corner(s,t,k,dt,grab):
    title={'01':'빨간 차를 먼저, 그다음엔 창문을','08':'어느 쪽이 화면에서 더 멀리 갈까요?',
           '11':'직접 운전할 때와 다시 볼 때','12':'한 장면만 멈춰 보면'}[s]
    f=Frame(title,CAR)
    if s=='01':
        replay=max(5.9,cue(s,1))
        a=t if t<replay else t-replay
        sample=74.45+min(5.9,a)
        label='빨간 차를 따라가세요.' if t<replay else '왼쪽 건물의 창문을 보세요.'
        if a>5.9 and k>=2:
            sample=78.65
            label='차와 건물의 경계를 비교하세요.'
    elif s=='08':
        sample=74.45+min(5.9,t)
        if t>5.9:sample=75.3
        label='차를 따라가는 카메라'
    elif s=='11':
        sample=75.12+min(6.6,t)
        if k>=2:sample=75.12+min(6.6,t-cue(s,2))
        label='표지판을 읽은 순간' if k<2 else '다시 보기  ·  건물을 지나는 속도'
    else:
        sample=77.8 if k<2 else 77.8+min(4.,t-cue(s,2))
        label='한 장면을 정지' if k<2 else '같은 순간부터 재생' if t-cue(s,2)<4 else '재생 후 정지'
    f.pic(417,155,1086,611,grab('rally',sample),FULL)
    if s=='08' and t>5.9:
        f.d.rectangle((829,406,1088,657),outline=G,width=5)
        f.d.rectangle((792,264,950,390),outline=Y,width=5)
    f.note(label)
    return f


@lru_cache(maxsize=25)
def rotation(grab,j):
    # Actual left-hand axis travels from x=497 to x=586 over one turn.
    x=round(497+89*j/660)
    return grab('pivot',(300+j)/60).crop((x-170,385,x+170,677))


@lru_cache(maxsize=12)
def interval(grab,step):
    # Each sector covers 30 degrees. The exposure demonstration averages
    # twelve sRGB samples from that sector, not an engine post-process.
    samples=[np.asarray(rotation(grab,step*55+j),dtype=np.uint16) for j in range(0,56,5)]
    return Image.fromarray(((sum(samples)+6)//12).astype('uint8'))


def disk(f,img,cx,y,w,label,c):
    h=round(w*292/340)
    f.text(cx,203,label,41,c)
    f.pic(cx-w//2,y,w,h,img,(0,0,340,292))


def spinner(s,t,k,dt,grab):
    title={'02':'회전에서 열두 장만 고르면?', '03':'두 장 사이에서 무슨 일이 있었을까?',
           '04':'초당 한 바퀴  ·  같은 순간을 나란히', '05':'멈출 때와 돌 때, 무늬 두 장',
           '13':'움직임을 남길 곳, 선명하게 둘 곳'}[s]
    f=Frame(title,DISK)
    # 5 display frames per selected pose at 60 fps.
    j=(round(t*60)//5)%12
    if s=='02':
        if k<2:
            i=min(660,round(60*t))
            img=rotation(grab,i)
            label='원래 속도  ·  한 바퀴 11초'
        else:
            j=round(60*(t-cue(s,2)))//5%12
            img=rotation(grab,j*55)
            label='12장으로 돌려 보기  ·  한 바퀴 1초'
        disk(f,img,960,251,604,label,Y)
        f.note('왼쪽으로 도는 빨간 선을 봐 주세요.' if k<2 else '한 칸에 30도씩 움직입니다.')
    elif s=='03':
        disk(f,rotation(grab,0),346,291,540,'시작  ·  0°',G)
        disk(f,rotation(grab,55),1574,291,540,'다음  ·  30°',G)
        if k==1:
            disk(f,rotation(grab,min(55,round(dt*20))),960,291,540,'사이를 지나는 모습',Y)
        if k>=2:disk(f,interval(grab,0),960,291,540,'12번 관찰해 한 장으로',Y)
        f.note('연달아 표시할 두 장' if k<2 else '시작과 끝 사이에 지나온 위치를 한 장에 담았습니다.')
    elif s=='05':
        disk(f,rotation(grab,55),495,246,602,'멈춤  ·  선을 뚜렷하게',G)
        disk(f,interval(grab,0),1425,246,602,'회전용  ·  지난 자리를 함께',Y)
        f.note('회전할 때 쓸 무늬의 예' if k<3 else '텍스처  ·  표면에 입히는 그림')
    else:
        disk(f,rotation(grab,(j+1)*55),496,246,602,'한 순간만',G)
        disk(f,interval(grab,j),1424,246,602,'지나온 각도 포함',Y)
        f.note('양쪽의 회전 속도는 같습니다.' if s=='04' else '다음 행동을 알려 주는 정보는 선명하게 남기세요.')
    return f

def strike(s,t,k,dt,grab):
    if s=='06':
        f=Frame('빛이 지나가는 방향을 보세요.',SWORD)
        slow_start=max(cue(s,1)+.65,2.95)
        if t<slow_start:
            stamp=8.68+min(t,2.94)
            text='태도  ·  1배속' if t<2.94 else '동작 끝에서 정지'
        else:
            a=t-slow_start
            stamp=9.35+a/4 if a<6.4 else 10.50
            text='같은 휘두르기  ·  0.25배속' if a<6.4 else '대각선으로 번진 빛  ·  정지'
        f.pic(416,153,1088,612,grab('sword',stamp),FULL)
        f.note(text)
        return f
    f=Frame('자취를 그릴까, 움직임을 번지게 할까?',SWORD)
    f.pic(78,251,778,438,grab('sword',10.50),FULL)
    f.text(467,201,'태도를 휘두른 순간',38,M)
    f.text(1340,201,'설명을 위한 별도 그림',36,M)
    x,y=1010,346
    f.line(x,y,1690,y,GRID,3)
    if k<2:
        end=min(1.,t/2.)
        span=.56 if k==0 else .8-.58*min(1,dt/2.2)
        f.text(1340,289,'트레일  ·  칼끝의 자취',42,G)
        for z in range(1,65):
            u=max(0.,end-span+span*z/64)
            v=max(0.,u-span/64)
            tint=tuple(int(16+(q-16)*z/64) for q in ImageColor.getrgb(G))
            f.line(x+v*670,377+v*v*290,x+u*670,377+u*u*290,tint,round(5+25*z/64))
        f.dot(x+end*670,377+end*end*290,WHITE,14)
    else:
        f.text(1340,289,'모션 블러  ·  한 장에 담는 범위',42,Y)
        for j in range(21):
            x1=1126+j*14
            y1=423+j*6
            color=tuple(int(20+(v-20)*(1-abs(10-j)/11)) for v in ImageColor.getrgb(Y))
            f.line(x1,y1,x1+243,y1+143,color,10)
    f.note('왼쪽 장면의 빛을 보고 두 표현을 비교해 봅니다.')
    return f


def sign(s,k,tau,grab):
    f=Frame('화면에서 움직인 거리' if s=='09' else '어느 쪽으로 돌아야 할까요?',CAR)
    if s=='09':
        for j,stamp in enumerate([75.3,75.5]):
            x=76+910*j
            f.pic(x,264,856,481,grab('rally',stamp),FULL)
            f.text(x+428,205,'첫 순간' if not j else '0.2초 뒤',44,WHITE)
            if k:
                f.dot(x+(372 if not j else 292),403,Y,58,True)
                f.dot(x+396,516,G,36,True)
                if j:
                    f.arrow(x+372,333,x+292,333,Y,6)
        f.note('노랑은 표지판  ·  초록은 차 지붕' if k<2 else '모션 벡터  ·  화면에서 움직인 방향과 크기')
    else:
        patch=grab('rally',75.30).crop((400,110,1220,571))
        smear=patch.resize((7,461),Image.Resampling.BOX).resize(patch.size,Image.Resampling.BILINEAR)
        amount=.97*min(1,tau/2.) if k==0 else .97
        panel=Image.blend(patch,smear,amount)
        for j,img in enumerate((patch,panel)):
            x=76+910*j
            f.text(x+428,205,'주행 화면 확대' if not j else '가로 흐림 추가  ·  편집 예시',40,G if not j else Y)
            f.pic(x,262,856,481,img,(0,0,*img.size))
        f.note('화살표의 방향을 맞혀 보세요.' if k<2 else '회전하기 전에 정보를 읽을 수 있어야 합니다.')
    return f


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    n=2 if scene=='13' else 4
    k=sum(t>=cue(scene,i) for i in range(1,n))
    dt=max(0.,t-cue(scene,k))
    if scene=='13' and k:
        f=Frame('회전하기 전에 표지가 보이나요?',CAR)
        f.pic(417,155,1086,611,grab('rally',75.30),FULL)
        f.d.rectangle((792,264,950,390),outline=Y,width=5)
        f.note('다음 행동을 알려 주는 정보는 선명하게 남기세요.')
        return f.im
    if scene in ('02','03','04','05','13'):return spinner(scene,t,k,dt,grab).im
    if scene in ('06','07'):return strike(scene,t,k,dt,grab).im
    if scene in ('09','10'):return sign(scene,k,dt,grab).im
    return corner(scene,t,k,dt,grab).im
