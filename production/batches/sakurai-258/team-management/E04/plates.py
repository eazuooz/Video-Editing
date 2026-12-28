"""TM04. Staffing examples are hypothetical. The Unity input gate is measured."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((22,24,25,27,30,31,31,33,29,28,27,28,26,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
COOK="오버쿡드! 2   ·   Team17 공식 예고편"
CAM="Unity   ·   자체 시연"
PLAN_LABEL="가상의 방 제작 일정"
ROOM=(76,315,1844,800)


def audio_windows(scene):
    return []


def cue(s,k,fallback):
    frames=CUE_FRAMES.get(s,())
    return frames[k-1] if len(frames)>=k else round(REFERENCE_SECONDS[s]*60*fallback)


def step(s,i,*marks):
    return sum(i>=cue(s,k,t) for k,t in enumerate(marks,2))


def pic(f,src,x,y,w,h,crop=None):
    if crop:
        src=src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def progress(i,a,b):
    return clamp((i-a)/max(1,b-a))


def end(s):
    return round(60*REFERENCE_SECONDS[s])


def box(f,x,y,w,h,c):
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=8,fill=c)


def ring(f,x,y,r):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,Y,r,True)


def excerpt(i,clips):
    for start,count in clips:
        if i<count:
            return start+i/60
        i-=count
    return None


def raft(i,grab):
    f=Frame("손이 더 필요하다면 어느 쪽일까?",COOK)
    k=step("01",i,.24,.49,.76)
    # Each cut is an independent kitchen. Their real cooking times are unknown.
    t=excerpt(i,((30.12,81),(24.42,95),(28.26,90)))
    pic(f,grab("cook",30.32 if t is None else t),79,178,1216,684)
    f.text(1566,259,"주방 배치 예시" if t is not None else "우리 주방이라면",42,M)
    if t is None:
        for j,(x,y,w,h) in enumerate(((495,270,474,167),(391,549,670,299))):
            f.d.rounded_rectangle((x,y,x+w,y+h),14,outline=BG,width=11)
            f.d.rounded_rectangle((x,y,x+w,y+h),14,outline=(G,Y)[j],width=7)
    f.text(1566,405,"위쪽   ·   두 명" if not k or t is not None else "위에서 재료 손질",47,G)
    f.text(1566,554,"아래   ·   두 명" if not k or t is not None else "아래에서 익히기",47,Y)
    f.text(1566,736,("서로 다른 장면" if t is not None else ("위아래로 나눈 주방","손질이 밀렸다면?","위에 둘을 더?","냄비가 꽉 찼다면?")[k]),43,WHITE)
    return f


def object_strip(f,grab,t,high=False):
    pic(f,grab("door",t),76,243,1768,485,ROOM)
    if high:
        for j,(x,target,txt) in enumerate(((227,465,"상자"),(896,475,"문"),(1311,432,"벽"),(1648,686,"바닥"))):
            f.text(x,200,txt,43,(G,Y)[j%2])
            x0=(445,888,1311,1631)[j]
            f.arrow(x,235,x0,target,BG,11)
            f.arrow(x,235,x0,target,(G,Y)[j%2],6)


def room(i,grab):
    k=step("02",i,.14,.41,.61,.83)
    f=Frame("네 명에게 네 명 더 붙여 주면?",CAM)
    object_strip(f,grab,.64+i/60 if i<259 else 3.14,k>=3)
    f.note(("마감이 다가오는 어느 팀","4명에서 8명으로","작은 방 한 칸을 준비합니다.","네 가지를 함께 넣어 봅니다.","제작 시간은 지금부터 가정합니다.")[k])
    return f


def time_labels(f,x,unit,n,y):
    for j in range(n+1):
        f.text(x+j*unit,y,str(j)+("시간" if j==n else ""),35,M)
        f.line(x+j*unit,y+42,x+j*unit,y+56,M,3)


def schedule_row(f,x,y,unit,people,show_review=True):
    hours=(4+people-1)//people
    f.text(186,y,str(people)+"명",50)
    for j in range(hours):
        box(f,x+j*unit+3,y-39,unit-6,78,G)
        label=("문","상자","벽","바닥")[j] if people==1 else ("두 가지" if people==2 else "네 가지")
        f.text(x+(j+.5)*unit,y,label,35,BG)
    if show_review:
        box(f,x+hours*unit+3,y-39,unit*2-6,78,Y)
        f.text(x+(hours+1)*unit,y,"합치고 검사",38,BG)
        f.text(x+(hours+2)*unit+43,y,f"{hours+2}시간",43,Y,"l")


def few(i):
    k=step("03",i,.16,.43,.62,.84)
    f=Frame("둘이 나누면 얼마나 줄어들까?",PLAN_LABEL)
    time_labels(f,355,208,6,242)
    schedule_row(f,355,405,208,1,k>=1)
    if k>=3:
        schedule_row(f,355,621,208,2,k>=4)
    else:
        f.text(955,630,"한 명이 한 가지를 한 시간에 만듭니다." if not k else "네 가지가 다 모여야 마지막 검사를 시작합니다.",46,M)
    f.note(("민트색 한 칸은 한 시간입니다.","노란 구간은 한 사람이 두 시간 동안 맡습니다.","4시간 + 2시간 = 6시간","한 사람에게 두 가지씩","2시간 + 2시간 = 4시간")[k])
    return f


def many(i):
    k=step("04",i,.19,.39,.63,.77)
    f=Frame("넷에서 여덟으로 늘려도",PLAN_LABEL)
    time_labels(f,355,208,6,206)
    for j,n in enumerate((1,2,4,8)):
        y=332+j*131
        if n==8 and k<2:
            f.text(186,y,"8명",50)
            f.text(510,y,"몇 시간?",43,M)
        else:
            schedule_row(f,355,y,208,n)
    if k>=3:f.line(979,540,979,773,WHITE,6)
    f.note(("네 가지를 동시에 만들면 한 시간","한 가지에 한 명만 붙을 수 있다면?","마지막 두 시간은 그대로입니다.","네 명도 여덟 명도 세 시간","이제 노란 구간을 들여다볼 차례입니다.")[k])
    return f


def work(i,grab):
    f=Frame("일한 양과 기다린 시간은 다릅니다.",PLAN_LABEL)
    k=step("05",i,.19,.35,.55,.69,.82)
    for j in range(4):
        y=273+j*129
        f.text(173,y,("첫 번째","두 번째","세 번째","네 번째")[j],38,M)
        box(f,309,y-39,219,78,G)
        f.text(415,y,"제작 1시간",33,BG)
        if not j:
            box(f,543,y-39,446,78,Y)
            f.text(766,y,"조립과 검사 2시간",40,BG)
        elif k>=4:
            f.arrow(550,y,702,y,BLUE,6)
            f.text(836,y,"다른 일 가능",36,BLUE)
    pic(f,grab("door",4.55),1086,207,732,365,(99,316,1068,799))
    f.text(1455,631,"작업량   4 + 2 = 6인시" if k>=2 else "나눠 맡은 작업",43,G)
    if k>=3:f.text(1455,719,"경과   1 + 2 = 3시간",44,Y)
    f.note(("민트색 네 칸은 동시에 일합니다.","네 명 가운데 한 명이 조립까지","한 명이 한 시간 일하면 1인시","완성까지는 세 시간","나머지 세 명은 다음 방으로 갈 수 있습니다.","이 방을 시험할 사람은 조립을 기다립니다.")[k])
    return f


def parallel(i):
    f=Frame("한 명 더 온다면 무슨 일을 맡길까?",PLAN_LABEL)
    k=step("06",i,.17,.34,.56,.71,.86)
    time_labels(f,529,351,3,210)
    for j,(lab,y) in enumerate((("4명으로",358),("제작자 4명",542),("새 동료 1명",684))):
        f.text(250,y,lab,46,(WHITE,G,BLUE)[j])
        if j<2:
            box(f,534,y-46,337,92,G)
            f.text(700,y,"부품 네 개",43,BG)
        if j==0 or j==1 and k>=4:
            box(f,888,y-46,337,92,Y)
            f.text(1057,y,"검사" if not j else "통합 확인",41,BG)
        if not j:
            box(f,1238,y-46,337,92,Y)
            f.text(1406,y,"통합 확인",41,BG)
    f.line(111,450,1730,450,GRID,4)
    f.line(78,497,78,731,BLUE,5)
    if k>=3:
        box(f,534,639,337,92,BLUE)
        f.text(700,685,"모형 검사",40,BG)
        f.arrow(881,680,973,604,BLUE,7)
    if k>=4:
        f.line(1231,472,1231,752,WHITE,5)
        f.text(1391,543,"2시간",49,Y)
    f.note(("일을 다시 나눠 봅시다.","문과 벽이 맞물릴 치수를 먼저 정합니다.","한 시간은 모형으로 미리 검사할 수 있다고 가정합니다.","모형 검사를 제작과 동시에","같은 6인시   ·   경과는 3시간에서 2시간으로","다음 동료가 지금 바로 할 수 있는 일은?")[k])
    return f


def team(i):
    f=Frame("열 명이 하루 동안 한 일","별도 가정   ·   한 사람당 8시간")
    k=step("07",i,.17,.34,.53,.70,.92)
    # A unit represents one person-hour. Rows are not assigned people.
    for n in range(80):
        x=99+(n%10)*96
        y=234+(n//10)*63
        c=(G if n<56 else Y) if k>=3 else M if k else GRID
        box(f,x,y,82,49,c)
    f.text(99,786,"한 칸은 1인시",36,M,"l")
    f.text(1448,276,"10명 × 8시간",52,WHITE)
    if k>=1:f.text(1448,376,"전체 80인시",49,WHITE)
    if k>=2:f.text(1448,505,"일정 · 외부 협의 · 검토",40,Y)
    if k>=3:f.text(1448,584,"조율 24인시",47,Y)
    if k>=4:f.text(1448,715,"직접 제작 56인시",48,G)
    f.text(1096,850,("누가 치수를 정하고 확인했을까요?","이번에는 한 팀의 하루입니다.","조율도 일정에 들어가는 일입니다.","여럿이 쓴 시간을 합쳐 24인시","56인시 = 7명 × 8시간","팀과 시기에 따라 달라지는 예시입니다.")[k],38)
    return f


def lead(i,grab):
    k=step("08",i,.15,.32,.49,.63,.85)
    f=Frame("팀장이 오늘 만든 상자가 0개라면?",PLAN_LABEL)
    t=5.03+i/60 if i<268 else 5.78
    pic(f,grab("door",t),96,249,1004,470,(76,316,1104,797))
    if k>=2:
        for x,y,c in ((480,432,G),(956,361,Y)):
            f.line(x-82,y,x+82,y,BG,13)
            f.line(x-82,y,x+82,y,c,7)
    f.text(1460,314,"직접 제작" if k<2 else "팀 전체 검토",44,M)
    a,b=(("상자를 잘 만들던","우리 팀원"),("오늘 만든 상자","0개"),("문에 비해 상자가","너무 큰가요?"),("다른 방도 만들기","전에 확인"),("기획 책임자와","개발 책임자"),("검토한 시간도","일정에 반영"))[k]
    f.text(1460,466,a,49,WHITE)
    f.text(1460,560,b,57,Y)
    f.note("Unity 예시   ·   크기는 가상의 검토 질문입니다." if k>=2 else "오늘 직접 만든 개수만 보고 판단해 볼까요?")
    return f


def onboarding(i):
    f=Frame("입사일과 첫 작업 완료일 사이","새 팀원의 하루")
    k=step("09",i,.20,.46,.66,.84)
    for j,(lab,a,b) in enumerate((("도구","어떤 버전으로","열까요?"),("보안","어디까지 볼 수","있을까요?"),("규칙","어느 수정을 먼저","합칠까요?"))):
        x=371+590*j
        c=(G,Y,BLUE)[j]
        f.text(x,267,lab,54,c)
        f.line(x-209,337,x+209,337,c if k>=1+(j==2) else GRID,7)
        if k>=1+(j==2):
            f.text(x,451,a,45)
            f.text(x,533,b,45)
    f.text(211,711,"합류",40)
    f.arrow(338,713,1399,713,M,8)
    f.text(1610,711,"첫 작업 완료",45)
    f.note("기준을 배우고 함께 맞추는 시간을 계획합니다." if k>=3 else "처음 문을 열기 전에 확인할 것들")
    return f


def gate(f,n):
    for j,x in enumerate((425,1468)):
        ready=n>=(DOOR_OPEN,INPUT_ON)[j]
        c=G if ready else R if j else Y
        f.dot(x-249,205,c,17)
        f.text(x,205,("문 열림 완료" if ready else "문이 열리는 중" if n>300 else "문 열기 전") if j==0 else ("이동 허용" if ready else "이동 대기"),45,c)


DOOR_OPEN = 720
INPUT_ON = 840


def control_marker(f, n, left=76, top=243, scale=1):
    # DS17/03, bottom HUD bar in the video crop. Keep the original fill visible.
    c = R if n < INPUT_ON else G
    x, y = left + round(154*scale), top + round(433*scale)
    w, h = round(500*scale), round(24*scale)
    f.d.rounded_rectangle((x-10,y-10,x+w+10,y+h+10),8,outline=BG,width=8)
    f.d.rounded_rectangle((x-9,y-9,x+w+9,y+h+9),7,outline=WHITE,width=4)
    f.arrow(x+w+95,y+h//2,x+w+22,y+h//2,BG,14)
    f.arrow(x+w+95,y+h//2,x+w+22,y+h//2,c,7)


def screen(i,grab):
    f=Frame("문이 열리면 바로 움직일 수 있을까?",CAM)
    # Start with one uninterrupted run. Use the replay only during the question.
    if i<780:
        n=276+i
        note="기본 속도   ·   왼쪽 아래 조작 표시를 보세요."
    else:
        n=min(904,696+i-780)
        note="다시 보기   ·   문이 열린 뒤 발이 언제 움직이는지 보세요."
    object_strip(f,grab,n/60)
    gate(f,n)
    if i>=780:
        control_marker(f,n)
    f.note(note)
    return f


def wait(i,grab):
    f=Frame("같은 장면을 보고도 완료 시점이 다르다면?",CAM)
    k=step("11",i,.24,.40,.64,.85)
    if i<444:
        n=696+i//2
        object_strip(f,grab,n/60)
        gate(f,n)
        control_marker(f,n)
        # A single scale measures source time even at half speed.
        span=min(INPUT_ON-DOOR_OPEN,max(0,n-DOOR_OPEN))
        f.line(484,766,1436,766,GRID,12)
        x=484+round(952*span/(INPUT_ON-DOOR_OPEN))
        if span:
            f.line(484,766,x,766,G if n>=INPUT_ON else Y,12)
        f.dot(x,766,WHITE,12)
        f.text(443,766,"문 열림",35,Y,"r")
        f.text(1477,766,"이동 허용",35,G if n>=INPUT_ON else M,"l")
        f.note("0.5배속   ·   시연 속 대기 시간   %d / 120프레임" % span)
    else:
        for j,n in enumerate((DOOR_OPEN,INPUT_ON)):
            x=83+j*903
            src=grab("door",n/60)
            pic(f,src,x,275,843,409,(76,315,1074,800))
            control_marker(f,n,x,275,843/998)
            f.text(x+421,217,("12초   ·   문 열림","14초   ·   이동 허용")[j],47,(Y,G)[j])
            f.text(x+421,740,("전진 입력 대기","전진 입력 허용")[j],40,(R,G)[j])
        f.note("시연에 넣은 대기 시간   ·   14초 − 12초 = 2초" if k<3 else "최종 검사에서 확인할 시점은 어디일까요?")
    return f


def present(i,grab):
    k=step("12",i,.20,.39,.58,.78)
    f=Frame("이번에 만든 걷기 동작을 보여 준다면","가상 발표   ·   캐릭터 팀")
    n=850+i if i<311 else 946
    pic(f,grab("door",n/60),112,210,875,560,(599,313,1356,798))
    f.text(1439,274,"Unity   ·   걷기 시연",39,M)
    a,b=(("새 걷기 동작을","만들었습니다."),("어떤 질문을","해 볼까요?"),("첫발을 떼기까지","답답하지 않나요?"),("동작과 입력이","만나는 지점"),("처음 보는 사람에게","직접 설명해 보기"))[k]
    f.text(1439,445,a,51)
    f.text(1439,553,b,52,Y)
    f.note("기본 속도" if i<311 else "발표의 끝에 플레이어 입장에서 한 가지를 묻습니다.")
    return f


def return_to_kitchens(i,grab):
    f=Frame("같은 인원도 어디서 돕느냐에 따라",COOK)
    k=step("13",i,.23,.42,.61,.80)
    t=excerpt(i,((26.30,95),(33.28,82),(35.13,64)))
    if t is not None:
        pic(f,grab("cook",t),403,164,1114,627)
    else:
        for j,t in enumerate((26.97,33.36,35.16)):
            x=83+j*590
            pic(f,grab("cook",t),x,287,566,318)
            f.text(x+283,680,("나뉜 작업대","가운데 놓인 재료","엇갈리는 통로")[j],43,(G,Y,BLUE)[j])
    f.note(("서로 다른 세 주방을 봅니다.","만들 사람이 필요한 곳","함께 확인할 시간이 필요한 곳","완성된 방을 처음 보는 사람","출시 전에 직접 플레이해 볼 시간을 남깁니다.")[k])
    return f


def recap(i,grab):
    f=Frame("한 사람을 더 부르기 전에","오늘의 정리")
    f.text(471,232,"당장 나눠 맡을 일",50,G)
    f.text(1392,232,"함께 기다리는 일",50,Y)
    for j,t in enumerate(("문","상자","벽","바닥")):
        y=340+86*j
        box(f,112,y,228,63,G)
        f.text(226,y+31,t,37,BG)
    box(f,353,340,480,63,Y)
    f.text(593,371,"조립과 검사",39,BG)
    for j in range(3):
        f.line(382,456+86*j,826,456+86*j,GRID,5)
    pic(f,grab("door",16.05),973,315,825,369,(76,319,1150,799))
    f.text(960,830,"새 동료가 바로 시작할 수 있나요?" if i<cue("14",2,.49) else "다 같이 기다리는 마지막 과정은 뭘까요?",44)
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    charts={"03":few,"04":many,"06":parallel,"07":team,"09":onboarding}
    if scene in charts:return charts[scene](i).im
    filmed={"01":raft,"02":room,"05":work,"08":lead,"10":screen,
            "11":wait,"12":present,"13":return_to_kitchens,"14":recap}
    return filmed[scene](i,grab).im
