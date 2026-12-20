"""GE05. Preserve both 3DS screens. A second crop reads details, not a simulated game input."""
from PIL import Image
from early import Frame, BG, G, GRID, M, R, WHITE, Y

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1, 17)),
                             (22,25,22,23,25,23,21,23,26,24,24,26,24,24,23,10)))
CUE_FRAMES = {}
# All real-time sources run at 60 Hz. Stop before the black cut after Round 1.
TAKES = {"01": ("pit",4260,690), "03": ("pit",1410,600), "04": ("pit",2160,810),
         "05": ("pit",4440,360), "08": ("pit",4920,720), "09": ("pit",3300,840),
         "13": ("hero",1680,480), "14": ("hero",4350,744)}
CREDIT = "SpectreBull  ·  LongplayArchive"
GATE = (120, 4, 855, 604)
STATUS = (86,649,879,1296)


def cue(scene,n,ratio):
    marks = CUE_FRAMES.get(scene,())
    return marks[n-1] if n<=len(marks) else round(60*REFERENCE_SECONDS[scene]*ratio)


def audio_windows(scene):
    if scene not in TAKES:
        return ()
    key,start,length=TAKES[scene]
    return ((key,0.,length/(60*REFERENCE_SECONDS[scene]),start/60,(start+length)/60),)


def heart(f,x,y,r,c=R):
    for d in (-1,1):
        f.d.ellipse((x+d*r-r,y-r,x+d*r+r,y+r),fill=c)
    f.d.polygon([(x-2*r,y),(x+2*r,y),(x+round(r*1.77),y+r//2),
                 (x,y+round(2.57*r)),(x-round(r*1.77),y+r//2)],fill=c)


def vessel(f,spill=False):
    # Editorial symbol, not the game's user interface.
    d=f.d
    d.rounded_rectangle((268,425,644,621),radius=85,fill=GRID,outline=G,width=6)
    d.rounded_rectangle((239,396,673,442),radius=18,fill=BG,outline=G,width=8)
    for x in (326,586):
        f.line(x,612,x-9,646,G,18)
    for x,y in ((406,347),(505,305),(458,242)):
        heart(f,x,y,17)
    heart(f,456,502,34,Y)
    if spill:
        for x,y in ((689,448),(744,515),(771,603)):
            heart(f,x,y,14)


def scale(f,y,mode):
    # Keep 2.0 at 2/9 of the interval. 5.0 is a gate requirement, not a second default.
    color=G if mode=="low" else Y
    center=488
    f.line(144,y,1692,y,GRID,13)
    if mode=="low":
        f.arrow(center,y,144,y,G,11)
    elif mode=="high":
        f.arrow(center,y,1004,y,Y,11)
    for n in (0,2,5,9):
        x=144+n*172
        active=(mode=="high" and n==5) or (mode=="low" and n==0)
        c=color if active else WHITE if n==2 else M
        f.dot(x,y,c,18 if active else 12)
        f.text(x,y+62,f"{n}.0",51 if active else 43,c)
    f.text(center,y-55,"기본",39,WHITE)


def mark_gate(f,grab,x=90,y=195):
    f.pic(x,y,735,600,grab("pit",77),GATE)
    f.dot(x+360,y+233,Y,68,True)


def pit_run(grab,scene,i):
    _,start,length=TAKES[scene]
    if i>=length:
        return ENDS[scene](grab,i)
    titles={"01":"열쇠를 찾기 전에  ·  문에 적힌 5","03":"지상전 직전  ·  아래 화면의 기록",
            "04":"기본 난이도 2.0에서의 지상전","05":"단서  ·  문에 적힌 숫자",
            "08":"싸움이 끝난 뒤라면?  ·  지상전 관찰","09":"조준하고, 피하고, 아이템을 챙기고"}
    f=Frame(titles[scene],CREDIT+"  ·  1배속")
    raw=grab("pit",(start+i)/60)
    f.im.paste(raw.resize((580,696),Image.Resampling.BILINEAR),(92,172))
    if scene=="03":
        # The status screen only lasts a moment. Label the held frame explicitly.
        f.pic(744,238,592,483,grab("pit",23.5),STATUS)
        f.text(1040,801,"하단 화면  ·  중간 기록 정지",37,M)
        f.text(1575,392,"기본 난이도",43,WHITE)
        f.text(1575,489,"2.0",78,Y)
        if i>=cue("03",4,.41):
            f.text(1575,625,"획득 하트  279",43,G)
    else:
        f.im.paste(raw.crop((0,0,1080,648)),(750,195))
        f.d.rectangle((92,172,671,518),outline=G,width=4)
        f.arrow(685,356,738,356,G,6)
    return f.im


def locked(grab,i):
    f=Frame("조건은 출발할 때 정해집니다", "첫 번째 장  ·  정지 판독")
    mark_gate(f,grab)
    f.text(1330,313,"문에 적힌 숫자",46,M)
    f.text(1330,473,"5",130,Y)
    f.text(1330,688,"출발 전에 뭘 골랐을까?",53,G)
    return f.im


def names(grab,i):
    f=Frame("신 광신화 파르테나의 거울", "Nintendo 3DS")
    if cue("02",4,.33)<=i<cue("02",7,.66):
        f.pic(88,215,706,576,grab("pit",23.5),STATUS)
    else:
        f.pic(88,215,706,576,grab("pit",77),GATE)
    f.text(1328,260,"新・光神話 パルテナの鏡",47,M)
    f.text(1328,366,"Kid Icarus: Uprising",55,WHITE)
    f.line(895,474,1770,474,GRID)
    if i<cue("02",7,.66):
        f.text(1328,628,"쉬움   /   보통   /   어려움",46,M)
    else:
        f.text(1328,583,"악마의 솥",63,Y)
        f.text(1328,697,"The Fiend’s Cauldron",45,G)
    return f.im


def currency(grab,i):
    f=Frame("하트는 어디에 쓸까?", "원리 도식")
    f.pic(122,188,740,604,grab("pit",23.5),STATUS)
    heart(f,1037,386,43)
    f.text(1037,540,"하트",48,R)
    for n,(y,name) in enumerate(((314,"무기 구입"),(634,"난이도 조절"))):
        if not n or i>=cue("03",6,.71):
            f.arrow(1170,456,1320,y,G)
            f.text(1573,y,name,56,WHITE if not n else Y)
    f.text(498,844,"279는 이때까지 모은 하트",36,M)
    return f.im


def price(grab,i):
    f=Frame("난이도를 올리면", "출격 규칙  ·  원리 도식")
    vessel(f)
    f.text(1320,276,"더 적극적인 적",56,R)
    f.text(1320,376,"공격력과 방어력 상승",48,WHITE)
    if i>=cue("04",6,.58):
        f.line(930,448,1730,448,GRID)
        f.text(1320,533,"더 많은 하트",55,G)
        f.text(1320,628,"더 강한 무기를 얻을 기회",48,WHITE)
    f.text(960,810,"높은 난이도에 도전할 이유가 생깁니다",47,Y)
    return f.im


def threshold(grab,i):
    f=Frame("문은 5.0 이상에서 열립니다", "실제 문  ·  조건 설명")
    f.pic(91,200,530,433,grab("pit",77),GATE)
    f.pic(658,232,520,277,grab("pit",23.5),(278,781,893,1109))
    f.text(919,566,"이번 도전  2.0",44,M)
    unlocked=i>=cue("05",6,.58)
    f.text(1510,299,"다음에 고를 값" if unlocked else "지금은",44,M)
    f.text(1510,442,"5.0 이상" if unlocked else "2.0 < 5.0",67,Y)
    scale(f,734,"high" if unlocked else "base")
    return f.im


def loss(grab,i):
    f=Frame("하트를 걸고 출격했다면", "이어하기  ·  원리 도식")
    if i < cue("06",3,.24):
        mark_gate(f,grab)
        f.text(1320,354,"더 큰 도전에 거는 하트",53,Y)
        f.text(1320,547,"무기를 사는 데 쓸 수도 있다",46,WHITE)
        return f.im
    vessel(f,i>=cue("06",4,.34))
    f.text(461,763,"걸었던 하트",48,Y)
    steps=((3,"도중에 쓰러짐",WHITE),(4,"하트 일부 손실",R),
           (5,"이어하기 난이도 하락",G),(7,"좋은 장비를 얻을 기회 감소",Y))
    for j,(n,label,c) in enumerate(steps):
        if j and i<cue("06",n,.12*(n-1)):
            continue
        y=234+184*j
        f.text(1320,y,label,51,c)
        if j:
            f.arrow(1320,y-129,1320,y-55,M,6)
    return f.im


def easier(grab,i):
    f=Frame("반대쪽으로도 움직일 수 있습니다", "악마의 솥  ·  원리 도식")
    f.pic(90,213,631,339,grab("pit",23.5),(289,783,901,1112))
    heart(f,889,356,35)
    f.text(1381,308,"기본보다 낮출 때도",50,WHITE)
    f.text(1381,417,"하트를 사용",62,R)
    if i>=cue("07",5,.52):
        f.text(1381,543,"0.0에서는 거의 무적",45,G)
    scale(f,730,"low")
    return f.im


def dialog(grab,i):
    f=Frame("패배 뒤에 난이도가 내려가는 두 방식", "비교 도식")
    vessel(f,True)
    f.text(472,759,"하트가 흘러나옴",48,R)
    f.text(1340,247,"가상의 확인창",41,M)
    f.text(1340,351,"“쉬움으로 바꾸시겠어요?”",52,WHITE)
    f.line(875,471,1810,471,GRID)
    f.text(1340,576,"악마의 솥",44,Y)
    f.text(1340,685,"눈금이 내려간 채 이어하기",53,G)
    return f.im


def busy(grab,i):
    f=Frame("처음 하는 사람이 놓치기 쉬운 것", "지상전  ·  정지 판독")
    f.pic(104,190,565,678,grab("pit",68),(0,0,1080,1296))
    f.text(1254,298,"조준과 회피",53,WHITE)
    f.text(1254,410,"그 자리에서 바로 재개 불가",47,R)
    f.line(815,523,1692,523,GRID)
    f.text(1254,654,"2.0 아래가 보였을까?",57,Y)
    return f.im


def prompts(grab,scene,i):
    if scene=="10":
        stamp=60+i%300 if i<900 else 280
        count=min(2,i//300)
        tag="1배속  "+str(count+1)+"/3" if i<900 else "정지"
        title=("‘점프’가 뜨는 순간을 보세요", "왼쪽  ·  미리 보고 지나간 안내",
               "오른쪽  ·  뛰기 직전 나타난 안내")[count]
    else:
        if i>=max(353,cue("11",3,.30)):
            return proposal(grab,i)
        stamp=min(280,120+i//2)
        tag="절반 속도" if stamp<280 else "정지"
        title="뛰어오를 때 글자가 보이는 쪽은?"
    f=Frame(title,"Unity  ·  자체 시연  ·  "+tag)
    shot=grab("hint",stamp/60)
    for j,(a,label,c,active) in enumerate(((116,"먼저 안내",G,stamp<150),
                                          (1076,"장애물 앞에서 안내",Y,188<=stamp<421))):
        x=86+j*918
        f.text(x+414,219,label,46,c)
        f.pic(x,282,828,501,shot,(a,318,a+728,758))
        if active:
            f.d.rectangle((x+143,706,x+685,781),fill=BG,outline=c,width=5)
            f.text(x+414,743,"점프",44,c)
    f.text(960,843,"동일한 점프  ·  안내 글자만 확대",39,M)
    return f.im


def proposal(grab,i):
    f=Frame("필요한 순간에 설명을 놓는다면", "안내 문구 제안")
    f.pic(113,217,567,295,grab("pit",23.5),(284,798,896,1116))
    f.text(1281,277,"한 장을 시작할 때",43,M)
    if i>=cue("11",5,.45):
        f.text(1281,392,"이번 장만 쉽게 하고 싶다면",49,Y)
    if i>=cue("11",6,.56):
        f.text(1281,506,"하트를 써서 왼쪽으로 낮춰 보세요",45,G)
    scale(f,722,"low")
    return f.im


def redesign(grab,i):
    f=Frame("낮출 자유와 도전할 보상", "얌얌코딩의 설계 제안")
    f.pic(142,204,680,368,grab("pit",23.5),(306,790,899,1111))
    f.text(482,656,"더 쉽게 바꿀 때",46,WHITE)
    if i>=cue("12",4,.39):
        f.text(482,778,"언제든 무료",61,G)
    if i>=cue("12",5,.51):
        f.pic(1093,204,680,368,grab("pit",77),(144,52,944,485))
        f.text(1433,656,"어렵게 도전할 때",46,WHITE)
        f.text(1433,778,"더 좋은 무기와 숨은 길",51,Y)
    return f.im


def hero_run(grab,scene,i):
    _,start,length=TAKES[scene]
    first=scene=="13"
    if i>=length:
        return score(grab,first)
    title="클래식 모드  ·  출발 전" if first else "첫 라운드가 끝나면"
    f=Frame(title,CREDIT+"  ·  1배속")
    raw=grab("hero",(start+i)/60)
    f.im.paste(raw.resize((1216,684),Image.Resampling.BILINEAR),(352,178))
    return f.im


def score(grab,first):
    title="슈퍼 스매시브라더스 얼티밋" if first else "이 플레이에서는 0.7 상승"
    f=Frame(title,"용사  ·  클래식 모드  ·  정지")
    pair=((30,"2.2","30,320"),(31,"3.0","39,560")) if first else (
          (31,"3.0","39,560"),(84.5,"3.7","47,060"))
    for j,(t,n,points) in enumerate(pair):
        x=88+919*j
        raw=grab("hero",t)
        f.pic(x,187,822,462,raw,(0,0,1920,1080))
        f.text(x+411,720,n,65,(M,G)[j])
        f.text(x+411,825,points+"점",46,WHITE)
    f.arrow(763,722,1157,722,Y)
    return f.im


def home(grab,i):
    f=Frame("거실에서 다시 이 문을 만난다면", "큰 화면 구성 제안")
    mark_gate(f,grab)
    if i<cue("15",3,.27):
        f.pic(954,233,755,383,grab("pit",23.5),(262,768,942,1113))
        return f.im
    f.text(1330,260,"지금  2.0",58,M)
    f.text(1330,413,"문이 열리는 조건  5.0 이상",49,Y)
    if i>=cue("15",4,.44):
        f.line(928,521,1722,521,GRID)
        f.text(1330,634,"오늘은 지나가도 괜찮아요",48,WHITE)
    if i>=cue("15",6,.74):
        f.text(1330,758,"다음엔 도전할 이유가 생겼죠",45,G)
    return f.im


def recap(grab,i):
    f=Frame("다음에 다시 고르고 싶은 난이도", "오늘의 정리")
    mark_gate(f,grab)
    for j,(label,c) in enumerate((("막히면 낮출 길",G),("올리면 얻는 보상",Y),
                                  ("내가 정하는 다음 도전",WHITE))):
        if i>=cue("16",(1,2,3)[j],.31*j):
            f.dot(965,305+183*j,c,17)
            f.text(1045,305+183*j,label,56,c,"l")
    return f.im


ENDS={"01":locked,"03":currency,"04":price,"05":threshold,"08":dialog,"09":busy}
SCENES={"02":names,"06":loss,"07":easier,"12":redesign,"15":home,"16":recap}


def render(scene,progress,grab):
    total=round(REFERENCE_SECONDS[scene]*60)
    i=min(total-1,round(progress*total))
    if scene in ENDS:
        return pit_run(grab,scene,i)
    if scene in ("10","11"):
        return prompts(grab,scene,i)
    if scene in ("13","14"):
        return hero_run(grab,scene,i)
    return SCENES[scene](grab,i)
