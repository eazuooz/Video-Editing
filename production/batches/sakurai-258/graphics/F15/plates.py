"""GR15. Observe contact in the Unity room, isolate one rule, return to the room."""
from math import cos, exp, pi, sin

from early import CaptureFrame as Frame, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = {f"{i:02d}":v for i,v in enumerate(
    (17,18,20,19,19,22,19,17,18,17,18,17,10),1)}
CUE_FRAMES = {}
SOLO_AUDIO_SCENES = ('07',)
ROOM = '얌얌코딩  ·  Unity 로파이 방'
FULL = (0,0,1920,1080)
FEET = (704,581,1184,851)
POT = (576,0,1056,270)
HEAD = ["이 탁자는 발을 받칠 수 있을까","그린 모양과 부딪힐 면","공을 놓는 순간","발이 떠 보이지 않게","발밑을 받치는 바닥","찌가 움직이자 물이 튀었다","소리로도 공간을 채운다","크기를 짐작할 단서","탁자와 등받이의 재질","무게를 받는 자세","보이지 않는 공기","짧은 바람이 지나간다면","주변까지 반응하는 장면"]
DROP = ((521,295,940,822),(1317,295,1736,822))


def audio_windows(scene):
    if scene == '07':
        return (('hearth',0.,2.6/REFERENCE_SECONDS[scene],2.,4.6),)
    return ()


def timing(s,t):
    n = 2 if s=='13' else 5 if s=='06' else 4
    starts = CUE_FRAMES.get(s) or [round(i*60*REFERENCE_SECONDS[s]/n) for i in range(n)]
    k = sum(round(t*60)>=a for a in starts[1:])
    return k,max(0,t-starts[k]/60)


def pair(f,im,details,labels):
    for j,x in enumerate((84,988)):
        f.text(x+424,205,labels[j],38,(Y,G)[j])
        f.pic(x,262,848,477,im,details[j])


def ball(f,t,k,tau,s,grab):
    f.pic(85,200,400,225,grab('lofi',12),FULL)
    f.text(88,480,'옆에서 본 탁자',37,Y,'l')
    f.text(88,549,'공은 중력을 받음' if s=='02' else '양쪽의 상판은 고정',34,M,'l')
    for j,x in enumerate((844,1504)):
        active = k>=1+j if s=='02' else (j and k>=2)
        u = tau if k==(j+1 if s=='02' else 2) else 2.
        height = 285 + (min(442 if not j and s=='02' else 238,265*u*u) if active else 0)
        label = ('충돌면 없음','상판에 충돌면 추가')[j] if s=='02' else ('위치 고정','강체에 중력 적용')[j]
        color = (R,G)[j] if s=='02' else (M,G)[j]
        f.text(x,201,label,38,color)
        f.line(x-302,753,x+302,753,GRID,7)
        for a in (x-182,x+182):
            f.line(a,570,a,749,'#98634b',26)
        f.d.rounded_rectangle((x-248,550,x+248,581),radius=8,fill='#c88f63')
        if j or s=='03':
            f.line(x-248,550,x+248,550,G,7)
        if active:
            for y in range(285,int(height-28),26):
                f.dot(x,y,M,3)
        f.dot(x,round(height),Y,26)
        if height==523:
            f.arrow(x+115,484,x+37,537,G,6)
    if s=='02':
        f.note(('같은 높이에서 같은 공을 놓습니다.','왼쪽에서는 상판을 지나칩니다.','오른쪽에서는 공이 닿는 높이를 정했습니다.','콜라이더  ·  물체가 다른 물체와 부딪힐 범위')[k])
    else:
        f.note(('공의 위치가 바뀌는 조건은?','공이 처음 놓인 자리에 머뭅니다.','오른쪽 공에 중력을 적용합니다.','아래로 움직이는 공  +  상판에서 받치는 힘')[k])


def ledge(f,t,k,tau,grab):
    tick = 1.85+t%3.94 if t<3*3.94 else 3.8+min(1.75,t-3*3.94)
    raw = grab('hold',tick)
    for j,x in enumerate((312,1118)):
        f.text(x+235,191,('잠깐 밀기','계속 밀기')[j],40,(G,Y)[j])
        f.pic(x,234,470,591,raw,DROP[j])
        if j:
            f.d.rectangle((x,610,x+216,713),fill='black')
    if t>=3*3.94 and tick>=4.5:
        f.text(960,568,'→',52,Y)
        f.text(960,672,'낮은 발판',31,M)
    f.text(960,854,'정속 재생  ·  '+str(1+int(t/3.94))+' / 3' if t<3*3.94 else '발판 끝에서 두 발의 높이를 비교해 보세요.',35)


def fish(f,t,k,tau,grab):
    stamp = 3.85+t if t<7.82 else 7.25+min(2.87,(t-7.82)*.42) if k<3 else 8.3
    raw = grab('fish',stamp)
    f.pic(86,176,1088,612,raw,FULL)
    f.pic(1224,271,608,342,raw,(448,306,1088,666))
    f.text(1528,214,'찌 주변 확대',37,G)
    f.text(1528,693,'정속' if t<7.82 else '느리게 다시 보기' if k<3 else '물보라 순간 정지',35,Y)
    f.note(('낚싯줄 끝을 따라가 보세요.','작은 물결이 퍼지는 방향','낚아채는 순간 바뀌는 물의 모양','낚싯줄이 팽팽해지는 순간','찌와 그 주변의 반응을 함께 봅니다.')[k])


def wind(f,t,k,tau,grab):
    f.pic(86,232,788,444,grab('lofi',79.3+t%3.39),POT)
    f.text(480,734,'실제 방의 잎  ·  확대 재생',35,M)
    f.text(1410,213,'돌풍을 더한 경우  ·  원리 도식',38,Y)
    u = max(0., t-(CUE_FRAMES['12'][1]/60 if CUE_FRAMES.get('12') else REFERENCE_SECONDS['12']/4))
    bend = 20*sin(3*t) + 225*exp(-.59*u)*sin(3.6*u)
    for i in (-1,0,1):
        length = 352 - abs(i)*88
        for side in (-1,1):
            points = []
            for n in range(65):
                p = n/64
                x = 1410 + 172*i*p + bend*p*p + 26*side*sin(pi*p)
                points.append((round(x),round(650-length*p)))
            if side<0:
                left = points
            else:
                f.d.polygon(left+points[::-1],fill=(G if not i else '#469579'))
    f.d.polygon([(1304,635),(1516,635),(1492,756),(1328,756)],fill='#b67953')
    f.line(1292,635,1528,635,Y,13)
    if 0<u<.85:
        for y in (352,406,460):
            f.arrow(981,y,1221,y,Y,7)
    f.note(('창문이 열린 순간을 가정합니다.','평소의 흔들림에 돌풍을 더합니다.','잎 끝이 돌아오면서 흔들리는 폭이 줄어듭니다.','원인이 사라져도 움직임은 잠깐 이어집니다.')[k])


def room(f,s,t,k,tau,grab):
    if s=='04':
        pair(f,grab('lofi',12+t%7.86),(FULL,FEET),('독서 자세','발뒤꿈치와 상판'))
        f.arrow(1293,711,1372,610,Y,6)
        f.arrow(1682,711,1586,630,Y,6)
        f.note('발뒤꿈치 아래를 보세요. 탁자가 다리를 받칩니다.')
    elif s=='09':
        raw = grab('lofi',12.1+t%6.1)
        pair(f,raw,((598,683,1286,1070),(620,395,908,557)),('상판  ·  이어지는 나뭇결','등받이  ·  반복해서 엮은 줄'))
        f.note('손이 닿고 무게가 실리는 자리는 어디일까요?' if k==3 else '빛을 받는 면과 그늘지는 틈을 비교합니다.')
    elif s=='11':
        pair(f,grab('lofi',79.3+t%3.39),((292,0,1636,756),POT),('창가에 놓인 화분','잎 끝과 고정된 화분'))
        f.note('화분 가장자리와 잎 사이의 간격을 따라가 보세요.')
    else:
        start,duration = {'01':(12,7.8),'07':(12,7.85),'08':(12,10.05),'10':(45.4,7.94),'13':(12,8.72)}[s]
        crop = FULL
        stamp = start+t%duration
        if s=='08':
            if k<2:
                crop = (590,685,1246,1054)
                stamp = 12+t%5.5
            else:
                stamp = min(22.04,19.2+tau) if k==2 else 22.04
        if s=='10' and k==3:
            crop = (850,396,1330,666)
        if s=='07' and t<2.8:
            crop = (222,32,910,419)
        f.pic(408,172,1104,621,grab('lofi',stamp),crop)
        caption = {'01':'발밑의 탁자에 공을 떨어뜨린다면?', '07':'장작 타는 소리를 들어보세요.' if t<2.8 else '얌얌코딩 로파이 방의 벽난로 효과음',
                   '08':'탁자만 확대' if k<2 else '사람과 방 전체를 함께 보기',
                   '10':'몸과 방석이 닿는 자리' if k<3 else '고양이의 옆구리  ·  확대 재생',
                   '13':'닿는 곳  →  움직이는 것  →  주변으로 번지는 소리'}
        f.text(960,844,caption[s],38)


def render(scene,progress,grab):
    t = round(progress*REFERENCE_SECONDS[scene]*60)/60
    k,tau = timing(scene,t)
    tag = {'02':'탁자 옆면  ·  원리 도식','03':'중력  ·  원리 도식','05':'얌얌코딩  ·  Unity 발판 실험',
           '06':'모여봐요 동물의 숲  ·  LongplayArchive','12':'Unity 관찰  +  원리 도식'}.get(scene,ROOM)
    f = Frame(HEAD[int(scene)-1],tag)
    if scene in ('02','03'):
        ball(f,t,k,tau,scene,grab)
    elif scene=='05':
        ledge(f,t,k,tau,grab)
    elif scene=='06':
        fish(f,t,k,tau,grab)
    elif scene=='12':
        wind(f,t,k,tau,grab)
    else:
        room(f,scene,t,k,tau,grab)
    return f.im
