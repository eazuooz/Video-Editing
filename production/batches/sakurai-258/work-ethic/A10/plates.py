"""WE10. Recorded observations become notes, a short column and a new question."""
import json
from pathlib import Path
from PIL import Image
from early import Frame, BG, M, G, Y, R, GRID

MIN_ACTION=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(
    encoding="utf-8"))["minActionFrames"]
REFERENCE_SECONDS={f"{i:02}":s for i,s in enumerate(
    (16,17,18,18,16,17,21,16,17,18,17,16,18,17,17,10),1)}
CUE_FRAMES={}
# Native 60 fps takes. The official trailer uses its source timestamps below.
TAKES={"01":("wonder",528), "05":("wonder",504), "08":("jump",0),
       "15":("wonder",2124)}
# Purple coin centres measured every 10 source frames, starting at frame 504.
# Keep its height fixed while the coin spins edge-on under the brick arch.
COIN_X=(948,948,948,930,915,898,867,856,856,856,856,834,802,756,708,648,
        587,558,558,558,557,557,557,557,552,528,490,448,448,455,484,528,584)
SOUND={"wonder":"wonderAudio"}
GAME="슈퍼 마리오브라더스 원더"
TITLES={"wonder":GAME,"jump":"얌얌코딩  ·  Unity","moon":"돌아온 마계촌"}
PAPER="#eee5ca"
INK="#263833"


def length(scene):
    n=round(REFERENCE_SECONDS[scene]*60)
    if n<MIN_ACTION.get(scene,0):
        raise ValueError((scene,n,MIN_ACTION[scene]))
    return n


def cue(scene,n,at):
    starts=CUE_FRAMES.get(scene,())
    return starts[n-1] if n<=len(starts) else round(length(scene)*at)


def audio_windows(scene):
    if scene not in TAKES or scene=="08":
        return []
    key,offset=TAKES[scene]
    n=MIN_ACTION[scene]
    return [(SOUND[key],0,n/length(scene),offset/60,(offset+n)/60)]


def photo(f,src,x,y,w,h,crop=None):
    if crop:
        src=src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def detail(f,grab,t,x,y,w,h):
    # The arch moves with the camera. Each still uses the same 960x540 crop size.
    cx={8.8:944,13.6:665,14.94:794}[t]
    photo(f,grab("wonder",t),x,y,w,h,(cx-480,458,cx+480,998))


def notebook(f,x,y,w,h,heading):
    d=f.d
    d.rectangle((x,y,x+w,y+h),fill=PAPER)
    for j in range(y+116,y+h-25,85):
        f.line(x+24,j,x+w-24,j,"#c6c4aa",2)
    f.line(x+48,y+17,x+48,y+h-15,"#b87762",3)
    f.text(x+77,y+59,heading,37,INK,"l")


def play(f,key,frame,scene,i):
    photo(f,frame,0,0,1552,873)
    if scene=="05" and 36<=i<320:
        j,part=divmod(i,10)
        x=round((COIN_X[j]+(COIN_X[j+1]-COIN_X[j])*part/10)*1552/1920)
        f.dot(x,676,BG,76,True)
        f.dot(x,676,Y,71,True)
    f.d.rectangle((1552,0,1919,890),fill=BG)
    if key=="wonder":
        f.text(1736,129,"슈퍼 마리오",41,G)
        f.text(1736,190,"브라더스 원더",41,G)
    else:
        f.text(1736,154,TITLES[key],43,G)
    question={"01":("왜 다시","돌아갔을까?"),"05":("이번에는","동전만 보기"),
              "11":("어디를","먼저 봤나요?"),"15":("토관이","바뀌는 순간")}[scene]
    for j,line in enumerate(question):
        f.text(1736,393+75*j,line,46,Y)
    f.text(1736,722,"1배속",41,M)
    f.line(1615,794,1856,794,GRID,5)
    f.line(1615,794,1615+241*i/MIN_ACTION[scene],794,Y,5)


def coin_pair(scene,i,grab):
    f=Frame({"01":"앞으로 달리다 되돌아간 순간", "04":"친구에게 한 문장으로 말해 보기",
             "05":"동전은 언제부터 보였을까?", "06":"내가 본 것과 느낀 것"}[scene],GAME+"  ·  정지 비교")
    second=14.94 if scene=="01" else 13.6
    if scene in ("04","06"):
        observation=scene=="06"
        detail(f,grab,13.6 if observation else 8.8,86,265,800,450)
        notebook(f,954,222,875,546,"관찰과 해석" if observation else "친구와 나눈 이야기")
        if observation:
            f.text(1040,390,"동전이 먼저 보였다.",42,INK,"l")
            if i>=cue(scene,3,.3):
                f.text(1040,476,"나중에 벽돌이 깨졌다.",42,INK,"l")
            if i>=cue(scene,5,.68):
                f.text(1040,641,"나는 그 동전이 계속 생각났다.",41,"#834526","l")
            f.note("사진으로 확인한 일에 내 느낌을 더합니다.")
        else:
            f.text(1040,392,"“나 아까 마리오 하다가",43,INK,"l")
            f.text(1040,476,"뒤로 갔다?”",43,INK,"l")
            if i>=cue(scene,5,.7):
                f.text(1040,650,"“왜 그랬는데?”",45,"#834526","l")
            f.note("친구가 되묻는 순간, 글감이 생깁니다." if i>=cue(scene,5,.7) else "평소 생각을 말로 꺼내 보기")
        return f
    detail(f,grab,8.8,87,223,832,468)
    detail(f,grab,second,1001,223,832,468)
    f.arrow(936,453,980,453,M)
    f.dot(503,552,G,91,True)
    if second==13.6:
        # Mark only the gap that opened on the right, not the elephant itself.
        f.arrow(1684,596,1494,596,INK,16)
        f.arrow(1684,596,1494,596,Y,8)
        f.text(504,738,"먼저 보인 동전",38,G)
        f.text(1417,738,"오른쪽에 생긴 틈",38,Y)
    if scene=="01":
        f.note("이 한 장면으로 무슨 글을 쓸 수 있을까요?")
    else:
        f.note("길은 나중에 열렸습니다.")
    return f


def series(i,grab):
    f=Frame("다음 마감에도 쓸 수 있을까?","주간 패미통  ·  2003~2021년")
    f.text(561,225,"18년 넘게 이어진 게임 칼럼",44,G)
    # Each stroke stands for one issue, 32 columns x 20 rows.
    total=640 if i>=cue("02",3,.34) else min(639,1+round(638*i/max(1,cue("02",3,.34))))
    for j in range(total):
        x=127+j%32*28
        y=297+j//32*20
        f.line(x,y,x+16,y,G if j<639 else Y,7)
    f.text(561,754,"마지막 원고   ·   640회" if total==640 else f"{total}회",47,Y if total==640 else G)
    detail(f,grab,8.8,1104,300,704,396)
    f.text(1456,748,"오늘의 글감은 동전 한 닢",41)
    return f


def blank(i,grab):
    f=Frame("바쁜 주에 무엇을 쓸까?","가상 상황  ·  금요일 마감")
    for j,day in enumerate("월화수목금"):
        x=113+j*172
        f.text(x+65,270,day,48)
        f.line(x,336,x+130,336,R if j==4 else M,6)
        for k in range(3 if j<4 else 1):
            f.d.rectangle((x,380+62*k,x+130,425+62*k),fill=GRID)
    f.text(526,651,"미공개 장면은 보류" if i>=cue("03",4,.47) else "개발 일정",46,R)
    notebook(f,1010,222,816,536,"이번 주 원고")
    if i>=cue("03",6,.79):
        detail(f,grab,8.8,1102,352,592,333)
        f.text(1419,721,"아까 왜 돌아갔지?",37,INK)
    else:
        f.line(1102,365,1102,411,INK,3)
    return f


def timebox(i,grab):
    f=Frame("한 시간에 끝낼 수 있는 크기","작성 시간 배분  ·  연습 예시")
    detail(f,grab,13.6,91,249,736,414)
    f.text(459,735,"오늘은 동전 이야기",41,G)
    f.text(1371,253,"한 편에 한 시간",52,Y)
    at=928
    for j,(mins,label,color) in enumerate([(10,"찾기",M),(30,"쓰기",G),(20,"고치기",Y)]):
        width=mins*15
        visible=i>=cue("07",4 if j<2 else 5,.42 if j<2 else .61)
        f.d.rectangle((at,385,at+width-5,460),fill=color if visible else GRID)
        if visible:
            f.text(at+width//2,534,label,40,color)
            f.text(at+width//2,602,str(mins)+"분",38)
        at+=width
    if i>=cue("07",6,.76):
        f.note("다음 메모   ·   코끼리 코로 또 뭘 할 수 있을까?")
    return f


def platforms(i,grab):
    on=i<MIN_ACTION["08"]
    f=Frame("뛰어야 할 자리가 먼저 보인 쪽은?","Unity  ·  "+("1배속" if on else "점프 전으로 돌아가기"))
    shot=grab("jump",i/60 if on else .4)
    for j,xx in enumerate([190,980]):
        x=86+j*907
        f.text(x+415,234,("평지","턱과 보석")[j],45,(G,Y)[j])
        photo(f,shot,x,305,830,425,(xx,297,xx+760,686))
    if not on:
        f.dot(1634,688,Y,51,True)
    f.note("두 사람이 출발하기 전을 떠올려 보세요." if not on else "두 사람이 어디에서 뛰는지 보세요.")
    return f


def hypothesis(i,grab):
    f=Frame("보석 하나만 달랐을까?","Unity 녹화와 다음 실험의 설계도")
    src=grab("jump",.4)
    f.text(502,235,"이번 녹화",44,G)
    for j,x in enumerate((190,980)):
        photo(f,src,90+420*j,398,398,204,(x,297,x+760,686))
    f.text(294,651,"평지",39,M)
    f.text(706,651,"턱과 보석",39,Y)
    if i>=cue("09",3,.34):
        f.text(1396,235,"다음 실험  ·  계획",44,Y)
        for j in range(2):
            y=418+228*j
            f.line(1022,y,1778,y,M,9)
            f.d.rectangle((1340,y-82,1440,y),fill=M)
            f.text(1100,y-53,("턱","턱 + 보석")[j],38)
            if j:
                f.d.polygon([(1625,y-70),(1662,y-38),(1625,y-6),(1588,y-38)],fill=R)
        f.note("같은 위치에 턱을 놓고 보석만 바꿔 보기")
    else:
        f.note("오른쪽에는 턱도 추가됐습니다.")
    return f


def column(i,grab):
    f=Frame("한 편을 끝낼 만큼만","글쓰기 연습  ·  제목 고치기")
    detail(f,grab,8.8,88,262,752,423)
    f.text(464,744,"오늘 한 가지 재미있던 것",38,G)
    notebook(f,910,215,914,577,"이번 주 칼럼")
    if i<cue("10",4,.55):
        f.text(995,399,"게임의 재미를 전부 설명하려면",43,INK,"l")
        if i>=cue("10",3,.39):
            f.line(980,413,1671,378,"#934431",5)
    else:
        f.text(995,397,"왜 나는 달리다 돌아섰을까?",45,INK,"l")
        if i>=cue("10",5,.66):
            for j,line in enumerate(("벽돌 밑으로 동전이 보였다.","한참 눈에 밟히던 그 동전.","틈이 열리자 바로 돌아갔다.")):
                f.text(995,525+82*j,line,38,INK,"l")
    return f


def pointer(f,x0,y0,x1,y1,c):
    f.arrow(x0,y0,x1,y1,BG,18)
    f.arrow(x0,y0,x1,y1,c,9)


def readers(i,grab):
    # One reaction per person, both anchored to the very same image.
    # Leave at least 1.8 s to compare the two marks on the same frozen frame.
    replay=max(255,min(cue("11",4,.50),length("11")-312-108))
    if i<255 or replay<=i<replay+312:
        first=i<255
        stamp=58.8+i/60 if first else 60.95+(i-replay)*.30/60
        f=Frame("","")
        photo(f,grab("moon",stamp),0,0,1552,873)
        if not first and 61.18 <= stamp < 61.72:
            # Shift the tip ahead of the wing opening at 61.45 s, then follow
            # the returning edge. Keep the shaft off the silhouette.
            spread=min(1,max(0,(stamp-61.35)/.09))
            fold=min(1,max(0,(stamp-61.53)/.16))
            x=round(894-132*spread+65*fold)
            y=round(399+48*spread-15*fold)
            pointer(f,x-205,y+121,x,y,Y)
        f.text(1736,126,"돌아온 마계촌",42,G)
        f.text(1736,206,"공식 소개 영상",33,M)
        for j,s in enumerate(("무엇이 먼저","보였나요?") if first else ("오른쪽을","보세요")):
            f.text(1736,393+75*j,s,45,Y)
        f.text(1736,721,"1배속" if first else "0.3배속",41,M)
        p=i/255 if first else (i-replay)/312
        f.line(1615,794,1856,794,GRID,5)
        f.line(1615,794,1615+241*p,794,Y,5)
        return f
    f=Frame("한 장면, 두 사람의 시선","돌아온 마계촌  ·  가상 대화")
    still=grab("moon",61.5)
    if i<replay:
        photo(f,still,86,184,1200,675)
        f.text(1566,365,"무엇이 먼저",46,M)
        f.text(1566,446,"보였나요?",46,M)
        if i>=cue("11",3,.35):
            pointer(f,444,452,615,310,G)
            f.text(1566,630,"저는 붉은 달이요",45,G)
        return f
    for j in range(2):
        photo(f,still,87+916*j,239,832,468)
    pointer(f,286,415,454,318,G)
    f.text(503,779,"내 눈에 들어온 붉은 달",42,G)
    pointer(f,1257,575,1441,470,Y)
    f.text(1419,779,"친구가 본 날개의 움직임",42,Y)
    return f


def morning(i,grab):
    f=Frame("다음 주의 첫 문장","돌아온 마계촌  ·  메모 예시")
    photo(f,grab("moon",61.5),90,243,864,486)
    f.text(520,789,"날개가 막 펼쳐질 때",38,M)
    notebook(f,1008,244,803,484,"다음 날 아침")
    if i>=cue("12",2,.2):
        pointer(f,275,431,466,318,G)
        pointer(f,328,600,548,482,Y)
        f.text(1094,414,"왜 날개보다 달을",47,INK,"l")
        f.text(1094,498,"먼저 봤을까?",47,INK,"l")
    if i>=cue("12",3,.45):
        f.text(1094,649,"사진 한 장  ·  날아오르기 직전",36,INK,"l")
    return f


def formats(i,grab):
    f=Frame("한 문장을 화면으로 옮기면","얌얌코딩  ·  칼럼을 영상으로")
    notebook(f,86,238,564,480,"짧은 글")
    f.text(169,432,"먼저 보인 건",43,INK,"l")
    f.text(169,516,"동전이었다.",43,INK,"l")
    if i>=cue("13",3,.33):
        f.arrow(690,472,775,472,Y)
        detail(f,grab,8.8,820,315,480,270)
        f.text(1060,662,"먼저 보인 동전",39,G)
    if i>=cue("13",5,.64):
        detail(f,grab,13.6,1342,315,480,270)
        f.text(1582,662,"나중에 열린 길",39,Y)
    f.note("같은 문장에 장면 두 장 붙이기")
    return f


def party(i):
    f=Frame("처음 연재를 제안한 사람과는 어디서 만났을까?","만남의 경위  ·  도식")
    band=i>=cue("14",3,.34)
    for j,(x,name) in enumerate(((458,"글쓴이"),(1458,"편집자"))):
        col=(G,Y)[j]
        f.dot(x,375,col,69)
        f.d.rounded_rectangle((x-119,461,x+119,571),radius=53,fill=col)
        f.text(x,665,name,43,col)
    if band:
        f.text(960,246,"파이널 판타지 XI",52)
        f.line(610,459,1303,459,GRID,5)
        f.text(960,389,"같은 파티에서 플레이",44,G)
    if i>=cue("14",5,.66):
        f.arrow(1292,515,615,515,Y)
        f.text(960,583,"잡지 연재 제안",44,Y)
    return f


def next_note(scene,i,grab):
    f=Frame("다음 칼럼을 시작하는 방법" if scene=="16" else "이번에는 토관입니다",
            "오늘의 정리" if scene=="16" else GAME+"  ·  정지 비교")
    if scene=="15":
        for j,t in enumerate((38.6,42.4)):
            x=87+j*916
            photo(f,grab("wonder",t),x,230,832,468)
            f.text(x+416,755,("높이가 다른 토관","길이 된 토관")[j],43,(G,Y)[j])
        f.note("여러분은 어떤 질문을 남기고 싶나요?")
    else:
        detail(f,grab,8.8,92,305,532,299)
        notebook(f,703,254,506,383,"오늘의 원고")
        f.text(785,447,"눈에 밟힌",44,INK,"l")
        f.text(785,529,"동전 한 닢",44,INK,"l")
        photo(f,grab("wonder",42.4),1291,305,532,299)
        active=int(i>=cue("16",2,.28))+int(i>=cue("16",3,.62))
        for j,label in enumerate(("말로 꺼내기","짧게 쓰기","질문 하나 남기기")):
            f.text(358+j*600,727,label,45,Y if j==active else M)
    return f


def render(scene,u,grab):
    i=round(u*length(scene))
    if scene=="08":
        frame=platforms(i,grab)
    elif scene in TAKES and i<MIN_ACTION[scene]:
        k,offset=TAKES[scene]
        frame=Frame("","")
        play(frame,k,grab(k,(offset+i)/60),scene,i)
    elif scene in ("01","04","05","06"):
        frame=coin_pair(scene,i,grab)
    elif scene=="02":
        frame=series(i,grab)
    elif scene=="03":
        frame=blank(i,grab)
    elif scene=="07":
        frame=timebox(i,grab)
    elif scene=="09":
        frame=hypothesis(i,grab)
    elif scene=="10":
        frame=column(i,grab)
    elif scene=="11":
        frame=readers(i,grab)
    elif scene=="12":
        frame=morning(i,grab)
    elif scene=="13":
        frame=formats(i,grab)
    elif scene=="14":
        frame=party(i)
    elif scene in ("15","16"):
        frame=next_note(scene,i,grab)
    else:
        raise KeyError(scene)
    return frame.im
