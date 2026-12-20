"""GE06. Ceiling route, decision diagrams, and a recorded two-stream draw."""
from early import BG, G, GRID, M, R, WHITE, Y, Frame, clamp

REFERENCE_SECONDS = {f'{j:02d}': v for j,v in enumerate(
    [16,23,19,21,21,19,24,14,27,26,27,10],1)}
CUE_FRAMES = {}
VIOLET = '#b785fa'
REDGEM = '#ff736b'
# Source time and voice cue for each live segment. The second pass has no game sound.
PLAY = {
    '01': (104.65,108.95,1,0),
    '02': (96.35,104.10,3,.26),
    '09': (2.65,12.80,3,.34),
    '10': (14.0,21.4,1,0),
    '11': (106.85,115.5,1,0),
}


def cue(s,i,ratio):
    times = CUE_FRAMES.get(s,())
    return times[i-1]/60 if len(times)>=i else ratio*REFERENCE_SECONDS[s]


def lead(s):
    a,b,i,p = PLAY[s]
    tail = 5.7 if s=='02' else 2.0
    return max(0,min(cue(s,i,p),REFERENCE_SECONDS[s]-(b-a)-tail))


def audio_windows(s):
    if s not in ('01','02','11'):
        return ()
    a,b,*_ = PLAY[s]
    t,full = lead(s),REFERENCE_SECONDS[s]
    return (('roof',t/full,(t+b-a)/full,a,b),)


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+5,True)
    f.dot(x,y,c,r,True)


def box(f,x,y,w,h,c):
    f.d.rectangle((x,y,x+w,y+h),fill=c)


def list_lines(f,x,y,rows,space=113):
    for n,(line,color) in enumerate(rows):
        f.text(x,y+n*space,line,45,color,'l')


def roof(f,grab,sec,x=138,y=174,w=672,mark=None):
    h=round(w*1080/1152)
    f.pic(x,y,w,h,grab('roof',sec),(384,0,1536,1080))
    if mark is not None:
        px,py,r=mark
        ring(f,x+px*w,y+py*h,r*w)


def intro(t,grab):
    f=Frame('마리오가 어디 갔을까요?', '슈퍼 마리오브라더스  ·  1-2')
    sec=104.65+t if t<4.3 else 108.95
    found=t>=cue('01',3,.41)
    roof(f,grab,sec,mark=(.47,.068,.058) if found else None)
    f.text(948,245,'기본 속도' if t<4.3 else '정지',38,G,'l')
    if found:
        f.text(948,373,'동전 개수 옆을 보세요',49,Y,'l')
        # The top strip is a second crop of the same instant. Never cover the HUD.
        f.pic(949,463,743,168,grab('roof',sec),(542,0,1285,168))
        if t>=cue('01',4,.63):
            ring(f,1337,527,63)
            f.text(948,718,'천장 위를 달리고 있습니다',46,WHITE,'l')
    else:
        list_lines(f,951,398,[('아래에는 적과 동전',WHITE),('마리오는 어디에?',Y)])
    f.text(960,852,'이 길을 남길까요, 막을까요?' if found else '화면 전체에서 플레이어를 찾아보세요',40)
    return f


def rewind(t,grab):
    f=Frame('천장 위로 올라가는 대가','슈퍼 마리오브라더스  ·  1-2')
    elapsed=t-lead('02')
    if elapsed<0:
        sec,tag=96.35,'잠시 전'
    elif elapsed<7.75:
        sec,tag=96.35+elapsed,'기본 속도'
    elif elapsed<11.53:
        sec,tag=102.35+(elapsed-7.75)/3,'1/3 속도'
    else:
        sec,tag=103.61,'정지'
    if tag=='정지':
        roof(f,grab,102.85,131,222,571,(.337,.34,.089))
        roof(f,grab,103.61,1198,222,571,(.425,.062,.059))
        f.arrow(784,475,1117,475,G)
        f.text(957,398,'위로 점프',40,G)
        f.text(419,823,'지금 쓰는 시간',43,Y)
        f.text(1486,823,'이후의 안전',43,G)
    else:
        roof(f,grab,sec)
        f.text(959,256,tag,42,G,'l')
        f.text(959,414,'밑에서 동전을 더 줍기',47,WHITE,'l')
        if t>=cue('02',4,.37):
            f.text(959,540,'위에서 적을 지나치기',47,Y,'l')
        f.text(959,699,'어느 쪽이 이득일까요?',42,M,'l')
    return f


def genre(s,t):
    first=s=='03'
    f=Frame('어떤 대가를 감수할까?' if first else '지금과 다음 기회 사이에서','장르별 선택  ·  예시')
    cards=(('일인칭 슈팅','돌아가는 시간','측면을 노릴 기회'),
           ('격투','작은 피해','큰 기술의 사거리'),
           ('역할 수행','마을까지의 거리','아껴 둔 회복약')) if first else (
           ('실시간 전략','지금 뽑을 병력','이후의 생산력'),
           ('낙하 퍼즐','빈칸을 남긴 부담','여러 줄 동시 제거'),
           ('운이 따르는 게임','지금 챙길 몫','한 번 더 노릴 기회'))
    for j,(title,cost,gain) in enumerate(cards):
        start=cue(s,j+(2 if first else 1),(.22,.46,.69)[j] if first else (0,.25,.48)[j])
        if j and t<start:
            continue
        u=clamp((t-start)/1.35)
        x=361+597*j
        f.text(x,242,title,47,Y)
        if first and j==0:
            box(f,x-107,433,214,39,M)
            f.dot(x,364,R,27)
            f.line(x,545,x+164,545,G,7)
            f.arrow(x+164,545,x+164,369,G)
            f.arrow(x+135,369,x+49,369,G)
            f.dot(x,545,G,20)
        elif first and j==1:
            f.dot(x+158,430,R,35)
            f.dot(x-170+209*u,430,G,36)
            f.arrow(x+110,374,x-60,374,R)
            f.arrow(x-154,514,x+91,514,G)
        elif first:
            f.d.polygon([(x-199,420),(x-128,344),(x-57,420)],fill=M)
            box(f,x-179,420,102,91,M)
            box(f,x+118,392,30,37,VIOLET)
            f.dot(x+133,463,VIOLET,49)
            f.arrow(x+62,446,x-43,446,G)
        elif j==0:
            for k in range(4):
                f.dot(x-161+(k%2)*63,388+(k//2)*86,M if k/4<u else WHITE,21)
            f.arrow(x-50,438,x+51,438,G)
            box(f,x+75,496-111*u,121,111*u+10,Y)
            box(f,x+147,434-104*u,44,90,G)
        elif j==1:
            for k in range(6):
                if k==4:
                    continue
                for n in range(3):
                    box(f,x-168+k*56,402+n*53,51,48,G)
            f.arrow(x+84,307,x+84,379,Y)
            f.d.rectangle((x+57,400,x+110,558),outline=R,width=5)
        else:
            f.dot(x-123,437,Y,43)
            f.arrow(x-64,424,x+48,366,G)
            f.arrow(x-64,450,x+48,507,R)
            f.text(x+134,366,'보관',37,G)
            f.text(x+134,507,'도전',37,R)
        if t>=start+.36:
            f.text(x,641,cost,40,R)
            f.text(x,719,gain,42,G)
    if first:
        f.note('지금 내주는 것과 나중에 얻는 것을 한 쌍으로 보세요')
    else:
        f.note('규칙이 겹쳐서 거의 잃는 게 없어진다면?' if t>=cue(s,4,.71) else
               '한쪽을 고를 때 다른 기회를 내려놓습니다')
    return f


def cliff(t):
    f=Frame('검을 휘두르지 않고 소울을 얻는다면','다크 소울  ·  원리 도식')
    # Side view to isolate the drop, with a lower step for the player.
    for n in range(5):
        box(f,157+n*143,526-n*44,143,173+n*44,GRID)
    box(f,872,537,166,162,GRID)
    f.line(1038,537,1038,766,R,7)
    f.text(472,738,'계단',37,M)
    f.text(1160,765,'절벽',37,R)
    f.dot(950,494,G,27)
    f.text(914,586,'나',40,G)
    u=clamp((t-cue('05',2,.21))/4.8)
    v=clamp((t-cue('05',3,.43)-.8)/2.4)
    x=198+599*u+352*v
    y=476-171*u+396*v*v
    if v<1:
        f.dot(x,y,R,26)
    else:
        ring(f,1150,702,26,R)
    for k in range(14):
        p=k/14
        f.dot(797+352*p,305+396*p*p,Y,6)
    f.arrow(1080,552,1148,697,Y)
    f.text(240,253,'추격하는 적',41,R)
    f.text(1328,301,'검은 숲의 정원',47,Y,'l')
    if t>=cue('05',3,.43):
        f.text(1328,440,'지형과 추격',43,WHITE,'l')
    if t>=cue('05',4,.64):
        f.text(1328,585,'낙하로 소울 획득',46,G,'l')
    f.note('적이 계단을 따라오다 떨어지는 경우를 단순화했습니다')
    return f


def decision(t):
    f=Frame('다음 전투에는 무엇이 남을까?', '개발자의 판단  ·  가정')
    f.text(692,227,'첫 전투',39,M)
    f.text(1153,227,'다음 전투',39,M)
    f.text(1614,227,'그다음 전투',39,M)
    for j,row in enumerate((('지형 활용','거리 조절','공격 타이밍'),('지형 활용','지형 활용','지형 활용'))):
        if j and t<cue('06',3,.4):
            continue
        y=375+247*j
        c=(G,R)[j]
        f.text(109,y,'한 번 발견' if not j else '계속 반복',46,c,'l')
        for i,name in enumerate(row):
            x=692+i*461
            if i:
                f.arrow(x-304,y,x-166,y,GRID,7)
            f.text(x,y,name,43,WHITE)
            f.line(x-105,y+59,x+105,y+59,Y if name=='지형 활용' else G,7)
    f.note('다음에도 똑같은 행동만 하게 된다면 발견이 숙제로 바뀝니다')
    return f


def metal(t):
    f=Frame('여러 번의 전투가 한 턴의 긴장으로','드래곤 퀘스트  ·  원리 도식')
    f.text(133,262,'보통의 전투',45,M,'l')
    for i in range(5):
        x=625+i*245
        f.dot(x,263,M,28)
        if i<4:
            f.line(x+30,263,x+213,263,GRID)
    f.line(119,382,1799,382)
    f.text(133,571,'메탈 슬라임',46,Y,'l')
    f.dot(637,566,Y,28)
    f.arrow(688,547,934,463,G)
    f.text(991,466,'처치',46,G,'l')
    f.text(1274,466,'많은 경험치',46,WHITE,'l')
    if t>=cue('07',3,.35):
        f.arrow(688,588,934,686,R)
        f.text(991,685,'도주',46,R,'l')
        f.text(1274,685,'사라진 기회',46,WHITE,'l')
    f.note('점은 반복을 뜻합니다. 실제 전투 횟수는 작품마다 다릅니다.' if t<cue('07',4,.5)
           else '도망가기 전까지 한 번 더 공격할 수 있을까요?')
    return f


def chest(t,grab):
    f=Frame('열기 직전으로 돌아가면 달라질까요?', '보상 상자  ·  가정')
    # Still details from the recorded Unity test provide a consistent item key.
    for i,(title,label) in enumerate((('저장','열기 직전'),('상자 열기','물약 획득'),('다시 열기','무엇이 나올까?'))):
        if i and t<cue('08',2 if i==1 else 4,.24 if i==1 else .6):
            continue
        x=362+597*i
        f.text(x,287,title,50,Y)
        if i:
            f.arrow(x-419,485,x-197,485,M)
        if i==0:
            box(f,x-135,412,270,150,GRID)
            f.line(x-135,470,x+135,470,Y,7)
            box(f,x-20,454,40,46,Y)
        elif i==1:
            f.pic(x-116,390,232,190,grab('draw',3.5),(156,499,388,689))
            ring(f,x,481,76,VIOLET)
        else:
            f.text(x,487,'?',111,G)
        f.text(x,687,label,46)
    f.note('이번에 필요한 보상은 동전입니다')
    return f

def rewards(s,t,grab):
    same=s=='09'
    f=Frame('같은 순서로 뽑았더니' if same else '오른쪽의 시작 상태만 바꿨더니',
            'Unity  ·  난수 생성기 비교')
    a,b,*_ = PLAY[s]
    elapsed=t-lead(s)
    end=elapsed>=b-a
    sec=(3.5 if same else 14.75) if elapsed<0 else min(b,a+elapsed)
    raw=grab('draw',sec)
    f.text(960,225,'물약',39,VIOLET)
    f.text(741,225,'보석',39,REDGEM)
    f.text(1182,225,'동전',39,Y)
    for i,x in enumerate((107,996)):
        f.text(x+407,340,'같은 시작 상태' if same else ('기존 상태','다른 시작 상태')[i],43,(G,Y)[i])
        left=96+864*i
        f.pic(x,401,814,302,raw,(left,488,left+814,790))
        # Six reward slots are 93 screen pixels apart in the native recording.
        if end or (not same and elapsed<4):
            ring(f,x+177-77*i,505,49,G if same or not i else Y)
            if same:
                ring(f,x+548-77*i,505,49,Y)
        f.text(x+403,661,('왼쪽  ·  ','오른쪽  ·  ')[i]+('정지' if end or elapsed<0 else '기본 속도'),32,WHITE)
    if same:
        label='같은 시작 상태에서 같은 순서로 뽑으면 결과도 같습니다'
        if t>=cue(s,5,.71):
            label='첫 번째는 물약, 다섯 번째는 동전입니다'
    elif t<cue(s,5,.64):
        label='첫 칸에 놓인 물약과 동전을 비교해 보세요'
    else:
        label='설계 제안   ·   상자 앞에서 한 번 더 고를 수 있다면?'
    f.note(label)
    return f


def ending(t,grab):
    f=Frame('천장이 끝나는 곳에서','슈퍼 마리오브라더스  ·  1-2')
    if t>=14.37:
        roof(f,grab,114.25,141,210,562,(.485,.83,.106))
        roof(f,grab,115.5,1217,210,562,(.543,.78,.134))
        f.arrow(781,455,1136,455,G)
        f.text(960,375,'다시 판단',43,G)
        f.text(423,786,'발판에 착지',42)
        f.text(1499,786,'바로 앞의 적',42)
        if t>=cue('11',7,.88):
            f.text(960,854,'경쟁에서는 두 사람 모두에게 공정해야 합니다',39,Y)
    else:
        slow=t>=8.65
        sec=113.37+(t-8.65)/4 if slow else 106.85+t
        roof(f,grab,sec)
        f.text(944,276,'1/4 속도' if slow else '기본 속도',44,G,'l')
        if slow:
            list_lines(f,944,433,[('천장의 끝',Y),('움직이는 발판',WHITE),('다음 적의 위치',WHITE)])
        else:
            list_lines(f,944,433,[('아래의 적과 동전',WHITE),('천장 끝은 어디일까요?',Y)])
        f.text(960,849,'내려오는 발과 움직이는 발판을 같이 보세요' if slow else
               '마리오는 동전 숫자 옆에 있습니다',39)
    return f


def recap(t,grab):
    f=Frame('묘수를 고치기 전에','오늘의 정리')
    roof(f,grab,104.65,122,209,568,(.47,.068,.058))
    roof(f,grab,114.25,1230,209,568,(.485,.83,.106))
    f.text(406,810,'스스로 찾아낸 여유',41,Y)
    f.text(1514,810,'다시 선택하는 순간',41,G)
    f.arrow(770,473,1148,473,G)
    f.text(960,381,'그다음에는?',44,WHITE)
    return f


def render(scene,progress,grab):
    full=REFERENCE_SECONDS[scene]
    t=min(round(full*progress*60)/60,full-1/60)
    if scene in ('03','04'):
        return genre(scene,t).im
    if scene in ('05','06','07'):
        return {'05':cliff,'06':decision,'07':metal}[scene](t).im
    if scene in ('09','10'):
        return rewards(scene,t,grab).im
    return {'01':intro,'02':rewind,'08':chest,'11':ending,'12':recap}[scene](t,grab).im
