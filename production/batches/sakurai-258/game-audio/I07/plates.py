"""I07. Footage stays at normal speed while the intro, tempo or return changes."""
from early import CaptureFrame as Frame, G, M, WHITE, GRID, Y, R

REFERENCE_SECONDS={f"{i:02}":sec for i,sec in enumerate(
    [26,15,17,25,16,17,16,19,30,15,17,18,17,17,16,22,17,10],1)}
CUE_FRAMES={}
FULL=(0,0,1920,1080)
CUTS={'01':285,'04':270,'09':420,'16':225}
SOLO_AUDIO_SCENES=tuple(CUTS)
PRESERVE_DYNAMICS=SOLO_AUDIO_SCENES
TITLES=["시작 신호에 맞춰 달라진 한 가지","좋아하는 노래를 대전용으로","후보는 넉넉하게 모으세요","팔이 돌아오기도 전에","시작선 앞에 놓을 소리","금방 끝나는 곡은 어떻게 늘릴까?","마지막에 한 번 더 힘주기","한 판 안에 절정이 들어올까?","다시 돌아왔을 때 전주도 들렸나요?","같은 곡도 맡는 사람에 따라","맡길 사람을 먼저 고르는 경우","아쉽다는 말을 들었을 때","장면과 함께 건네는 수정 요청","무엇을 다시 들을까요?","팬이 기다리는 한 소절","가락을 따라갈 수 있나요?","마지막 검수는 플레이하면서","편곡을 부탁하기 전에"]


def audio_windows(scene):
    head=0
    for sid,frames in CUTS.items():
        if sid==scene:
            return (('arena',0,frames*2/round(60*REFERENCE_SECONDS[scene]),head/60,(head+frames*2)/60),)
        head+=2*frames
    return ()


def match(f,n,t,k,grab):
    speed=n in (4,17)
    width=270 if speed else 285
    duration=width*2
    lead=duration+18 if n in (1,4) else 0
    if t<lead:
        phase=t%width if t<duration else width-1
    elif n==17:
        phase=min(t%450,419)
    else:
        phase=min((t-lead)%(width+41),width-1)
    frame=grab('fight' if speed else 'smash',((210 if speed else 2731)+phase)/60)
    f.pic(408,165,1104,621,frame,FULL)
    if t<lead:
        j=int(t>=width)
        label=('첫 번째','두 번째')[j]+'   ·   '+('팔이 뻗는 순간을 보세요' if speed else '음악이 언제 들어오나요?')
        f.text(960,840,label,37,(G,Y)[j])
    elif n==4:
        f.text(960,840,'같은 실황  ·  음악만 두 번째에 1.2배 빠르게',37)
    elif n==17:
        f.text(960,840,'시작, 절정, 반복이 어울리는지 한 판을 끝까지 듣기',36)
    else:
        f.line(408,801,1512,801,GRID,7)
        f.line(408,801,641,801,Y,8)
        f.dot(641,801,Y,10)
        f.dot(408+round(1104*phase/width),801,WHITE,9)
        f.text(960,851,'준비 구간  1초   ·   큰 글자가 가운데 올 때 음악 시작',34)
        if 58<=phase<=70:f.dot(641,801,Y,18,ring=True)


def loops(f,t,k):
    listening=t<840
    for j,y in enumerate((342,605)):
        spans=[(0,60,Y,'전주'),(60,225,G,'주요 부분')]
        if not j:spans.extend([(285,60,Y,'전주'),(345,75,G,'주요 부분')])
        else:spans.append((285,135,G,'주요 부분부터'))
        for offset,length,c,label in spans:
            x=303+offset*3
            blind=listening and offset>=285
            f.line(x+3,y,x+length*3-3,y,GRID if blind else c,52)
            if not blind:f.text(x+length*1.5,y-83,label,36,c)
        if not listening:
            f.line(1158,y+36,1158,y+78,M,5)
            f.arrow(1158,y+78,303+j*180,y+78,WHITE,5)
        if listening and t//420==j:
            x=303+(t%420)*3
            f.line(x,y-43,x,y+43,WHITE,9)
        f.text(1699,y,('처음','다음')[j],35,M)
    f.text(960,822,'어디로 돌아가는지 들어 보세요' if listening else
           '루프 지점  ·  다음 재생을 시작할 위치',38)


def count_bars(f,t,k):
    f.text(960,210,'경기 시간에 맞춰 볼 가상의 절정',39)
    for j,(label,length) in enumerate((('2분',120),('2분 30초',150),('곡의 절정',180))):
        y=362+149*j
        color=(G,Y,R)[j]
        f.text(213,y,label,39,color,'l')
        f.line(486,y,1621,y,GRID,19)
        stop=486+round(1135*length/180)
        f.line(486,y,stop,y,color,19)
        f.dot(stop,y,color,18)
        f.text(stop,y-59,('종료','종료','3분')[j],29,color)
    f.text(960,824,'절정이 3분에 오면 두 경기 모두 이미 끝났습니다.',37)


def shape(f,n,k):
    if n==3:
        for j in range(6):
            x=260+j*277
            chosen=j in (1,2,4)
            c=G if k<1 or chosen else M
            f.dot(x,366,c,35,ring=not chosen or k<1)
            f.text(x,472,('가','나','다','라','마','바')[j],42,c)
            if chosen and k>=1:
                f.arrow(x,549,x,635,G,6)
                f.text(x,697,'후보 선택',32,G)
        f.text(960,824,'예시  ·  후보 여섯 곡에서 세 곡으로',39)
        return
    if n in (6,15):
        parts=[('주제',G),('주제',G),('주제',G)]
        if n==15 or k>=2:parts[1]=('다른 곡',Y)
        for i,(label,c) in enumerate(parts):
            x=464+i*496
            f.line(x-228,458,x+228,458,c,18)
            f.text(x,361,label,45,c)
        f.text(960,665,'한 번 돌아온 가락을 알아볼 수 있나요?' if n==15 else '메들리  ·  여러 곡을 하나로 이어 연주하기',40)
        return
    for j,tempo in enumerate((1,1.12)):
        y=330+j*290
        f.text(153,y,('기존 속도','더 빠르게')[j],37,(G,Y)[j],'l')
        for i in range(8+j):
            x=468+round(i*157/tempo)
            f.dot(x,y,(G,Y)[j],17)
        if j*225<=k<(j+1)*225:
            pos=468+round((k%225)*157*tempo/28.125)
            f.line(pos,y-63,pos,y+63,WHITE,6)
    f.text(960,814,'같은 녹음을 두 가지 속도로 재생  ·  점은 박의 간격을 설명합니다',32,M)


def steps(f,n,k):
    items={2:[('가락','기억할 부분'),('반주와 빠르기','바꿀 부분'),('한 판','확인할 장면')],
          10:[('애착','좋아하던 곡'),('강점','자신 있는 표현'),('선택','맡아 보고 싶은 곡')],
          11:[('곡의 특징','복잡한 리듬'),('작업자의 강점','타악기'),('작업 시작','원곡과 함께')],
          12:[('게임을 하는 사람','조금 아쉬워요'),('음향 감독','장면과 시각 지정'),('편곡자','다음 시안')],
          14:[('빠르기와 강약','힘을 줄 순간'),('채보','원곡과 다른 음'),('편곡 방향','장면과의 어울림')],
          18:[('경기 시작','전주를 넣을까?'),('절정과 반복','끝나기 전에 올까?'),('가락','무엇을 기억할까?')]}[n]
    for j,(label,note) in enumerate(items):
        x=393+j*567
        c=G if j<=k or n==18 else M
        f.text(x,349,label,41,c)
        f.dot(x,486,c,25,ring=c==M)
        if j<2:f.arrow(x+51,486,x+516,486,GRID,8)
        f.text(x,623,note,37)


def render(scene,progress,grab):
    n=int(scene)
    span=round(REFERENCE_SECONDS[scene]*60)
    t=round(progress*span)
    count=[4,3,4,4,4,4,4,4,4,3,4,4,4,4,4,4,4,2][n-1]
    lead=2*CUTS[scene]+18 if scene in CUTS else 0
    starts=CUE_FRAMES.get(scene) or [lead+round(j*(span-lead)/count) for j in range(count)]
    k=sum(t>=m for m in starts[1:])
    tag='얌얌코딩  ·  편곡 설계'
    if n in (1,5,7,13):tag='대난투 얼티밋  ·  LongplayArchive'
    if n in (4,17):tag='ARMS  ·  LongplayArchive'
    if n in (9,16):tag='Wholesome  ·  Kevin MacLeod'
    f=Frame(TITLES[n-1],tag)
    if n in (1,4,5,13,17):
        match(f,n,t,k,grab)
    elif n==7:
        f.pic(408,172,1104,621,grab('peach',12+min(659,t//2)/60),FULL)
        f.text(960,839,'공중과 지상을 오가는 장면  ·  절반 속도',37)
    elif n==8:
        count_bars(f,t,k)
    elif n==9:
        loops(f,t,k)
    elif n in (3,6,15,16):
        shape(f,n,t if n==16 else k)
    else:
        steps(f,n,k)
    return f.im
