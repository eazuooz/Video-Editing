"""TM03. First impressions, camera framing and a fictional test conversation."""
from pathlib import Path
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((18,24,24,26,24,24,22,25,23,23,26,22,25,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
RAY="레이맨 레전드   ·   NoCopyrightGameplays"
CAM="Unity   ·   자체 시연"
TEAM="가상 사례   ·   첫 구간 테스트"
LEFT=(65,262,925,738)
RIGHT=(995,262,1855,738)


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


def frame_num(i,first,last,rest):
    return first+i if first+i<=last else rest


def underline(f,x,y,w,tone):
    f.line(x,y,x+w,y,BG,12)
    f.line(x,y,x+w,y,tone,7)


def first(i,grab):
    f=Frame("게임을 다 만들고 나서 들은 말",TEAM)
    k=step("01",i,.27,.52,.72,.85)
    n=frame_num(i,90,390,273 if k<2 else 188)
    pic(f,grab("barrel",n/60),89,222,1037,574,LEFT)
    f.text(91,841,"Unity   ·   "+("기본 속도" if i<=300 else "같은 구간 다시 보기"),33,M,"l")
    f.text(1495,287,("회식 자리에서","동료","나와 동료","나","여러분이라면")[k],40,G)
    t,b=(("사실 그때 말이야…",""),("나도 나무통이","늦게 보이더라."),("언제부터?","첫날부터."),("그때 왜","말 안 했어?"),("이 의견,","언제 꺼낼까요?"))[k]
    f.text(1495,459,t,55)
    if b:f.text(1495,554,b,54,Y)
    return f


def still(f,grab,t,x,y,w):
    pic(f,grab("ray",t),x,y,w,round(w*9/16))


def watch(i,grab):
    k=step("02",i,.20,.40,.68,.87)
    f=Frame("어디를 먼저 보셨나요?",RAY)
    if i<750:
        still(f,grab,62+i/60,385,168,1150)
        f.text(960,855,"기본 속도   ·   다음에 눈이 가는 곳을 따라가 보세요.",34,M)
    else:
        for j,(t,label) in enumerate(((64.77,"눈 달린 덩굴"),(68.18,"초록색 친구"),(71.78,"조작 안내"))):
            x=86+592*j
            still(f,grab,t,x,300,564)
            f.text(x+282,711,label,45,Y if j==2 and k>=3 else G)
        f.note("동그라미 버튼으로 친구에게 눈을 찌르게 하는 안내입니다.")
    return f


def newcomer(i,grab):
    f=Frame("처음 보는 사람이 알려 줄 수 있는 것",RAY)
    k=step("03",i,.21,.43,.61,.84)
    if i<198:
        still(f,grab,69.45+i/60,389,172,1142)
        f.text(960,849,"조작 안내가 등장하는 구간   ·   기본 속도",38,M)
        return f
    x,y,w=87,224,1088
    still(f,grab,71.78,x,y,w)
    if k!=1:
        underline(f,x+603,y+248,463,Y)
    if k>=1:
        ring(f,x+672,y+353,69)
    f.text(1487,296,("버튼을 봤다면","동작을 봤다면","처음이었다면","이 말을 듣고 싶어요","다음 시도부터")[k],44,G)
    a,b=(("안내가 뜨는","위치를 알아요."),("눈에 닿는 순간을","봤어요."),("어디를 보죠?",""),("덩굴을 보다가","안내를 놓쳤어요."),("이미 어디에 뜰지","알고 있습니다."))[k]
    f.text(1487,476,a,53)
    if b:f.text(1487,566,b,49,Y)
    return f


def tomorrow(i,grab):
    f=Frame("첫 플레이는 한 번뿐입니다.",TEAM)
    k=step("04",i,.21,.40,.58,.80)
    for j,(x,t) in enumerate(((368,3.14),(1294,4.60))):
        f.text(x,229,("오늘   ·   의견을 꺼내면","내일   ·   테스트가 끝나면")[j],45,(G,Y)[j])
        pic(f,grab("barrel",t),x-262,284,524,290,LEFT)
    f.text(843,348,"내일 오전",37,M)
    f.arrow(674,426,993,426,G,7)
    f.text(843,507,"첫 테스트",45,WHITE)
    under=("통이 늦게 보였어요.","안내 없이 한번 뛰어 볼까요?")
    f.text(477,698,under[1] if k==1 else under[0],41,G)
    f.text(1404,698,"처음 본 반응을 놓쳤습니다." if k>=3 else "어제도 그랬는데…",41,Y if k>=2 else M)
    f.note(("내일 첫 구간을 확정한다고 해 볼게요.","처음 해 보는 사람과 확인할 기회가 있습니다.","지금 들은 의견을 언제 확인할까요?","다시 불러도 첫 플레이는 돌아오지 않습니다.","다음 결정 전으로 돌아가 볼게요.")[k])
    return f


def no_answer(i,grab):
    f=Frame("원인까지 알아야 말을 꺼낼 수 있을까?",TEAM)
    k=step("05",i,.15,.37,.59,.82)
    t=2+i/60 if i<231 else 4.24 if k<3 else 4.65
    pic(f,grab("barrel",t),89,218,1037,574,LEFT)
    f.text(90,845,"Unity   ·   가운데를 따라가는 카메라",34,M,"l")
    f.text(1480,291,"관찰",40,G)
    f.text(1480,389,"통을 늦게 봤다",51,WHITE)
    f.line(1236,486,1733,486)
    f.text(1480,570,"원인 후보",40,Y)
    a,b=(("달리는 속도?",""),("같이 확인할까요?",""),("내가 틀렸다면?",""),("카메라 위치?","통을 놓은 자리?"),("아직 확인 중",""))[k]
    f.text(1480,662,a,46)
    if b:f.text(1480,744,b,46)
    return f


def suggestion(i,grab):
    f=Frame("불편했던 곳에 한 문장을 더하면",TEAM)
    k=step("06",i,.25,.52,.67,.87)
    pic(f,grab("barrel",3.14),90,236,772,427,LEFT)
    f.text(477,734,"아직 통이 보이지 않는 지점",39,M)
    for j,(key,a,b) in enumerate((("관찰","처음 달릴 때 점프를","준비할 시간이 짧았어요."),("제안","내일 테스트 전에 카메라만","앞선 버전과 비교해 볼까요?"))):
        y=227+j*310
        c=(G,Y)[j]
        f.text(976,y,key,39,c,"l")
        f.text(976,y+87,a if not j or k>=3 else "어떻게 확인할 수 있을까?",46,WHITE if not j or k>=3 else M,"l")
        if not j or k>=3:f.text(976,y+165,b,46,WHITE,"l")
    if k>=1:
        f.text(960,842,"받는 사람   ·   구간을 배치한 동료와 카메라 담당자",39,G)
    return f


def run_panels(f,frame,n,detail=False):
    for j,area in enumerate((LEFT,RIGHT)):
        x=69+925*j
        f.text(x+427,226,("인물을 가운데에","진행 방향을 더 넓게")[j],49,(G,Y)[j])
        pic(f,frame,x,287,856,474,area)
        limit=(237,157)[j]
        if detail:
            if n>=limit:
                # Position in each source viewport from native telemetry.
                px=round(x+856*(.99904549-.00234293*(n-limit)))
                f.line(px,466,px,544,BG,11)
                f.arrow(px,466,px,544,(G,Y)[j],7)
                f.line(x+4,757,x+852,757,(G,Y)[j],7)
            f.text(x+427,828,"통 중심이 화면 안에" if n>=limit else "통 중심이 화면 밖에",41,G if n>=limit else M)


def test(i,grab):
    f=Frame("통의 위치는 두고 카메라만 바꿉니다.",CAM)
    moving=i<792
    n=90+i%264 if moving else 188
    run_panels(f,grab("barrel",n/60),n,detail=i>=528)
    if i>=528:
        f.text(960,181,"3 / 3" if moving else "동시 정지",29,WHITE)
        return f
    f.text(960,831,("기본 속도    "+str(1+i//264)+" / 3" if moving else "같은 시각에 멈춤")+"   ·   화면 오른쪽 가장자리를 보세요.",41)
    return f


def measure(i,grab):
    k=step("08",i,.19,.44,.70,.82)
    f=Frame("통의 중심이 화면 안으로 들어온 순간",CAM)
    if i<240 or k<2:
        n=138+i//2 if i<240 else 188
        run_panels(f,grab("barrel",n/60),n,True)
        f.text(960,796,"0.5배속" if i<240 else "정지",37,WHITE)
        return f
    for j,(n,area) in enumerate(((237,LEFT),(157,RIGHT))):
        x=188+867*j
        pic(f,grab("barrel",n/60),x,177,677,375,area)
        f.arrow(x+634,310,x+673,383,(G,Y)[j],8)
        f.text(x+337,600,("중앙   ·   237프레임","앞쪽   ·   157프레임")[j],42,(G,Y)[j])
    # The two stills show different instants. Put them on a single measured clock.
    first, last = 390 + 5*(157-120), 390 + 5*(237-120)
    f.line(390,696,1190,696,GRID,6)
    f.line(first,696,last,696,WHITE,7)
    for px,col,tag in ((first,Y,"앞쪽"),(last,G,"중앙")):
        f.dot(px,696,col,11)
        f.text(px,657,tag,30,col)
    f.text((first+last)//2,660,"80프레임",33,WHITE)
    f.text(1348,694,"시간 순서 →",33,M)
    f.text(960,772,"80프레임 차이   ÷   초당 60프레임   ≈   1.33초",47,WHITE)
    f.text(960,853,"화면 진입 시점   ·   녹화 첫 장을 0으로 계산" if k<3 else "점프가 쉬워졌는지는 처음 하는 사람이 확인할 차례입니다.",35,M)
    return f


def keep(i,grab):
    k=step("09",i,.21,.38,.63,.77)
    f=Frame("원래 카메라를 유지하자는 이유",CAM)
    src=grab("barrel",3.14)
    for j,x in enumerate((92,988)):
        loc=x+(410 if not j else 256)
        f.text(x+409,225,("가운데에 둔 인물","앞을 더 보여 준 화면")[j],47,(G,Y)[j])
        pic(f,src,x,276,818,453,(LEFT,RIGHT)[j])
        if k>=1:
            f.line(loc,574,loc,709,(G,Y)[j],5)
            f.arrow(loc,700,x+15,700,(G,Y)[j],8)
        f.text(x+409,772,("뒤쪽 공간이 넓음","뒤쪽 공간이 좁음")[j],37,M)
    f.text(960,850,("어느 쪽이 좋을까요?","뒤쪽에 남은 공간을 비교합니다.","다음 구간에 뒤에서 오는 적이 있다면?","다른 의견을 들어 보니","첫 구간의 통만 더 먼 곳에 둔다면?")[k],40)
    return f


def decision(i):
    f=Frame("얼마나 더 확인하고 말할까요?",TEAM)
    k=step("10",i,.18,.38,.57,.78)
    f.text(340,260,"불편을 발견",49,G)
    f.text(1150,260,"첫 구간 확정",50,Y)
    f.line(1150,329,1150,745,Y,5)
    for j,y in enumerate((430,650)):
        f.text(184,y,("바로 확인","답을 기다림")[j],38,M)
        f.dot(340,y,G,21)
        x=(906,1583)[j]
        f.arrow(376,y,x-38,y,(G,R)[j],7)
        f.dot(x,y,(G,R)[j],18)
        if k>=1 or not j:
            t="새 버전으로 확인" if k<2 else "새 버전에서는 해결"
            f.text((622 if not j else 1486),y-72,t if not j else "확인이 늦어졌다면",40,(G,R)[j])
    if k>=4:
        f.text(712,720,"결정 전에 먼저 알리기",38,G)
    f.note("확인할 시간이 충분한가요?" if k<3 else "내가 답을 찾는 동안 동료가 결정을 내릴까요?")
    return f


def board(i,grab):
    f=Frame("회의에서 말하기가 어렵다면","가상 예시   ·   팀 의견란")
    k=step("11",i,.2,.4,.63,.84)
    pic(f,grab("barrel",4.60),87,279,674,373,LEFT)
    f.text(421,721,"첨부   ·   첫 구간 달리기",39,M)
    f.text(873,253,"첫 구간에서 통을 늦게 봤어요.",53,WHITE,"l")
    f.line(873,327,1816,327)
    entries=(("작성자","점프를 준비하기 어려웠어요."),("진행 담당","카메라 담당자에게 전달했어요."),("카메라 담당","뒤쪽 공간도 함께 비교해 볼게요."))
    for j,(who,answer) in enumerate(entries):
        y=409+j*143
        if k<j+1:
            continue
        f.text(873,y,who,36,(G,BLUE,Y)[j],"l")
        f.text(873,y+58,answer,41,WHITE,"l")
    if k>=4:f.text(960,850,"글을 쓴 사람이 다시 확인할 수 있게 답합니다.",37,G)
    return f


def meeting(i):
    f=Frame("회의가 끝난 뒤에야 글을 읽는다면?","가상 사례   ·   운영 방식")
    k=step("12",i,.21,.45,.61,.85)
    for j,y in enumerate((341,648)):
        f.text(197,y,("지난 회의","다음 회의")[j],40,(M,G)[j])
        for h,x in enumerate((548,1026,1529)):
            read_first=h==(2 if not j else 0)
            label=(("구간 결정","회의 종료","의견 확인"),("의견 확인","구간 결정","회의 종료"))[j][h]
            tone=(R,G)[j] if read_first else WHITE
            if j and k<2:
                label="?"
                tone=GRID
            f.text(x,y,label,49,tone)
            f.line(x-138,y+78,x+138,y+78,tone if read_first else GRID,6)
            if h<2:f.arrow(x+167,y,x+296,y,M,6)
    f.note("의견을 읽는 순서를 바꿀 수 있을까요?" if k<3 else "결정 전에 답이 없는 글 한 건부터 살핍니다.")
    return f


def receive(i,grab):
    f=Frame("“난 잘 보이던데” 다음에 할 말",RAY)
    k=step("13",i,.19,.38,.61,.80)
    start=min(cue("13",3,.38),end("13")-364)
    playing=start<=i<start+363
    t=68.45+(i-start)/60 if playing else (69.5 if i<start else 71.78)
    still(f,grab,t,89,218,1088)
    if i>=start+363:
        underline(f,693,463,460,Y)
    f.text(1484,293,"듣는 사람의 답",41,G)
    a,b=(("나에게는","잘 보였는데…"),("난 잘 보이던데.",""),("안내가 뜰 때","무엇을 봤을까?"),("어디를 보고","있었어요?"),("그때 화면을","같이 볼까요?"))[k]
    f.text(1484,470,a,51,WHITE if k!=1 else R)
    if b:f.text(1484,553,b,51,Y)
    return f


def recap(i,grab):
    f=Frame("아직 바꿀 수 있을 때", "오늘의 정리")
    pic(f,grab("barrel",3.14),91,221,820,454,LEFT)
    still(f,grab,71.78,1004,218,820)
    f.text(501,755,"결정 전에 막힌 곳을 말하기",44,G)
    f.text(1414,755,"같이 확인하고 답을 주기",44,Y if i>=cue("14",2,.46) else M)
    f.text(960,848,"자체 Unity 시연   ·   레이맨 레전드   ·   NoCopyrightGameplays",32,M)
    return f


def render(scene,u,grab):
    n=end(scene)
    assert n>=MIN[scene]
    i=round(u*n)
    if scene=="10":return decision(i).im
    if scene=="12":return meeting(i).im
    filmed={"01":first,"02":watch,"03":newcomer,"04":tomorrow,"05":no_answer,"06":suggestion,
            "07":test,"08":measure,"09":keep,"11":board,"13":receive,"14":recap}
    return filmed[scene](i,grab).im
