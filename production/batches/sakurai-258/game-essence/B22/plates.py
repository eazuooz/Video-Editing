"""GE22. Observation first, then an independent test of one rule."""
from PIL import ImageDraw
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': duration for i,duration in enumerate(
    [19,21,23,24,22,21,25,22,20,21,25,24,10],1)}
CUE_FRAMES = {}
HAMMER = (532,156,1432,1056)
GUN = (306,155,1426,995)
AMMO = (1460,829,1770,884)
LAND = (106,360,1814,736)
JUMPER = (935,364,1665,729)
BOW = (0,120,1920,1080)
COUNTER = (390,235,1600,895)
CLASH = (610,286,1450,846)


def audio_windows(scene):
    return ()


def cue(s,n,ratio):
    times = CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else REFERENCE_SECONDS[s]*ratio


def phase(t,s,n,ratio,span,offset=0.):
    start = max(0.,min(cue(s,n,ratio)+offset,REFERENCE_SECONDS[s]-span-1.))
    return t-start


def panels(f,grab,key,stamps,labels,crop,highlight=2):
    width = 544
    height = round(width*(crop[3]-crop[1])/(crop[2]-crop[0]))
    y = 461-height//2
    for i,(stamp,label) in enumerate(zip(stamps,labels)):
        x = 88+600*i
        c = (G,Y,R)[i] if i==highlight else WHITE
        f.pic(x,y,width,height,grab(key,stamp),crop)
        f.line(x,y+height,x+width,y+height,c if i==highlight else GRID,9)
        f.text(x+272,741,label,44,c)


def hunt(t,grab,slow=False):
    if slow:
        dt = phase(t,'05',2,.16,10.5,-1.25)
        moving = 0<=dt<10.5
        stamp = 6+.4*dt if moving else 6.
        compare = dt>=10.5
        title = '해머가 닿는 자리에서 얼마나 버틸까요?'
        tag = '0.4배속'
    else:
        dt = t
        moving = t<6.2
        stamp = 4.5+t if moving else 10.1
        compare = t>=max(7.2,cue('01',4,.56))
        title = '지금 한 대 더 때릴까요?'
        tag = '기본 속도'
    f = Frame(title,'몬스터 헌터 월드  ·  '+(tag if moving else '정지'))
    if compare:
        if slow:
            for i,(frame,label) in enumerate(((7.50,'해머가 닿는 거리'),(9.45,'뿔이 닿는 거리'))):
                x = 218+i*876
                f.pic(x,174,602,602,grab('hammer',frame),HAMMER)
                f.text(x+301,826,label,46,(G,R)[i])
            f.line(960,204,960,840,GRID,4)
        else:
            panels(f,grab,'hammer',(7.50,8.1,9.45),('한 번 더','타격','반격'),(532,200,1432,984))
            f.note('가까이 붙으면 서로의 공격이 모두 닿습니다')
        return f
    f.pic(198,180,680,680,grab('hammer',stamp),HAMMER)
    if stamp<8.5:
        f.text(1378,387,'이 거리에서',48,M)
        f.text(1378,502,'한 번 더 때릴까?',62,Y)
        f.text(1378,655,'계속 공격     /     뒤로 빠지기',39)
    else:
        f.text(1378,387,'몬스터의 반격',47,R)
        f.text(1378,531,'내게도 닿는 거리',59)
        f.line(1106,642,1650,642,R,7)
    return f


def launch(t,grab):
    dt = phase(t,'02',3,.42,3.4,-.2)
    if dt>=3.4:
        f = Frame('버튼을 누르는 쪽은 뭘 정했을까?', '유니티  ·  오른쪽 동작 분해')
        panels(f,grab,'jump',(3.3,4,4.8),('발판 끝에 접근','점프','착지'),JUMPER,0)
        f.note('어디에서 발을 뗄지 직접 고릅니다')
    else:
        f = Frame('점프할 순간을 누가 결정할까요?', '유니티  ·  '+('기본 속도' if dt>=0 else '출발 전'))
        f.text(516,252,'끝에서 자동 도약',49,G)
        f.text(1404,252,'버튼으로 점프',49,Y)
        f.pic(106,334,1708,376,grab('jump',1.9+max(dt,0)),LAND)
        f.note('출발점과 건널 거리는 같습니다')
    return f


def gap(t):
    f = Frame('뛸 수 있는 거리가 네 칸이라면?', '가상 규칙  ·  옆에서 본 도약')
    f.text(960,215,'두 발판의 간격은 세 칸입니다',42,M)
    for i,(start,caption,color) in enumerate(((-2,'두 칸 전',R),(-1,'한 칸 전',G))):
        if i==1 and t<cue('03',3,.38):
            break
        y=452+277*i
        x=798
        dx=143
        f.text(233,y-49,caption,49,color)
        f.line(x-3*dx,y,x,y,M,15)
        f.line(x+3*dx,y,x+5*dx,y,M,15)
        for k in range(-3,6):
            f.line(x+k*dx,y-14,x+k*dx,y+25,M if k<=0 or k>=3 else GRID,5)
        elapsed = t-(cue('03',3,.38) if i else 0)
        u = clamp(elapsed/2.6)
        def path(a):
            return (x+dx*(start+4*a),y-17-135*4*a*(1-a))
        f.dot(*path(0),Y,12,True)
        for k in range(1,round(64*u)+1):
            f.line(*path((k-1)/64),*path(k/64),color,6)
        f.dot(*path(u),color,15)
        if u>=1:
            if i==0:
                f.arrow(x+2*dx,y+8,x+2*dx,y+83,R)
            f.text(1658,y-46,'낙하' if i==0 else '착지',53,color)
    if t>=cue('03',4,.60):
        f.note('이 규칙에서는 발판을 벗어난 뒤엔 점프할 수 없어요')
    else:
        f.note('노란 고리에서 출발해 가로로 네 칸 이동합니다')
    return f


def run(t,grab):
    dt=phase(t,'04',3,.39,7.4,-2.)
    moving=0<=dt<7.4
    stamp=1.8+dt if moving else (1.8 if dt<0 else 8.9)
    f = Frame('끝에 먼저 닿으면 유리할까요?', '유니티  ·  '+('기본 속도' if moving else '정지'))
    raw = grab('dash',stamp).copy()
    # Preserve the lower platform while masking the earlier lesson's labels.
    clean = ImageDraw.Draw(raw)
    clean.rectangle((150,635,571,735),fill='black')
    clean.rectangle((1010,635,1650,735),fill='black')
    f.pic(91,262,1738,528,raw,(91,290,1829,818))
    for i,(speed,state) in enumerate((('빠르게', '낙하'),('천천히','정지'))):
        ready=stamp>=(225 if not i else 513)/60
        f.text((469,1266)[i],221,speed+('   →   '+state if ready else ''),48,(R,G)[i])
    f.text(960,842,'이번 규칙은 끝에서 속력이 낮을 때만 멈춰 줍니다',43)
    return f


def aim(t,grab):
    f = Frame('어디에서 활을 겨눌까요?', '호라이즌 제로 던  ·  '+('기본 속도' if t<4.1 else '정지'))
    stamp=16.3+t if t<4.1 else 18.
    f.pic(86,192,1240,620,grab('bow',stamp),BOW)
    f.text(1583,329,'거리가 멀 때',42,G)
    f.text(1583,422,'먼저 쏠 기회',51)
    if t>=cue('06',3,.35):
        f.dot(1045,385,Y,119,True)
        f.text(1583,607,'바위 뒤라면?',43,Y)
        f.text(1583,702,'시야도 좁아짐',46)
    return f


def ammo(t,grab):
    dt = phase(t,'07',2,.15,4,-.65)
    moving=0<=dt<4
    f = Frame('총인데 왜 이렇게 가까이 갈까요?', '몬스터 헌터 월드  ·  '+('기본 속도' if moving else '정지'))
    stamp = 3+dt if moving else 5.25
    f.pic(86,178,910,683,grab('gun',stamp),GUN)
    f.text(1437,247,'헤비보우건   ·   용격탄',48,Y)
    for i,(s,n) in enumerate(((5.25,3),(5.95,2))):
        if i and dt<2.95:
            continue
        y=370+235*i
        f.pic(1055,y,434,77,grab('gun',s),AMMO)
        f.text(1670,y+38,('전   ' if i==0 else '후   ')+str(n)+'발',51,(G,R)[i])
    if dt>=2.95:
        f.text(1437,797,'다시 쏘려면 재장전',43)
    return f



def evade(t,grab):
    dt = phase(t,'08',2,.22,2.9,-.35)
    slow = phase(t,'08',3,.42,7)
    if slow>=7:
        f = Frame('구르는 동안 바뀌는 자세', '호라이즌 제로 던  ·  동작 분해')
        panels(f,grab,'bow',(2.1,3.1,3.75),('조준','구르기','자세 회복'),(0,218,1220,1031),1)
        f.note('조준 자세를 풀고 공격을 피할 기회를 얻습니다')
    else:
        if slow>=0:
            stamp,tag=2.1+slow*.25,'0.25배속'
        elif 0<=dt<2.9:
            stamp,tag=1.6+dt,'기본 속도'
        else:
            stamp,tag=(2.1 if dt<0 else 3.75),'정지'
        f = Frame('피하는 동안 활은 어떻게 될까요?', '호라이즌 제로 던  ·  '+tag)
        f.pic(275,171,1370,685,grab('bow',stamp),BOW)
    return f


def clash(t,grab):
    dt = phase(t,'09',2,.19,2.,-.12)
    slow = phase(t,'09',4,.56,6.,-.2)
    if slow>=6:
        return three_hits(grab,2)
    if slow>=0:
        stamp,tag=4.9+slow*.2,'0.2배속'
    elif 0<=dt<2:
        stamp,tag=4.55+dt,'기본 속도'
    else:
        stamp,tag=(4.9 if dt<0 else 5.56),'정지'
    f = Frame('노란빛이 보였나요?', '메트로이드 드레드  ·  '+tag)
    f.pic(86,183,1210,660,grab('counter',stamp),COUNTER)
    f.text(1568,333,'멜레이 카운터',48,Y)
    f.text(1568,416,'Melee Counter',38,M)
    label = '접근' if stamp<5.12 else ('신호' if stamp<5.36 else ('반격' if stamp<5.79 else '후속 공격'))
    f.text(1568,638,label,68,G)
    if slow>=0 and 5.14<=stamp<5.33:
        f.dot(740,497,Y,146,True)
    return f


def three_hits(grab,i):
    f = Frame('기다렸다가 받아치는 이유', '메트로이드 드레드  ·  동작 분해')
    panels(f,grab,'counter',(5.25,5.56,5.82),('신호','반격','후속 공격'),CLASH,i)
    f.note(('적이 공격 직전에 내는 빛을 봅니다','너무 늦으면 공격이 먼저 닿습니다','받아친 직후 공격할 기회가 생깁니다')[i])
    return f


def cover(f,enemies):
    # The stone separates the line of sight until the player leaves cover.
    for i,(enemy,show,label) in enumerate(enemies):
        left=113+872*i
        center=left+409
        f.text(center,225,label,44,(G,Y)[i])
        f.line(left+119,525,left+727,525,GRID,7)
        f.d.rounded_rectangle((left+245,411,left+377,626),24,fill='#52615D')
        f.text(left+311,520,'바위',37)
        xx=left+(424 if show else 137)
        if show:
            f.arrow(xx+41,525,left+enemy-50,525,Y)
        else:
            f.line(xx+41,525,left+227,525,G,7)
            f.line(left+390,525,left+enemy-51,525,R,7)
        f.dot(xx,525,G,32)
        f.dot(left+enemy,525,R,37)
        f.text(xx,641,'나',42,G)
        f.text(left+enemy,641,'적',42,R)
        if i==0:
            f.line(960,220,960,740,GRID,4)


def hidden(t,grab):
    if t<max(3.2,cue('11',3,.33)):
        f=Frame('저 바위 뒤에 숨는다면?', '호라이즌 제로 던  ·  지형 관찰')
        f.pic(357,175,1206,603,grab('bow',23.2+t if t<3.2 else 25.93),BOW)
        if t>=3.2:
            f.dot(1035,414,Y,170,True)
        f.note('이 지형을 바탕으로 숨기 규칙을 만들어 볼게요')
    else:
        f=Frame('언제 모습을 드러낼까요?', '가상 규칙  ·  위에서 본 길')
        appear=t>=cue('11',5,.66)
        cover(f,((724,False,'숨어서 기다리기'),(620,appear,'옆으로 나오기' if appear else '적이 가까워질 때')))
        f.note('한 발에 맞힐 거리  ·  나도 바로 들킬 위험' if appear else '숨은 동안은 서로 공격할 수 없습니다')
    return f


def arrows(t):
    f = Frame('화살이 한 발뿐이라면?', '가상 규칙  ·  관찰 실험')
    cover(f,((760,True,'멀리서 쏘기'),(588,True,'가까이서 쏘기')))
    f.text(522,730,'빗나가면 기회를 잃는다',41)
    f.text(1395,730,'도망칠 틈이 줄어든다',41)
    if t>=cue('12',4,.60):
        f.note('화살을 두 발로 늘리면 어느 거리에서 나올까요?' if t>=cue('12',5,.82)
               else '바위 밖으로 나온 순간의 거리를 재 보세요')
    return f


def recap(t,grab):
    f=Frame('버튼을 누르기 직전의 선택', '오늘의 정리')
    f.text(502,233,'끝까지 가서 뛴다',48,G)
    f.text(1394,233,'가까이 붙어서 때린다',48,Y)
    f.pic(137,309,730,365,grab('jump',4),JUMPER)
    f.pic(1079,274,630,420,grab('hammer',7.5),(532,270,1432,870))
    f.line(960,225,960,712,GRID,4)
    f.text(502,738,'멀리 닿지만 떨어질 수 있다',41)
    f.text(1394,738,'나도 공격을 받을 수 있다',41)
    if t>=cue('13',2,.53):
        f.note('얻는 것과 잃을 것을 함께 보여 주세요')
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene=='03':
        return gap(t).im
    if scene=='05':
        return hunt(t,grab,True).im
    if scene=='10':
        stage = 0 if t<cue('10',2,.25) else (1 if t<cue('10',4,.62) else 2)
        return three_hits(grab,stage).im
    if scene=='12':
        return arrows(t).im
    shots={'01':hunt,'02':launch,'04':run,'06':aim,'07':ammo,
           '08':evade,'09':clash,'11':hidden,'13':recap}
    return shots[scene](t,grab).im
