"""GE09. Read the payoff, then look back at how it was earned."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [18,26,20,17,22,21,21,20,21,23,25,10],1)}
CUE_FRAMES = {}
VIOLET = '#c7a9ff'
INK = '#182635'
PLAY = {
    '02': ('cells',18.5,26.45,1,0.),
    '03': ('gate',2.6,13.8,2,.24),
    '04': ('gate',18.,23.9,3,.34),
    '05': ('cup',17.35,20.65,1,0.),
    '09': ('salmon',67.,76.3,3,.36),
    '11': ('cells',26.88,30.5,4,.52),
}


def cue(s,n,ratio):
    times=CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else ratio*REFERENCE_SECONDS[s]


def lead(s):
    _,a,b,n,ratio=PLAY[s]
    # 69.85 is the first checked, fully readable 20/20 frame after the flash.
    onset=cue(s,4,.49)-2.85 if s=='09' else cue(s,n,ratio)
    return max(0.,min(onset,REFERENCE_SECONDS[s]-(b-a)-1))


def audio_windows(s):
    if s not in PLAY or PLAY[s][0]=='gate':
        return ()
    media,a,b,*_=PLAY[s]
    t,full=lead(s),REFERENCE_SECONDS[s]
    return ((media,t/full,(t+b-a)/full,a,b),)


def clock(s,t,before,after):
    _,a,b,*_=PLAY[s]
    elapsed=t-lead(s)
    if elapsed<0:
        return before,'관찰'
    if a+elapsed<b-1e-6:
        return a+elapsed,'기본 속도'
    return after,'정지'


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,c,r,True)


def box(f,x,y,w,h,c):
    f.d.rectangle((x,y,x+w,y+h),fill=c)


def outline(f,x,y,w,h,c):
    f.d.rectangle((x-3,y-3,x+w+3,y+h+3),outline=BG,width=12)
    f.d.rectangle((x,y,x+w,y+h),outline=c,width=6)


def shot(f,raw,x=88,y=193,w=1056):
    f.pic(x,y,w,round(w*9/16),raw,(0,0,1920,1080))


def door(f,grab,sec,x,y,w):
    # Only one playthrough. Cut away the old save-state comparison and labels.
    f.pic(x,y,w,round(w*464/624),grab('gate',sec),(255,319,879,783))


def gem(f,x,y,r=21):
    f.d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=G)


def lamp(f,x,y,on):
    f.d.arc((x-16,y-54,x+16,y-16),180,360,fill=M,width=5)
    f.d.rectangle((x-26,y-33,x+26,y+29),fill=Y if on else INK,outline=M,width=5)
    f.line(x-35,y+31,x+35,y+31,M,8)


def upgrades(t,grab):
    f=Frame('두 쪽 모두 15%라면 무엇을 고를까요?', '데드 셀  ·  정지')
    raw=grab('cells',27)
    f.pic(394,215,1132,402,raw,(394,28,1526,430))
    if t>=cue('01',2,.18):
        for x,c,label in ((418,R,'Brutality'),(981,VIOLET,'Tactics')):
            f.line(x,632,x+523,632,c,7)
            f.text(x+261,688,label,45,c)
    if t>=cue('01',4,.56):
        outline(f,403,419,539,129,R)
        outline(f,965,419,550,129,VIOLET)
    f.note('무엇을 들고 있는지에 따라 쓸모가 달라집니다' if t>=cue('01',5,.78)
           else '피해량을 올려 주는 두 선택지입니다')
    return f


def motives(t,grab):
    f=Frame('적 한 마리까지 더 잡고 싶은 이유', '데드 셀  ·  보상의 예')
    sec,tag=clock('02',t,24.25,26.5)
    if tag=='기본 속도' or t<cue('02',4,.44):
        shot(f,grab('cells',sec))
        f.text(1221,283,tag,39,G,'l')
        f.text(1221,425,'앞으로 이동',46,WHITE,'l')
        f.text(1221,544,'새로운 대상 발견',46,Y,'l')
        f.note('더 멀리 갈 수 있게 되는 것 자체도 보상입니다')
    else:
        f.pic(99,278,657,428,grab('cells',24.25),(1072,266,1729,694))
        f.text(424,221,'다가갈 이유',44,Y)
        for i,(a,b) in enumerate((('점수','기록 갱신'),('돈','무기 구매'),('경험치','레벨 상승'),('기술','다른 전투 방식'))):
            if i and t<cue('02',5 if i<3 else 6,.64 if i<3 else .82):
                continue
            y=268+144*i
            f.text(854,y,a,42,G,'l')
            f.arrow(1054,y,1215,y,M)
            f.text(1280,y,b,44,WHITE,'l')
        f.note('설계 예시   ·   다음에 할 수 있는 일이 달라집니다')
    return f


def pickup(t,grab):
    f=Frame('보상을 쓰고 나면 무엇이 달라질까?','Unity  ·  열쇠와 문')
    sec,tag=clock('03',t,2.6,14.1)
    door(f,grab,sec,106,204,624)
    # The state variable hasKey flips at local seconds 6 and 10.
    state=int(sec>=6)+int(sec>=10)
    f.text(417,726,tag,38,M)
    if sec==2.6:
        ring(f,305,606,79)
    for i,(text,held) in enumerate((('문 앞에 도착',0),('열쇠 획득',1),('열쇠를 써서 열기',0))):
        y=269+i*173
        c=Y if i==state else G if i<state else GRID
        if i:
            f.line(868,y-153,868,y-20,c,5)
        f.dot(868,y,c,17)
        f.text(933,y,text,48,WHITE if i<=state else M,'l')
        if i<=state:
            f.text(1780,y,f'보유 {held}개',42,c,'r')
    f.note(('문이 닫혀 있습니다','손에 열쇠가 하나 생겼습니다','열쇠를 쓰면 문이 열립니다')[state])
    return f


def after(t,grab):
    f=Frame('둘 다 열쇠가 없는데 다른 점은?', 'Unity  ·  사용 전후')
    sec,tag=clock('04',t,14.1,20.6)
    for i,(stamp,text) in enumerate(((2.6,'처음  ·  0개'),(sec,'통과 직전  ·  0개' if tag=='정지' else '사용 후  ·  0개'))):
        x=176+944*i
        f.text(x+312,222,text,45,(Y,G)[i])
        door(f,grab,stamp,x,285,624)
    f.arrow(857,516,1063,516,M)
    f.note('쓰고 나서 남은 것은 지나갈 수 있는 길입니다' if tag=='정지' else
           '왼쪽은 문을 열기 전, 오른쪽은 열쇠를 쓴 다음입니다')
    return f


def shop(t,grab):
    f=Frame('동전을 보여 줄 때 쓰임새까지', '컵헤드  ·  튜토리얼')
    if t>=cue('05',4,.61):
        f.text(448,232,'상상을 하나 더 해 볼게요',42,Y)
        f.pic(133,303,630,441,grab('cup',18.6),(1015,237,1645,678))
        f.text(1023,328,'동전이 두 배로 늘어도',48,WHITE,'l')
        for x in (1088,1193):
            f.dot(x,463,Y,40)
            f.line(x,440,x,486,BG,8)
        f.text(1023,606,'갖고 싶은 물건이 없다면?',51,G,'l')
        f.note('동전이 얼마나 많은지보다 어디에 쓸지가 먼저 보입니다')
    else:
        sec,tag=clock('05',t,18.6,20.4)
        shot(f,grab('cup',sec))
        f.text(1220,269,tag,37,G,'l')
        f.pic(1218,341,568,152,grab('cup',19.08),(978,246,1546,398))
        f.text(1220,579,'동전을 모으면',44,Y,'l')
        f.text(1220,669,'상점에서 구매 가능',44,WHITE,'l')
        f.note('동전 바로 위에 적혀 있던 안내입니다')
    return f


def cave(t):
    f=Frame('돌 세 개가 반가워지는 순간','설계 예시  ·  동굴')
    light=clamp((t-cue('06',4,.58))/1.25)
    for i in range(3):
        if t>=cue('06',2,.22)+.32*i:
            gem(f,190+i*76,268,30)
    f.text(457,268,'빛나는 돌 3개',42,G,'l')
    if light>0:
        f.arrow(733,268,953,268,M)
        lamp(f,1033,268,True)
        f.text(1111,264,'등불 제작',42,Y,'l')
    box(f,126,400,1668,351,'#0e1c23')
    f.d.polygon([(126,401),(400,401),(465,516),(545,401),(704,401),
                 (766,472),(831,401),(1142,401),(1190,447),(1241,401),
                 (1443,401),(1550,526),(1610,401),(1794,401),(1794,372),(126,372)],fill=BG)
    box(f,126,641,581,110,GRID)
    f.line(126,641,707,641,M,6)
    if light:
        right=692+1057*light
        f.d.polygon([(689,561),(right,411),(right,711)],fill='#57482a')
        if light>.43:
            f.line(1132,598,1132+471*clamp((light-.43)/.57),598,Y,10)
            f.text(1326,525,'건너편 발판',40,WHITE)
    f.dot(569,580,G,41)
    if light:
        lamp(f,656,564,True)
    elif t>=cue('06',3,.4):
        f.text(1353,564,'?',96,M)
    f.note('등불을 들면 다음 발판이 보입니다' if light else '지금 필요한 것은 건너편을 볼 방법입니다')
    return f

def route(t):
    f=Frame('같은 동굴을 밝히는 세 가지 보상','설계 예시  ·  같은 목표')
    f.text(183,220,'받는 것',37,M,'l')
    f.text(792,220,'할 수 있는 일',37,M,'l')
    f.text(1530,220,'달라지는 경험',37,M,'l')
    for i,(label,action,why) in enumerate((('재료','등불 만들기','직접 완성'),('동전','장비 고르기','내 취향대로'),('동료','함께 길 밝히기','새 인물 조작'))):
        if i and t<cue('07',i+2,.37 if i==1 else .6):
            continue
        y=350+i*170
        if i==0:
            gem(f,159,y,31)
        elif i==1:
            f.dot(159,y,Y,32)
            f.line(159,y-17,159,y+17,BG,6)
        else:
            f.dot(148,y,G,25)
            f.dot(187,y-18,Y,19)
        f.text(242,y,label,48,WHITE,'l')
        f.arrow(457,y,684,y,M)
        f.text(764,y,action,48,G,'l')
        f.arrow(1130,y,1355,y,M)
        f.text(1450,y,why,48,Y,'l')
    f.note('무엇을 해 보는 게 즐거울지에 따라 주는 방식도 달라집니다')
    return f


def chores(t):
    f=Frame('다음 방에서도 또 모아야 한다면?','설계 예시  ·  반복')
    start=cue('08',2,.25)
    for i in range(3):
        x=386+570*i
        if i and t<start+(i-1)*1.18:
            continue
        f.text(x,288,f'{i+1}번째 방',46,M)
        for j in range(3):
            gem(f,x-105+j*105,453,36)
        if i:
            f.arrow(x-361,453,x-212,453,GRID,8)
        f.text(x,615,('저 너머엔 뭘까?','다시 세 개','또 세 개')[i],42,G if i==0 else R)
    if t>=cue('08',4,.64):
        f.note('모으는 일은 같아도 숫자가 바뀌는 순간의 의미는 다를 수 있습니다')
    else:
        f.note('동굴을 탐험하다가 어느새 돌의 개수만 세고 있습니다')
    return f


def eggs(t,grab):
    f=Frame('황금 연어알 한 개가 바꾸는 것','스플래툰 3  ·  새먼 런')
    sec,tag=clock('09',t,68,70)
    raw=grab('salmon',sec)
    shot(f,raw)
    f.text(1223,247,'목표 한 개 전' if tag=='정지' else '팀 전체 납품 현황',42,Y,'l')
    f.pic(1223,315,514,169,grab('salmon',68) if tag=='정지' else raw,(0,0,514,169))
    if tag=='정지':
        f.pic(1223,557,514,169,grab('salmon',70),(0,0,514,169))
        f.text(1223,519,'목표를 채운 직후',33,M,'l')
        f.note('스무 개를 채운 뒤에도 시간이 46초 남았습니다')
    else:
        f.text(1223,567,tag,36,M,'l')
        if sec<69.35:
            f.text(1223,668,'한 개 더 필요',47,G,'l')
        elif sec>=69.85:
            f.text(1223,668,'목표 달성',47,G,'l')
        f.note('현재 납품 수와 목표 수가 왼쪽 위에 있습니다')
    return f


def spirits(t):
    f=Frame('처음부터 전부 가지고 있었다면?','슈퍼 스매시브라더스 얼티밋  ·  스피릿')
    f.text(116,246,'배틀에서 얻을 때',43,Y,'l')
    for j,label in enumerate(('배틀 승리','스피릿 획득','장착','점프 강화')):
        if j>1 and t<cue('10',3,.38):
            continue
        x=294+446*j
        if j:
            f.arrow(x-296,369,x-166,369,M)
        f.text(x,369,label,45,G if j else WHITE)
    f.line(105,475,1815,475,GRID,4)
    if t>=cue('10',4,.58):
        f.text(116,563,'모두 주고 시작한다면',43,Y,'l')
        for j,label in enumerate(('전체 보유','바로 장착','점프 강화')):
            x=740+446*j
            if j:
                f.arrow(x-296,669,x-166,669,M)
            f.text(x,669,label,45,WHITE)
    f.note('처음부터 조합할 자유와 직접 이겨서 얻은 기쁨을 비교해 보세요')
    return f


def result_crop(f,grab,x,y):
    f.pic(x,y,563,144,grab('cells',27.7),(676,162,1239,306))


def decision(t,grab):
    f=Frame('같은 15%가 달라 보이는 순간','데드 셀  ·  선택 확인')
    sec,tag=clock('11',t,27,27.7)
    if tag=='관찰':
        raw=grab('cells',sec)
        shot(f,raw)
        outline(f,294,662,97,74,R)
        f.pic(1220,298,558,175,raw,(21,811,579,986))
        outline(f,1568,339,191,120,R)
        f.text(1210,558,'장비의 빨간 테두리',44,R,'l')
        if t>=cue('11',3,.34):
            f.text(1210,676,'해당 색의 장비 강화',42,G,'l')
        f.note('표시된 장비와 같은 색의 피해량 항목을 보세요')
    elif tag=='기본 속도':
        shot(f,grab('cells',sec))
        f.text(1219,358,'기본 속도',41,G,'l')
        if sec>=27.6:
            f.text(1219,514,'빨간 쪽 선택',49,R,'l')
        f.note('선택을 확정하고 다시 움직입니다')
    else:
        result_crop(f,grab,163,301)
        f.text(442,552,'Brutality 증가',47,R)
        for i,(stamp,title) in enumerate(((27,'선택 전'),(27.7,'선택 후'))):
            x=965+i*451
            f.text(x+153,258,title,42,M)
            f.pic(x,322,308,265,grab('cells',stamp),(0,815,308,1080))
            f.text(x+153,658,'첫 수치  '+str(i+1),41,R)
        f.arrow(766,430,888,430,G)
        f.note('이 장면에서 선택한 강화가 어떤 장비에 쓰이는지 보세요')
    return f


def recap(grab):
    f=Frame('보상을 정하기 전에 그릴 장면','오늘의 정리')
    door(f,grab,14.1,174,230,624)
    f.text(486,766,'열쇠를 쓴 뒤 열린 길',47,G)
    result_crop(f,grab,1141,288)
    f.pic(1140,478,558,175,grab('cells',27.7),(21,811,579,986))
    f.text(1417,766,'강화를 고른 뒤 쓸 장비',47,Y)
    f.line(957,201,957,760,GRID,4)
    f.text(960,848,'쓰고 난 뒤에 하고 싶은 일이 생기나요?',40)
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene=='12':
        return recap(grab).im
    if scene in ('06','07','08','10'):
        return {'06':cave,'07':route,'08':chores,'10':spirits}[scene](t).im
    return {'01':upgrades,'02':motives,'03':pickup,'04':after,'05':shop,
            '09':eggs,'11':decision}[scene](t,grab).im
