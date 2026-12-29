"""Five recorded experiments and original decision diagrams for the arcade tour."""
import json
from math import cos, sin, pi
from pathlib import Path

from early import CaptureFrame as Frame, G, M, WHITE, Y, GRID, R, BG, clamp
from kit import ramp

TITLES = [s['title'] for s in json.loads(Path(__file__).with_name('narration.json').read_text('utf8'))['scenes']]
REFERENCE_SECONDS = {f'{i:02}': 14 if i < 39 else 10 for i in range(1,40)}
CUE_FRAMES = {}

# Each experiment is a continuous four-second take. Captions sit outside the source.
TAKES = {
    1:(0, '지금 자리', '조금 앞', '아래 두 곳 중 하나를 골라 보세요', '두 발을 함께 쏘면?'),
    2:(0, '빗나감', '명중', '같은 시간에 같은 거리를 날아가요', '움직이는 시간만큼 앞을 봅니다'),
    7:(0, '현재', '예상 위치', '표적은 멈추지 않아요', '표적이 지나는 길목을 먼저 잡아요'),
    12:(1, '회전', '회전 + 추진', '먼저 두 화살표의 방향을 보세요', '왼쪽은 계속 옆으로 갑니다'),
    13:(1, '직선', '곡선', '점 사이의 간격은 같은 시간이에요', '오른쪽 속도가 남아 있어요'),
    16:(2, '여섯 개', '네 개', '윗줄의 시간이 다 되기 전에 돌아오세요', '문이 닫히는 순간을 보세요'),
    17:(2, '문 앞에서 멈춤', '문 통과', '두 칸 더 가면', '돌아올 때도 두 칸을 더 써요'),
    22:(3, '수평', '수평 + 낙하', '같은 곳에서 쏜 두 공', '여기서는 낙하를 곡선으로 단순화했어요'),
    34:(4, '창밖을 보는 느낌', '먼 산과 가까운 숲', '오른쪽의 세 표식이 움직입니다', '아래쪽 나무가 가장 빨리 지나가요'),
    35:(4, '출발선을 맞춘 세 점', '시차 비교', '출발선을 맞춰 볼게요', '같은 시간, 다른 이동 거리'),
    36:(4, '시차 스크롤', '거리 표현', '먼 산이 천천히 움직입니다', '앞쪽 숲이 화면을 먼저 가로지릅니다'),
    37:(0, '출발점', '도착점', '처음에는 어느 쪽을 골랐나요?', '불빛이 지나갈 길목을 보세요'),
}


def audio_windows(scene):
    return ()


def experiment(f,n,k,t,u,grab):
    take,left,right,question,answer=TAKES[n]
    # Hold the choice frame until the viewer has heard both options.
    if n in (1,37):
        frame=round(108*clamp(u*1.15)) if k==0 else 108 if k<3 else 108+round(104*clamp(u*1.38))
    elif n==2:
        # First hold the result, then replay only the interval from firing to impact.
        frame=202 if k<2 else 108+round(94*clamp(.68*(k-2+u)))
    elif n==12:
        frame=round((55*u,55+38*u,93+49*u,142+97*clamp(u*1.4))[k])
    elif n==13:
        frame=239 if k==0 else 81+round(158*clamp((k-1+u)*.47))
    elif n==17:
        frame=round((107+15*u,122+54*clamp(1.38*u),81+41*u,122+54*clamp(1.38*u))[k])
    elif n==22:
        frame=round((25*u,25+8*u,33+80*u,113+121*clamp(u*1.42))[k])
    elif n==35:
        frame=0 if k<2 else round(239*clamp((k-2+u)*.63))
    elif n==16:
        frame=round((10*u,10+23*u,33+57*u,90+30*u)[k])
    else:
        frame=min(239,t) if k<2 else round(239*clamp(.6*(k-2+u)))
    raw=grab('decisions',take*4+frame/60)
    if take==4:
        f.pic(307,213,1306,588,raw,(0,107,1920,971))
        f.text(960,180,left,40,G)
    else:
        for j,label in enumerate((left,right)):
            x=330+j*724
            f.pic(x,230,536,570,raw,(j*960,12,960+j*960,1032))
            f.text(x+268,189,label if k>=2 or n in (1,12,16,22,37) else ('왼쪽','오른쪽')[j],41,Y if j==0 else G)
    f.text(960,843,answer if k>=2 else question,43,WHITE)


def peers(f,n,k,u):
    if n==4:
        for j in range(25):
            x=306+j%9*162
            y=290+j//9*139
            c=G if j<9 and k else M if not k else GRID
            f.dot(x,y,c,34,True)
            if c!=GRID:
                f.text(x,y,str(j+1),31,c)
        f.text(960,737,'첫 아홉 작품에서 무엇을 먼저 볼까요?' if k else '세 번에 걸친 스물다섯 게임',51,Y)
        return
    for j,(label,rule) in enumerate((('도전자 1','남은 기회까지'),('도전자 2','한 번 맞으면 끝'))):
        x=530+j*863
        f.text(x,270,label,52,M)
        f.text(x,440,rule if k>j else '동시에 출발',57,(G,R)[j])
        f.line(x-299,557,x+299,557,GRID,6)
        if k==3:
            f.arrow(x,574,x,667,Y)
    if k==3:
        f.text(960,751,'한 명이 끝나면 둘 다 다음 게임으로',56,Y)


def formation(f,n,k,u):
    for j,label in enumerate(('가운데 비우기','양 끝 줄이기')):
        x=493+925*j
        f.text(x,240,label,46,G if j else Y)
        for edge in (-1,1):
            f.line(x+edge*382,325,x+edge*382,707,GRID,8)
        travel=clamp((k+u-1)*.98) if n==6 else clamp(.78*(k+u))
        for i in range(9):
            removed=(i in ((3,4,5) if j==0 else (0,1,8)))
            dx=(i-4)*72
            if n==6 and removed:
                continue
            c=(R if removed and k>=2+j else M) if n==5 else (G if j else Y)
            for row in range(3):
                drop=86*clamp((travel-.84)/.16) if n==5 or j==0 else 0
                f.dot(x+dx+min(1,travel/.84)*72,421+75*row+drop,c,22)
        if n==6 and k>=2:
            f.text(x,739,'아직 한 칸 남음' if j else '벽에 닿아 아래로',39,G if j else R)
    f.note('지울 세로줄을 골라 보세요' if n==5 else '남은 수는 같고 대열의 폭이 달라요')


def dive(f,n,k,u):
    x=1020
    if n==10:
        for j,order in enumerate(((2,0,1),(0,1,2))):
            y=356+j*310
            f.text(268,y,'대장 먼저' if j==0 else '호위 먼저',49,M)
            for i,z in enumerate(order):
                a=584+i*335
                c=Y if z==2 else G
                if i>0:
                    f.arrow(a-227,y,a-107,y,GRID)
                f.dot(a,y,c,94,True)
                f.text(a,y,'대장' if z==2 else '호위',50,c)
                if k>=1 and u+.5*(k-1)>i*.34:
                    f.line(a-44,y+61,a+44,y+61,c,8)
            if k>0:
                f.text(1619,y,'먼저 제거' if not j else '추가 점수',43,Y if j else M)
        f.note('한 번의 위험을 더 감수할까?')
        return
    f.line(215,266,1704,266,GRID)
    for a in range(260,1661,140):
        f.dot(a,266,M if a not in (540,1380) else GRID,21)
    for j in range(1 if n==8 else 2):
        def point(t):
            return (540+724*t*t if j==0 else 1380+174*t*t,266+432*t)
        t=clamp(.37*(k+u-j*.83))
        for i in range(23):
            f.dot(*point(i/22),GRID,7)
        f.dot(*point(t),Y if not j else R,26)
    if n==9:
        x=1264+290*clamp((k+u)*1.15)-150*clamp((k+u-2)*.95)
        f.dot(x,700,G,24)
        if k<2:f.arrow(1295,767,1554,767,G)
        else:f.arrow(1554,767,1404,767,G)
        f.text(1440,837,'첫 번째 회피' if k<2 else '다시 한 발 왼쪽으로',38,G)
    else:
        f.text(960,837,'처음 줄을 떠나 아래로 파고듭니다',44,WHITE)


def vectors(f,n,k,u):
    if n==11:
        pts=[(518,625),(706,295),(1109,288),(1349,503),(1238,685),(919,723),(797,606),(518,625)]
        span=clamp((k+u)/3)*7
        for i,((x,y),(a,b)) in enumerate(zip(pts,pts[1:])):
            p=clamp(span-i)
            x1=x+(a-x)*p
            y1=y+(b-y)*p
            if p:
                f.line(x,y,x1,y1,G,6)
                if p<1:f.dot(x1,y1,Y,16)
        if k==3:f.arrow(827,457,1100,457,Y,12)
        f.note('빛이 지나가는 순서' if k<3 else '작은 화살표는 바라보는 방향')
        return
    if n==14:
        f.text(960,260,'가던 방향',47,G)
        f.arrow(940,363,1560,363,G,14)
        if k>=1:
            f.text(593,539,'반대쪽 추진',42,Y)
            f.arrow(936,467,936-485*clamp(k-1+u)-22,467,Y,14)
        if k>1:
            f.arrow(943,650,1560-473*clamp(k-2+u),650,WHITE,14)
            f.text(960,760,'남은 속도',43,WHITE)
        return
    for j in range(4):
        x=354+j*408
        if j:
            f.arrow(x-304,468,x-103,468,GRID,6)
        f.dot(x,468,G if k>=j else GRID,88,True)
        f.text(x,468,f'{j+1}',62,G if k>=j else M)
        f.text(x,643,['한 번','두 번','세 번','네 번'][j],39,M)
        if j<=k:
            f.line(x-83,340-j*37,x+83,340-j*37,Y,11)
    f.note('같은 기회에 연달아 잡을수록 한 마리의 점수가 올라갑니다')


def grip(f,n,k,u):
    for i in range(3):
        for j in range(2):
            a=291+i*246
            y=245+j*267
            close=clamp((k-1+u)*.9) if n==19 and j==0 and i==1 else 0
            f.d.rectangle([a,y,a+212,y+189],outline=GRID,width=8)
            if close:f.d.rectangle([a,y,a+212,y+187*close],fill=R)
    pos=clamp(k+u-2)
    x=561+pos*246 if n==19 else 561
    for i in range(2):
        a=x+i*165
        y=701-267*(pos if i==0 and n==18 else 0)
        f.dot(a,y,G if i==0 else Y,24)
        b=1247+i*322
        dx=96 if n==19 and k>=2 else 0
        dy=94 if n==20 and k>=2 else -92 if n==18 and not i and k>=2 else 0
        f.dot(b,486,GRID,115,True)
        f.line(b,486,b+dx,486+dy,M,14)
        f.dot(b+dx,486+dy,G if i==0 else Y,33)
        f.text(b,679,'왼손' if i==0 else '오른손',44,M)
    if n==20:
        f.dot(640,219+375*clamp((k+u)*.3),R,35)
        if k>=2:f.line(561,737,726,737,G,8)
    f.note({18:'한 손으로 버티고 다음 손을 위로',19:'닫히는 창 옆으로 두 막대를 함께',20:'화분이 오면 두 막대를 아래로'}[n])


def flight(f,n,k,u):
    f.dot(308,329,G,35)
    f.text(309,230,'발사 위치',39,G)
    f.line(119,725,1785,725,GRID,8)
    f.line(308,392,308,705,GRID,3)
    for j in range(12):
        f.line(530+106*j,741,530+106*j,758,M,3)
    if n==21:
        f.arrow(365,330,1521,330,G,10)
        f.text(1597,330,'정면',48,G)
        if k>=2:
            f.arrow(361,364,966,657,Y,9)
            f.d.rectangle((922,675,1010,718),outline=Y,width=6)
            f.dot(1718,329,R,30)
            f.text(1146,673,'아래쪽',48,Y)
    else:
        f.d.rectangle((1120,608,1350,717),outline=Y,width=6)
        f.text(1235,662,'FUEL',45,Y)
        shape=[(308,329),(949,329),(1235,504),(1235,599)]
        progress=(.28*u if k==0 else .28+1.72*u if k==1 else 2+clamp(1.6*(k-2+u))) if n==23 else min(3,2*(k+u))
        for j,((x,y),(a,b)) in enumerate(zip(shape,shape[1:])):
            t=clamp(progress-j)
            if t>0:
                f.line(x,y,x+(a-x)*t,y+(b-y)*t,Y,8)
                f.dot(x+(a-x)*t,y+(b-y)*t,WHITE,15)
        if n==23:
            for j,(a,b,z) in enumerate([(690,259,'옆으로'),(1234,359,'비스듬히'),(1427,542,'수직으로')]):
                if progress>=j:f.text(a,b,z,41,Y)
        else:
            f.text(915,248,'남은 연료',41,M)
            f.line(1105,246,1700,246,GRID,20)
            fuel=235-95*clamp((k+u)/1.5)+360*clamp((k-1.5+u)*2)
            f.line(1105,246,1105+round(fuel),246,G,20)
    f.note({21:'지상과 공중, 어느 버튼을 누를까요?',23:'스크램블의 낙하 경로  ·  방향을 나눈 도식',24:'연료 탱크까지 미리 거리를 둡니다'}[n])


def leap(f,n,k,u):
    f.line(179,655,1731,655,GRID,9)
    if n in (27,28):
        f.line(179,348,1731,348,GRID,9)
        for i in range(6): f.line(1060,370+i*50,1200,370+i*50,M,7)
        for x in (1060,1200): f.line(x,347,x,658,WHITE,7)
        if n==27:
            t=clamp((k-1+u)*.67)
            f.dot(530+600*clamp(t*2),302+309*clamp(t*2-1),R,37)
            f.dot(956,620,G,27)
            f.text(570,232,'굴러오던 통',45,R)
            f.text(1491,483,'내려오는 길',45,WHITE)
            f.arrow(1304,395,1304,604,R)
        else:
            f.dot(868,612,G,25)
            f.text(363,576,'망치',52,Y)
            f.arrow(812,612,477,612,Y)
            f.text(478,455,'통을 부술 수 있어요',40,M)
            f.text(1503,459,'지금은 비었어요',39,G)
            f.arrow(1239,607,1239,387,G)
        f.note('오르려던 길로 통이 내려와요' if n==27 else '망치를 휘두르는 동안은 오르지 못해요')
        return
    t=clamp((k-1+u)*.48) if n==26 else clamp((k%2+u)*.72)
    f.text(424,271,'출발',40,M)
    f.text(1250,271,'착지할 자리',44,Y)
    for j in range(33):
        a=j/32
        f.dot(422+828*a,618-990*a*(1-a),GRID,6)
    f.dot(1250,618,Y,41,True)
    f.dot(918-405*t,613,R,32)
    if n!=25 or k>=2:
        f.dot(1655-405*t,613,R,32)
    # Keep the player visible against the barrel as the two positions coincide.
    f.dot(422+828*t,618-990*t*(1-t),BG,22)
    f.dot(422+828*t,618-990*t*(1-t),G,17)
    if t>.905 and (n!=25 or k>=2):
        f.text(1477,456,'같은 자리',40,R)
        f.arrow(1447,493,1281,570,R,6)
    if n==38:f.note('다음 통을 처음 본 순간은 언제인가요?')
    else:f.note('점프를 시작할 때 빈 자리' if t<.81 else '땅에 닿을 때는 어떤가요?')


def tunnel(f,n,k,u):
    for x in (571,1339):
        f.line(x,331,x,584,GRID,94)
    f.line(525,575,1385,575,GRID,91)
    falling=(n==30 and k>=2) or (n==31 and k==3)
    if not falling:
        f.dot(955,348,Y,69,True)
        f.text(955,348,'돌',44,Y)
    t=clamp((k-1+u)*.76)
    if n==31 and k>=2:
        f.line(955,575,955,741,GRID,87)
        f.line(955,709,1140,709,GRID,87)
    for j,d in enumerate((-1,1)):
        x=955+d*(384-318*t)
        f.dot(x,576,R,42 if n==29 and k>=1 else 25)
    if n==31:
        f.dot(955+179*clamp((k-2.6+u)*3),575+134*clamp((k-2+u)*2),G,24)
    if falling:
        a=clamp((k-2+u)*.8) if n==30 else clamp(1.55*u)
        f.dot(955,348+202*a,Y,83)
        f.text(955,348+202*a,'돌',44,BG)
    f.note(['지나갈 곳을 파면서 공격할 자리도 정합니다','두 길이 만나는 곳에 떨어뜨려요','내가 숨을 곳부터 확인하세요'][n-29])


def distances(f,n,k,u):
    for j,d in enumerate((660,1030)):
        y=389+336*j
        f.line(135,y,732,y,GRID,14)
        f.line(1324,y,1802,y,GRID,14)
        f.text(332,y-138,['느리게','빠르게'][j],46,(M,G)[j])
        t=clamp((k%2+u)*.77)
        for i in range(33):
            a=i/32
            f.dot(579+d*a,y-31-636*a*(1-a),GRID,6)
        fall=clamp((k%2+u-1.3)*2)*86 if not j else 0
        f.dot(579+d*t,y-31-636*t*(1-t)+fall,(R,G)[j],24)
    f.note('같은 자리에서 뛰어도 달리던 속도가 다릅니다')


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==39 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=clamp((t-starts[k])/max(1,(starts+[span])[k+1]-starts[k]))
    tag='얌얌코딩  ·  유니티 실험' if n in TAKES else '원리 도식'
    f=Frame(TITLES[n-1], '정리' if n==39 else tag)
    if n in TAKES:
        experiment(f,n,k,t,u,grab)
    elif n in (3,4):peers(f,n,k,u)
    elif n in (5,6):formation(f,n,k,u)
    elif n<=10:dive(f,n,k,u)
    elif n<=15:vectors(f,n,k,u)
    elif n<=20:grip(f,n,k,u)
    elif n<=24:flight(f,n,k,u)
    elif n<=28 or n==38:leap(f,n,k,u)
    elif n<=31:tunnel(f,n,k,u)
    elif n<=33:distances(f,n,k,u)
    elif n==39:
        for j,(act,where) in enumerate([('쏘기 전에','표적이 올 자리'),('뛰기 전에','착지할 자리'),('쫓기 전에','돌아올 시간')]):
            x=382+j*580
            if j==2 and not k: continue
            f.text(x,337,act,52,M)
            f.arrow(x,424,x,536,Y)
            f.text(x,654,where,54,G)
    else: raise ValueError(n)
    return f.im
