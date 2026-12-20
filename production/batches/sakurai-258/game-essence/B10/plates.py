"""GE10. Source times are local seconds, measurements are zero-based Unity frames."""
from PIL import Image
from early import Frame, G, R, M, Y, WHITE, GRID, BG, clamp

REFERENCE_SECONDS = dict(zip((f"{n:02d}" for n in range(1,14)),
                             (21,21,23,21,20,22,24,26,25,26,22,24,10)))
CUE_FRAMES = {}
CREDIT = {"sfB":"스트리트 파이터 6  ·  Street Fighter Replay Corner",
          "sfD":"스트리트 파이터 6  ·  Street Fighter Replay Corner",
          "smash":"슈퍼 스매시브라더스 얼티밋  ·  Spazbo4 / LongplayArchive",
          "sf2":"슈퍼 스트리트 파이터 II 터보  ·  FightSpy"}
# Source, start and duration in 60Hz output ticks.
LIVE = {"01":("sfB",240,720), "07":("smash",2910,480), "09":("sf2",870,384),
        "10":("sfD",480,660), "12":("smash",3600,450)}
TITLES = {"01":"처음 본 경기, 어디를 봐야 할까?", "07":"저 빨간 실드를 보세요",
          "09":"멀리서 쏘고 낮게 파고들고", "10":"한 판과 백 판의 차이",
          "12":"점프 뒤, 두 사람의 높이"}


def audio_windows(scene):
    if scene not in LIVE:
        return ()
    key,start,count=LIVE[scene]
    return (("sf2Audio" if key=="sf2" else key,0.,count/(60*REFERENCE_SECONDS[scene]),
             start/60,(start+count)/60),)


def cue(scene,n,fraction):
    frames=CUE_FRAMES.get(scene,())
    return frames[n-1] if len(frames)>=n else round(60*REFERENCE_SECONDS[scene]*fraction)


def live(key,title,pic,rate="1배속"):
    f=Frame(title,CREDIT[key]+"  ·  "+rate)
    f.im.paste(pic.resize((1248,702),Image.Resampling.BILINEAR),(336,167))
    return f


def pair(f,grab,shift=0,focus=False):
    # The two toe positions refer to the instant 27.05 / 19.95 only.
    for i,(key,center,color,label,x0) in enumerate((
            ("sfB",27.05,G,"발끝에 남은 틈",350), ("sfD",19.95,R,"발목에서 튄 불꽃",0))):
        x=86+i*920
        raw=grab(key,center+shift)
        if focus:
            f.pic(x,256,828,460,raw,(x0,488,x0+1044,1068))
            cx=x+(325 if not i else 284)
            f.dot(cx,607,BG,98,True)
            f.dot(cx,607,color,92,True)
            f.text(x+414,207,label,44,color)
        else:
            f.pic(x,234,828,466,raw,(0,0,1920,1080))
            f.text(x+414,763,("첫 장면","두 번째 장면")[i],44,color)


def toes(i,grab):
    if i<450:
        f=Frame("오른쪽 제이피의 발끝만 보세요",CREDIT["sfB"]+f"  ·  1배속  {i//150+1}/3")
        pair(f,grab,(i%150-75)/60)
    elif i<690:
        f=Frame("발을 뻗는 순간",CREDIT["sfB"]+"  ·  1/4배속")
        pair(f,grab,(i-570)/240)
    else:
        f=Frame("바닥이 보이나요?",CREDIT["sfB"]+"  ·  확대")
        pair(f,grab,focus=True)
        f.note("닿을 듯 말 듯한 거리에서 한 걸음의 값이 달라집니다.")
    return f


def one_button(i,grab):
    f=Frame("주먹 한 개로 대전 만들기","설계 예  ·  걷기 전후")
    move=cue("03",4,.39)
    for row,y in enumerate((320,590)):
        if row and i<move:
            break
        f.text(97,y,("제자리","걷기 허용")[row],48,Y,"l")
        left=583
        offset=round(365*clamp((i-move)/100)*clamp((cue("03",6,.65)+88-i)/98)) if row else 0
        right=954+offset
        f.line(470,y,1510,y,GRID,6)
        for x in range(490,1499,93):
            f.line(x,y-13,x,y+13,GRID,3)
        f.line(left,y,974,y,G,15)
        f.dot(left,y,G,32)
        f.dot(right,y,R,32)
        f.text(765,y-75,"주먹이 닿는 거리",39,G)
        if row:
            if offset>60:
                f.arrow(991,y-77,right,y-77,R,6)
            f.text(1680,y,"빗나감" if offset>50 else "진입",44,R)
        else:
            f.text(1680,y,"연타",44,WHITE)
    if i>=cue("03",7,.72):
        f.pic(494,678,348,188,grab("sfB",27.05),(445,610,1257,1049))
        f.text(900,774,"어느 순간에 들어갈까?",46,WHITE,"l")
    return f


def ring(grab,index,title,tag,left,right,foot):
    f=Frame(title,"Unity 직접 시연  ·  "+tag)
    for x,label,c in ((539,"짧은 주먹",G),(1382,"긴 견제",Y)):
        f.text(x,221,label,52,c)
    f.pic(122,291,1676,331,grab("duel",index/60),(38,392,1882,756))
    for x,s,c in ((539,left,G),(1382,right,Y)):
        f.text(x,693,s,48,c)
    f.note(foot)
    return f


def approach(i,grab):
    n=min(i//360,2)
    hint=("각 경기의 오른쪽 선수를 따라가세요.","바닥 선이 길수록 멀리서 견제할 수 있습니다.",
          "어느 쪽이 먼저 주먹을 뻗을 거리까지 갈까요?")[n]
    return ring(grab,180+min(i,1079)%360,"같은 거리에서 출발",f"1배속  {n+1}/3" if i<1080 else "정지",
                "짧은 사거리  1.2","긴 사거리  4.8",hint)


def measure(i,grab,total):
    point=min(total-316,max(384,cue("05",5,.60)))
    if i<135:
        index,tag=443,"첫 도착"
    elif i<361:
        index,tag=330+(i-135)//2,"접근 다시 보기  ·  1/2배속"
    elif i<point:
        index,tag=443,"첫 도착"
    elif i<point+255:
        index,tag=443+(i-point)//3,"두 번째 접근  ·  1/3배속"
    else:
        index,tag=528,"둘 다 도착"
    a="접근 성공" if index>=443 else "가까이 진입"
    b="접근 성공" if index==528 else "아직 거리 밖"
    if 443<index<528:
        b=f"접근 중  ·  +{index-443}프레임"
    note=("85프레임  ÷  초당 60프레임  ≈  1.42초" if index==528 else
          "같은 순간의 두 경기  ·  선수가 멈춘 위치를 보세요.")
    return ring(grab,index,"언제까지 다가오지 못했을까?",tag,a,b,note)


def recover(i,grab):
    if i<240:
        return live("sfB","이 발차기를 피한 뒤라면?",grab("sfB",26.65+i/240),"1/4배속")
    f=Frame("긴 기술에 어떤 빈틈을 줄까?","설계 예  ·  가상 규칙")
    f.pic(95,240,627,570,grab("sfB",27.05),(185,100,1252,1070))
    f.text(404,197,"발끝 관찰  ·  주리와 JP",36,M)
    f.dot(430,735,G,66,True)
    start=cue("06",4,.43)
    for row,(y,name,reach,rest) in enumerate(((320,"주먹",280,160),(592,"발차기",515,360))):
        f.text(790,y,name,43,WHITE,"l")
        f.arrow(982,y,982+reach,y,G,12)
        f.text(984+reach/2,y-62,"닿는 거리",37,G)
        if i>=start:
            f.line(982,y+83,982+rest,y+83,R,26)
            f.text(1012+rest,y+83,"회복 시간",38,R,"l")
    if i>=cue("06",6,.71):
        f.text(1318,816,"긴 회복 시간에 반격",47,Y)
    return f


def block(i,grab):
    f=Frame("막고 기다리면 어떻게 할까?","설계 예  ·  막기와 잡기")
    f.pic(98,251,680,390,grab("smash",55),(0,0,1880,1078))
    f.text(438,694,"스피릿 대전의 실드",43,WHITE)
    f.text(438,758,"Spazbo4 / LongplayArchive",32,M)
    x=902
    for j,(verb,answer,col) in enumerate((("계속 막기","가까이서 잡기",G),
                                          ("잡기를 피함","긴 발차기",Y),
                                          ("낮은 발차기","뛰어넘기",R))):
        if j and i<cue("07",2*j+2,.25+.19*j):
            break
        y=304+j*202
        f.text(x,y,verb,44,WHITE,"l")
        f.arrow(x+294,y,x+423,y,col)
        f.text(x+467,y,answer,46,col,"l")
    return f

def sticks(i,grab):
    f=Frame("기술을 손으로 꺼내려면", "오락실 조작  ·  개념도")
    y=577
    if i<cue("08",3,.26):
        f.text(960,286,"버튼 한 개로 발사",60,Y)
        f.dot(713,476,R,68,True)
        f.arrow(837,476,1087,476,WHITE)
        for j in range(4):
            f.dot(1178+j*67,476,Y,19)
        return f
    f.text(545,240,"1984  ·  가라테 챔프 대전판",44,Y)
    for j,x in enumerate((358,725)):
        direction=(1,-1)[j]
        f.line(x-110,y+18,x+110,y+18,M,15)
        f.line(x,y,x+direction*56,y-172,WHITE,18)
        f.dot(x+direction*56,y-172,R,57)
        f.text(x,y+97,("왼손","오른손")[j],42,M)
    f.text(545,806,"두 레버로 스무 가지 넘는 기술",43,G)
    if i>=cue("08",6,.6):
        f.line(961,195,961,850,GRID,4)
        f.text(1411,240,"1987  ·  스트리트 파이터",44,Y)
        f.text(1411,394,"필살기에 집중하는 사이",48,WHITE)
        f.dot(1160,554,G,34)
        f.dot(1687,554,R,34,True)
        pos=round(1687-382*clamp((i-cue("08",6,.60))/186))
        if pos<1620:
            f.arrow(1642,554,pos,554,R)
        f.dot(pos,554,R,30)
        f.text(1411,696,"다가오는 상대",45,R)
        if i>=cue("08",8,.85):
            f.pic(1072,755,189,106,grab("sf2",14.5),(0,0,1920,1080))
            f.text(1298,812,"다음은 II의 터보판",39,WHITE,"l")
    return f


def ranged(grab):
    f=Frame("공격마다 맡은 일이 다릅니다",CREDIT["sf2"])
    for j,(t,tag,answer,col) in enumerate(((15.75,"장풍","떨어져서 견제",G),(17,"낮은 진입","거리 좁히기",Y))):
        x=103+j*912
        f.pic(x,195,801,573,grab("sf2",t),(0,0,1510,1080))
        cx,cy=((421,376),(432,515))[j]
        f.dot(x+cx,cy+195,col,67,True)
        f.text(x+400,819,tag+"  ·  "+answer,46,col)
    return f


def rematch(i,grab):
    f=Frame("내가 멈출 걸 친구도 안다면?",CREDIT["sfD"]+"  ·  설계 예")
    f.pic(86,221,935,526,grab("sfD",13),(0,0,1920,1080))
    f.text(1100,269,"처음엔",43,M,"l")
    f.text(1100,356,"먼저 세 번 맞히기",54,G,"l")
    if i>=cue("10",5,.52):
        f.text(1100,515,"다시 만났을 땐",43,M,"l")
        f.text(1100,605,"들어가는 척 멈추기",54,Y,"l")
    if i>=cue("10",7,.75):
        f.note("다음 판에는 상대도 내 버릇을 압니다.")
    return f


def remove(i,grab):
    f=Frame("기술표에서 한 줄 지워 보기","설계 실험")
    f.text(110,239,"지워 본 규칙",42,M,"l")
    f.text(1020,239,"대전에서 생기는 변화",42,M,"l")
    f.line(110,302,1806,302,GRID,3)
    for n,(name,ans,c) in enumerate((("같은 주먹의 추가 명령","거리 싸움이 남음",G),
                                     ("긴 발차기","헛발질을 유도할 기회가 사라짐",R))):
        if n and i<cue("11",5,.57):
            break
        y=405+202*n
        f.text(110,y,name,48,WHITE,"l")
        if i>=cue("11",4+2*n,.4+.25*n):
            f.arrow(741,y,936,y,c)
            f.text(1020,y,ans,46,c,"l")
    f.pic(117,715,320,152,grab("sfB",27.05),(471,620,1363,1044))
    f.text(500,790,"상대의 행동을 바꿀 기회가 남았나요?",44,Y,"l")
    return f


def hop(i,grab):
    f=Frame("어디에서 뛰고 어디에 내릴까?",CREDIT["smash"])
    f.pic(91,233,913,514,grab("smash",64.7),(0,0,1920,1080))
    f.dot(661,398,Y,66,True)
    f.dot(662,637,G,67,True)
    f.text(546,805,"위쪽 P1  ·  아래쪽 CPU",43,WHITE)
    if i<cue("12",4,.41):
        f.text(1414,447,"두 캐릭터의",46,WHITE)
        f.text(1414,548,"높이를 보세요",56,Y)
    else:
        f.text(1423,241,"얼티밋  ·  공식 조작법",41,M)
        f.dot(1244,416,Y,79,True)
        f.text(1244,416,"A",60,Y)
        f.text(1374,416,"+",53,WHITE)
        f.dot(1526,416,G,90,True)
        f.text(1526,416,"점프",46,G)
        f.text(1396,568,"동시에 입력",42,M)
        f.arrow(1396,622,1396,682,WHITE)
        f.text(1396,759,"작은 점프 공격",54,WHITE)
    return f


def render(scene,progress,grab):
    total=round(REFERENCE_SECONDS[scene]*60)
    i=min(total-1,round(progress*total))
    if scene in LIVE:
        key,start,count=LIVE[scene]
        if i<count:
            return live(key,TITLES[scene],grab(key,(start+i)/60)).im
    if scene=="01":
        f=live("sfB","다음엔 오른쪽 선수의 발끝만",grab("sfB",14),"정지")
        f.dot(1223,777,Y,83,True)
    elif scene=="02":
        f=toes(i,grab)
    elif scene=="03":
        f=one_button(i,grab)
    elif scene=="04":
        f=approach(i,grab)
    elif scene=="05":
        f=measure(i,grab,total)
    elif scene=="06":
        f=recover(i,grab)
    elif scene=="07":
        f=block(i,grab)
    elif scene=="08":
        f=sticks(i,grab)
    elif scene=="09":
        f=ranged(grab)
    elif scene=="10":
        f=rematch(i,grab)
    elif scene=="11":
        f=remove(i,grab)
    elif scene=="12":
        f=hop(i,grab)
    elif scene=="13":
        f=Frame("조작은 쉽게, 다음 수는 깊게",CREDIT["sfB"])
        pair(f,grab,focus=True)
        f.note("상대가 한 발 물러서면, 나는 다음 판에 뭘 바꿀까?")
    else:
        raise KeyError(scene)
    return f.im
