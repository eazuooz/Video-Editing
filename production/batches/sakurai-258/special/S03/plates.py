"""Choice, projectile lifetime and two players' sight lines. Five Unity takes."""
from math import sin, cos, pi
from pathlib import Path
import json

from early import CaptureFrame as Frame, G, M, WHITE, Y, GRID, R, BG, clamp

TITLES = [s['title'] for s in json.loads(Path(__file__).with_name('narration.json').read_text('utf8'))['scenes']]
REFERENCE_SECONDS = {f'{i:02}': 14 if i < 39 else 10 for i in range(1,40)}
CUE_FRAMES = {}
SHOTS = {1:1,2:1,5:0,6:0,18:1,19:1,20:2,21:2,22:2,24:3,25:3,26:3,33:4,34:4,37:1}
LABELS = {
    1: ('친구  ·  위', '나  ·  아래', '누가 고리를 받을까요?'),
    2: ('위쪽에 양보', '아래쪽에 양보', '두 손의 선택이 달라져요'),
    5: ('위로 밀기', '위로 밀기', '표시를 올려 볼까요?'),
    6: ('위로 이동', '아래로 이동', '양쪽 손잡이는 같이 올라가요'),
    18: ('한 개의 고리', '한 개의 고리', '두 대가 노리는 곳은 같아요'),
    19: ('위에서 받기', '아래에서 받기', '금색 테두리를 따라가세요'),
    20: ('먼 표적', '가까운 표적', '화면에 남는 탄은 두 발까지'),
    21: ('두 발이 날아가는 중', '한 자리 비움', '첫 번째 탄이 닿는 시점 비교'),
    22: ('멀리서', '가까이서', '벽에 닿은 횟수를 세어 보세요'),
    24: ('경계가 바깥쪽', '경계가 안쪽', '앞에 얼마나 남을까요?'),
    25: ('늦게 움직이는 화면', '먼저 움직이는 화면', '흰 기체 앞쪽을 보세요'),
    26: ('뒤에 여유가 있어요', '뒤쪽이 좁아져요', '이번에는 초록 기체를 보세요'),
    33: ('앞이 가려져요', '안쪽이 보여요', '두 불빛은 어디 있나요?'),
    34: ('채운 원판', '테두리만', '언제 노랗게 바뀌나요?'),
    37: ('친구가 받으면', '내가 받으면', '옆 사람은 어디를 보고 있죠?'),
}


def audio_windows(scene):
    return ()


def box(f,x,y,w,h,color,fill=None):
    f.d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=12,fill=fill,outline=color,width=5)


def recorded(f,n,k,t,u,grab):
    # All local indices belong to the same 240-frame shot. Freeze at the choice or contact.
    left,right,note=LABELS[n]
    a,b=(k%2+u)/2,(k+u)/4
    frame=round(239*clamp(a*1.13)) if k>=2 else min(239,t)
    if n==1:
        frame=min(61,t)
        f.pic(680,169,560,630,grab('couriers',4+frame/60),(0,0,960,1080))
        f.text(411,367,'친구',44,WHITE)
        f.text(411,601,'나',44,G)
        f.arrow(527,367,819,367,WHITE)
        f.arrow(527,601,819,601,G)
        f.text(1516,481,'금색 고리 한 개',43,Y)
        f.note(note)
        return
    if n==2:frame=round(239*b)
    if n==5:frame=0 if k<2 else round(201*a)
    if n==6:frame=round(59+141*clamp(b*1.32))
    if n==18:frame=min(95,t)
    if n==19:frame=round(239*clamp((k+u)*.48))
    if n==20:frame=min(t,239) if k<2 else round(60*a)
    if n==21:
        frame=[round(21*u),21+round(9*u),30+round(12*u),42][k]
    if n==22:
        frame=min(t,239) if k<2 else 239
        if k>=2:
            left,right,note='네 발','열네 발','같은 시간, 같은 탄속'
    if n==24:frame=min(t,239) if k<2 else round(239*a)
    if n==25:frame=round(82+157*clamp(b*1.25))
    if n==26:frame=min(t,239) if k<2 else round(74+165*a)
    if n==33:frame=min(91,t) if k<2 else round(91*a)
    if n==34:frame=round(91*a) if k<2 else 91+round(99*clamp((a-.4)*2))
    if n==37:frame=round(239*b)
    f.pic(135,228,1056,594,grab('couriers',SHOTS[n]*4+frame/60),(0,0,1920,1080))
    f.text(399,190,left,39,Y)
    f.text(927,190,right,39,G)
    f.text(1504,472,note,34,WHITE)
    if n in (20,21,22):
        f.text(1504,363,'연습장 규칙',39,M)
        f.text(1504,596,'동시에 두 발까지',37,Y)
    elif n in (24,25,26):
        f.text(1504,354,'화면 이동 기준선',42,Y)
        f.text(1504,610,'앞사람' if n!=26 else '뒷사람',42,WHITE if n!=26 else G)
        for j,x in enumerate((663,1191)):
            gate=x-(99 if j==0 else 209)
            if n==26:
                # Mark the space behind the second courier, using its recorded trajectory.
                back=-2.84+min(4,frame/52)-max(0,-2.5+min(6.6,frame/29)-(3-2*j))
                gate=x-264+back*55-31
                f.arrow(x-518,657,gate,657,G)
            else:f.arrow(gate,303,x-9,303,Y)
    else:
        f.arrow(1578,602,1370,602,G)


def memory(f,n,k,u):
    if n==3:
        for x in (255,962,1669):
            f.line(x,288,x,731,GRID,26)
            f.line(x-85,288,x+85,288,M,12)
        for x in (255,962):
            for j in range(50):
                a,b=j/50,(j+1)/50
                f.line(x+707*a,288+71*sin(pi*a),x+707*b,288+71*sin(pi*b),M,7)
        t=clamp((k+u)/2)
        x=255+1414*t
        y=288+71*abs(sin(2*pi*t))
        f.line(x,y,x,y+125,Y,10)
        f.dot(x,y+153,G,41)
        f.note('한 번 해 본 동작이 오래 기억날 때')
    else:
        for i,label in enumerate(['마지막 한 번','끝이라고 생각한 때','다음 단계']):
            x=402+i*557
            c=Y if i<=k else GRID
            box(f,x,410,442,153,c)
            f.text(x,410,label,40,c)
            if i and i<=k:f.arrow(x-316,410,x-234,410,c)
        f.text(960,650,'여기서 손을 놓을까요?' if k<2 else '아직 끝나지 않았어요',54,R)


def sound(f,n,k,u):
    if n==7:
        f.text(960,278,'처음 손에 익히는 시간',48,Y)
        f.line(222,532,1692,532,GRID,25)
        f.line(222,532,222+1470*(k+u)/4,532,G,25)
        for i in range(3):
            x=482+i*410
            if x<222+1470*(k+u)/4:
                f.dot(x,532,Y,21)
                f.text(x,629,'다시 도전',38,WHITE)
        f.note('처음 몇 번의 실수를 연습 기회로')
    elif n==8:
        for j,word in enumerate(('발사음 + 화면','화면만')):
            y=364+j*281
            f.text(285,y,word,42,(G,M)[j])
            f.line(546,y,1704,y,GRID,6)
            if not j:
                for m in range(19):
                    amp=11+61*abs(sin(m*.85))*sin(m*pi/18)
                    f.line(591+m*9,y-amp,591+m*9,y+amp,G,6)
            f.dot(1143,y,R,24)
            f.dot(546+1158*((k%2+u)/2),y,Y,12)
        f.text(669,214,'듣기',40,G)
        f.text(1143,214,'탄을 발견',40,R)
        f.note('발사를 먼저 알아채는 상황  ·  설명용 시간 비교')
    else:
        for i in reversed(range(10)):
            x=1451-86*i
            y=449+100*sin(i*.78)
            f.dot(x,y,Y if not i and k>=2 else GRID,75 if i==0 else 46)
        f.text(1451,449,'머리',37,BG if k>=2 else WHITE)
        f.arrow(205,670,672 if k<2 else 1390,492 if k<2 else 531,Y)
        f.note('몸통과 공격이 통하는 곳을 구분하세요')

def shop(f,n,k,u):
    if n==10:
        x=332+798*clamp((k+u)/3)
        f.line(235,567,1417,567,GRID,11)
        for j in range(4):
            p=497+204*j
            if x<p:f.dot(p,567,Y,24,True)
        f.dot(x,567,G,42)
        box(f,1555,515,293,237,Y)
        f.text(1555,515,'상점',56,Y)
        f.text(933,302,'지나간 동전   '+str(sum(x>=(497+204*j) for j in range(4))),46,Y)
        f.note('조금 더 다가가야 살 수 있어요')
    elif n==11:
        for j,(problem,fix) in enumerate([('자꾸 피하는 게 늦어요','큰 날개  ·  이동 속도'),('아래쪽을 놓쳐요','폭탄  ·  아래쪽 공격')]):
            x=486+944*j
            c=G if k>j else M
            f.text(x,268,problem,47,c)
            f.arrow(x,372,x,516,c)
            box(f,x,641,694,124,c)
            f.text(x,641,fix,43,c)
        f.note('지난번에 무엇이 어려웠나요?')
    else:
        f.line(245,658,1711,658,GRID,15)
        for x,label in ((340,'구매'),(926,'가는 길'),(1573,'목적지')):
            f.dot(x,658,G,17)
            f.text(x,741,label,40,WHITE)
        x=340+586*clamp((k+u)/2)
        y=286+301*clamp(k+u-2)
        f.dot(x,y-71,Y,31,True)
        box(f,x,y,152,132,Y,Y)
        f.text(x,y,'추',45,BG)
        f.text(1573,430,'여기서 쓸 계획',40,M)
        f.note('무엇을 사느냐에서 언제 쓰느냐로')


def controls(f,n,k,u):
    if n==13:
        for i,d in enumerate([-1,1]):
            x=960+d*604
            c=G if k-2==i else M
            f.dot(960+d*(681-201*(k+u)/4),427,R,60)
            if k>=2+i:f.arrow(960+d*92,427,960+d*391,427,c)
            box(f,x,664,361,122,c)
            f.text(x,664,('왼쪽','오른쪽')[i]+' 공격',40,c)
        f.dot(960,427,G,54)
        f.note('상대가 있는 쪽의 공격 버튼을 골라요')
    elif n==14:
        x=372+701*clamp(k+u-2)
        f.dot(x,510,G,55)
        r=55*sin((k+u-1)*11) if k==1 else -50 if k>=2 else 0
        f.line(1240,589,1240+r,406,R,36)
        f.dot(1240+r,361,R,53)
        f.text(1240,251,['멀리 있음','휘청임','다가가기','잡을 수 있는 거리'][k],41,Y)
        if k>=2 and x>=1030:box(f,1177,488,416,393,G)
        f.note('상대의 상태와 거리, 두 조건이 맞는 순간')
    elif n==15:
        f.line(261,644,1647,644,GRID,8)
        for x in [882,1182]:f.line(x,301,x,644,Y,29)
        f.line(761,301,1303,301,Y,33)
        f.line(799,392,1265,392,Y,21)
        if k<2:f.arrow(370,548,1634,548,M)
        else:
            f.arrow(370,548,1032,548,G)
            f.arrow(1032,548,1032,414,G)
        f.note('배경에 보이는 문이 길을 여는 자리라면?')
    else:
        f.text(500,266,'누르고 있는 동안',44,G)
        f.line(236,413,764,413,GRID,21)
        f.line(236,413,236+528*(k+u)/4,413,G,21)
        f.text(500,556,'방향 위  +  공격',41,WHITE)
        angle=-1.2+1.59*clamp((k+u)/1.77)
        for i in range(20):
            a=-1.2+1.59*i/19
            f.dot(1187+410*cos(a),586+410*sin(a),GRID,6)
        f.line(1187,586,1187+410*cos(angle),586+410*sin(angle),Y,19)
        f.dot(1187,586,G,35)
        f.note('칼을 내린 후에도 버튼을 누르고 있어요')


def wide(f,k,u):
    for i in range(3):
        x=404+556*i
        box(f,x,484,545,391,M if k<3 else G)
        f.text(x,237,['화면 하나','화면 둘','화면 셋'][i],36,M)
    for j in range(2):
        x=367+295*(k+u)+157*j
        y=401+170*j+34*sin((k+u)*pi*(1+j*.52))
        f.dot(x,y,(WHITE,G)[j],30)
        box(f,x-109,y,138,62,BG,BG)
        f.text(x-109,y,['왼손','오른손'][j],33,WHITE)
    f.note('세 화면을 하나의 긴 공간으로 이어 붙인 구성')


def trade(f,n,k,u):
    if n==23:
        for i,d in enumerate((1122,568)):
            y=357+i*297
            distance=d-101
            travel=clamp((k%2+u-0.15)/1.72)*1021
            x=1568-d
            f.dot(x,y,G,31)
            f.dot(1568,y,R,39)
            f.line(x+49,y,1516,y,GRID,7)
            f.dot(1516-min(travel,distance),y,Y,17)
            if travel>=distance:f.dot(x,y,Y,51,True)
            f.text((1568+x)//2,y-99,['멀면 피할 시간도 길어요','가까우면 금방 닿아요'][i],40,Y)
        f.note('탄속은 같고 거리가 달라요')
    else:
        for i in range(2):
            x=484+952*i
            box(f,x,481,765,385,GRID)
            f.text(x,247,['앞사람 시점','뒷사람 시점'][i],44,M)
            f.dot(x+117,402,WHITE,43)
            f.dot(x-211,563,G,43)
            f.arrow(x+174,402,x+344,402,Y if i==0 else GRID)
            f.arrow(x-269,563,x-352,563,Y if i==1 else GRID)
            f.dot(x+331,520,R,28)
        f.note('앞사람이 적을 볼 때, 뒷사람은 어디로 피할까요?')

def match(f,n,k,u):
    if n in (28,29):
        joined=n==29 or k==3
        for i,name in enumerate(['나','친구' if joined else '컴퓨터']):
            x=451+1018*i
            c=(G,Y)[i]
            f.text(x,294,name,58,c)
            f.line(x-182,396,x+182,396,GRID,32)
            health=1 if joined else .15 if i==0 and k>=2 else .87
            f.line(x-182,396,x-182+364*health,396,c,32)
            direction=1 if not i else -1
            off=244*clamp(k+u-2) if n==29 else 0
            f.dot(x+direction*(249-off),622,c,75)
        f.text(960,315,'대결',47,WHITE)
        f.note('새 상대와 처음부터' if joined else '혼자 게임을 하던 중')
    elif n==30:
        f.text(420,278,'아래',49,G)
        f.text(943,278,'앞',49,G)
        f.text(1460,278,'주먹',49,Y)
        f.arrow(420,373,420,616,G)
        f.arrow(836,496,1076,496,G)
        pressed=(k==1 and u>=.352) or k==3 or (k==0 and u>=.64)
        f.dot(1460,483,R if k==1 and pressed else Y,94,not pressed)
        # Track a quarter turn from down to forward. Show where the failed attempt stopped.
        for j in range(25):
            a=pi*j/48
            f.dot(553+196*sin(a),455+196*cos(a),GRID,8)
        p=clamp(u*1.65) if k<2 else clamp(k+u-2)
        a=pi*.5*min(.58 if k==1 else 1,p)
        f.dot(553+196*sin(a),455+196*cos(a),R if k==1 else G,21)
        caption=['아래에서 앞으로','방향을 다 돌리기 전에 눌렀어요','앞까지 돌리고','이제 주먹을 눌러요'][k]
        f.text(973,748,caption,43,R if k==1 else Y)
        f.note('방향을 돌린 다음 공격 버튼을 누르는 흐름')
    else:
        f.text(960,249,'보이는 동작과 줄어드는 체력',47,WHITE)
        p=clamp((k+u)/1.5)
        for i in (-1,1):
            f.line(493,472+i*75,493+310*p,472+i*53,G,24)
            f.dot(493+310*p,472+i*53,Y,36)
        f.arrow(921,472,1071,472,M)
        f.line(1195,472,1686,472,GRID,52)
        f.line(1195,472,1686-238*clamp(k+u-2),472,R,52)
        f.note('위력을 상상해 본 뒤 결과와 비교해 보세요  ·  설명용 예시')


def extra(f,n,k,u):
    if n==32:
        for i,(label,count) in enumerate([('1부',9),('2부',9),('3부',7)]):
            x=400+560*i
            f.text(x,248,label,49,M)
            for m in range(count):f.dot(x+89*(m%3-1),363+88*(m//3),G,24)
        f.text(960,693,'총 25편' if k==0 else '추가 한 판   ·   펀치 아웃!!',55,Y)
        f.note('마지막에는 상대의 눈을 보세요')
    elif n==35:
        for j,x in enumerate([523,1397]):
            f.text(x,256,['선을 따라 보기','크기를 줄이기'][j],46,G)
            for dx in (-75,75):f.dot(x+dx,443,Y,28)
            f.dot(x,508+122*j,G,177-80*j,not j)
        f.note('가운데를 비우거나 머리 위로 보여 줍니다')
    else:
        for i,label in enumerate(['서둘러 피함','늦춰서 피함']):
            y=340+312*i
            a=min(.79,(k%2+u)/2)
            f.text(337,y,label,42,M)
            x=1596-965*clamp(a*1.3)
            f.line(627,y,1636,y,GRID,5)
            f.dot(x,y,R,34)
            avoid=sin(pi*clamp((a-.12-.42*i)/.47))
            f.dot(607,y-109*avoid,G,42)
            if a>.76 and not i:
                f.dot(613,y,Y,66,True)
                f.text(1100,y-83,'다시 돌아온 자리에서 맞음',37,R)
            if a>.76 and i:
                f.text(1100,y-83,'공격이 닿을 때는 피한 상태',37,G)
        f.note('공격이 닿을 때 내 위치를 확인해요')


def wrap_up(f,n,k,u):
    if n==38:
        for i,label in enumerate(['내가 본 곳','친구가 본 곳']):
            x=532+i*856
            f.text(x,244,label,47,WHITE)
            box(f,x,513,766,368,GRID)
            for j,c in enumerate((WHITE,G)):f.dot(x-204,433+j*154,c,29)
            f.dot(x+124,510,Y,44,True)
            if k>0:
                a,b=(x+124,510) if not i else (x-204,433)
                f.dot(a,b,G,82,True)
                f.arrow(a,b+154,a,b+90,G)
        f.note('화면을 멈추고 각자 보던 곳을 짚어 주세요')
        return
    for i,(label,target) in enumerate([('앞에서','적을 볼 시간'),('뒤에서','물러설 자리')]):
        x=537+843*i
        c=(Y,G)[i]
        f.text(x,301,label,53,c)
        f.arrow(x,408,x,546,c)
        f.text(x,667,target,58,WHITE)
    f.note('서로 자리를 바꿔 같은 장면을 다시 보세요')


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    count=2 if n==39 else 4
    starts=CUE_FRAMES.get(scene) or [round(i*span/count) for i in range(count)]
    t=round(progress*span)
    k=sum(t>=a for a in starts[1:])
    u=clamp((t-starts[k])/max(1,(starts+[span])[k+1]-starts[k]))
    tag='얌얌코딩  ·  유니티 실험' if n in SHOTS else '원리 도식'
    f=Frame(TITLES[n-1], '정리' if n==39 else tag)
    if n in SHOTS:recorded(f,n,k,t,u,grab)
    elif n in (3,4):memory(f,n,k,u)
    elif n<=9:sound(f,n,k,u)
    elif n<=12:shop(f,n,k,u)
    elif n<=16:controls(f,n,k,u)
    elif n==17:wide(f,k,u)
    elif n in (23,27):trade(f,n,k,u)
    elif n<=31:match(f,n,k,u)
    elif n<=36:extra(f,n,k,u)
    else:wrap_up(f,n,k,u)
    return f.im
