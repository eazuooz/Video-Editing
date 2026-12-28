"""GR13: test identical pixels, then inspect details needed for play."""
from PIL import Image
from functools import lru_cache

from early import G, M, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}':n for i,n in enumerate(
    [16,18,18,17,19,18,16,20,17,18,19,17,10],1)}
CUE_FRAMES = {}
ROOM = "얌얌코딩  ·  Unity 로파이 방"
GAME = "루이지 맨션 3  ·  LongplayArchive"
JUMP = "메트로이드 드레드  ·  LongplayArchive"
FULL = (0,0,1920,1080)
MUG = (695,422,1555,906)
XS = (74,986)
BAND = 238


def audio_windows(scene):
    return ()


def timing(s,t):
    n = 2 if s == '13' else 4
    starts = CUE_FRAMES.get(s) or [round(j*60*REFERENCE_SECONDS[s]/n) for j in range(n)]
    k = sum(round(t*60)>=a for a in starts[1:])
    return k,max(0,t-starts[k]/60)


def shade(im,level):
    # Only a didactic shadow rolloff, never a display measurement.
    lut=[round(v*((1-level)+level*min(1,max(0,(v-49)/84)))) for v in range(256)]
    return im.point(lut*3)


def panel(f,j,img,txt):
    x=XS[j]
    f.text(x+430,191,txt,39,(G,Y)[j])
    f.im.paste(img.resize((860,484),Image.Resampling.LANCZOS),(x,BAND))


def mug(s,k,tau,grab):
    titles={'01':'어느 쪽에서 손잡이가 더 잘 보이나요?', '04':'컵 색을 바꾸기 전에',
            '07':'서로 같은 곳을 보고 있나요?', '12':'수정 요청을 보내기 전에',
            '13':'같은 화면에서 한 번, 집에서 한 번 더'}
    f=Frame(titles[s],ROOM+'  ·  편집 예시')
    raw=grab('lofi',42).crop(MUG)
    if s=='07' or (s=='12' and k<=1):
        f.pic(432,157,1056,594,raw,(0,0,860,484))
        if k>=1:
            f.dot(929,632,Y,42,True)
        if k>=2:
            f.d.rectangle((786,555,879,696),outline=G,width=5)
        f.note(('한곳에 모여 같은 화면을 봅니다.','손잡이 안쪽으로 보이는 책상','노랑은 틈새  ·  초록은 컵 몸통','함께 볼 곳과 판단 기준을 정합니다.')[k])
        return f
    dark=shade(raw,.96)
    if s=='01' and k==3:
        dark=Image.blend(dark,raw,min(1,tau/.78))
    if (s=='04' and k>=2) or (s=='13' and k==0):
        dark=raw
    if s=='01':
        labels=('화면 A','화면 B' if k<3 else '화면 A와 같은 조건')
        footer='같은 게임 화면을 두 가지로 표시했습니다.' if k<3 else '두 사람이 본 화면부터 맞춰 보죠.'
    elif s=='04':
        labels=('작업자가 본 그림','검토자가 본 그림' if k<2 else '같은 조건으로 확인')
        footer=('수정 요청    “컵이 어두워요.”','작업자의 화면에서는 이미 잘 보입니다.','같은 이미지를 엽니다.','컵 주변의 책상과 벽도 함께 봅니다.')[k]
    else:
        labels=('기준 화면','집에서 다르게 보인다면?' if dark is not raw else '같은 조건')
        footer='컵 손잡이 안쪽의 틈을 비교하세요.' if s=='12' else ('같은 화면에서 같은 부분' if k==0 else '플레이에 필요한 정보가 남는지 확인하세요.')
    for j,img in enumerate((raw,dark)):
        panel(f,j,img,labels[j])
        x=XS[j]
        if s!='01' or k>=1:
            f.dot(x+405,BAND+385,Y,36,True)
        if s=='04' and k==3:
            for a,b in ((570,396),(640,102)):
                f.d.rectangle((x+a-32,BAND+b-18,x+a+32,BAND+b+18),outline=G,width=5)
    f.note(footer)
    return f


def room(t,k,grab):
    f=Frame("두 사람이 열어 본 같은 파일",ROOM)
    f.pic(408,148,1104,621,grab('lofi',min(44.83,37+t)),FULL)
    f.note(('벽과 책상, 그 위에 놓인 컵','같은 이미지를 두 대의 모니터에서 열면?','화면의 설정과 작업실의 조명','이후의 차이는 한 화면에서 만든 편집 예시입니다.')[k])
    return f


def grey(k,tau):
    f=Frame('가운데 회색은 어느 쪽이 더 밝을까요?', '주변색 실험  ·  같은 회색')
    grey=(128,128,128)
    for x,base in ((510,(28,28,28)),(1410,(222,222,222))):
        f.d.rectangle((x-387,219,x+387,688),fill=base)
        f.d.rectangle((x-96,357,x+96,549),fill=grey)
    if k>=2:
        p=1 if k>=3 else min(1,tau/1.18)
        f.d.rectangle((510,402,510+round(900*p),504),fill=grey)
    if k>=1:
        f.text(960,749,"두 칸 모두     R 128     G 128     B 128",41,Y)
    f.note(('두 사각형의 안쪽을 번갈아 보세요.','가운데에 같은 회색을 넣었습니다.','한 줄로 이어서 확인해 봅니다.','주변색도 판단에 영향을 줍니다.')[k])
    return f


def display(k,s,grab):
    prof=s=='06'
    f=Frame('모니터 프로파일' if prof else '캘리브레이션', '색 관리  ·  원리 도식')
    f.d.rounded_rectangle((101,229,973,690),radius=23,fill=(34,41,44),outline=M,width=5)
    f.d.rectangle((496,691,578,732),fill=M)
    f.line(406,732,670,732,M,12)
    if not prof and k==0:
        f.pic(137,236,800,450,grab('lofi',42),FULL)
    else:
        colors=[(36,36,36),(84,84,84),(164,164,164),(234,234,234),(200,70,68),(71,165,99),(47,101,190),(241,200,110)]
        for j,c in enumerate(colors):
            x=166+(j%4)*190
            y=294+(j//4)*173
            f.d.rectangle((x,y,x+168,y+153),fill=c)
        if not prof and k>=3:
            f.line(530,223,530,385,WHITE,9)
            f.d.rounded_rectangle((468,374,592,536),radius=48,fill=(20,22,23),outline=WHITE,width=4)
            f.dot(530,439,G,19,True)
    rows=(('화면마다 다른 색의 범위','실제 표시 특성 기록','모니터 프로파일','지원하는 앱에서 색 변환') if prof else
          ('함께 볼 모니터','밝기와 백색점 정하기','목표에 맞춰 화면 조정','측정기로 결과 확인'))
    for j,txt in enumerate(rows):
        if j>k:break
        y=283+125*j
        f.text(1142,y,str(j+1).zfill(2),34,G)
        f.text(1490,y,txt,45,Y if j==k else WHITE)
        if j<k:f.line(1142,y+36,1142,y+90,G,5)
    f.note('화면이 색을 어떻게 보여 주는지 기록합니다.' if prof else '팀의 기준으로 쓸 화면을 맞춥니다.')
    return f


def hall(s,t,k,tau,grab):
    f=Frame('복도에서 어디까지 보이나요?' if s=='08' else '보석과 신발을 번갈아 보세요.',GAME)
    if s=='08' and k<3:
        stamp=11.2+(t%7.56) if t<7.56 else 14.25
        f.pic(408,148,1104,621,grab('corridor',stamp),FULL)
        if k>=2:
            f.d.rectangle((466,584,784,744),outline=Y,width=5)
        f.note('복도 추격 장면  ·  1배속' if t<7.56 else '루이지가 앞으로 달려갈 바닥')
        return f
    raw=grab('corridor',14.25)
    p=min(1,tau/.85) if s=='08' else 1
    for j,img in enumerate((raw,shade(raw,.92*p))):
        panel(f,j,img,('같은 순간','어두운 부분을 더 어둡게  ·  편집 예시')[j])
        if s=='09':
            if k==0:f.dot(XS[j]+764,341,Y,60,True)
            if k in (1,2):f.d.rectangle((XS[j]+148,591,XS[j]+289,684),outline=Y,width=6)
    f.note('밝은 보석과 바닥의 그림자를 살펴보세요.' if s=='08' or k==0 else '발을 디딜 자리가 여전히 보이나요?')
    return f


def ledge(k,tau,grab):
    f=Frame("점프 전에 어디를 봐야 할까요?",JUMP)
    stamp=23.0
    if k==0:stamp=min(23,21.86+tau)
    if k==3:stamp=min(24.38,23+max(0,tau-1.05))
    f.pic(309,160,1302,609,grab('dread',stamp),(0,0,1920,898))
    if k==2 or (k==3 and tau<1.05):
        f.arrow(1048,504,960,612,G,8)
        f.arrow(1052,434,1120,537,Y,8)
    f.note(('점프 직전에 정지','캐릭터는 잘 보입니다.','발밑의 끝과 건너편 시작','출발과 착지를 함께 확인하세요.')[k])
    return f


def lamp(k,grab):
    f=Frame('작업실 조명도 함께 확인하세요.',ROOM+'  ·  편집 예시')
    raw=grab('lofi',42).crop(MUG)
    simulated=raw.point([round(v*.82) for v in range(256)]+[round(v*.93) for v in range(256)]+[min(255,round(v*1.22)) for v in range(256)])
    for j,tint in enumerate(((235,180,94),(139,139,139))):
        x=XS[j]
        f.d.rectangle((x,218,x+860,718),fill=tint)
        f.text(x+430,183,('노란 조명 아래','다른 방에서 확인')[j],40,(Y,G)[j])
        if k<2:
            f.d.rectangle((x+224,332,x+636,604),fill=((255,236,191) if not j else (241,241,241)))
        else:
            f.pic(x+60,260,740,416,raw if not j else simulated,(0,0,860,484))
    f.note(('조명에 따라 달라지는 흰 종이','노란빛이 강한 작업실을 가정한 예입니다.','파랑을 더한 그림을 다른 방에서 본다면?','주변에서 강하게 비치는 색을 줄여 보세요.')[k])
    return f


def render(scene,progress,grab):
    t=round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau=timing(scene,t)
    # Copy a held image before the compositor writes captions on it.
    if scene=='02' or (scene=='08' and k<3):
        return paint(scene,t,k,tau,grab)
    end={'01':.78,'03':1.18,'08':.85,'10':2.43}.get(scene,0)
    if tau>=end:
        return held(scene,k,end,grab).copy()
    return paint(scene,t,k,tau,grab)


@lru_cache(maxsize=1)
def held(scene,k,end,grab):
    return paint(scene,0,k,end,grab)


def paint(scene,t,k,tau,grab):
    if scene=='02':return room(t,k,grab).im
    if scene=='03':return grey(k,tau).im
    if scene in ('05','06'):return display(k,scene,grab).im
    if scene in ('08','09'):return hall(scene,t,k,tau,grab).im
    if scene=='10':return ledge(k,tau,grab).im
    if scene=='11':return lamp(k,grab).im
    return mug(scene,k,tau,grab).im
