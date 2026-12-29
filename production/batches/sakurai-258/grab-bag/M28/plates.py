from early import CaptureFrame as Frame,G,M,WHITE,Y,GRID,R,BG,ink
from kit import ramp
REFERENCE_SECONDS={f"{i:02}":17 if i!=23 else 10 for i in range(1,24)}
TITLES=["지금 실패하면 공연이 끝난다","게임과 연주를 한 무대에","어느 장면을 골랐을까?","관객이라면 어디를 볼까요?","끝날 때를 정할 수 없는 싸움","같은 시각에 넘어가면","다시 도전할 수 없는 약속","다음 신호를 기다리는 객석","우리 무대에서는 불빛 하나로","처음에는 딱 맞습니다","한 번 늦게 쐈을 뿐인데","여기서 멈출 사람은 누구죠?","화면을 신호로 쓰면","다시 한 화면에서 비교하기","조금 더 길게 버틴다면","언제 끝날지 모르니까","한 번 놓치면 어떻게 될까?","객석에 있던 사람의 눈","실제로는 어떻게 됐을까요?","게임 안에서도 써 볼까요?","문턱을 지날 때까지","눈으로만 한번 맞혀 보세요","무엇을 기다릴까요?"]
CUE_FRAMES={}
FULL=(0,0,1920,1080)
SOLO_AUDIO_SCENES=('10','11','13')
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
MUSIC_PREROLL_FRAMES=9
TRIAL={10:(75,75),11:(135,75),13:(135,135)}
def audio_windows(scene):
    if scene not in SOLO_AUDIO_SCENES:return ()
    span=round(REFERENCE_SECONDS[scene]*60)
    start=TRIAL[int(scene)][1]-30
    return (('sound',start/span,(start+72)/span,0,1.2),)


from math import cos,sin,pi
def mark(f,x,y,word,c=Y):
    f.dot(x,y,c,21)
    f.text(x+77,y-59,word,36,c)

def hall(f,k,n):
    line=['실시간 플레이','신 광신화 파르테나의 거울','실패하면 종료','시계와 게임','체력에 눈이 간다면','두 번의 도전'][[2,3,7,8,18,19].index(n)]
    f.text(461,263,line,42,Y)
    for row in range(4):
        for i in range(row+4):
            x=round(462+(i-(3+row)/2)*92)
            y=492+86*row
            c=G if n!=19 or k>=1 else M
            f.dot(x,y,c,16)
            f.d.rounded_rectangle((x-29,y+26,x+29,y+47),8,fill=c)
    f.line(136,395,790,395,GRID,11)
    f.dot(464,354,Y,23)
    if n==2:
        f.text(1346,338,'2012년',49,G)
        f.text(1346,475,'PRESS START',74)
        if k>=2:f.text(1346,675,'플레이와 연주가 만나는 곳',40,Y)
    elif n==3:
        f.text(1344,315,'제12장   ·   공중전',50,G)
        f.arrow(977,543,1668,543,WHITE)
        f.dot(1679,543,Y,48,True)
        if k>=3:f.text(1345,736,'약 5분',46,Y)
    elif n==8:
        f.dot(1130,470,WHITE,114,True)
        f.line(1130,470,1130,390,Y,11)
        f.line(1130,470,1186,506,Y,11)
        f.d.rounded_rectangle((1350,358,1741,581),23,outline=G,width=8)
        f.dot(1545,470,Y,45,True)
        f.text(1130,680,'시계',38)
        f.text(1545,680,'화면',38)
    elif n==19:
        for j,word in enumerate(['낮 공연','저녁 공연']):
            f.text(1107,394+j*186,word,44)
            f.text(1513,394+j*186,'성공' if k else '?',53,G if k else Y)
        f.text(1320,755,'도쿄 공연 기록',35,M)
    else:
        f.text(1351,314,'남은 체력',47)
        width=0 if n==7 else max(62,540-156*k)
        f.line(1072,464,1632,464,GRID,66)
        if width:f.line(1072,464,1072+width,464,R if width<204 else G,66)
        f.text(1351,635,'게임 오버  →  연주 종료' if n==7 else '어디까지 들을 수 있을까?',43,Y)

def lab(f,n,t,k,grab,span):
    if n in (1,9,22):
        if n==1:sec=min(2.95,3*t/span)
        elif n==9:sec=.19 if k<=1 else 38/60 if k==2 else .89
        else:sec=min(2.95,t/250) if k<2 else 38/60
        f.pic(384,171,1152,648,grab('blast',sec),FULL)
        if n==9 and k in (1,2) or n==22 and k>=2:f.dot(962,490,G,111,True)
        if n==22:f.text(960,855,'비행 연습장  ·  첫 섬광',36,Y)
        return
    hit,signal=TRIAL[n]
    now=min(t,210)
    shot=max(0,min(now-hit+38,180))
    if t>=210:shot=38 if k<2 else 67
    f.pic(237,182,896,504,grab('blast',shot/60),FULL)
    f.text(1436,279,'시계 기준' if n!=13 else '표적 기준',46,G)
    f.text(1436,418,'표적',37)
    f.dot(1325,418,Y if now>=hit else GRID,28)
    f.text(1436,558,'소리',37)
    f.dot(1325,558,G if now>=signal else GRID,28)
    if t>=210:
        f.text(1436,664,'1초 차이' if hit!=signal else '동시에',44,Y)
    for j,(label,a,c) in enumerate([('첫 섬광',hit,Y),('첫 소리',signal,G)]):
        y=755+77*j
        f.text(260,y,label,34,c)
        f.line(432,y,1692,y,GRID,12)
        f.line(432,y,432+now*6,y,c,6)
        if now>=a:f.dot(432+6*a,y,c,20)
    f.line(432+now*6,711,432+now*6,864,WHITE,6)

def track(f,n,k,u):
    if n==4:
        for i,(label,v,c) in enumerate([('난이도  9.0',1,Y),('공격력   중간',.5,G),('방어력   0',0,R)]):
            if i>k:continue
            f.text(485,330+i*177,label,44,c)
            f.line(758,330+i*177,1591,330+i*177,GRID,48)
            if v:f.line(758,330+i*177,round(758+833*v),330+i*177,c,48)
        f.text(960,829,'체력은 얼마나 남을까요?' if k==3 else '공연에서 고른 조건',36,M)
    elif n==14:
        for j,word in enumerate(['시계에 맞출 때','표적에 맞출 때']):
            y=366+291*j
            f.text(364,y,word,43,WHITE)
            f.line(643,y,1700,y,GRID,13)
            f.dot(1353,y,Y,30)
            f.text(1353,y-83,'첫 섬광',37,Y)
            x=1036 if not j else 1353
            f.dot(x,y,G,48,True)
            f.text(x,y+82,'첫 소리',37,G)
            if not j:f.line(1092,y,1300,y,R,8)
    elif n==17:
        f.text(960,263,'마지막 도전',47)
        f.line(334,487,1598,487,GRID,26)
        x=round(334+837*(u if k==0 else 1))
        f.line(334,487,x,487,G,23)
        f.dot(x,487,Y,35)
        if k:f.text(x,605,'여기서 끝',41,R)
        f.text(1597,392,'다음 장면',36,M)
    else:
        pos=[880,1377]
        if n in (6,12):
            f.line(880,236,880,753,Y,5)
            f.text(880,819,'같은 시간',37,Y)
        for j,label in enumerate(['먼저 성공','늦게 성공']):
            y=360+291*j
            f.text(280,y,label,41)
            f.line(530,y,1666,y,GRID,15)
            f.line(530,y,pos[j],y,G,16)
            mark(f,pos[j],y,'통과',G)
        if n==12 and k>=3:
            f.arrow(934,736,1357,736,Y)
            f.text(1385,819,'기준 바꾸기',37,Y)

def lap(f,n,k,u,t,span):
    def at(turn):
        return round(673+228*cos(2*pi*turn)),round(502+228*sin(2*pi*turn))
    f.dot(673,502,GRID,228,True)
    f.line(901,502,1457,502,GRID,8)
    f.dot(1457,502,G,52,True)
    f.text(1457,386,'다음 신호',41,G)
    if n==15:
        turns=max(0,2.6*(u-.12)/.84) if k==3 else 0
        x,y=at(turns) if turns<2 else (901+round(556*min(1,(turns-2)/.6)),502)
        f.text(673,504,'준비' if k<3 else '지금!' if turns>=2 else '관찰',40)
        f.text(1312,704,'원을 벗어나면 톡!',44,Y)
    else:
        turns=2.6*min(t/(span*.91),1)
        if turns<2:x,y=at(turns)
        else:x,y=901+round(556*(turns-2)/.6),502
        f.text(673,504,'첫 바퀴' if turns<1 else '둘째 바퀴' if turns<2 else '출발',40)
        if turns>=2:f.arrow(951,555,1408,555,Y)
    f.dot(x,y,Y,28)

def door(f,n,k,u,t,span):
    for i in (0,1):
        y=341+319*i
        f.text(293,y,'바로 이동' if i==0 else '상자를 본 뒤',38)
        f.line(501,y,1570,y,GRID,12)
        f.d.rectangle((1288,y-100,1309,y+100),fill=G)
        f.text(1472,y-73,'문턱',35,G)
        # Both players walk the same route; only the lower one pauses to look.
        time=5.5*t/span if n==20 else (3 if k<2 else min(5.5,3+2.5*(k-2+u)))
        travel=time if not i else time-min(1.82,max(0,time-1.20))
        if i:
            f.d.rectangle((780,y+50,863,y+121),fill='#c57542',outline=Y,width=7)
            f.line(781,y+77,862,y+77,Y,6)
            f.text(821,y+176,'상자',33,Y)
        x=round(501+min(travel/3,1.29)*798)
        f.dot(x,y,Y,28)
        if n==21 and k>=2 and x>=1299:
            f.dot(1299,y,Y,44,True)
        if n==21 and k<2:f.text(845,y-99,'3초 뒤  ·  '+('통과' if not i else '아직 상자 앞'),35,Y)

def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==23 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=(t-starts[k])/max(1, (starts+[span])[k+1]-starts[k])
    label='얌얌코딩  ·  유니티 비행 시연' if n in (1,9,10,11,13,22) else '공연 이야기  ·  설명도' if n in (2,3,4,5,6,7,8,18,19) else '얌얌코딩  ·  신호 실험'
    f=Frame(TITLES[n-1],label)
    if n in (1,9,10,11,13,22):lab(f,n,t,k,grab,span)
    elif n in (2,3,7,8,18,19):hall(f,k,n)
    elif n in (4,5,6,12,14,17):track(f,n,k,u)
    elif n in (15,16):lap(f,n,k,u,t,span)
    elif n in (20,21):door(f,n,k,u,t,span)
    else:
        for i,word in enumerate(['플레이어','행동을 마치면','다음 장면']):
            x=408+544*i
            f.dot(x,498,Y if i==1 else G,179,True)
            f.text(x,498,word,43)
            if i:f.arrow(x-351,498,x-191,498,Y,11)
    return f.im
