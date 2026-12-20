"""GE18. Review match footage separately from illustrative, unrecorded commands."""
from pathlib import Path
from math import cos, sin, pi
import json

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN=PLAN["minActionFrames"]
REFERENCE_SECONDS={f"{n:02}":d for n,d in enumerate((16,18,21,22,16,18,21,20,21,20,27,22,19,23,20,10),1)}
CUE_FRAMES={}
BLUE="#94d4ff"
CREDIT="스트리트 파이터 6   ·   Street Fighter Replay Corner"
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


def direction(f, x, y, vector, color, size=56):
    dx, dy=vector
    r=size/(dx*dx+dy*dy)**.5
    f.arrow(x-r*dx,y-r*dy,x+r*dx,y+r*dy,color,11)


def command(f,x,y,side,lit=3,fire=False):
    order=[(side,0),(0,1),(side,1)]
    if fire:
        order=order[1:]+order[:1]
    for k,d in enumerate(order):
        direction(f,x+151*k,y,d,Y if k<lit else GRID,47)
    c=R if lit==3 else GRID
    f.text(x+412,y,"+",52,c)
    f.dot(x+515,y,c,54,True)
    f.text(x+515,y,"펀치",36,c)


def stage(f, x, y, rising, u):
    f.line(x,y,x+535,y,M,4)
    dx,dy=(160,-316) if rising else (470,0)
    start=x+30,y-44
    f.arrow(*start,start[0]+dx,start[1]+dy,G if rising else BLUE,10)
    f.dot(start[0]+u*dx,start[1]+u*dy,Y,25)


def live(f,grab,t):
    pic(f,grab("marisa",t),85,178,1088,612)


def contact(f,grab,j,x,hot):
    # Both crops keep the original side of the screen and use the same scale.
    box=(435,144,1795,994)
    pic(f,grab("marisa",(38.81,39.12)[j]),x,235,848,530,box)
    px,py=((1061,716),(1129,921))[j]
    if hot:
        f.dot(x+(px-box[0])*.624,235+(py-box[1])*.624,Y,61,True)
    f.text(x+424,195,("서서 막기","앉아서 막기")[j],44,G if hot else M)


def guards(s,i,grab):
    f=Frame("두 발을 어떻게 막았을까?" if s=="01" else "가드를 바꾼 두 순간",CREDIT)
    a,b,rate=(37.8,40.6,1) if s=="01" else (38.23,39.61,.25)
    if i < (b-a)*60/rate:
        live(f,grab,a+i/60*rate)
        f.text(1500,333,"원래 속도" if rate==1 else "1/4 속도",46,G)
        f.text(1500,495,"오른쪽의 류",60,Y)
        f.text(1500,636,"팔과 무릎에 주목",40,WHITE)
        return f
    k=step(s,i,.27,.5,.73,.89)
    for j,x in enumerate((85,987)):
        contact(f,grab,j,x,(k>=2 if s=="01" else k>=3) or j==(0 if k<=1 else 1))
    if s=="01":
        f.note("첫 공격을 막기 전에 쳐냈다면?" if k>=3 else "상체에 한 번, 다리에 한 번")
    else:
        direction(f,238,830,(1,0),Y,43)
        direction(f,1140,830,(1,1),Y,43)
        f.text(560,830,"뒤",48,Y)
        f.text(1488,830,"뒤쪽 대각선 아래",45,Y)
    return f


def moves(i,grab):
    k=step("02",i,.2,.43,.62,.83)
    f=Frame("파동권과 승룡권이 겨누는 곳",CREDIT if k<2 else "오른쪽 기준   ·   방향 비교")
    t=min(23.8,21.45+i/60) if i<142 else min(23.08,22.43+(i-142)/420)
    if k<2:
        live(f,grab,t)
        f.text(1495,310,"파동권",65,BLUE)
        f.arrow(1720,480,1268,480,BLUE,13)
        f.text(1495,624,"앞으로 뻗는다",44)
    else:
        f.text(503,227,"파동권",55,BLUE)
        f.text(1410,227,"승룡권",55,G)
        u=clamp((i-cue("02",3,.43))/95)
        stage(f,235,715,False,u)
        stage(f,1142,715,True,clamp((i-cue("02",4,.62))/62))
        f.note("대공   ·   위에서 들어오는 상대를 쳐낸다" if k>=3 else "기술의 진행 방향을 오른쪽 기준으로 비교해 봅시다.")
    return f


def history(i):
    k=step("03",i,.2,.43,.62,.8)
    f=Frame("꺼내기 어려웠던 한 방","시리즈의 변화")
    f.line(188,440,1732,440,GRID,9)
    for j,(year,title,summary,c) in enumerate(((1987,"스트리트 파이터","어려운 입력과 강한 한 방",Y),(1991,"스트리트 파이터 II","쉬워진 입력과 줄어든 위력",G))):
        x=495+930*j
        if j and k<3:
            f.text(x,337,"그다음에는?",52,M)
            continue
        f.text(x,265,year,94,c)
        f.text(x,370,title,44)
        f.dot(x,440,c,19)
        if k:
            f.text(x,551,summary,48,c)
    if k>=3:
        f.arrow(596,440,1337,440,G,9)
    f.note(("첫 승룡권은 오락실에서 만날 수 있었습니다.","두세 번의 성공으로 승부가 날 만큼 강력했습니다.","그 첫 성공까지는 연습이 필요했습니다.","시합에서 몇 번이고 꺼내 볼 수 있다면?","이제 중요한 건 언제 꺼내느냐입니다.")[k])
    return f


def hand(i):
    k=step("04",i,.24,.35,.54,.72,.88)
    f=Frame("앞, 아래, 대각선과 펀치","오른쪽을 보는 기준")
    x,y,d=437,482,161
    paths=[(1,0),(0,1),(1,1)]
    lit=0 if k==0 else 1+(i>=(cue("04",2,.24)+cue("04",3,.35))//2) if k==1 else 3
    for dx in range(-1,2):
        for dy in range(-1,2):
            a,b=x+d*dx,y+d*dy
            if not (dx or dy):
                f.dot(x,y,M,13)
                continue
            used=(dx,dy) in paths[:lit]
            direction(f,a,b,(dx,dy),Y if used else GRID,42)
            if used:
                f.text(a-46,b-52,paths.index((dx,dy))+1,36,WHITE)
    f.text(1250,237,"승룡권",49,G)
    command(f,990,365,1,lit)
    if k>=4:
        f.text(1250,542,"파동권",49,BLUE)
        command(f,990,671,1,3,True)
    else:
        f.text(1250,601,("손가락으로 따라 해 보세요","앞에서 아래로","마지막 방향과 펀치를 함께","커맨드   ·   기술의 입력 순서")[k],45)
    f.note("같은 세 방향도 순서가 다르면 기술이 달라집니다." if k>=4 else "앞은 상대가 있는 쪽입니다.")
    return f


def mirror(i,grab):
    f=Frame("지금 류에게 앞은 어느 쪽일까?",CREDIT)
    k=step("05",i,.24,.47,.6,.8)
    live(f,grab,min(45.39,39.7+i/60))
    f.text(1500,282,"류가 보는 쪽",46,G)
    if k>1:
        direction(f,1500,436,(-1,0),Y,116)
        f.text(1500,562,"앞은 왼쪽",48,Y)
    else:
        f.text(1500,476,"앞은?",72)
    if k>=3:
        direction(f,1434,698,(-1,1),R,55)
        f.text(1580,698,"끝 방향",39,R)
    f.note("공격을 막는 방향은?" if k==4 else "왼쪽을 보는 류의 기본 방향")
    return f


def risk(i):
    k=step("07",i,.16,.38,.59,.79)
    f=Frame("막으려면 뒤, 승룡권은 앞부터","왼쪽을 보는 기준")
    f.text(476,232,"방어",54,G)
    f.text(1375,232,"승룡권",54,Y)
    f.line(879,195,879,751)
    for j,(label,d) in enumerate((("서서 막기",(1,0)),("앉아서 막기",(1,1)))):
        direction(f,303,409+223*j,d,G,57)
        f.text(560,409+223*j,label,47)
    labels=["앞","아래","앞쪽 대각선 아래"]
    for j,d in enumerate(((-1,0),(0,1),(-1,1))):
        lit=k>=j+int(j>0)
        direction(f,1078,347+154*j,d,Y if lit else GRID,51)
        f.text(1228,347+154*j,labels[j],45,WHITE if lit else M,"l")
    f.note(("첫 입력부터 가드와 반대입니다.","점프를 보며 가드를 풉니다.","아래만 누르면 몸만 낮아집니다.","마지막 대각선도 상대 쪽입니다.","세 방향 어디에도 뒤가 없습니다.")[k])
    return f

def branch(i,grab):
    k=step("08",i,.19,.4,.58,.79)
    f=Frame("발이 닿기 전, 두 가지 선택",CREDIT)
    t=min(38.69,38.23+i/150) if k==0 else min(39.28,38.69+max(0,i-cue("08",2,.19))/230)
    pic(f,grab("marisa",t),95,257,836,472,(201,92,1831,1012))
    f.text(510,202,"실황   ·   가드",44,G)
    f.text(1401,202,"가정   ·   승룡권을 골랐다면",44,Y)
    f.line(1052,711,1760,711,M,4)
    if k>=2:
        f.arrow(1140,313,1446,467,R,11)
        f.text(1320,308,"상대의 발",40,R)
        if k>=3:
            f.arrow(1598,699,1455,473,G,14)
            f.text(1672,588,"대공",46,G)
            t=clamp((i-cue("08",4,.58))/65)
            f.dot(1598-t*143,699-t*226,Y,24)
        if k>=4:
            f.dot(1450,471,Y,70,True)
    else:
        f.text(1399,454,"막기 전에 칠 수 있을까?",48,M)
    f.note(("점프 공격이 닿기 직전","실제로는 다음 공격도 막았습니다.","오른쪽은 다른 선택을 상상한 그림입니다.","펀치를 눌러 위로 뻗습니다.","머리 위 빈틈이 반격 지점이 됩니다.")[k])
    return f


def approach(i):
    k=step("09",i,.2,.41,.64,.79)
    f=Frame("더 가까이 부르는 이유","스트리트 파이터 II   ·   개념도")
    for j,x in enumerate((166,1086)):
        f.text(x+334,215,("먼 거리에서","가까이 끌어들인 뒤")[j],48)
        f.line(x,703,x+681,703,M,4)
        f.arrow(x+590,695,x+414,305,G,13)
        f.text(x+229,339,"상대",42,R)
        a,b=((x+428,336),(x+547,601))[j]
        u=clamp((i-15*j)/100)
        f.arrow(x+153,398,a,b,R,9)
        f.dot(x+153+(a-x-153)*u,398+(b-398)*u,R,21)
        if k>=1:
            f.dot(a,b,Y,60,True)
        f.text(x+169,649,("상승 중","시작 지점")[j],46,Y if j and k else M)
        if k>=2:
            f.line(x+590,688,x+534,564,Y,16)
    f.note(("올라가는 주먹의 어느 부분에 맞을까요?","시작 지점에서 맞을수록 강합니다.","노란 부분   ·   시작할 때의 짧은 무적","가까이 부르면 반격이 강해집니다.","기다릴수록 상대의 발도 가까워집니다.")[k])
    return f


def beats(i):
    k=step("10",i,.23,.44,.66,.81)
    f=Frame("손에 남은 시간은 몇 박자일까?","가상 실험   ·   실제 프레임과 무관")
    for j,(x,name,c) in enumerate(((465,"점프 인지",BLUE),(958,"입력",Y),(1450,"남는 시간",G))):
        f.dot(x-143,239,c,17)
        f.text(x,239,name,45,c)
    for j,total in enumerate([6,4]):
        if j and k<3:
            continue
        y=430+j*250
        f.text(241,y,f"{total}박자",52)
        for ix in range(6):
            x=472+226*ix
            c=BLUE if ix<2 else Y if ix<5 else G
            if ix>=total:
                c=GRID
            f.dot(x,y,c,72,True)
            if not k:
                f.text(x,y,ix+1,49,M)
            elif ix<2:
                f.text(x,y,"인지"[ix],46,BLUE)
            elif ix<5:
                direction(f,x,y,[(1,0),(0,1),(1,1)][ix-2],c,39)
            elif total==6:
                f.text(x,y,"여유",44,G)
        if k>=2:
            x=472+226*(total-1)+109
            f.line(x,y-96,x,y+96,R,9)
            f.text(x-4,y-118,"도착",38,R)
        if j and k>=4:
            f.line(1324,y-48,1428,y+49,R,8)
            f.line(1428,y-48,1324,y+49,R,8)
    f.note(("발이 닿기까지 여섯 박자를 세어 보세요.","점프를 읽는 두 박자, 손을 움직일 세 박자","다섯 번째에 펀치까지 입력합니다.","네 박자 만에 공격이 닿는다면?","마지막 입력보다 공격이 먼저입니다.")[k])
    return f


def opening(i,grab):
    s="11"
    k=step(s,i,.16,.32,.52,.66,.84)
    f=Frame("공격을 놓치면 누가 먼저 다가올까?","유니티   ·   독립 실험")
    if not k:
        f.line(350,676,1600,676,M,6)
        f.arrow(760,662,980,269,Y,11)
        f.arrow(992,274,1190,662,M,11)
        f.text(550,397,"빗나간 공격",55,Y)
        f.text(1370,433,"내려오는 빈틈",55,R)
        f.note("반격할 기회가 생깁니다.")
        return f

    # B16 analyses the left shooter before frame 402. Here only the right
    # attempt is shown first. Compare both targets after frame 405.
    elapsed=max(0,i-cue(s,2,.16))
    if elapsed<284:
        t=min(9.79,2.95+elapsed/60)
        pic(f,grab("adv",t),104,209,1040,557,(968,310,1840,777))
        f.text(1483,333,"긴 회복",56,G)
        f.text(1483,487,"4초",99,Y)
        f.text(1483,647,"접근하는 상대에 주목",40)
        f.note("오른쪽 실험   ·   첫발을 피한 뒤")
        return f
    # Hold the first arrival while the gap is discussed. Continue chronologically.
    first=cue(s,4,.52)
    resume=cue(s,6,.84)
    frame=min(443,405+max(0,i-first)//3) if i<resume else min(524,443+i-resume)
    src=grab("adv",frame/60)
    for j,x in enumerate((81,977)):
        left=80+888*j
        pic(f,src,x,309,860,386,(left,390,left+872,781))
        color=(G,Y)[j]
        f.text(x+430,228,("회복 0.3초","회복 4초")[j],54,color)
        f.text(x+430,747,"접근 성공" if frame>=(524,443)[j] else "접근 중",48,color)
    f.note(("오른쪽이 먼저 접근합니다." if k>=4 else "왼쪽은 후속 공격으로 접근을 늦춥니다." if k==3 else "발사 뒤 대기 시간만 다릅니다.") if k<5 else "다음 행동까지 기다리는 시간   ·   회복 시간")
    return f


def heights(i):
    k=step("12",i,.2,.39,.61,.77)
    f=Frame("높이 뜨는 주먹에는 어떤 보상이 필요할까?","높이 비교   ·   설계 예시")
    u=clamp(i/150)
    f.line(162,679,1758,679,M,4)
    for j,x in enumerate((380,949,1518)):
        h=[146,250,377][j]
        c=Y if (k,j) in ((3,0),(4,2)) else G
        pts=[(x-168+336*t/64,678-h*4*(t/64)*(1-t/64)) for t in range(65)]
        f.d.line(pts,fill=c,width=10)
        a,b=pts[round(u*64)]
        f.dot(a,b,c,25)
        f.text(x,732,["약","중","강"][j],57,c)
        if k>=2:
            f.text(x,219,"큰 보상" if j==2 and k>=4 else "비슷한 보상",43,c)
    f.note(("펀치의 세기를 바꿔 봅니다.","높이와 위력이 달라집니다.","빈틈은 큰데 보상 차이가 작다면?","짧게 뜨는 쪽에 손이 갑니다.","더 위험한 선택을 할 이유를 남겨 둡니다.")[k])
    return f


def choices(i):
    k=step("13",i,.28,.52,.8)
    f=Frame("같은 기술을 쓰는 두 가지 방법","대난투 스매시브라더스   ·   류")
    for j,y in enumerate((350,619)):
        if j>k:
            continue
        c=(G,Y)[j]
        if j:
            command(f,211,y,1)
        else:
            direction(f,225,y,(0,-1),G,58)
            f.text(526,y,"+   필살기 버튼",57,G)
        f.arrow(894,y,1181,474,c,10)
    f.text(1486,477,"승룡권",80,WHITE)
    f.note(("위 방향과 필살기 버튼","기존 방향 커맨드도 사용할 수 있습니다.","커맨드 입력   ·   위력 증가와 더 긴 무적","얼티밋에서는 켄도 승룡권 커맨드를 씁니다.")[k])
    return f


def first(i):
    k=step("14",i,.2,.33,.55,.76,.88)
    f=Frame("처음 패드를 잡은 날에도","둘이서 해 보는 실험")
    f.text(960,246,"친구가 내 점프를 읽었다",61)
    easy=k>=3
    for j,x in enumerate((520,1400)):
        c=G if j and easy else Y if not j else M
        f.arrow(960,302,x,429,c,9)
        f.text(x,515,("손이 늦는다","한 번 쳐낸다")[j],58,c)
        if k>=2:
            f.text(x,670,("입력부터 연습","다음 점프를 망설인다")[j],43,WHITE if not j or easy else GRID)
    f.note(("둘이 처음 한 판 한다면?","숙련 보상이 너무 크면","입력이 먼저 관문이 됩니다.","첫날부터 한 번 성공한다면?","이제 뛰는 쪽도 고민합니다.","두 사람의 심리전이 시작됩니다.")[k])
    return f


def jumps(i,grab):
    k=step("15",i,.24,.42,.63,.81)
    f=Frame("두 점프, 어떻게 다를까?",CREDIT)
    for j,x in enumerate((89,989)):
        a,b=((21.64,23.48),(38.08,39.77))[j]
        t=min(b,a+i/60)
        if i>115:
            if k in (1,2) and j==k-1:
                t=min(b,a+max(0,i-cue("15",k+1,(.24,.42)[j]))/175)
            elif k==3:
                t=(21.96,38.46)[j]
            else:
                t=(22.75,38.81)[j]
        pic(f,grab("marisa",t),x,246,842,474)
        f.text(x+421,195,("뒤로 뛴다","파고든다")[j],45,(BLUE,Y)[j])
        f.text(x+421,763,("간격이 넓어진다","간격이 좁아진다")[j],42,(BLUE,Y)[j])
    f.note("상대의 착지 방향부터 읽어 보세요." if k<4 else "막을 시간과 쳐낼 시간을 가늠해 봅니다.")
    return f


def recap(i):
    f=Frame("승룡권의 한 방이 짜릿한 이유","오늘의 정리")
    command(f,702,279,1)
    for j,(label,c) in enumerate((("가드를 푼다",R),("코앞까지 기다린다",Y),("대공으로 반격한다",G))):
        x=380+580*j
        f.text(x,534,label,54,c if j<2 or i>=cue("16",2,.5) else M)
        if j<2:
            f.arrow(x+224,532,x+320,532,WHITE,8)
    f.note("위험을 감수한 만큼 흐름을 바꿀 기회를 줍니다.")
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=MIN[scene]
    i=round(u*n)
    if scene in ("01","06"):
        return guards(scene,i,grab).im
    filmed={"02":moves,"05":mirror,"08":branch,"11":opening,"15":jumps}
    if scene in filmed:
        return filmed[scene](i,grab).im
    return {"03":history,"04":hand,"07":risk,"09":approach,"10":beats,"12":heights,"13":choices,"14":first,"16":recap}[scene](i).im
