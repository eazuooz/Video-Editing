"""TM02. Trace a punch from the first brief to the next round of tests."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [19,24,24,22,24,22,23,22,23,24,23,22,23,24,25,25,23,23,23,23,23,23,10],1)}
CUE_FRAMES = {}
SOLO_AUDIO_SCENES = ('11',)
FULL = (0,0,1920,1080)
LEFT = (210,335,730,755)
RIGHT = (1120,335,1640,755)


def cue(s,n):
    times=CUE_FRAMES.get(s,())
    if len(times)>=n:
        return times[n-1]/60
    return REFERENCE_SECONDS[s]*(n-1)/5


def since(s,t,n,length,shift=0.):
    return t-max(0.,min(cue(s,n)+shift,REFERENCE_SECONDS[s]-length-.75))


def audio_windows(scene):
    if scene=='11':
        return (('fightAudio',0.,7.8/REFERENCE_SECONDS[scene],3.6,11.4),)
    return ()


def still(title,tag,image,a,b,color=G,crop=FULL):
    f=Frame(title,tag)
    f.pic(86,180,1216,684,image,crop)
    f.text(1570,441,a,43,color)
    f.line(1349,510,1791,510,GRID,4)
    f.text(1570,593,b,40)
    return f


def side(f,idx,image,caption,c=WHITE,crop=FULL):
    x=86+908*idx
    f.text(x+420,219,caption,44,c)
    f.pic(x,274,840,473,image,crop)


def highlight(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)


def opening(t,grab):
    if t<2.25:
        return still('주먹 한 번 뻗는 데 몇 명이 필요할까요?','ARMS  ·  기본 속도',
                     grab('fight',8.5+t),'리본걸의 오른팔','롤라팝을 향해')
    if t<cue('01',4):
        f=still('어디서 맞았는지 보이나요?','ARMS  ·  정지',grab('fight',10.5),
                '상대 위의 숫자','팔 끝의 불꽃',Y)
        # The timer and hit number happen to read 80 together. Isolate the number over Lola Pop.
        f.pic(86,180,1216,684,grab('fight',10.5),(478,22,1662,688))
        highlight(f,675,314,103)
        return f
    f=Frame('한 대를 만들기 위한 일들','ARMS  ·  같은 공격')
    for j,(stamp,label) in enumerate([(10.2,'팔의 궤적'),(10.5,'빛과 숫자'),(10.7,'맞은 반응')]):
        x=86+j*596
        f.text(x+278,222,label,43,(G,Y,G)[j])
        f.pic(x,276,556,477,grab('fight',stamp),(380,55,1520,1033))
    f.note('우리 팀도 대전 게임을 만든다면?')
    return f


def direction(t,grab):
    dt=since('02',t,3,6.7,-1.75)
    if dt<6.7:
        return still('디렉터가 먼저 정할 것','ARMS  ·  '+('정지' if dt<0 else '기본 속도'),
                     grab('fight',13.3+max(0.,dt)),'경기장의 높이','상대가 보일까?')
    f=Frame('무대가 달라져도 지킬 기준','디렉터  ·  의사결정 예시')
    side(f,0,grab('fight',13.3),'바닥이 올라오기 시작할 때',M)
    side(f,1,grab('fight',19.6),'높이가 달라진 뒤',Y)
    f.note('상대의 공격을 보고 피할 수 있도록')
    return f


def spec(t,grab):
    f=Frame('어떻게 시험할 수 있는 말로 바꿀까요?','기획자  ·  가상 사양서')
    first=grab('stop',1.7)
    f.pic(90,199,648,523,first,LEFT)
    for j,(head,body) in enumerate([('첫 타격','주먹이 닿으면 명중'),
                                    ('히트 스톱','두 동작을 잠깐 멈추기'),
                                    ('후속 판정','그때 다시 닿아도 명중')]):
        y=279+j*186
        if t<cue('03',j+2):
            continue
        f.text(836,y,head,40,Y,'l')
        f.text(1240,y,body,43,WHITE,'l')
        f.line(836,y+72,1802,y+72)
    if t>=cue('03',4):
        f.pic(90,199,648,523,grab('box',106/60),RIGHT)
    f.note('기대하는 결과까지 적으면 같은 조건에서 시험할 수 있습니다.')
    return f


def actors(title,tag,raw,labels,foot):
    f=Frame(title,'유니티  ·  '+tag)
    for i,crop in enumerate((LEFT,RIGHT)):
        center=514+892*i
        f.text(center,217,labels[i],43,(G,Y)[i])
        f.pic(center-302,267,604,488,raw,crop)
    f.line(960,197,960,746,GRID,4)
    f.note(foot)
    return f


def meters(f,stamp):
    # Same 19-frame scale for both lanes; only the first 7 are held on the left.
    for center,span,c in [(514,7,G),(1406,19,Y)]:
        x=center-264
        held=max(0,min(round(stamp*60)-102,span))
        for n in range(19):
            left=x+28*n
            f.d.rectangle((left,757,left+21,781),fill=c if n<held else GRID)
        f.line(x+28*span-4,752,x+28*span-4,788,WHITE,4)
    return f


def timer(s,t,grab):
    designer=s=='04'
    if designer:
        dt=since(s,t,2,5.7,-.84)
        moving=0<=dt<5.7
        hold=1.5 if dt<0 else 1.9 if t<cue(s,5) else 2.1
        stamp=.85+dt%1.9 if moving else hold
        tag=f'기본 속도  {int(dt/1.9)+1}/3' if moving else '설정값 비교'
        title='기획자  ·  정지 시간을 조정해 보기'
        foot=('주먹이 닿고 다시 움직이는 순간에 주목하세요.' if moving or dt<0
              else '두 설정을 같은 공격에서 시험합니다.')
        f=actors(title,tag,grab('stop',stamp),('짧게  ·  0.12초','길게  ·  0.32초'),foot)
        return meters(f,stamp)
    tester=s=='16'
    dt=since(s,t,2,3.8 if tester else 5.)
    if tester:
        moving=0<=dt<3.8
        stamp=1.4+.25*dt if moving else 1.9 if t<cue(s,4) else 2.1
    else:
        moving=0<=dt<5.
        stamp=1.4+.2*dt if moving else 1.5 if dt<0 else 1.9 if t<cue(s,5) else 2.1
    tag=('0.25배속' if tester else '0.2배속') if moving else '정지'
    frame=round(stamp*60)
    state=lambda end:'준비' if frame<102 else '정지' if frame<end else '재개'
    heading='플레이 테스터  ·  반격할 때가 보였나요?' if tester else '프로그래머  ·  언제 동작을 재개할까?'
    labels=('왼쪽  ·  '+state(109),'오른쪽  ·  '+state(121))
    foot='플레이 의견을 기획자에게 전달하고 설정을 바꿔 다시 시험합니다.' if tester else (
         '접촉을 확인한 뒤 두 정지 시간을 따로 셉니다.' if frame<102 else
         '접촉 102번   /   왼쪽 재개 109번   /   오른쪽 재개 121번')
    return meters(actors(heading,tag,grab('stop',stamp),labels,foot),stamp)


def model(t,grab):
    dt=since('06',t,2,4.15,-.6)
    if dt<0:
        f=still('위에서부터 말려 있는 머리카락','ARMS  ·  정지',grab('setup',20.25),
                '뒤에서 본 리본걸','머리와 양팔')
        highlight(f,678,599,156)
        return f
    if dt<4.15:
        return still('돌아섰을 때도 모양이 보이나요?','ARMS  ·  기본 속도',
                     grab('fight',25.35+dt),'몸이 돌아갈 때','팔과 머리 구분')
    f=Frame('3D 모델러  ·  어떤 물체를 만들까?','ARMS  ·  부분 확대')
    panels=[(grab('setup',20.25),(595,352,1219,990),'캐릭터'),
            (grab('fight',26.15),(267,426,891,1064),'장비'),
            (grab('fight',28.6),(1232,142,1856,780),'경기장')]
    for j,(src,crop,label) in enumerate(panels):
        x=103+j*584
        f.pic(x,204,526,538,src,crop)
        f.text(x+263,824,label,43,G)
    return f


def portrait(t,grab):
    f=Frame('2D 아티스트  ·  작은 그림에 남길 특징','ARMS  ·  두 화면의 크기 비교')
    f.pic(88,212,865,504,grab('setup',5.7),(0,154,1272,895))
    f.text(520,796,'대전 소개',44,G)
    if t>=cue('07',2):
        f.pic(1012,212,818,460,grab('fight',9.5),FULL)
        f.d.rectangle((1030,219,1082,273),outline=Y,width=5)
        f.text(1421,796,'경기 중 초상',44,Y)
    if t>=cue('07',3):
        f.pic(1009,211,819,460,grab('fight',9.5),(0,5,368,212))
        f.text(1421,711,'표시 확대',33,M)
    return f


def poses(t,grab):
    if t<4.5:
        return still('애니메이터  ·  뻗기 전에 보이는 자세',f'ARMS  ·  기본 속도  {int(t/1.5)+1}/3',
                     grab('fight',9.5+t%1.5),'몸을 돌리고','팔을 뻗기')
    if t<9:
        # One full replay at 1/3 speed after the three uninterrupted runs.
        frame=570+round((t-4.5)*60)//3
        label, detail = (('오른팔을 뒤로','몸을 비트는 준비') if frame<598 else
                         ('팔을 앞으로','끝이 휘는 궤적') if frame<630 else
                         ('맞은 뒤의 반응','상대의 몸이 밀려남'))
        return still('오른팔에서 상대의 몸까지','ARMS  ·  1/3배속',
                     grab('fight',frame/60),label,detail)
    f=Frame('애니메이터가 잡는 세 자세','ARMS  ·  한 동작에서')
    # Rectangles are anchored to the source pixels of three exact stills.
    for j,(frame,label,left,rect) in enumerate((
        (588,'팔을 뒤로',260,(282,775,542,1029)),
        (618,'팔을 앞으로',411,(1075,221,1484,462)),
        (642,'상대가 밀려남',374,(745,99,1218,504)))):
        x=86+j*596
        f.text(x+278,220,label,44,(G,Y,WHITE)[j])
        f.pic(x,274,556,483,grab('fight',frame/60),(left,48,left+1152,1049))
        x0,y0,x1,y1=rect
        frame_box=(x+round((x0-left)*556/1152),274+round((y0-48)*483/1001),
                   x+round((x1-left)*556/1152),274+round((y1-48)*483/1001))
        x0,y0,x1,y1=frame_box
        f.d.rectangle((x0-3,y0-3,x1+3,y1+3),outline=BG,width=10)
        f.d.rectangle(frame_box,outline=R,width=5)
    f.note('공격을 알리는 동작은 어디서 시작될까요?')
    return f


def rig(t,grab):
    dt=since('09',t,4,2.5,-.86)
    moving=0<=dt<2.5
    raw=grab('stop',1.45+dt*.2 if moving else 1.5 if dt<0 else 1.7)
    f=Frame('리거  ·  손을 움직이면 팔은 어떻게 따라올까?','유니티  ·  '+('0.2배속' if moving else '정지'))
    f.pic(92,205,754,610,raw,LEFT)
    f.text(1339,259,'관절 연결 예시',38,M)
    points=[(1000,450,'어깨'),(1310,551,'팔꿈치'),(1650,405,'손목')]
    for a,b in zip(points,points[1:]):
        f.line(a[0],a[1],b[0],b[1],M,16)
    for x,y,name in points:
        f.dot(x,y,G,24)
        f.text(x,y+72,name,41)
    if dt>=0:
        f.text(1348,756,'시연의 타격 위치  ·  왼손',42,Y)
    return f


def burst(t,grab):
    dt=since('10',t,2,1.9,-.5)
    slow=since('10',t,3,3.5)
    live=0<=dt<1.9
    if live or 0<=slow<3.5:
        when=23.4+dt if live else 24.25+.2*slow
        return still('시각 효과  ·  언제 빛이 터지나요?','ARMS  ·  '+('기본 속도' if live else '0.2배속'),
                     grab('fight',when),'불꽃의 크기','보이는 시간')
    f=Frame('시각 효과  ·  다음 동작도 보이게','ARMS  ·  정지')
    side(f,0,grab('fight',24.5),'타격광',Y)
    if t>=cue('10',4):
        side(f,1,grab('fight',26.15),'다음 공격',G)
    f.note('효과가 얼마 동안 남아야 할까요?')
    return f


def listen(t,grab):
    if t<7.8:
        return still('여러 소리가 섞인 한 장면','ARMS  ·  기본 속도  ·  게임 원음',
                     grab('fight',3.6+t),'노랫가락','짧은 타격음',Y)
    f=Frame('소리의 역할을 나눠 들으면','ARMS  ·  정지')
    f.pic(86,218,880,495,grab('fight',5.6 if t<cue('11',3) else 10.5),FULL)
    for i,(name,detail) in enumerate([('음악','경기의 리듬'),('효과음','스침과 충돌'),('목소리','짧은 기합')]):
        if i==2 and t<cue('11',5):
            continue
        y=323+i*166
        f.text(1093,y,name,44,G,'l')
        f.text(1457,y,detail,43,WHITE,'l')
        f.line(1093,y+68,1798,y+68)
    f.note('작곡과 효과음 제작, 녹음이 한 장면에서 만납니다.')
    return f


def voice(t,grab):
    f=Frame('녹음 감독  ·  어떤 기합을 고를까?','가상 편집 예시  ·  실제 길이와 무관')
    for j,(at,label) in enumerate([(10.3,'팔이 뻗고'),(12.2,'주먹이 돌아옴')]):
        x=186+775*j
        f.pic(x,198,523,295,grab('fight',at),FULL)
        f.text(x+262,540,label,39,WHITE)
    if t>=cue('12',3):
        f.line(1223,572,1223,847,Y,6)
        for i,(title,width,c) in enumerate([('긴 녹음',1190,R),('짧은 녹음',622,G)]):
            if i and t<cue('12',5):
                continue
            y=652+i*120
            f.text(232,y,title,42,c)
            f.line(448,y,448+width,y,c,36)
    return f


def menu(t,grab):
    dt=since('13',t,2,3.35,-2.72)
    if 0<=dt<3.35:
        return still('UI  ·  어느 손의 장비를 고를까요?','ARMS  ·  기본 속도',
                     grab('setup',21.15+dt),'왼쪽 세 칸','오른쪽 세 칸')
    if t>=cue('13',5):
        f=Frame('선택한 모양이 손에 보이나요?','ARMS  ·  선택과 장착')
        side(f,0,grab('setup',23.9),'장비 선택',G)
        side(f,1,grab('setup',25.2),'장착한 모습',Y)
        f.note('프로그래머가 입력과 장착 결과를 연결합니다.')
        return f
    f=still('UI  ·  어느 손의 장비를 고를까요?','ARMS  ·  정지',
            grab('setup',21.45 if dt<0 else 23.9),
            '처음 선택' if dt<0 else '왼손  ·  가운데','둘 다 맨 위' if dt<0 else '오른손  ·  아래')
    if dt>=0:
        for x,y,c in [(310,541,G),(1073,674,Y)]:
            f.d.rectangle((x-87,y-85,x+87,y+85),outline=c,width=8)
    return f


def operations(t,grab):
    f=Frame('기술 운영  ·  다른 파일을 받았다면?','가상 상황  ·  장비 조합은 비교 예시')
    side(f,0,grab('setup',21.45),'내 기기  ·  이전 버전',R)
    side(f,1,grab('setup',23.9),'팀 기기  ·  새 버전',G)
    steps=['같은 버전을 받았는지부터 확인합니다.','배포 서버와 개발 환경을 점검합니다.',
           '전송이 끊긴 곳을 찾아 다시 받아 봅니다.','기계 한 대를 두 팀이 기다린다면?']
    f.note(steps[sum(t>=cue('14',k) for k in (3,4,5))])
    return f


def manager(t,grab):
    moved=t>=cue('15',3)
    f=Frame('매니저  ·  기계 한 대를 어떻게 나눠 쓸까요?','가상 일정  ·  테스트와 촬영')
    for i,(label,image,crop) in enumerate([('테스트',grab('box',106/60),LEFT),('촬영',grab('setup',25.2),FULL)]):
        y=337+260*i
        f.text(104,y,label,43,(G,Y)[i],'l')
        if i:
            f.pic(322,y-90,320,180,image,crop)
        else:
            f.pic(373,y-87,216,174,image,crop)
        f.line(758,y,1782,y,GRID,6)
        x=1270 if i and moved else 758
        f.line(x,y,x+498,y,(Y if moved else R) if i else G,61)
        f.text(x+249,y,'사용',39,BG)
    f.text(1007,212,'오전',42,M)
    f.text(1519,212,'오후',42,M)
    f.line(1263,263,1263,705,GRID,3)
    f.note('먼저 테스트를 마치고 그다음에 촬영합니다.' if moved else '지금은 두 팀의 사용 시간이 겹칩니다.')
    return f


def collision(s,t,grab):
    fast=s=='17'
    dt=since(s,t,2,5.4,-.62) if fast else t
    live=0<=dt<(5.4 if fast else 6.)
    if fast:
        stamp=1.+dt%1.8 if live else 1.5 if dt<0 else 106/60
        tag=f'기본 속도  {int(dt/1.8)+1}/3' if live else '정지'
        title='버그 테스트  ·  같은 자리를 다시 칩니다'
    else:
        stamp=1.54+.1*dt if live else 106/60
        tag='0.1배속' if live else '재현 결과'
        title='무엇을 적어야 다시 볼 수 있을까요?'
    if not fast and t>=cue('18',3):
        f=Frame('버그 보고  ·  같은 위치에서 다시 시험하기','유니티  ·  가상 사양과 대조')
        f.pic(83,216,683,552,grab('box',106/60),LEFT)
        steps=[('재현','접촉 0.08초 뒤 같은 자리 검사',Y),
               ('예상','두 번 명중',G),('실제','왼쪽은 한 번 명중',R),('조치','담당 배정 후 수정과 재시험',G)]
        for i,(label,value,c) in enumerate(steps):
            if t<cue('18',3+(i>0)+(i==3)):
                continue
            y=259+i*161
            f.text(857,y,label,42,c,'l')
            f.text(1091,y,value,42,WHITE,'l')
            f.line(857,y+73,1786,y+73)
        return f
    i=round(stamp*60)
    foot=('첫 접촉 전' if i<102 else '첫 타격  ·  두 쪽 모두 명중' if i<106 else
          '같은 위치를 다시 검사  ·  왼쪽 누적 1회   /   오른쪽 누적 2회')
    f=actors(title,tag,grab('box',stamp),('피격 영역도 흔들림','겉모습만 흔들림'),foot)
    if i>=106 and not live:
        # Fixed crops reveal the gap between the small follow-up box and the hurtbox.
        f.d.rectangle((122,262,1800,755),fill=BG)
        for x,box,label,c in [(514,(416,452,654,640),'빗나감',R),(1406,(1326,452,1564,640),'명중',G)]:
            f.pic(x-233,268,466,368,grab('box',106/60),box)
            f.text(x,702,label,46,c)
    return f


def shoot(t,grab):
    dt=since('19',t,3,2.8)
    if dt<0:
        return still('촬영 담당자  ·  어디서 시작할까?','ARMS  ·  정지',grab('fight',10.3),
                     '이미 뻗은 팔','그 앞 동작은?')
    if dt<2.8:
        return still('조금 앞에서 다시 보기','ARMS  ·  기본 속도',grab('fight',9.5+dt),
                     '몸을 돌리고','팔이 휘어 나감')
    f=Frame('촬영할 위치와 동작 순서를 정합니다','ARMS  ·  같은 펀치의 전후')
    side(f,0,grab('fight',9.6),'상대와의 거리',G)
    side(f,1,grab('fight',10.7),'명중한 직후',Y)
    f.note('팔이 늘어나는 과정을 한 장면 안에 담습니다.')
    return f


def release(t,grab):
    f=Frame('게임을 밖으로 알리기까지','가상 팀  ·  역할의 예')
    if t<cue('20',3):
        f.pic(93,261,789,414,grab('setup',1.2),(0,140,1920,908))
    else:
        f.pic(93,261,789,414,grab('setup',5.7),(0,140,1920,908))
    for j,(label,question) in enumerate([('홍보','무엇을 알릴까?'),('영업','어디서 팔까?'),('프로듀서','예산과 일정은?')]):
        if j==0 or t>=cue('20',j+2):
            y=303+171*j
            f.text(988,y,label,44,G,'l')
            f.text(1410,y,question,43,WHITE,'l')
            f.line(988,y+70,1810,y+70)
    f.note('회사에 따라 개발 조직 안팎에서 함께합니다.')
    return f


def teams(t,grab):
    arena=t>=cue('21',5)
    f=Frame('한 팀에 여러 직군이 모입니다','직군과 팀  ·  구성 예시')
    f.pic(86,205,865,487,grab('fight',19.6) if arena else grab('setup',20.25),FULL)
    f.text(519,767,'경기장팀' if arena else '캐릭터팀',45,Y)
    grid=[('규칙','기획자와 프로그래머'),('모습','모델러와 아티스트'),
          ('움직임','리거와 애니메이터'),('반응','시각 효과와 사운드')]
    if arena:
        grid=[('높이','기획자와 프로그래머'),('바닥','배경 모델러'),('조명','시각 효과 담당자'),('함성','사운드 디자이너')]
    for i,(role,label) in enumerate(grid):
        if not arena and t<cue('21',min(4,2+int(i>0)+int(i>2))):
            continue
        y=270+i*154
        f.text(1079,y,role,42,G,'l')
        f.text(1344,y,label,42,WHITE,'l')
        f.line(1079,y+63,1790,y+63)
    return f


def finish(t,grab):
    dt=since('22',t,2,7.5)
    if dt<7.5:
        return still('디렉터가 두 팀에 건네는 같은 질문','ARMS  ·  '+('정지' if dt<0 else '기본 속도'),
                     grab('fight',17.6 if dt<0 else 19.25+dt),'바닥이 솟아도','공격이 보일까?')
    f=Frame('상대의 공격을 미리 알아볼 수 있도록','캐릭터팀과 경기장팀  ·  조정 예시')
    side(f,0,grab('fight',26.15),'경기장팀  ·  바닥 높이',G)
    side(f,1,grab('fight',24.5),'캐릭터팀  ·  빛의 크기',Y)
    f.note('같은 장면을 다시 보고 다음에 바꿀 것을 정합니다.')
    return f


def recap(t,grab):
    f=Frame('펀치 한 대를 함께 만드는 법','핵심 정리')
    side(f,0,grab('fight',10.5),'플레이어에게 보이는 것',G)
    side(f,1,grab('box',106/60),'게임이 판정하는 것',Y,(208,396,788,723))
    f.note('직군마다 하는 일은 달라도 플레이어에게 보여 줄 목표는 함께 정하세요.')
    return f


ROUTES={'01':opening,'02':direction,'03':spec,'06':model,'07':portrait,'08':poses,
        '09':rig,'10':burst,'11':listen,'12':voice,'13':menu,'14':operations,
        '15':manager,'19':shoot,'20':release,'21':teams,'22':finish,'23':recap}


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene in ('04','05','16'):
        return timer(scene,t,grab).im
    if scene in ('17','18'):
        return collision(scene,t,grab).im
    return ROUTES[scene](t,grab).im
