"""I10. A playable creative brief for a magic arrow."""
from pathlib import Path
from functools import lru_cache
import numpy as np
import soundfile as sf
from inventory import load
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [23,19,18,23,17,16,22,17,19,22,17,22,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={s:240 for s in ('01','04','07','10','12')}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["좀 더 세게 해 주세요","말한 사람만 떠올린 소리","무엇을 알려 주는 화살일까요?","좋은 부분까지 사라지지 않게","제트 엔진을 떠올려 보세요","링크 옆에 한 줄 더","바뀐 게 시작일까요, 끝일까요?","단체 대화방에 쨍 한 글자","의성어가 감정을 전할 때","부탁한 것보다 더 잘 맞는 답","수정 요청을 실제로 써 보면","다른 화면에 붙여도 전달될까요?","소리 수정을 부탁하는 세 문장"]
PICKS={1:('낮고 묵직하게','높고 선명하게','같은 주문  ·  두 가지 해석'),
       4:('길게 울리는 끝','짧게 줄인 끝','남길 것  ·  처음 닿는 소리'),
       7:('서서히 커지는 시작','짧고 빠른 시작','바꿀 것  ·  어택'),
       10:('맑은 소리','짧은 마찰음 추가','고를 기준  ·  명중이 또렷할까?'),
       12:('낮  ·  뾰족한 불꽃','밤  ·  둥근 후광','같은 소리  ·  배경이 달라도 잘 맞을까?')}


def audio_windows(scene):
    if scene in CUTS:
        offset=4*SOLO_AUDIO_SCENES.index(scene)
        return (('crystal',0,4/REFERENCE_SECONDS[scene],offset,offset+4),)
    return ()


@lru_cache(1)
def levels():
    path=load(Path(__file__).with_name('source-review.json'))['media']['crystal']['file']
    signal,sr=sf.read(path)
    assert sr==48000 and signal.shape==(960000,2)
    rms=np.sqrt(np.mean(signal[:,0].reshape(10,240,400)**2,axis=2))
    return np.rint(49*rms.reshape(5,2,-1)/rms.reshape(5,-1).max(axis=1)[:,None,None]).astype(int).tolist()


def magic(f,n,t,k,grab):
    if n==3:
        i=min(119,(t//2)%153)
        f.pic(408,156,1104,621,grab('impact',24+i/60),FULL)
        if 38<=i<75:
            f.dot(943,460,R,104,ring=True)
        f.text(960,837,('날아오는 화살' if i<38 else '명중 신호' if i<75 else '다음 행동을 결정'),37)
        return
    if t<240:
        j=t//120
        start=4 if n==12 and j else 24
        f.pic(408,156,1104,621,grab('impact',start+t%120/60),FULL)
        f.text(960,834,('첫 번째','두 번째')[j]+'   ·   마법 화살',38,(G,Y)[j])
        return
    local=min(119,(max(0,t-258)//2)%146)
    a,b,goal=PICKS[n]
    for j,x in enumerate((76,995)):
        start=4 if n==12 and j else 24
        c=(G,Y)[j]
        f.text(x+424,204,(a,b)[j],40,c)
        f.pic(x,260,848,477,grab('impact',start+local/60),FULL)
        f.line(x,797,x+848,797,GRID,3)
        for i,h in enumerate(levels()[SOLO_AUDIO_SCENES.index(f'{n:02}')][j]):
            mark=x+round(848*i/240)
            if h:f.line(mark,797,mark,797-h,c,3)
        f.line(x+269,747,x+269,800,WHITE,2)
        mark=x+round(848*local/120)
        f.line(mark,734,mark,803,WHITE,4)
    f.text(960,853,goal,39)


def branch(f,n,k):
    a,l,r,caption={
        2:('더 세게','낮게  ·  무게감','또렷하게  ·  선명함','무엇이 달라지면 좋을까?'),
        8:('쨍하게','더 높은 소리?','더 길게 울릴까?','대화방에 남은 단서 하나'),
        9:('깨질 것처럼 쨍하게','표현  ·  얇은 유리','감정  ·  깨질까 봐 걱정','장면과 감정을 같이 알려 주세요')
    }[n]
    if n==2 and k==1:
        for i,x in enumerate((418,1160)):
            f.d.rounded_rectangle((x,305,x+346,632),radius=i*88,outline=(G,Y)[i],width=7)
            f.dot(x+326,326,Y,92,ring=True)
        f.arrow(838,483,1084,483,WHITE,7)
        f.text(960,802,'그림이라면 원하는 부분을 가리킬 수 있죠',39)
        return
    f.text(960,282,'“'+a+'”',55)
    if k>=2:
        for x,tag,c in ((497,l,G),(1423,r,Y)):
            f.arrow(960,374,x,540,c,6)
            f.text(x,620,tag,45,c)
    f.text(960,816,caption,36,M)


def jet(f,t,k):
    f.text(960,227,'“제트 엔진처럼”',48)
    x=360+min(1200,t*2%1450)
    f.line(260,519,1658,519,GRID,5)
    f.line(320,519,860,519,G,13)
    f.line(1040,519,1580,519,Y,13)
    f.d.polygon([(x-90,418),(x+1,410),(x-44,369),(x-6,369),(x+52,410),
                 (x+101,424),(x+52,438),(x-6,479),(x-44,479),(x+1,438),
                 (x-90,430),(x-105,451),(x-119,451),(x-104,423),(x-119,397),(x-105,397)],fill=WHITE)
    if k>=2:f.text(590,621,'다가올 때의 굉음',40,G)
    if k>=3:f.text(1310,621,'멀어질 때의 바람',40,Y)
    f.text(960,817,'같은 비행기도 듣는 지점에 따라 다릅니다',37)


def brief(f,n,k):
    if n==13:
        for j,(key,hint) in enumerate((('장면','어디에서'),('목적','무엇을 알릴지'),('확인','게임에서 다시 듣기'))):
            x=390+567*j
            f.text(x,324,key,50,(G,Y,WHITE)[j])
            f.dot(x,468,(G,Y,WHITE)[j],22)
            if j<2:f.arrow(x+45,468,x+518,468,GRID,6)
            f.text(x,625,hint,38)
        return
    f.text(960,218,'효과음 수정 요청  ·  마법 화살',42)
    rows=[('어디서','두 번째 화살이 수정에 닿을 때'),
          ('남길 것','앞의 맑은 소리' if n==6 else '화살 끝의 짧은 마찰음'),
          ('바꿀 것','뒤에 울리는 시간을 줄이기' if n==6 else '다음 사격 전에 잔향이 잦아들도록')]
    for i,(name,value) in enumerate(rows):
        y=377+i*163
        f.text(462,y,name,39,G)
        f.line(333,y+77,1583,y+77,GRID,3)
        if k>=min(i+1,2 if n==6 else 3):f.text(703,y,value,42,WHITE,'l')


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    lead=258 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(span-lead)/4) for i in range(4)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  유니티 시연' if scene in CUTS or n==3 else '얌얌코딩  ·  작업 요청 예시'
    f=Frame(TITLES[n-1],tag)
    if scene in CUTS or n==3:magic(f,n,t,k,grab)
    elif n in (2,8,9):branch(f,n,k)
    elif n==5:jet(f,t,k)
    else:brief(f,n,k)
    return f.im
