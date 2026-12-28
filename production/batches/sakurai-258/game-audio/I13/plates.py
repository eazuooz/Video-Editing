"""I13. Educational scope traces, DPCM steps, and a two-way channel swap."""
from pathlib import Path
import importlib.util
import numpy as np
from early import CaptureFrame as Frame,G,M,Y,WHITE,GRID,R

spec=importlib.util.spec_from_file_location('au13_probe',Path(__file__).with_name('channels.py'))
bank=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bank)
CUTS=bank.CUTS
SOLO_AUDIO_SCENES=tuple(CUTS)
LISTENING_TRIM_DB={'03':-6,'05':-6,'06':-6,'07':-5,'09':-5,'14':-6,'17':-5}
REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [18,18,23,18,24,23,23,19,27,18,23,19,18,24,19,18,23,16,16,17,10],1)}
CUE_FRAMES={}
TITLES=["점프하면 반주 한 줄이 사라진다?","소리를 낼 수 있는 다섯 자리","몇 번 되풀이하는 소리일까요?","성벽처럼 생긴 펄스파","폭을 바꾸면 음색이 달라져요","세 번째 자리는 삼각파","잡음으로 한 번의 타격 만들기","어느 자리가 비어 있을까요?","동전이 나올 때 낮은 소리를 따라가세요","다섯 번째 자리에 목소리를 넣으면","같은 말이 거칠게 들리는 이유","처음부터 있던 자리가 뒤늦게 돋보이다","몇 초나 더 담을 수 있나요?","파형을 직접 그려서 넣는다면","게임을 바꾸면 악기가 늘어난다","같은 게임이 지역마다 다르게 들린 이유","자리가 하나 더 있으면 생기는 차이","후기로 갈수록 달라진 선택","다섯 자리에서 무엇을 들을까요?","다시 첫 점프로 돌아가 볼게요","옛 게임을 들을 때 짚어 볼 세 가지"]
COUNTS=[4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,3,3,3,3,2]
SERIES={3:(('173 Hz',173,.5),('346 Hz',346,.5)),
        4:(('펄스파',192,.5),),
        5:(('1 / 8',192,.125),('2 / 8',192,.25),('4 / 8',192,.5)),
        6:(('펄스파',192,.5),('삼각파',192,-1)),
        7:(('이어지는 잡음',0,0),('짧은 충격',0,1)),
        14:(('펄스파',192,.5),('저장한 모양',192,-2))}


def audio_windows(scene):
    start=0
    for sid,length in CUTS.items():
        if sid==scene:
            return (('probes',0,length/round(60*REFERENCE_SECONDS[scene]),start/60,(start+length)/60),)
        start+=length
    return ()


def scope(f,n,t,k):
    rows=SERIES[n]
    lines={1:[467],2:[339,638],3:[270,487,704]}[len(rows)]
    for j,((name,hz,width),y) in enumerate(zip(rows,lines)):
        active=t//120==j
        c=(G,Y,WHITE)[j] if active or t>=len(rows)*120 or n==4 else M
        f.text(257,y,name,37,c)
        f.line(474,y,1718,y,GRID,3)
        left=485
        points=[]
        if not hz:
            rng=np.random.default_rng(714)
            levels=rng.uniform(-1,1,size=410)
            if width:levels*=np.exp(-np.arange(410)*.027)
            for i,v in enumerate(levels):
                x=left+3*i
                f.line(x,y-round(88*v),x,y+round(88*v),c,3)
        else:
            count=6 if hz==346 else 3
            div=32 if width==-1 else 64 if width==-2 else 8
            size=1200/(count*div)
            for i in range(div*count):
                x=round(left+i*size)
                z=round(left+(i+1)*size)
                phase=i%div
                if width==-1:h=round((min(phase,31-phase)/7.5-1)*70)
                elif width==-2:h=round(75*np.interp(phase,[0,11,25,37,44,60,64],[0,.7,.3,.52,-1,-.78,0]))
                else:h=60 if phase<div*width else -60
                points.extend([(x,y-h),(z,y-h)])
                if n==5:f.line(x,y+76,x,y+86,GRID,3)
            f.d.line(points,fill=c,width=6)
        if active and n!=4:
            f.dot(419,y,c,15)
    hints={3:'같은 시간  ·  세 번과 여섯 번',4:'높은 상태와 낮은 상태를 오갑니다',
           5:'듀티 사이클  ·  한 주기 중 높은 쪽의 비율',6:'두 번째는 한 주기를 32단계로 그립니다',
           7:'잡음의 크기를 빠르게 줄이기',14:'한 바퀴의 모양을 저장하고 반복합니다'}
    f.text(960,839,hints[n],35)


def channels(f,n,k):
    names=('펄스 1','펄스 2','삼각파','노이즈','녹음 재생')
    uses=('가락','가락','낮은 음','거친 소리','DPCM')
    for i,(label,example) in enumerate(zip(names,uses)):
        x=280+340*i
        c=(G,G,Y,WHITE,R)[i]
        f.text(x,344,label,38,c)
        f.line(x-127,459,x+127,459,c,19)
        if n!=2 or k>=2:f.text(x,562,example,31)
    if n==8 and k>=1:
        f.arrow(960,687,960,613,Y,6)
        f.text(960,762,'낮은 소리를 잠시 빼는 듣기 실험',38)
    elif n==10:
        f.text(960,756,'델타 변조  ·  한 번에 한 칸씩 따라가기',37)
    else:f.text(960,752,'본체의 기본 소리 채널 다섯 개',37)


def game(f,n,t,k,grab):
    audio=n in (9,17)
    live=audio and t<480
    pos=t%240 if live else min(239,(max(0,t-(498 if audio else 0))//2)%279)
    img=grab('nes',(318+pos)/60)
    f.pic(103,156,708,664,img,(384,0,1536,1080))
    if not audio:
        f.text(1331,313,'점프  ·  동전  ·  착지',43,Y)
        f.text(1331,513,'어떤 소리가 자리를 내줄까요?',41)
        f.text(1331,720,'실황 원음 제외  ·  절반 속도',32,M)
        return
    j=t//240 if live else min(k,1)
    cut=(n==9)==(j==0)
    f.text(1335,254,('첫 번째','두 번째')[j]+'  ·  소리 실험',40)
    if live:
        f.text(1335,451,'낮은 음을 따라가 보세요',43,G)
        f.line(991,587,1681,587,GRID,6)
        f.dot(991+round(690*pos/240),587,WHITE,13)
    else:
        for i,y in enumerate((449,612)):
            f.text(996,y,'낮은 음' if i==0 else '효과음',33,(G,Y)[i])
            f.line(1129,y,1753,y,GRID,8)
        f.line(1129,449,1457,449,G,28)
        if not cut:f.line(1457,449,1535,449,G,28)
        f.line(1535,449,1753,449,G,28)
        f.line(1457,612,1535,612,Y,28)
        xx=1129+round(624*pos/240)
        f.line(xx,364,xx,702,WHITE,5)
    f.text(1329,785,'자체 제작한 실험음  ·  실황 원음 제외',30,M)


def sample(f,t,k):
    if t<240:
        f.text(960,287,'지금 들어가도 되나?',56)
        f.text(960,530,'처음 녹음' if t<120 else '작은 계단으로 따라간 녹음',42,(G,Y)[t//120])
        f.line(488,654,1432,654,GRID,7)
        f.dot(488+round(944*(t%120)/120),654,WHITE,12)
        return
    values=[0,2,3,4,5,6,5,1,-2,-4,-3,-2,-1,0,1,2,3]
    approx=[0]
    for y in values[1:]:approx.append(approx[-1]+(1 if y>approx[-1] else -1))
    f.text(960,217,'한 번에 한 칸씩 움직이는 예시',41)
    pts=[(281+83*i,548-37*v) for i,v in enumerate(values)]
    f.d.line(pts,fill=M,width=6)
    x,y=pts[0]
    for i,v in enumerate(approx[1:],1):
        a,b=281+83*i,548-37*v
        f.d.line([(x,y),(a,y),(a,b)],fill=Y,width=6)
        x,y=a,b
    f.text(647,805,'회색  ·  따라갈 값',34,M)
    f.text(1273,805,'노랑  ·  한 칸씩 이동',34,Y)


def expansion(f,n,k):
    if n==13:
        f.text(960,198,'한 걸음에 1비트  ·  같은 속도로 기록',40)
        for j,y in enumerate((384,619)):
            f.text(382,y,('길이 한 배','길이 두 배')[j],38)
            for i in range(8*(j+1)):
                x=680+i*61
                f.d.rectangle((x,y-30,x+50,y+30),fill=(G,Y)[j])
        f.text(960,806,'저장하는 비트 수도 두 배가 됩니다',37)
        return
    for j,c in enumerate((G,Y)):
        y=338+j*293
        f.text(307,y,('패미컴','해외 NES')[j] if n==16 else ('기본 소리','추가 소리')[j],40,c)
        f.text(786,y,('카트리지' if n==16 else ('본체','카트리지')[j]),36)
        if j==1 and n==16:
            f.line(972,y,1392,y,GRID,5)
            f.line(1155,y-32,1220,y+32,R,9)
            f.line(1155,y+32,1220,y-32,R,9)
        else:f.arrow(972,y,1392,y,c,7)
        f.text(1564,y,'본체 소리와 합류' if n==16 else '스피커',34)
    f.text(960,820,'카트리지의 추가 소리가 들어가는 경로' if n==16 else '확장 음원  ·  게임과 함께 들어온 소리 칩',34,M)


def notes(f,n):
    cards={12:[('녹음한 소리','팀파니'),('게임에서 재생','슈퍼 마리오브라더스 3')],
           18:[('저장 공간 증가','녹음 활용 폭이 넓어짐'),('감상 예시','Silver Surfer')],
           19:[('선소프트  ·  고다카 나오키','Journey to Silius'),('또 다른 감상 예시','Super Spy Hunter')],
           21:[('귀로 따라가기','파형과 사용 중인 자리'),('기기 살펴보기','저장 공간과 확장 음원')]}[n]
    for j,(label,note) in enumerate(cards):
        x=526+j*864
        c=(G,Y)[j]
        f.text(x,321,label,39,c)
        f.line(x-300,472,x+300,472,c,7)
        f.text(x,606,note,43)
    if n in (18,19):f.text(960,812,'감상할 때 낮은 음과 효과음의 자리를 따라가 보세요',32,M)


def render(scene,progress,grab):
    n=int(scene)
    t=round(progress*REFERENCE_SECONDS[scene]*60)
    lead=CUTS[scene]+18 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(i*(60*REFERENCE_SECONDS[scene]-lead)/COUNTS[n-1]) for i in range(COUNTS[n-1])]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  원리 실험'
    if n in (1,9,17,20):tag='슈퍼 마리오브라더스  ·  Gameplay Project'
    f=Frame(TITLES[n-1],tag)
    if n in SERIES:scope(f,n,t,k)
    elif n in (1,9,17,20):game(f,n,t,k,grab)
    elif n in (2,8,10):channels(f,n,k)
    elif n==11:sample(f,t,k)
    elif n in (13,15,16):expansion(f,n,k)
    else:notes(f,n)
    return f.im
