"""WE16. Identical plays under different prompts, then a recorded boost comparison."""
from hashlib import sha256
from functools import lru_cache
from math import sin
import json
from pathlib import Path
from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION=BOARD["minActionFrames"]
REFERENCE_SECONDS={f"{j:02}":s for j,s in enumerate((16,15,16,16,17,18,18,18,17,17,10),1)}
CUE_FRAMES={}
# Times in 1/60 s. The commercial game is 60000/1001 fps, so sample at native presentation times.
GAME={"01":(1920,750),"02":(1920,750),"10":(270,600)}
TURQ="#8ce5eb"
GOLD="#ffdf83"
ASPHALT="#353d4c"


def length(scene):
    n=round(REFERENCE_SECONDS[scene]*60)
    if n<MIN_ACTION.get(scene,0):
        raise ValueError((scene,n,MIN_ACTION[scene]))
    return n


def cue(scene,k,frac):
    starts=CUE_FRAMES.get(scene,())
    return starts[k-1] if len(starts)>=k else round(length(scene)*frac)


def audio_windows(scene):
    if scene not in GAME:
        return []
    offset,n=GAME[scene]
    return [("run",0,n/length(scene),offset/60,(offset+n)/60)]


@lru_cache(maxsize=1)
def positions():
    meta=BOARD["nativeDecision"]
    raw=Path(meta["evidence"]).read_bytes()
    if sha256(raw).hexdigest()!=meta["evidenceSha256"]:
        raise ValueError("Unexpected DS14 race telemetry")
    result=[]
    for n,line in enumerate(raw.decode("utf-8-sig").splitlines()):
        record=json.loads(line)
        state=record["state"]
        assert record["frame"]==n and state["episode"]=="DS14" and state["cut"]=="02"
        x={o["id"]:o["position"]["x"] for o in state["objects"]}
        result.append(tuple((x[f"rear{k}"],x[f"lead{k}"]) for k in range(2)))
    assert len(result)==1440
    return result


def paste(f,img,x,y,w,h,crop=None):
    if crop:
        img=img.crop(crop)
    f.im.paste(img.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def run(scene,i,grab):
    off,n=GAME[scene]
    if i<n:
        f=Frame("","")
        paste(f,grab("run",(off+i)/60),0,0,1552,873)
        f.d.rectangle((1552,0,1919,890),fill=BG)
        f.text(1734,130,"소닉 오리진스",38,G)
        f.text(1734,190,"그린 힐",40,G)
        prompt={"01":("결승점을","떠올려요"),"02":("뒤에서 파도가","온다고 상상"),"10":("내가 움직일","한마디는?")}[scene]
        for k,text in enumerate(prompt):
            f.text(1734,410+72*k,text,45,Y)
        f.text(1734,709,"1배속",40,M)
        f.line(1616,782,1852,782,GRID)
        f.line(1616,782,1616+236*i/n,782,Y)
        return f
    if scene=="10":
        f=Frame("어느 쪽이 나를 움직였나요?","소닉 오리진스  ·  정지 사진")
        paste(f,grab("run",9),83,277,822,462)
        f.text(1398,336,"눈앞의 링을 따라가자",46,G)
        f.line(1045,483,1760,483,GRID,4)
        f.text(1398,608,"뒤의 파도를 피해 가자",46,Y)
        f.note("파도는 머릿속으로만 떠올린 상황입니다.")
        return f
    if scene=="01":
        f=Frame("표지판을 통과한 자리","소닉 오리진스  ·  정지 사진")
        paste(f,grab("run",44),87,202,1040,585)
        f.text(1483,427,"이번에는",48)
        f.text(1483,518,"뒤를 상상해 보세요.",46,G)
    else:
        f=Frame("같은 장면, 두 가지 상상","소닉 오리진스  ·  같은 시점")
        still=grab("run",36)
        for j in (0,1):
            x=86+j*915
            paste(f,still,x,263,832,468)
            f.text(x+416,207,("앞에 있는 결승점","뒤에서 오는 파도")[j],42,(G,Y)[j])
        f.note("재생 속도와 게임 소리를 그대로 유지했습니다.")
    return f


def imagine(i,grab):
    f=Frame("자기 암시란 무엇일까요?","관찰과 상상")
    for j,(t,text) in enumerate(((36,"화면에서 본 것"),(44,"마음속으로 그린 것"))):
        x=86+j*910
        f.text(x+417,239,text,44,(G,Y)[j])
        if j==0:
            paste(f,grab("run",t),x,293,832,468)
        else:
            # A separate diagram. Never composite a chase or an effect into the commercial title.
            f.d.rectangle((x,293,x+832,761),fill="#122b30")
            for r in range(4):
                points=[(x+54+p,530+43*r+round(34*sin(p/63))) for p in range(600)]
                f.d.line(points,fill=TURQ,width=9)
            f.text(x+410,393,"파도가 따라온다",47,Y)
            f.arrow(x+690,577,x+774,577,Y)
    if i>=cue("03",4,.48):
        f.note("상상한 상황으로 내 행동을 이끌어 보기")
    return f


def race_story(i):
    f=Frame("출발선에서 떠올린 장면","한 사람의 회고  ·  도식")
    chase=i>=cue("04",4,.50)
    depart=cue("04",5,.68)
    t=min(1,max(0,(i-depart)/max(1,cue("04",6,.89)-depart)))
    x=678+971*(t*t*(3-2*t))
    for y in (370,638):
        f.line(147,y,1766,y,GRID,9)
    for y in range(382,621,38):
        for col in (0,1):
            if (col+y//38)%2==0:
                f.d.rectangle((1553+col*38,y,1590+col*38,y+37),fill=WHITE)
    f.text(1590,288,"결승",39,M)
    f.dot(x,501,G,43)
    f.text(x,730,"달리는 사람",38,G)
    if not chase:
        f.d.ellipse((x+90,486,x+306,520),fill="#50665d")
        f.text(x+215,288,"앞쪽 그림자",42,M)
    else:
        m=x-260
        f.d.rectangle((m-115,430,m+24,572),fill="#5d332d")
        for j in range(3):
            f.d.polygon(((m+24,430+j*47),(m+62,453+j*47),(m+24,476+j*47)),fill=R)
        f.arrow(m+85,501,x-91,501,R)
        f.text(m-23,290,"상상 속 기계",40,R)
    if t>=1:
        f.note("그날의 결과는 한 사람이 들려준 경험입니다.")
    return f


def cars(f,grab,index,lane,x,y,w,focus=None):
    # Project the two recorded x coordinates to the original Orthographic Unity camera image.
    src=grab("race",index/60)
    rear,front=positions()[index][lane]
    left=966 if lane else 82
    h=round(w*294/870)
    paste(f,src,x,y,w,h,(left,484,left+870,778))
    if focus is not None:
        car=(rear,front)[focus]
        cx=round(x+(960+car*98.1-left)*w/870)
        c=(GOLD,TURQ)[focus]
        f.arrow(cx,y-56,cx,y+round(h*.15),c,9)
        f.text(cx,y-95,"내 차",41,c)
    return front-rear


def viewpoint(i,grab):
    second=i>=420
    f=Frame("내가 앞차를 몰고 있다면?" if second else "뒤에서 따라잡아 볼까요?",
            "Unity  ·  같은 구간 1배속  "+("두 번째" if second else "첫 번째"))
    index=240+min(i-420 if second else i,419)
    cars(f,grab,index,1,236,295,1448,int(second))
    f.note("녹화는 같고 떠올린 운전자만 달라집니다." if i>=840 else
           "이번에는 하늘색 차가 내 차입니다." if second else "먼저 노란 차에 마음을 두고 보세요.")
    return f


def compare(i,grab):
    slow=i>=420
    idx=240+i if not slow else 330+min((i-420)//2,179)
    rate="정지 비교" if i>=780 else "0.5배속" if slow else "1배속"
    f=Frame("차간 거리가 실제로 달라진 이유","Unity  ·  "+rate)
    for k in range(2):
        x=87+915*k
        c=GOLD if k else TURQ
        f.text(x+416,257,("기본 속도 유지","뒤차가 한 번 가속")[k],46,c)
        gap=cars(f,grab,idx,k,x,322,832)
        f.line(x,650,x+832,650,GRID,10)
        f.line(x,650,x+round(832*gap/3.3),650,c,10)
        f.text(x+416,726,f"간격   {gap:.2f}",42,c)
    f.note("막대는 두 차의 중심 사이 거리입니다.  ·  시연 좌표 기준")
    return f


def visit(i,grab):
    f=Frame("친구가 해 볼 첫 장면","가상의 일정")
    cars(f,grab,480,1,90,353,891)
    f.text(522,746,"언젠가 추월을 재미있게",41,M)
    if i>=cue("07",4,.50):
        f.dot(1434,472,G,182,True)
        f.d.pieslice((1261,299,1607,645),-90,90,fill=GRID)
        f.line(1434,305,1434,637,G,5)
        f.text(1434,225,"친구 도착까지",42,G)
        f.d.rectangle((1297,397,1571,545),fill=BG)
        f.text(1434,472,"30분",63,Y)
        f.text(1434,746,"무엇을 먼저 보여 줄까?",42)
    return f


def button(i,grab):
    f=Frame("가속하는 순간을 직접 정한다면?","현재 시연과 변경 계획")
    cars(f,grab,330,1,90,339,802)
    f.text(490,236,"지금  ·  자동 가속",45,TURQ)
    f.text(490,710,"정해진 순간에 가속",40,M)
    if i>=cue("08",3,.35):
        f.arrow(924,469,994,469,Y)
        f.text(1421,236,"계획  ·  버튼을 눌러 가속",45,GOLD)
        for r,c in ((125,GRID),(112,GOLD)):
            f.dot(1421,469,c,r,True)
        f.text(1421,469,"가속",48,GOLD)
        f.text(1421,710,"언제 누를지 직접 선택",40)
    if i>=cue("08",6,.84):
        f.note("차 색 고르기는 다음으로 미룹니다.")
    return f


def calendar(i):
    f=Frame("진짜 마감 전에 작게 해 보기","가상의 일정")
    for j,s in enumerate(("월","화","수","목","금")):
        x=435+300*j
        f.text(x,244,s,37,M)
        for y in (372,570):
            f.line(x-132,y+82,x+132,y+82,GRID,5)
    f.text(193,372,"이번 주",41,G)
    f.text(193,570,"다음 주",41,Y)
    if i>=cue("09",2,.17):
        f.d.polygon(((1635,507),(1719,564),(1635,623),(1551,564)),fill=Y)
        f.text(1635,565,"제출",36,BG)
    if i>=cue("09",3,.34):
        f.dot(732,372,G,67,True)
        f.text(732,372,"시험",37,G)
    if i>=cue("09",4,.50):
        f.text(952,753,"시간이 부담되면 시계는 가리고, 버튼 한 번만.",44)
    return f


def recap(i,grab):
    f=Frame("목표가 멀게 느껴질 때","한눈에 정리")
    paste(f,grab("run",44),85,282,536,302)
    cars(f,grab,480,1,694,336,530)
    f.dot(1558,435,Y,93,True)
    f.text(1558,436,"가속",45,Y)
    active=int(i>=cue("11",2,.3))+int(i>=cue("11",3,.64))
    for j,label in enumerate(("멀리 있는 결승점","다가올 순간 상상","지금 시험할 행동")):
        x=86+602*j
        c=Y if j==active else M
        f.line(x,630,x+536,630,c,6)
        f.text(x+268,710,label,42,c)
    f.note("내가 움직일 수 있는 크기로 시작해 보세요.")
    return f


def render(scene,u,grab):
    i=round(u*length(scene))
    if scene in GAME:
        f=run(scene,i,grab)
    elif scene=="03":
        f=imagine(i,grab)
    elif scene=="04":
        f=race_story(i)
    elif scene=="05":
        f=viewpoint(i,grab)
    elif scene=="06":
        f=compare(i,grab)
    elif scene=="07":
        f=visit(i,grab)
    elif scene=="08":
        f=button(i,grab)
    elif scene=="09":
        f=calendar(i)
    elif scene=="11":
        f=recap(i,grab)
    else:
        raise KeyError(scene)
    return f.im
