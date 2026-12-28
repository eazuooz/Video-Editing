"""GR16. Compare one captured frame to its own graded copy and check the result in play."""
from functools import lru_cache
from PIL import Image,ImageEnhance,ImageDraw,ImageFilter
from early import Frame,G,M,R,Y,WHITE,GRID,clamp

REFERENCE_SECONDS = {f'{i:02d}':v for i,v in enumerate(
   (16,18,16,19,17,17,19,17,17,18,18,17,10),1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
HEAD = ["옷의 무늬가 어디로 갔을까","게임을 하는 거리에서 다시 보기","그림 한 장을 잠시 두는 자리","한 장을 보면서 다음 장을 그린다","화면 전체에 손대는 순간","한 장에서 딱 하나만 바꿔 보기","빛이 이웃한 물건까지 이어질 때","밝게 만들면 더 잘 보일까","배경이 바뀌어도 놓치지 않을까","옷 색은 그대로인데","한 부분을 고치기 전에","무엇이 먼저 보였나요","마지막 한 장에서 볼 것"]
UE = '얌얌코딩  ·  언리얼 엔진'
FLY = '라이더스 리퍼블릭  ·  NCR Gameplay'
MOUNTAIN = ('멈춘 화면','다음 화면을 그리는 중','표시할 그림을 바꿉니다','두 버퍼로 단순화한 예')


def audio_windows(scene):
    return ()


def time_at(s,t):
    n = 2 if s=='13' else 4
    marks = CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k = sum(round(t*60)>=a for a in marks[1:])
    return k, max(0,t-marks[k]/60)


def pair(f,images,labels,box=FULL):
    for j,x in enumerate((84,988)):
        f.text(x+424,207,labels[j],37,(M,G)[j])
        f.pic(x,264,848,477,images[j],box)


def whole(f,image,caption,box=FULL):
    f.pic(408,169,1104,621,image,box)
    f.text(960,839,caption,38)


def pixels(f,k,grab):
    im=grab('street',1.)
    f.pic(76,213,976,549,im,FULL)
    x,y=1586,228
    f.d.rectangle((846,307,937,358),outline=Y,width=4)
    f.line(937,307,1140,245,Y,4)
    f.line(937,358,1140,632,Y,4)
    f.pic(1140,245,688,387,im,(x-70,y-40,x+106,y+59))
    if k>=1:
        px=im.crop((x-8,y-4,x+8,y+5)).resize((688,387),Image.Resampling.NEAREST)
        f.im.paste(px,(1140,245))
        for n in range(17):
            f.line(1140+n*43,245,1140+n*43,632,GRID,2)
        for n in range(10):
            f.line(1140,245+n*43,1828,245+n*43,GRID,2)
        f.text(1484,701,'창문 일부  ·  16 × 9 픽셀',35,M)
    f.note(('한 장을 정지합니다.','한 칸마다 색이 하나씩 들어 있습니다.','이 값들을 잠시 어디에 둘까요?','프레임 버퍼  ·  한 장의 그림을 담는 메모리')[k])


def buffers(f,k,t,dt,grab):
    if k==0:
        whole(f,grab('ridge',762.5+min(6.9,t)),'눈 덮인 산을 나는 장면')
        return
    # Time is deliberately separated to make the roles of the two slots legible.
    phase = min(1,dt/1.25)
    show = 0 if k==1 else 1
    still = [grab('ridge',763.5),grab('ridge',765)]
    for j,x in enumerate((80,704)):
        f.pic(x,305,576,324,still[j],FULL)
        if j==1 and k==1 and phase<1:
            f.d.rectangle((x+round(576*phase),305,x+576,629),fill=GRID)
        color = G if j==show else M
        f.d.rectangle((x-4,301,x+579,633),outline=color,width=4)
        f.text(x+288,246,'버퍼 '+('A','B')[j],39,color)
        caption = '지금 표시' if j==show else '다음 그림 준비' if k==1 else '다시 사용 가능'
        f.text(x+288,688,caption,33,color)
    f.arrow(1314,462,1391,462,G)
    f.pic(1422,350,432,243,still[show],FULL)
    f.text(1638,269,'화면',39,G)
    f.note(MOUNTAIN[k])


@lru_cache(120)
def gain_lut(level):
    return [min(255,round(p*level/100)) for p in range(256)]*3


def grade(f,s,k,tau,grab):
    im = grab('water',5.5) if s=='08' else grab('street',2.4)
    u = clamp(tau/1.6)
    if s=='05':
        output = ImageEnhance.Color(im).enhance(1 if k==0 else 1-u if k==1 else 0)
        whole(f,output,('같은 장면에서 시작합니다.','색을 빼면  ·  옷과 불빛이 함께 바뀝니다.','후처리  ·  그려진 화면의 색과 밝기 등을 조절','캡처 화면의 채도를 낮춘 예시')[k])
    elif s=='06':
        q = 1+1.5*(0 if k==0 else u if k==1 else 1)
        output = ImageEnhance.Color(im).enhance(q)
        pair(f,(im,output),('촬영한 화면',f'편집 실험   ·   채도 × {q:.1f}'))
        f.note(('같은 한 장을 두고 비교합니다.','색의 선명한 정도를 높입니다.','오른쪽 창문과 바닥의 돌을 번갈아 보세요.','대상을 따로 골라내지 않으면 주변도 영향을 받습니다.')[k])
    else:
        amount = round(100+117*(u if k==0 else 1-u if k==3 else 1))
        output = im.point(gain_lut(amount))
        box = (602,286,1226,637) if k in (1,2) else FULL
        pair(f,(im,output),('촬영한 화면','편집 실험   ·   밝기 × %.2f'%(amount/100)),box)
        f.note(('옆에 있는 창문까지 밝게 바뀝니다.','같은 수면을 확대했습니다.','표현할 수 있는 밝기의 한계에서 차이가 사라집니다.','밝기를 낮추면 다시 경계가 보입니다.')[k])


def play(f,s,k,t,tau,grab):
    if s=='09':
        im = grab('ridge',762.6+t%10.75)
        if k==2:
            f.pic(640,282,640,360,im,FULL)
            f.note('작게 봐도 어디를 날고 있는지 찾을 수 있나요?')
        else:
            whole(f,im,'눈밭을 지나는 동안 양팔의 위치를 봐 주세요.')
    elif s=='10':
        if k<2:
            whole(f,grab('ridge',820+min(t,9.54)),'나무를 지날 때 양팔은 얼마나 잘 보이나요?')
        else:
            pair(f,(grab('ridge',765),grab('ridge',821)),('눈 덮인 비탈','나무를 지나는 순간'))
            f.note('날아가는 자세가 더 빨리 읽히는 쪽은 어디인가요?')
    else:
        whole(f,grab('ridge',762.7+t%7.77),'무엇이 먼저 보였나요?' if k<2 else '처음 보는 사람의 시선을 확인합니다.')


@lru_cache(1)
def light_mask():
    # A feathered edit on the far right window and both bright entries.
    mask = Image.new('L',(1920,1080))
    brush = ImageDraw.Draw(mask)
    for box in ((0,58,430,495),(1180,0,1320,357),(1498,63,1711,403)):
        brush.rectangle(box,fill=210)
    return mask.filter(ImageFilter.GaussianBlur(32))


def observe(f,s,t,k,grab):
    key = {'01':'surface','07':'water'}.get(s,'street')
    start = 1 if s=='13' else .1
    im = grab(key,start+t%(10.9 if s=='13' else 11.73))
    if s=='01':
        box = (716,317,1196,587) if k<2 else FULL
        whole(f,im,'가슴의 검은 선  ·  확대' if k<2 else '캐릭터 단독 촬영',box)
    elif s=='07':
        whole(f,im,'길게 비친 빛이 물결을 따라 갈라집니다.' if k<3 else '최종 화면에서 관찰할 수 있는 움직임')
    elif s=='02':
        whole(f,im,'불이 켜진 창문과 인물 중 어디가 먼저 보이세요?')
    elif s=='11':
        if k<2:
            whole(f,im,'같은 거리에서 다시 비교해 보세요.')
        else:
            source = grab('street',2.4)
            dim = Image.composite(source.point(gain_lut(35)),source,light_mask())
            pair(f,(source,dim),('촬영한 화면','편집 실험  ·  주변 불빛 낮추기'))
            f.note('인물의 머리와 어깨가 먼저 보이나요?')
    else:
        whole(f,im,'플레이할 크기로 확인  →  주변까지 다시 보기')


def render(scene,progress,grab):
    t = round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau = time_at(scene,t)
    if scene == '03' or (scene in ('10','11') and k>=2):
        return held(scene,k,0.,grab).copy()
    if scene in ('05','06','08'):
        moving = (k in (0,3)) if scene == '08' else k==1
        return held(scene,k,min(1.6,tau) if moving else 0.,grab).copy()
    return paint(scene,t,k,tau,grab)


@lru_cache(maxsize=1)
def held(scene,k,tau,grab):
    # Only use this for a still, or the settled part of a grade.
    return paint(scene,0.,k,tau,grab)


def paint(scene,t,k,tau,grab):
    tag = FLY if scene in ('09','10','12') else UE
    if scene in ('05','06','08'):
        tag = '언리얼 캡처  ·  편집 실험'
    if scene=='04':
        tag = '라이더스 리퍼블릭  ·  원리 도식' if k else FLY
    f = Frame(HEAD[int(scene)-1],tag)
    if scene=='03':
        pixels(f,k,grab)
    elif scene=='04':
        buffers(f,k,t,tau,grab)
    elif scene in ('05','06','08'):
        grade(f,scene,k,tau,grab)
    elif scene in ('09','10','12'):
        play(f,scene,k,t,tau,grab)
    else:
        observe(f,scene,t,k,grab)
    return f.im
