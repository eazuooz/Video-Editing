"""GR12. Synchronized selective-focus and color video composites."""
from functools import lru_cache
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f"{j:02d}": v for j,v in enumerate(
    [16,16,17,18,19,18,18,18,22,18,16,15,10],1)}
CUE_FRAMES={}
CITY=(0,134,1920,946)
FULL=(0,0,1920,1080)
TAG='심시티  ·  편집 실험'
UE='언리얼 거리  ·  직접 촬영'
PIK='피크민 4  ·  Krispyfur Gaming'
SNOW='라이더스 리퍼블릭  ·  NCR Gameplay'


def audio_windows(scene):
    return ()


def stage(scene,t):
    starts=CUE_FRAMES.get(scene)
    if starts:
        return sum(round(t*60)>=at for at in starts[1:])
    count=2 if scene=='13' else 5 if scene=='09' else 4
    return min(count-1,int(t*count/REFERENCE_SECONDS[scene]))


@lru_cache(maxsize=8)
def band(w,h,focus):
    # A vertical screen-space mask deliberately ignores world depth.
    y=np.abs((np.arange(h)+.5)/h-focus)
    ramp=np.clip((y-.073)/.26,0,1)
    z=ramp*ramp*(3-2*ramp)
    return Image.fromarray(np.uint8(z*255).reshape(h,1)).resize((w,h))


def narrow(frame,focus=.51,strength=1.):
    blurred=frame.filter(ImageFilter.GaussianBlur(round(frame.width*.012)))
    comp=Image.composite(blurred,frame,band(frame.width,frame.height,focus))
    return comp if strength==1 else Image.blend(frame,comp,strength)


def rich(frame,less_blue=True):
    out=ImageEnhance.Color(frame).enhance(1.78)
    if less_blue:
        r,g,b=out.split()
        out=Image.merge('RGB',(r,g,b.point(lambda v:.89*v)))
    return out


def panel(f,k,frame,label,color):
    x=(78,982)[k]
    f.text(x+430,211,label,40,color)
    f.im.paste(frame,(x,488-frame.height//2))


def city(grab,t):
    return grab("city",t).crop(CITY).resize((860,364), Image.Resampling.LANCZOS)


def paired(s,t,k,grab):
    title={'01':'어느 쪽이 모형처럼 보이나요?', '03':'위아래만 흐리게 만들면?',
           '08':'채도와 푸른 기운', '11':'움직이는 차를 따라가 보세요.',
           '13':'작게 보이는 도시를 만드는 두 가지 선택'}[s]
    f=Frame(title,TAG)
    moving=s in ('01','11')
    stamp=44.1+min(9.47,t) if moving else 50.8
    raw=city(grab,stamp)
    if s=='03':
        l,r=raw,narrow(raw,strength=min(1,t/2.1))
        labels=('추가 효과 없음','위아래만 흐리게')
        note=('가운데 교차로를 봐 주세요.','가까운 지붕의 경계는 흐려집니다.','가운데 도로의 선은 남습니다.','가까이서 본 작은 모형을 떠올려 보세요.')[k]
    elif s=='08':
        l=narrow(raw)
        r=l if k==0 else rich(l,k>=3)
        labels=('흐림 유지','같은 조건' if k==0 else '채도 높이기' if k<3 else '채도 높이고 파랑 줄이기')
        note=('같은 순간, 같은 초점 띠','지붕과 잔디에 주목하세요.','채도  ·  색이 얼마나 선명한가','두 단계로 만든 미니어처 효과')[k]
    else:
        l,r=raw,rich(narrow(raw))
        labels=('같은 녹화  ·  그대로','같은 녹화  ·  흐림과 색 보정')
        note={'01':'건물과 자동차의 크기, 카메라 이동은 같습니다.',
              '11':'도시를 소개할 때와 직접 운전할 때',
              '13':'선명한 범위와 색을 조정한 뒤 플레이에 필요한 정보를 확인하세요.'}[s]
    panel(f,0,l,labels[0],G)
    panel(f,1,r,labels[1],Y)
    if s=='03' and k==2:
        for x in (78,982):
            for yy in (462,518):
                f.line(x,yy,x+860,yy,Y,3)
    if s=='08' and k in (1,2):
        for x in (78,982):
            f.d.rectangle((x+523,365,x+720,489),outline=Y,width=5)
    if moving:
        f.line(79,713,1840,713,GRID,5)
        f.line(79,713,79+int(1761*min(1,t/9.47)),713,G,5)
        f.text(960,756,'동시 재생  ·  1배속' if t<9.47 else '같은 시점에서 멈춤',32,M)
    f.note(note)
    return f


def city_view(s,t,k,grab):
    opener=s=='02'
    f=Frame('교차로에서 잠깐 멈춰 보세요.' if opener else '조작을 돌려주기 직전','심시티  ·  게임 내 카메라')
    stamp=44.1+min(t,6.7) if opener else (55.55 if t>=5.16 else 55.2+t)
    f.pic(270,191,1380,584,grab('city',stamp),CITY)
    if opener and t>=6.7:
        f.dot(1042,495,Y,80,True)
    if not opener and t>=5.16:
        f.d.rectangle((452,477,604,653),outline=Y,width=6)
    f.note('선명한 범위   +   색의 선명함' if opener and k>=2 else '가운데 도로가 만나는 곳' if opener else '정류장을 눌러야 한다면 표지가 잘 보일까요?')
    return f


def depth(t,k,grab):
    f=Frame('피사계 심도  ·  어디까지 선명할까?',UE)
    f.pic(84,185,848,477,grab('street',min(10.75,.3+t)),FULL)
    f.text(509,725,'카메라가 보는 길',39,M)
    f.text(1400,219,'옆에서 보는 거리',39,G)
    floor=568
    f.line(987,floor,1834,floor,M,5)
    f.d.rounded_rectangle((1000,412,1085,466),radius=9,fill=G)
    f.d.polygon([(1085,435),(1126,406),(1126,473)],fill=G)
    for x,label in [(1043,'카메라'),(1204,'돌'),(1434,'사람'),(1725,'건물')]:
        f.text(x,621,label,34,M)
    f.d.rounded_rectangle((1165,531,1241,567),radius=16,fill=M)
    f.d.rectangle((1652,307,1806,565),outline=M,width=6)
    for y in (350,415,480):
        for x in (1686,1753):
            f.d.rectangle((x,y,x+23,y+25),fill=M)
    f.dot(1434,408,Y,24)
    f.line(1434,437,1434,497,Y,14)
    for sign in (1,-1):
        f.line(1434,450,1434+sign*36,479,Y,9)
        f.line(1434,495,1434+sign*27,557,Y,12)
    if k>=2:
        radius=91 if k==3 else 192
        for x in (1434-radius,1434+radius):
            f.line(x,311,x,566,G,5)
        f.line(1434-radius,327,1434+radius,327,G,6)
        f.text(1434,284,'선명한 범위',32,G)
        f.text(1400,720,'얕은 피사계 심도' if k==3 else '사람에게 초점을 맞춘 예',41,Y)
    f.note('카메라에서 얼마나 떨어져 있는지 봅니다.')
    return f

def pole(t,k,grab):
    f=Frame('한 가로등이 둘로 나뉜 까닭',UE)
    raw=grab('street',4).resize((860,484),Image.Resampling.LANCZOS)
    left=raw
    right=narrow(raw)
    panel(f,0,left,'언리얼 촬영',G)
    panel(f,1,right,'같은 촬영에 높이별 흐림 추가',Y)
    if k:
        for x in (78,982):
            f.d.rectangle((x+56,269,x+119,637),outline=Y,width=4)
    f.note('화면 위치로 만든 효과' if k<2 else '거리로 계산하는 초점과 화면 위치로 나눈 흐림을 구분하세요.')
    return f


def friends(s,t,k,grab):
    f=Frame('그때 누구를 보고 있었나요?' if s=='06' else '조작하기 전에 확인할 곳',PIK)
    if s=='06' and k<3:
        # Use the same four-second passage, then return to the exact freeze frame.
        stamp=8.82+(t%3.94) if t<7.88 else 11.5
        f.pic(428,178,1064,598,grab('pikmin',stamp),FULL)
        if t>=7.88:
            f.dot(984,383,Y,69,True)
            f.dot(1162,391,G,50,True)
        f.note('먼저 정상 속도로 보기' if t<7.88 else '적과 동료가 보이는 순간')
    else:
        raw=grab('pikmin',11.5).resize((860,484),Image.Resampling.LANCZOS)
        soft=raw.filter(ImageFilter.GaussianBlur(10))
        y,x=np.ogrid[:484,:860]
        weight=np.clip((np.hypot(x-448,y-171)-56)/60,0,1)
        focus=Image.composite(soft,raw,Image.fromarray(np.uint8(weight*255)))
        panel(f,0,raw,'같은 순간',G)
        panel(f,1,focus,'적 주변만 선명하게  ·  가상 편집',Y)
        if s=='07' and k>=1:
            for x in (78,982):
                f.dot(x+594,416,Y,40,True)
        f.note('오른편에 있던 작은 동료를 찾아보세요.' if k<2 else '다음에 조작할 대상을 확인합니다.')
    return f


def mountains(s,t,k,grab):
    f=Frame('먼 산이 푸르게 보이는 날' if s=='09' else '먼 산의 명암을 바꾸면?',SNOW)
    if s=='09':
        stamp=768+t if t<10.4 else 772
        f.pic(410,167,1100,619,grab('ridge',stamp),FULL)
        if t>=10.4:
            f.d.rectangle((507,565,690,766),outline=Y,width=6)
            f.d.rectangle((1158,298,1399,437),outline=G,width=6)
        f.note('산등성이 두 곳에 주목하세요.' if k<3 else '대기 원근법  ·  공기를 지난 빛이 만드는 거리감')
    else:
        raw=grab('ridge',772)
        near=raw.crop((25,548,835,1004)).resize((860,484),Image.Resampling.LANCZOS)
        far=raw.crop((1040,132,1850,588)).resize((860,484),Image.Resampling.LANCZOS)
        if k<3:
            panel(f,0,near,'가까운 나무',G)
            panel(f,1,far,'건너편 능선',Y)
        else:
            panel(f,0,far,'건너편 능선',G)
            panel(f,1,ImageEnhance.Contrast(far).enhance(1.8),'같은 능선  ·  대비를 높인 예',Y)
        f.note('하늘과 먼 곳의 색과 밝기를 비교합니다.' if k<3 else '구도와 크기는 같습니다.')
    return f


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k=stage(scene,t)
    # Once motion ends, draw each distinct caption cue once. Copy before adding subtitles.
    end={'01':9.47,'02':6.7,'03':2.1,'04':10.45,'05':0,'06':7.88,'07':0,
         '08':0,'09':10.4,'10':0,'11':9.47,'12':5.16,'13':0}[scene]
    if t>=end:
        return held(scene,end,k,grab).copy()
    return paint(scene,t,k,grab)


@lru_cache(maxsize=1)
def held(scene,t,k,grab):
    return paint(scene,t,k,grab)


def paint(scene,t,k,grab):
    if scene in ('01','03','08','11','13'):
        return paired(scene,t,k,grab).im
    if scene in ('02','12'):
        return city_view(scene,t,k,grab).im
    if scene=='04':
        return depth(t,k,grab).im
    if scene=='05':
        return pole(t,k,grab).im
    if scene in ('06','07'):
        return friends(scene,t,k,grab).im
    return mountains(scene,t,k,grab).im
