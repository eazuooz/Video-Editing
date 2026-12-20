"""GE12. Separate measurable responses, interpretation and the next choice."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{i:02d}': sec for i, sec in enumerate(
    [18,23,22,24,22,23,19,25,24,22,26,10],1)}
CUE_FRAMES = {}
LILAC = '#cbb4ff'
FULL = (0,0,1920,1080)
# The FPS capture only supplies sound for normal-speed, continuous gameplay.
PLAY = {'01': (3.55,8.85), '05': (.2,10.65), '09': (12.65,19.55)}


def cue(s,n,ratio):
    starts = CUE_FRAMES.get(s,())
    return starts[n-1]/60 if len(starts)>=n else ratio*REFERENCE_SECONDS[s]


def lead(s):
    a,b = PLAY[s]
    at = {'01':0., '05':cue('05',2,.17)-.8, '09':cue('09',3,.43)-.55}[s]
    return max(0.,min(at,REFERENCE_SECONDS[s]-(b-a)-1))


def audio_windows(s):
    if s not in ('01','09'):
        return ()
    a,b = PLAY[s]
    at,full = lead(s),REFERENCE_SECONDS[s]
    return (('ops',at/full,(at+b-a)/full,a,b),)


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+6,True)
    f.dot(x,y,c,r,True)


def score(t,grab):
    elapsed = t-lead('01')
    moving = elapsed<5.3
    stamp = 3.55+elapsed if moving else 7.8
    frame = Frame('백 점을 얻고 어디를 보나요?', '블랙 옵스 7  ·  '+('기본 속도' if moving else '정지'))
    frame.pic(86,192,1088,612,grab('ops',stamp),FULL)
    frame.text(1515,265,'교전 결과',43,M)
    if stamp>=3.9:
        frame.pic(1250,331,530,132,grab('ops',4.55),(870,425,1400,557))
        frame.text(1515,526,'상대 처치   +100',49,Y)
    if not moving:
        ring(frame,630,498,52)
        frame.arrow(1515,582,1515,654,G)
        frame.text(1515,735,'다시 창고 안을 본다',44,G)
    return frame


def face(t):
    f = Frame('표정의 작은 변화도 기록할 수 있어요','나이트파이어 실험  ·  측정 부위')
    f.text(475,222,'젊은 성인 36명',47,G)
    f.d.ellipse((261,301,689,744),outline=M,width=7)
    for x in (395,555):
        f.dot(x,512,WHITE,13)
        f.line(x-36,465,x+36,465,M,7)
    f.line(409,629,541,629,M,7)
    f.line(475,521,453,572,M,6)
    f.line(453,572,487,572,M,6)
    if t>=cue('02',3,.42):
        for x,y,label,c in ((541,629,'입꼬리',G),(604,512,'눈가',G),(475,465,'미간',LILAC)):
            dy = y-45 if x==475 else y
            f.line(x,y,751,dy,c,4)
            f.dot(x,y,c,13)
            f.text(782,dy,label,39,c,'l')
    f.line(957,221,957,765,GRID,4)
    f.text(1401,250,'007  나이트파이어',50)
    if t>=cue('02',4,.67):
        f.text(1401,396,'얼굴 근전도',50,G)
        f.text(1401,472,'표정 근육의 전기 신호',39)
    if t>=cue('02',5,.82):
        f.text(1401,601,'피부 전도 수준',50,Y)
        f.text(1401,677,'땀에 따라 달라지는 값',39)
    f.text(960,833,'Ravaja 외  ·  Emotion  ·  2008',34,M)
    return f


def findings(t):
    f = Frame('피부 반응은 같고 얼굴 반응은 다릅니다','실험 결과  ·  변화 방향')
    f.text(1030,232,'상대 캐릭터',46)
    f.text(1573,232,'내 캐릭터',46)
    f.text(1302,303,'부상 또는 사망 때',37,M)
    f.line(94,356,1826,356,GRID,3)
    for y,label,when,values in ((432,'피부 전도 수준',2,[1,1]),(568,'입꼬리와 눈가 근전도',4,[-1,1]),
                                (701,'미간 근전도',5,[0,-1])):
        if t<cue('03',when,{2:.26,4:.5,5:.73}[when]):
            continue
        f.text(139,y,label,44,WHITE,'l')
        for x,v in zip((1030,1573),values):
            if not v:
                f.text(x,y,'초록에 미기재',33,M)
                continue
            c = G if v>0 else Y
            f.arrow(x-94,y+29*v,x-94,y-29*v,c,8)
            f.text(x+32,y,'증가' if v==1 else '감소',49,c)
    if t>=cue('03',6,.85):
        f.note('연구진의 해석   ·   내 캐릭터가 당할 때 긍정적인 감정도 생길 수 있다')
    return f


def finish(t):
    f = Frame('이등이 아쉬워도 한숨 돌리는 순간','해석  ·  달리기 비유')
    at = max(.2,cue('04',2,.19))
    done = max(at+.5,cue('04',3,.43))
    p = clamp((t-at)/(done-at))
    for y in (300,467,634):
        f.line(112,y,1804,y,GRID,5)
    for y in range(301,619,40):
        f.line(1330,y,1330,y+20,WHITE,8)
    f.text(1330,234,'결승선',43)
    for y,initial,end,c,name in ((385,1070,1620,G,'상대'),(551,1025,1520,Y,'나')):
        x = round(initial+(end-initial)*p)
        f.text(225,y,name,48,c)
        f.line(397,y,x,y,c,7)
        f.dot(x,y,c,23)
        if x>1330:
            f.text(x+92,y,'1위' if y==385 else '2위',40,c)
    if t>=cue('04',5,.75):
        for i,(label,c) in enumerate((('캐릭터와의 거리',G),('복귀 시간',Y),('남은 목표',LILAC))):
            f.text(390+570*i,771,label,48,c)
            if i<2:
                f.arrow(612+570*i,771,712+570*i,771,M)
    else:
        f.note('결과를 기다리는 부담과 결과에 대한 아쉬움은 다를 수 있어요')
    return f


def names(t,grab):
    dt = t-lead('05')
    a,b = PLAY['05']
    scene = '전장' if dt<1 else ('시야가 기운다' if dt<2.5 else ('이름과 두 연도' if dt<6.05 else '다른 병사의 시야'))
    moving = 0<=dt<b-a
    f = Frame('병사가 쓰러진 자리에 남는 것','배틀필드 1  ·  '+('기본 속도' if moving else '정지'))
    if dt<b-a:
        f.pic(88,181,1168,657,grab('front',a+max(0,dt)),FULL)
        f.text(1544,365,'첫 임무',41,M)
        f.text(1544,452,'Storm of Steel',46,G)
        f.line(1310,530,1778,530,GRID,4)
        f.text(1544,629,scene,45,Y)
    else:
        for n,(at,label,c) in enumerate(((4.6,'한 병사의 이름과 생몰 연도',Y),(8.75,'다른 병사의 시야',G))):
            x = 86+904*n
            f.pic(x,212,844,475,grab('front',at),FULL)
            f.text(x+422,774,label,42,c)
    return f


def count(t,grab):
    f = Frame('그 자리에 대기 시간만 뜬다면?','실황과 가상 문구 비교')
    f.text(508,223,'실황  ·  배틀필드 1',43,M)
    f.pic(86,279,844,475,grab('front',4.6),FULL)
    f.text(1423,223,'가상 설계  ·  복귀 대기',43,Y)
    f.d.rectangle((1001,279,1845,540),fill='#020503')
    from_three = t-cue('06',2,.19)
    seconds = 3-max(0,int(from_three))
    if from_three<3:
        f.text(1423,404,'복귀까지  '+str(seconds)+'초',60,Y)
    else:
        f.text(1423,404,'다시 움직일 차례',52,G)
    if t>=cue('06',3,.40):
        f.text(1240,645,'경기 계속',43,G)
        f.text(1240,727,'팀원 확인',39)
    if t>=cue('06',4,.62):
        f.line(1424,610,1424,750,GRID,4)
        f.text(1610,645,'한 판 종료',43,Y)
        f.text(1610,727,'재대결 선택',39)
    return f


def controls(t,grab,slow):
    # Visible picture and accepted command are distinct events in the Unity log.
    if slow:
        index = min(180,int(round(t*60))//3)
        rate = '1/3배속' if index<180 else '정지'
    else:
        at = min(cue('07',2,.24)+.8,REFERENCE_SECONDS['07']-5.)
        tick = round((t-at)*60)
        index = 60 if tick>=180 else max(0,tick)
        rate = '시작 자세' if tick<0 else ('기본 속도' if tick<180 else '1초 뒤 정지')
    f = Frame('화면이 돌아온 순간부터 재 봅시다','유니티  ·  입력 실험  ·  '+rate)
    for col,(start,unlock,c) in enumerate(((384,90,Y),(816,9,G))):
        x = 85+905*col
        f.text(x+423,224,('왼쪽' if col==0 else '오른쪽')+'   ·   이동 명령 유지',41,c)
        f.pic(x,282,846,352,grab('gate',(start+index)/60),(345,314,1191,666))
        # Mark fixed initial foot position without redrawing either character.
        f.line(x+216,596,x+216,633,Y,6)
        f.line(x+188,616,x+245,616,Y,6)
        f.line(x,660,x+846,660,GRID,8)
        f.line(x,660,x+round(846*min(index,unlock)/90),660,c,8)
        f.line(x+round(846*unlock/90),640,x+round(846*unlock/90),678,c,6)
        if index<unlock:
            label = '입력 대기'
        elif slow:
            label = f'{unlock}프레임   ·   {unlock/60:.2f}초 뒤 수락'
        else:
            label = '이동 허용'
        f.text(x+423,735,label,49,c)
    if slow:
        f.note(f'화면 복구 후 {index}프레임   ·   1초에 60프레임')
    else:
        f.note('노란 표시는 처음 서 있던 자리입니다')
    return f


def objective(t,grab):
    start,end = PLAY['09']
    dt = t-lead('09')
    moving = 0<=dt<end-start
    stamp = start+dt if moving else (4.55 if dt<0 else 19.4)
    f = Frame('한 명을 제압해도 남아 있는 일','블랙 옵스 7  ·  '+('기본 속도' if moving else '정지'))
    f.pic(86,194,1088,612,grab('ops',stamp),FULL)
    f.text(1514,248,'오버로드',52,Y)
    f.text(1514,347,'장치를 상대 구역으로',42)
    if dt>=.87:
        f.pic(1298,408,432,116,grab('ops',13.55),(744,207,1176,323))
        f.text(1514,582,'장치 확보',45,G)
        if dt>=6.1:
            f.arrow(1514,627,1514,687,M)
            f.text(1514,767,'운반 중 피격',45,R)
    return f


def idea(t,grab):
    f = Frame('만약 여기서 탈락했다면?','가상의 패배 회고  ·  블랙 옵스 7')
    if t<cue('10',3,.39):
        f.pic(86,194,1088,612,grab('ops',19.4),FULL)
        if t>=cue('10',2,.16):
            f.text(1515,450,'실패',75,R)
            f.text(1515,573,'어디가 아쉬웠죠?',43)
        return f
    for i,(stamp,label) in enumerate(((13.55,'장치를 손에 넣은 순간'),(19.4,'통로 안에서 피격'))):
        x = 86+i*904
        f.text(x+422,221,label,43,G if not i else Y)
        f.pic(x,282,844,475,grab('ops',stamp),FULL)
    if t>=cue('10',4,.61):
        ring(f,269,501,129,G)
    if t>=cue('10',5,.72):
        f.note('다음 판에는 함께 들어가는 시간을 맞춰 볼까?')
    return f


def test(t,grab):
    f = Frame('다시 하기 직전의 첫마디를 들어 보세요','플레이 테스트  ·  예상 반응')
    f.pic(86,210,842,351,grab('gate',7.4),(345,314,1187,665))
    f.pic(994,210,842,351,grab('ops',17.15),(36,247,1436,831))
    for i,(n,r,quote,action,c) in enumerate(((3,.28,'왜 안 움직여?', '입력 복귀 시각 확인',Y),
                                             (4,.49,'이번엔 같이 가 볼까?', '다음 수를 고를 기회',G))):
        if t>=cue('11',n,r):
            x = 507+i*908
            f.text(x,629,quote,48,c)
            f.arrow(x,681,x,738,M)
            f.text(x,804,action,45)
    return f


def recap(grab):
    f = Frame('패배 뒤에 남길 것','오늘의 정리')
    for i,(key,stamp,clip,label,c) in enumerate((
            ('ops',7.8,(470,172,1600,989),'남은 목표',Y),
            ('ops',17.15,(0,151,1176,1001),'다음에 해 볼 일',G),
            ('gate',16.6,(502,315,1048,710),'제때 돌아오는 조작',LILAC))):
        x = 86+600*i
        f.pic(x,224,546,395,grab(key,stamp),clip)
        f.text(x+273,705,label,44,c)
    f.note('한숨 돌린 뒤에 또 한 판 해 보고 싶은가요?')
    return f


def render(scene,progress,grab):
    full = REFERENCE_SECONDS[scene]
    t = min(round(full*progress*60)/60,full-1/60)
    if scene in ('02','03','04'):
        return {'02':face,'03':findings,'04':finish}[scene](t).im
    if scene in ('07','08'):
        return controls(t,grab,scene=='08').im
    if scene=='12':
        return recap(grab).im
    return {'01':score,'05':names,'06':count,'09':objective,'10':idea,'11':test}[scene](t,grab).im
