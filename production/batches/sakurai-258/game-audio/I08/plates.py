"""I08. Compare ranges of a local recording and align taps to a captured valve clock."""
from pathlib import Path
from functools import lru_cache

import numpy as np
import soundfile as sf
from inventory import load
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [22,18,17,30,19,28,17,17,16,24,17,25,18,18,15,17,15,14,18,18,22,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={'01':300,'04':600,'06':600,'10':480,'12':480,'21':300}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["지금 기억나는 소리 한 가지만","수정할 때마다 멀어지는 곡","같은 곡에 이름표가 두 개","어느 소리를 따라가셨나요?","기억 속에서 가장 큰 가락","서로 다른 답이 돌아온 이유","고치기 전에 같이 들을 구간","틀린 것처럼 들리는 박자","기준을 눈으로 먼저 잡아 볼게요","같은 간격인데 왜 밀려 보일까요?","박 위와 박 사이","다시 맞추면 무엇이 사라질까요?","이번엔 목소리를 기억한다면","그 시절의 노래처럼 들리게","두 언어의 길이가 다르다","오락실에서는 그다음에 뭐가 나왔을까?","가운데 한 칸에 들어간 연주","사람 목소리가 쉬는 동안","발음에도 남아 있는 기억","어떤 버전의 기억인지 묻기","처음에 고른 소리가 돌아왔나요?","다시 들을 사람부터 생각하기"]


def audio_windows(scene):
    pos=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('memory',0,length/round(60*REFERENCE_SECONDS[scene]),pos/60,(pos+length)/60),)
        pos+=length
    return ()


@lru_cache(1)
def ranges():
    media=load(Path(__file__).with_name('source-review.json'))['media']
    data,rate=sf.read(media['memory']['file'],start=5*48000,frames=10*48000)
    assert rate==48000
    values=np.sqrt(np.mean(data.reshape(2,100,-1)**2,axis=-1))
    return np.rint(values*85/values.max(axis=1,keepdims=True)).astype(int)


def listening(f,n,t,k,grab):
    if n==4:
        for j,(y,label) in enumerate(((348,'낮은 쪽'),(652,'높은 쪽'))):
            color=(G,Y)[j]
            f.text(233,y,label,39,color)
            for i,level in enumerate(ranges()[j]):
                x=403+i*14
                c=color if t>=300*j+i*3 else GRID
                f.line(x,y-int(level),x,y+int(level),c,8)
        if t<600:
            x=403+round((t%300)*14/3)
            y=348+304*(t//300)
            f.line(x,y-112,x,y+112,WHITE,5)
        f.text(960,842,'같은 5초를 두 대역으로 나눠 보기  ·  막대는 구간별 소리 크기',34)
        return
    stamp=min(299,t%300) if t<CUTS[f'{n:02}'] else min(299,(t-CUTS[f'{n:02}'])%336)
    pos=75+stamp/60
    if n!=6:
        f.pic(408,170,1104,621,grab('lofi',pos),FULL)
        f.text(960,840,'어느 소리가 가장 먼저 기억나나요?' if n==1 else '처음과 똑같은 5초를 다시 듣습니다',37)
        return
    f.pic(82,234,1024,576,grab('lofi',pos),FULL)
    second=t>=300
    for j,label in enumerate(('낮은 쪽','높은 쪽')):
        y=349+j*222
        f.text(1198,y,label,40,(G,Y)[j],'l')
        f.line(1198,y+73,1773,y+73,GRID,24)
        f.line(1198,y+73,1198+round(575*(1 if second==bool(j) else .32)),y+73,(G,Y)[j],24)
    f.text(1484,778,'대역별 상대 비중',32,M)


def tank(f,n,t,k,grab):
    has_audio=n in (10,12)
    live=has_audio and t<480
    # The index at the first frame of each 30-frame group is the physical emission.
    local=t%240 if not has_audio or live else max(0,t-498)%240
    second=t>=240 if live else (k>=1 if n==10 else k==1)
    delay=15*int((n==10 and second) or (n==12 and not second))
    f.pic(409,166,1102,620,grab('tank',28+local/60),FULL)
    x=729+154*((local//30)%4)
    f.dot(x,681,G,40,ring=True)
    f.text(203,367,'방울',36,G)
    f.dot(203,464,WHITE if local%30<4 else G,29,ring=local%30>=5)
    if has_audio:
        f.text(1717,367,'소리',36,Y)
        on=local%30 in range(delay,delay+5)
        f.dot(1717,464,Y,29,ring=not on)
        text=('첫 번째' if not second else '두 번째')+'   ·   방울과 소리를 비교하세요' if live else (
            '정박  ·  방울이 올라오는 순간' if not delay else '엇박  ·  다음 방울까지의 중간')
    else:text='한 묶음이 올라올 때마다 손으로 박을 짚어 보세요'
    f.text(960,841,text,35)


def pulse(f,k):
    f.text(960,211,'반 박의 차이  ·  이 실험에서 한 박은 0.5초',39)
    for i in range(5):
        x=475+302*i
        f.line(x,325,x,731,GRID,5)
        f.text(x,784,('0','0.5','1.0','1.5','2.0')[i]+'초',31,M)
        if i<4:
            f.dot(x,417,G,21)
            if k>=2:f.dot(x+151,614,Y,21)
    f.text(224,417,'정박',41,G)
    f.text(224,614,'엇박',41,Y if k>=2 else M)
    if k>=3:
        f.arrow(475,511,621,511,WHITE,6)
        f.text(762,511,'0.25초',33)


def versions(f,n,k):
    jp=('1절','2절','3절')
    en=('1절','연주','다시 1절') if n>=17 else ('1절','?','?')
    if n==16:
        f.text(960,254,'오락실에서 1절 뒤에 들리던 소리',44)
        f.line(328,521,734,521,G,59)
        f.line(751,521,1592,521,Y,59)
        f.text(531,420,'노래',43,G)
        f.text(1172,420,'기기 안의 소리 회로가 연주',40,Y)
        f.text(960,734,'목소리가 멈춰도 음악은 계속됩니다',39)
        return
    f.text(960,206,'사이코 솔저  ·  언어별 구성' if n==15 else '대난투 편곡  ·  구간의 역할',39)
    for i,parts in enumerate((jp,en)):
        y=398+237*i
        f.text(251,y,'일본어' if not i else '영어',41)
        for j,part in enumerate(parts):
            x=675+428*j
            visible=not (n==17 and i==1 and k<j)
            c=M if part=='?' or not visible else Y if part=='연주' else G
            f.d.rectangle((x-186,y-69,x+186,y+69),outline=c,width=4)
            f.text(x,y,part if visible else '…',41,c)
    if n==17 and k<2:return
    f.text(960,822,{15:'노랫말이 준비된 범위',17:'가운데는 연주, 마지막은 처음 노래',18:'영어판의 가운데 구간  ·  테너 색소폰'}[n],34,M)


def lead(f,n,k):
    if n==2:
        f.text(960,241,'“주선율을 더 잘 들리게 해 주세요”',46)
        for i,(label,amount) in enumerate((('처음',.65),('수정 한 번',.4),('수정 두 번',.16))):
            if i>k:continue
            x=451+509*i
            f.text(x,374,label,35)
            f.line(x,695,x,441,GRID,62)
            f.line(x,695,x,695-round(254*amount),G,62)
        f.text(960,811,'내가 좋아하던 가락은 점점 작아집니다' if k>=2 else '내가 좋아하던 가락',37,G)
        return
    if n==3:
        f.text(960,207,'아테나  ·  같은 구간을 듣는 두 사람',43)
        for i,part in enumerate(('첫 가락','두 번째 가락')):
            y=409+207*i
            c=(G,Y)[i] if k>=1 else GRID
            f.text(354,y,part,39,c)
            f.line(532,y,1253,y,c,19)
            if k>=2:f.text(1490,y,'“이게 주선율!”',37,c)
        if k>=3:f.text(960,810,'주선율  ·  귀가 따라가는 중심 가락',38)
        return
    f.text(960,209,'아테나  ·  기억의 차이',44)
    for i,(a,b) in enumerate((('플레이한 사람','첫 가락'),('음악을 분석한 사람','두 번째 가락'))):
        x=505+i*910
        f.text(x,344,a,39)
        for j,name in enumerate(('첫 가락','두 번째 가락')):
            y=496+j*139
            chosen=i==j and k>=i*2
            c=(G,Y)[j] if chosen else GRID
            f.line(x-290,y,x+290,y,c,14)
            f.text(x,y-47,name,33,WHITE if chosen else M)
        if k>=i*2:f.text(x,757,b+'에 주목',37,(G,Y)[i])
    if k>=1:f.text(960,846,'오락실과 가정용 기기에서 들은 소리가 기억에 남습니다',31,M)


def brief(f,n,k):
    cards={
        7:[('가리킬 곳','몇 초부터 몇 초까지'),('같이 듣기','같은 녹음'),('다시 듣기','원하는 소리를 강조')],
        8:[('첫 구간','박에 맞춰'),('다음 구간','박 사이에'),('수정 전','어떤 느낌일까?')],
        13:[('1987년','SNK'),('사이코 솔저','오락실 속 노래'),('대난투','다시 만나는 목소리')],
        14:[('편곡','코시로 유조'),('노래','코테라 카나코'),('어울릴 분위기','당시 일본 대중가요')],
        20:[('버전','기종과 언어'),('시각','음악과 행동'),('기억','남기고 싶은 소리')],
        22:[('가락','같은 소리를 짚고'),('박자','어디에 놓였는지'),('발음','어떻게 기억하는지')]
    }[n]
    for i,(title,note) in enumerate(cards):
        x=392+i*568
        c=G if i<=k or n==22 else M
        f.text(x,341,title,43,c)
        f.dot(x,466,c,25,ring=c==M)
        if i<2:f.arrow(x+54,466,x+514,466,GRID,6)
        f.text(x,604,note,36)


def syllables(f,k):
    for i,(a,b) in enumerate((('음절을 또렷하게',63),('소리를 이어서',4))):
        y=338+i*266
        f.text(330,y,a,38,(G,Y)[i])
        for j in range(4):
            x=692+j*260
            f.line(x+b//2,y,x+260-b//2,y,(G,Y)[i],53)
    f.text(960,818,'발음을 설명하는 예시  ·  소리가 이어지는 방식',35,M)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[5,4,4,5,4,4,4,4,4,4,4,4,4,4,4,4,4,3,4,4,4,2][n-1]
    leadin=CUTS[scene]+18 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [leadin+round(j*(span-leadin)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  원리 도식'
    if n in (1,4,6,21):tag='Morning Coffee  ·  HoliznaCC0'
    if n in (9,10,12):tag='얌얌코딩  ·  유니티 수조'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,6,21):listening(f,n,t,k,grab)
    elif n in (2,3,5):lead(f,n,k)
    elif n in (9,10,12):tank(f,n,t,k,grab)
    elif n==11:pulse(f,k)
    elif n in (15,16,17,18):versions(f,n,k)
    elif n==19:syllables(f,k)
    else:brief(f,n,k)
    return f.im
