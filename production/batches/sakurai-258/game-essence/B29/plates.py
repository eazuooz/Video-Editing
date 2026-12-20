"""GE29. Compare the route a developer knows with the cues available on a first visit."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame

REFERENCE_SECONDS = {f'{i:02d}': sec for i,sec in enumerate(
    [19,20,25,22,24,21,23,20,23,22,25,25,10],1)}
CUE_FRAMES = {}
FULL = (0,0,1920,1080)
LOOP = (66,365,1854,711)   # Native Unity players without the existing title and captions.
PLATFORMS = (136,276,1784,688)
BERRY_COUNT = (4,56,203,141)


def cue(s,n,ratio):
    times = CUE_FRAMES.get(s,())
    return times[n-1]/60 if len(times)>=n else REFERENCE_SECONDS[s]*ratio


def phase(t,s,n,ratio,span,offset=0.):
    start = max(0.,min(cue(s,n,ratio)+offset,REFERENCE_SECONDS[s]-span-1.))
    return t-start


def audio_windows(scene):
    return ()


def main_shot(title,tag,raw,first,second,c=G):
    f=Frame(title,tag)
    f.pic(86,180,1216,684,raw,FULL)
    f.text(1570,434,first,44,c)
    f.line(1352,515,1790,515,GRID,4)
    f.text(1570,595,second,40)
    return f


def mark(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)


def platform(t,grab):
    dt=phase(t,'01',3,.51,3,-.32)
    if dt<0:
        f=main_shot('어느 쪽으로 뛰시겠어요?','셀레스트  ·  정지',grab('snow',320.6),
                    '왼쪽 아래 발판','오른쪽 집까지')
        mark(f,430,776,70,G)
        f.arrow(1068,337,1170,275,Y)
    elif dt<3:
        f=main_shot('어느 쪽으로 뛰시겠어요?','셀레스트  ·  기본 속도',grab('snow',320.6+dt),
                    '첫 번째 장면','오른쪽으로',Y)
    else:
        f=main_shot('이번엔 위를 봐 주세요','셀레스트  ·  정지',grab('snow',323.45),
                    '다시 출발','초록 마름모는?')
        mark(f,661,399,57)
    return f


def route(t,grab):
    # Match the diamond touch 1.75 s into the shot to the spoken cue.
    dt=phase(t,'02',2,.24,4.5,-1.75)
    if dt<4.5:
        f=main_shot('같은 발판에서 다른 방향으로','셀레스트  ·  '+('정지' if dt<0 else '기본 속도'),
                    grab('snow',325.8+max(0,dt)),'두 번째 장면',
                    '위로 먼저' if dt<1.75 else '집을 향해')
        return f
    f=Frame('시작하기 전에 이미 아는 길','셀레스트  ·  두 장면 비교')
    late=t>=cue('02',4,.78)
    shots=[(327.55,'마름모에 닿고',765,315),(329.67,'집 앞에 도착',1660,348)] if late else [
        (321.35,'오른쪽으로',1030,828),(326.95,'먼저 위로',694,491)]
    for i,(at,label,cx,cy) in enumerate(shots):
        x=86+908*i
        f.text(x+420,220,label,45,(Y,G)[i])
        f.pic(x,275,840,473,grab('snow',at),FULL)
        mark(f,x+round(cx*840/1920),275+round(cy*473/1080),50,(Y,G)[i])
    f.note('이 경로를 아는 사람이 겨우 깰 정도라면?' if late else '이미 길을 알고 시작하면 찾는 시간이 줄어듭니다.')
    return f


def scores(t,grab,middle=False):
    if not middle and t<cue('03',3,.42):
        f=main_shot('적어도 한 번은 통과했다면','셀레스트  ·  정지',grab('snow',329.67),
                    '성공한 경로','누가 찾았을까?',Y)
        mark(f,1132,410,66)
        return f
    focus=2 if middle else 0
    f=Frame('가운데 있는 팀원도 길을 압니다' if middle else '가장 잘하는 사람에게 맞출까요?',
            '가상 사례  ·  다섯 명이 열 번씩 시도')
    f.text(92,230,'팀원별 통과 횟수',42,Y,'l')
    for i,result in enumerate([10,9,6,4,2]):
        y=330+i*90
        color=G if i==focus else M
        f.text(130,y,f'{i+1}번',40,color)
        for j in range(10):
            x=220+j*49
            f.d.rectangle((x,y-18,x+35,y+18),fill=color if j<result else GRID)
        f.text(745,y,str(result)+'회',40,color,'l')
    f.pic(923,224,880,495,grab('snow',320.6 if middle else 329.67),FULL)
    if middle:
        if t>=cue('04',2,.18):
            mark(f,1099,560,60,R)
        f.note('우리만큼 연습할 시간이 있을까요?' if t>=cue('04',4,.55) else
               '누가 가시의 위치를 이미 알고 있을까요?')
    else:
        f.note('열 번 다 성공한 팀원은 더 어렵게 해 달라고 합니다.' if t>=cue('03',5,.82)
               else '같은 방을 반복해서 플레이한 팀입니다.')
    return f


def corner(t,grab):
    dt=phase(t,'05',3,.36,5.35,-2.7)
    if dt<0:
        return main_shot('처음 온 사람을 옆에서 본다면','트랙매니아  ·  정지',grab('car',10.9),
                         '다음 코너에서','무엇을 볼까요?')
    if dt<5.35:
        return main_shot('처음 온 사람을 옆에서 본다면','트랙매니아  ·  기본 속도',grab('car',9.9+dt),
                         '첫 주행 가정','먼저 관찰하기')
    ask=t>=cue('05',5,.79)
    f=main_shot('언제 방향을 알려 줄까요?','트랙매니아  ·  정지',grab('car',12.6),
                '주행 뒤에 질문' if ask else '미리 알려 주면',
                '뭘 보고 꺾었나요?' if ask else '표지일까, 말일까?',G if ask else Y)
    f.d.rectangle((945,302,1168,461),outline=Y,width=8)
    return f


def retest(t,grab):
    f=Frame('또 오신 분께 무엇을 물어볼까요?','트랙매니아  ·  같은 코너의 두 순간')
    again=t>=cue('06',2,.2)
    for i,(stamp,title,caption) in enumerate([(12.6,'처음 온 사람','표지를 처음 보고도 방향을 알까?'),
                                             (13.6,'다시 온 사람','배웠던 방향을 기억할까?')]):
        if i and not again:
            continue
        x=86+908*i
        f.text(x+420,220,title,45,(Y,G)[i])
        f.pic(x,275,840,473,grab('car',stamp),FULL)
        f.text(x+420,825,caption,39)
    if not again:
        f.text(1414,468,'마지막 스테이지까지',45,M)
        f.text(1414,555,'한 번에 살필 수 있을까?',45)
    return f


def buttons(f,i):
    # Direction is released on [163,190) only on the left. Both enter a dash at 190.
    f.text(500,233,'같은 방향 두 번',46,G)
    f.text(1420,233,'방향과 대시를 함께',46,Y)
    f.line(960,193,960,280,GRID,4)
    active=151<=i<163 or i>=190
    left='방향 입력 전' if i<151 else '처음 누름' if i<163 else '손을 뗌' if i<190 else '다시 누름'
    for x,label,c,on in [(500,left,G,active),(1260,'방향',Y,i>=151),(1570,'대시',Y,i>=190)]:
        f.d.rectangle((x-133,693,x+133,779),fill=c if on else BG,outline=c if on else M,width=4)
        f.text(x,736,label,43,BG if on else WHITE)


def dash(t,grab,slow=False):
    if slow:
        dt=phase(t,'08',2,.31,7.25,-3.1)
        moving=0<=dt<7.25
        hold=175 if dt<0 else 190
        stamp=2.4+.2*dt if moving else hold/60
        title='잠깐 손을 떼는 순간과 두 버튼이 겹치는 순간'
        speed='0.2배속' if moving else '정지'
    else:
        dt=phase(t,'07',3,.40,4.75,-.1)
        moving=0<=dt<4.75
        hold=2.35 if dt<0 else 190/60 if t<cue('07',5,.78) else 4.2
        stamp=2.35+dt if moving else hold
        title='한 손으로 시험한다면 어디서 손이 꼬일까요?' if dt<0 else '같은 달리기, 손동작 두 가지'
        speed='기본 속도' if moving else '정지'
    f=Frame(title,'유니티  ·  입력 재생  ·  '+speed)
    f.pic(66,305,1788,346,grab('dash',stamp),LOOP)
    buttons(f,round(stamp*60))
    label='어디로 갈지 아는지는 새로 온 사람과 확인합니다.' if slow and t>=cue('08',4,.74) else (
        '놓았다가 다시 누르기와 동시에 누르기를 따로 점검하세요.' if slow and not moving else
        '입력이 들어오면 해당 칸이 켜집니다.')
    f.text(960,842,label,37)
    return f


def heart(f,x,y,c):
    f.d.ellipse((x-46,y-32,x+6,y+20),fill=c)
    f.d.ellipse((x-6,y-32,x+46,y+20),fill=c)
    f.d.polygon([(x-42,y+8),(x+42,y+8),(x,y+51)],fill=c)


def damage(t):
    f=Frame('한 대 맞으면 얼마나 손해일까요?','가상 설정  ·  하트가 없으면 처음부터')
    for x,label in [(325,'시작할 때'),(949,'한 대 맞은 뒤'),(1535,'결과')]:
        f.text(x,245,label,43,M)
    f.line(112,524,1808,524)
    for i,count in enumerate([3,1]):
        y=386+i*258
        start=cue('09',i+3,.37+i*.21)
        for j in range(3):
            heart(f,206+j*118,y,R if j<count else GRID)
        if t>=start:
            f.arrow(569,y,707,y,Y)
            for j in range(3):
                heart(f,830+j*118,y,R if j<count-1 else GRID)
            f.text(1535,y,'계속 진행' if i==0 else '처음부터',55,G if i==0 else R)
    if t>=cue('09',5,.81):
        f.note('같은 곳에서 자꾸 맞았다면 무엇을 놓쳤는지 살펴보세요.')
    return f


def strict(t,grab):
    dt=phase(t,'10',3,.4,6.6,-1.4)
    moving=0<=dt<6.6
    stamp=11.5+dt if moving else 12.6 if dt<0 else 15.2
    f=Frame('개발자만 더 까다롭게 달려 본다면','트랙매니아  ·  '+('기본 속도' if moving else '정지'))
    f.pic(86,180,1216,684,grab('car',stamp),FULL)
    f.text(1570,288,'연습 조건 예시',38,M)
    f.text(1570,433,'우선 완주하기',45,G)
    if dt>=0:
        f.arrow(1570,512,1570,588,Y)
        f.text(1570,669,'벽에 닿지 않기',45,Y)
    if dt>=6.6:
        f.text(1570,802,'표지가 미리 보였나요?',36)
    return f


def guide(t,grab):
    dt=phase(t,'11',2,.18,7.6)
    moving=0<=dt<7.6
    if moving:
        stamp=dt
    elif dt<0:
        stamp=1.
    else:
        stamp=3.5 if t<cue('11',4,.60) else 7.2
    i=round(stamp*60)
    f=Frame('발판부터 넓혀야 할까요?','유니티  ·  같은 입력  ·  '+('기본 속도' if moving else '정지'))
    f.text(548,228,'출발 전에 여러 조작',44,G)
    f.text(1372,228,'장애물 앞에서 점프',44,Y)
    f.pic(136,274,1648,412,grab('hint',stamp),PLATFORMS)
    if i<150:
        f.text(548,735,'이동  ·  점프  ·  상호작용',40,G)
    if 188<=i<=420:
        f.text(1372,735,'점프',40,Y)
    f.line(960,193,960,704,GRID,4)
    if t>=cue('11',5,.76):
        f.note('다음 실험은 같은 문구로, 안내하는 시점만 바꿉니다.')
    else:
        f.note('같은 입력으로 양쪽 모두 도착했습니다.' if i>=421 else '양쪽의 점프 시점을 비교해 보세요.')
    return f


def strawberry(t,grab):
    dt=phase(t,'12',2,.17,9.7,.45)
    if dt<9.7:
        f=main_shot('더 해 보고 싶은 사람에게 줄 도전','셀레스트  ·  '+('정지' if dt<0 else '기본 속도'),
                    grab('snow',350.1+max(0,dt)),'왼쪽 벽의 딸기' if dt<3 else '가시밭을 건너',
                    '어떻게 딸까요?' if dt<3 else '다시 돌아오기')
        if dt<0:
            mark(f,329,464,51,R)
        return f
    f=Frame('딸기를 들고 건너온 뒤','셀레스트  ·  딸기 수 확대')
    f.pic(86,180,1216,684,grab('snow',356.2),FULL)
    mark(f,734,528,49,R)
    for j,s in enumerate([357.94,358.65]):
        f.pic(1391,238+331*j,376,161,grab('snow',s),BERRY_COUNT)
    f.arrow(1579,432,1579,530,G)
    f.text(1579,811,'일곱 개에서 여덟 개로',37)
    return f


def recap(t,grab):
    f=Frame('누구에게 제약을 걸까요?','핵심 정리')
    f.pic(86,252,840,448,grab('dash',190/60),(112,366,762,713))
    f.pic(994,252,840,448,grab('snow',320.6),(0,24,1920,1048))
    f.text(506,200,'개발자',42,Y)
    f.text(1414,200,'처음 온 사람',42,G)
    f.text(506,803,'스스로 제약을 걸고 점검하기',44,Y)
    f.text(1414,803,'시작은 넉넉하게',44,G if t>=cue('13',2,.42) else M)
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene=='09':
        return damage(t).im
    shots={'01':platform,'02':route,'03':scores,'04':lambda t,g:scores(t,g,True),
           '05':corner,'06':retest,'07':dash,'08':lambda t,g:dash(t,g,True),
           '10':strict,'11':guide,'12':strawberry,'13':recap}
    return shots[scene](t,grab).im
