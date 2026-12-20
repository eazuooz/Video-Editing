"""GR07. Run the original room capture beside the original spirit atlas."""
from pathlib import Path
from functools import lru_cache
import hashlib
import json

from PIL import Image, ImageDraw
from early import Frame, BG, M, Y, WHITE, GRID, G, clamp

HERE=Path(__file__).parent
PLAN=json.loads((HERE/"edit-blueprint.json").read_text("utf8"))
MEDIA=json.loads((HERE/"source-review.json").read_text("utf8"))["media"]
REFERENCE_SECONDS={"10":16,"11":19,"12":20,"13":19,"14":10,"01":18,"02":19,"03":19,"04":17,"05":15,"06":19,"07":14,"08":19,"09":19}
CUE_FRAMES={}
LIGHT="#ffe8a3"
ICE="#91dcf6"


def audio_windows(scene):
    return []


def cue(s,n):
    starts=CUE_FRAMES.get(s)
    if starts:
        return starts[n-1]
    return round((n-1)*REFERENCE_SECONDS[s]*60/len(CUES[s]))


CUES={b["id"]:b["cues"] for b in json.loads((HERE/"subtitle-pairs.json").read_text("utf8"))["scenes"]}


def at(s,i):
    return sum(i>=cue(s,n) for n in range(2,len(CUES[s])+1))


def change(i,start,duration=75):
    p=clamp((i-start)/duration)
    return p*p*(3-2*p)


def paste(f,src,x,y,w,h,rect=None):
    if rect:
        src=src.crop(rect)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def ring(f,x,y,r,c=Y):
    f.dot(x,y,BG,r+4,True)
    f.dot(x,y,c,r,True)




SOURCES=json.loads((HERE/"source-review.json").read_text("utf8"))["games"]["room"]
ROOT=HERE.parents[4]
ART=ROOT/"sites/yamyam-cartographers-room/dist/assets"
ATLAS=json.loads((ART/"spirit.json").read_text("utf8"))
INSET="#192828"
PAPER="#ffffff"
INK="#000000"
GRAY="#898989"
BLUE="#92d6ff"
MARK="#ff8966"
ROOM="얌얌코딩   ·   지도 제작자의 방"


@lru_cache(1)
def verify():
    for file,expected in SOURCES["assetSha256"].items():
        if hashlib.sha256((ROOT/file).read_bytes()).hexdigest()!=expected:
            raise ValueError(f"Game asset changed: {file}")


@lru_cache(26)
def sprite(tag="float",weather="sun"):
    verify()
    path=ART/"spirit.png" if weather=="sun" else ART/f"pixelbolt/spirit-{weather}.png"
    frame=ATLAS["frames"][tag]["frame"]
    x,y=frame["x"],frame["y"]
    with Image.open(path) as image:
        return image.convert("RGBA").crop((x,y,x+frame["w"],y+frame["h"]))


def elapsed_seconds():
    # Mirror the actual Canvas accumulator, including its rounding at boundaries.
    total=0.
    for _ in range(MEDIA["room"]["frames"]):
        total+=1/60
        yield total


TIMES=tuple(elapsed_seconds())


def idle_key(index):
    phase=TIMES[index%len(TIMES)]*1000%ATLAS["animations"]["idle"]["duration"]
    for key in ATLAS["animations"]["idle"]["frames"]:
        phase-=ATLAS["frames"][key]["duration"]
        if phase<0:
            return key
    return "rest"


def spirit(f,cx,cy,size,key="float",weather="sun",grid=False):
    original=sprite(key,weather)
    w=24*size
    x,y=cx-w//2,cy-w//2
    pix=original.resize((w,w),Image.Resampling.NEAREST)
    if grid:
        f.d.rectangle((x,y,x+w,y+w),fill=INSET)
    f.im.paste(pix,(x,y),pix)
    if grid:
        for j in range(25):
            color=GRID if j%4 else "#476055"
            f.line(x+j*size,y,x+j*size,y+w,color,1)
            f.line(x,y+j*size,x+w,y+j*size,color,1)
    return x,y


def opening(i,grab):
    f=Frame("정령의 눈이 바뀌는 순간",ROOM)
    k=at("01",i)
    if i<588:
        paste(f,grab("room",i/60),74,193,1024,576)
        spirit(f,1457,476,24,idle_key(i))
        f.text(1460,774,"원본 확대   ·   같은 속도",37,G)
    else:
        spirit(f,505,479,24,"float",grid=True)
        spirit(f,1415,479,24,"blink",grid=True)
        f.arrow(864,480,1052,480,Y,9)
    f.note(("눈을 감는 순간을 찾아보세요.","주인공을 따라가는 작은 친구","다시 칠해야 할 칸은 몇 개일까요?","두 눈을 합쳐 네 칸입니다.")[k])
    return f


def palette(i):
    k=at("02",i)
    f=Frame("원본 그림 한 장을 세어 볼까요?","정령 스프라이트   ·   실제 PNG")
    spirit(f,523,477,24,grid=True)
    f.text(1296,264,"스프라이트",56,Y)
    if k:
        f.text(1296,406,"24 × 24 = 576칸",58)
    if k>=2:
        colors=sorted((c for _,c in sprite().getcolors(256) if c[3]),key=lambda c: sum(c[:3]))
        for j,c in enumerate(colors):
            x=963+96*j
            f.d.rectangle((x,546,x+80,622),fill=c[:3],outline=M,width=2)
        f.text(1296,709,"투명한 칸 제외   ·   7색",42,G)
    f.note(("배경과 따로 움직이는 그림","투명한 여백까지 포함한 크기","정령 원본에서 직접 센 색","이보다 적은 색으로도 그릴 수 있을까요?")[k])
    return f


def disk(n):
    center=(n-1)/2
    return {(x,y) for x in range(n) for y in range(n) if (x-center)**2+(y-center)**2<=(n/2)**2}


def texture(style):
    # Two-color circle first. The only extra ink in the later exercise is gray.
    dot=disk(15)
    rim={p for p in dot if any((p[0]+dx,p[1]+dy) not in dot for dx,dy in ((0,1),(1,0),(0,-1),(-1,0)))}
    if style=="ring":
        return {p:INK for p in rim}
    if style in ("mesh","flip"):
        return {(x,y):INK for x,y in dot if (x,y) in rim or (x+y)%2==int(style=="flip")}
    shine={(3,4),(4,3),(5,3),(3,5),(4,4),(6,2),(8,2)}
    if style=="bubble":
        return {p:INK for p in rim|shine}
    image={p:PAPER if p in shine else INK for p in dot}
    if style in ("soft","metal"):
        # Each pixel occupies one whole grid cell. No filtered scaling.
        for a,b in ((4,0),(2,1),(1,2),(0,4)):
            for x in (a,14-a):
                for y in (b,14-b):
                    image[x,y]=GRAY
    if style=="metal":
        for x,y in ((3,10),(4,11),(5,11),(6,12),(7,12),(8,12),(9,11),(10,11),(11,10)):
            image[x,y]=GRAY
    return image


def icon(f,cx,cy,style,unit=31,bg=PAPER,grid=False):
    n=style if isinstance(style,int) else 15
    image={p:INK for p in disk(n)} if isinstance(style,int) else texture(style)
    size=unit*n
    left,top=cx-size//2,cy-size//2
    f.d.rectangle((left-unit,top-unit,left+size+unit-1,top+size+unit-1),fill=bg)
    for (x,y),color in image.items():
        a,b=left+x*unit,top+y*unit
        f.d.rectangle((a,b,a+unit-1,b+unit-1),fill=color)
    if grid:
        for j in range(n+1):
            f.line(left+j*unit,top,left+j*unit,top+size,"#8e9995",1)
            f.line(left,top+j*unit,left+size,top+j*unit,"#8e9995",1)
    return left,top


def center(i):
    f=Frame("가운데가 한 칸이면?","중심 비교   ·   같은 한 칸 크기")
    k=at("03",i)
    for j,x in enumerate((510,1410)):
        if j>k:
            break
        n=16-j
        f.text(x,211,f"{n} × {n}",49,G if j else Y)
        icon(f,x,522,n,28,grid=True)
        if k>=2:
            color=Y if not j else G
            f.line(x-242,522,x+242,522,color,4)
            f.line(x,280,x,764,color,4)
            half=28 if not j else 14
            f.d.rectangle((x-half,522-half,x+half,522+half),outline=MARK,width=6)
    f.note(("가로세로 열여섯 칸","가로세로 열다섯 칸","네 칸 사이와 한 칸의 중심","어느 쪽이 더 동그랗게 보이세요?")[k])
    return f


def houses(i):
    k=at("04",i)
    f=Frame("문을 한가운데에 놓으려면?","한 칸 문과 두 칸 문   ·   응용")
    for j,(cx,w) in enumerate(((508,6),(1412,5))):
        if j and k<2:
            continue
        a=cx-w*54
        doors=2 if k==3 and j==0 else 1
        f.text(cx,218,f"벽 {w}칸   ·   문 {doors}칸",47,G if j or k==3 else Y)
        for layer in range(5):
            left=a-28+layer*45
            right=a+w*108+28-layer*45
            f.d.rectangle((left,413-layer*26,right,440-layer*26),fill=("#9b4034","#c04f35")[layer%2])
        for col in range(w):
            x=a+col*108
            door=2<=col<2+doors
            for row in range(3):
                y=442+row*104
                paint="#866042" if door and row else ("#e5ba7b","#f3ca94")[(row+col)%2]
                f.d.rectangle((x,y,x+103,y+99),fill=paint)
            if door:
                f.dot(x+74,640,Y,9)
        f.line(cx,280,cx,770,G,6)
    f.note(("벽의 중심을 표시했습니다.","한 칸 문이 왼쪽으로 치우칩니다.","문 옆에 두 칸씩 남습니다.","두 짝 문은 여섯 칸에 들어맞습니다.")[k])
    return f


def compare(s,i):
    k=at(s,i)
    title,a,b,labels,notes={
        "05":("비어 있는 원에 빛을 얹으면","ring","bubble",("테두리","비눗방울"),("검정과 흰색만 씁니다.","가운데가 빈 원","왼쪽 위에 짧은 빛 한 조각","가벼운 비눗방울처럼 보이나요?")),
        "06":("회색 잉크 없이 회색처럼","mesh","flip",("교차 무늬","한 칸씩 뒤집기"),("한 칸 건너 검은 점을 찍습니다.","작아진 무늬도 확인하세요.","두 색을 섞어 보이게 하는 디더링","가장자리에서 어느 점이 붙었나요?")),
        "07":("같은 크기인데 어느 쪽이 무거울까요?","bubble","black",("비눗방울","쇠구슬"),("빛이 걸린 자리를 남깁니다.","원을 검게 채웠습니다.","터지는 소리와 떨어지는 소리를 상상해 보세요.")),
        "08":("회색을 어디에 놓을까요?","black","soft",("검정과 흰색","중간색 추가"),("한 가지 색을 더 쓸 수 있다면?","계단처럼 꺾이는 자리","둘레의 일부에 회색을 더합니다.","가장자리를 다듬는 안티앨리어싱")),
        "09":("같은 그림을 다른 배경에 놓으면","metal","metal",("밝은 배경","어두운 배경"),("아래쪽에 비친 바닥","그림의 색은 고정합니다.","테두리에 회색 점이 보이나요?","실제 배경 위에서 확인합니다."))}[s]
    f=Frame(title,"직접 그린 도트   ·   15 × 15")
    for j,x in enumerate((505,1415)):
        if j and k<{"05":2,"06":3,"07":0,"08":2,"09":1}[s]:
            if s=="06" and k:
                f.text(x,302,"작게 보면",44,G)
                for m in (2,4,7):
                    icon(f,x+106*(m-4),484,a,m)
                f.text(x,656,"색은 여전히 두 가지",38,M)
            continue
        f.text(x,211,labels[j],44,G if j else Y)
        l,t=icon(f,x,524,(a,b)[j],29,"#333333" if s=="09" and j else PAPER)
        if s=="08" and k in (1,2):
            f.d.rectangle((l+28,t+28,l+92,t+92),outline=MARK,width=6)
        if s=="09" and k==2:
            f.d.rectangle((l+28,t+28,l+92,t+92),outline=MARK,width=6)
    f.note(notes[k])
    return f

def follow(i,grab):
    f=Frame("원본의 칸을 보존하려면",ROOM)
    k=at("10",i)
    n=600+min(i,461)
    paste(f,grab("room",n/60),75,203,1008,567)
    spirit(f,1465,461,22,idle_key(n),grid=k>=2)
    f.text(1465,754,"정령 PNG   ·   정수 배율",37,G)
    f.note(("기록을 마치고 창가로 갑니다.","책상 아래를 지나는 정령","확대할 때 이웃한 색을 자동으로 섞지 않습니다.","중간색은 도안에서 직접 선택합니다.")[k])
    return f


def seasons(i,grab):
    f=Frame("창밖과 정령이 함께 바뀝니다.",ROOM)
    # Hold the opening pose to let the viewer see the green sprite first.
    delay=min(120,max(0,cue("11",2)-35),max(0,round(REFERENCE_SECONDS["11"]*60)-612))
    n=1062+min(max(0,i-delay),611)
    t=n/60
    current=0 if t<18 or t>=27 else 1 if t<21 else 2 if t<24 else 3
    paste(f,grab("room",t),74,196,1024,576)
    for j,(tag,caption) in enumerate((("sun","맑음"),("rain","비"),("snow","눈"),("night","밤"))):
        x,y=1294+321*(j%2),300+308*(j//2)
        f.d.rectangle((x-128,y-124,x+128,y+159),fill=INSET,outline=Y if current==j else GRID,width=6)
        spirit(f,x,y-14,9,"float",tag)
        f.text(x,y+118,caption,38,Y if j==current else WHITE)
    f.note("같은 자세의 원본을 비교합니다." if n<1673 else "모양은 같고 색이 다릅니다.")
    return f


def eyes(i):
    f=Frame("눈을 감을 때 바뀐 네 칸","24 × 24 원본   ·   같은 위치")
    k=at("12",i)
    for j,x in enumerate((486,1434)):
        f.text(x,210,("뜬 눈","감은 눈")[j],46,Y if j==0 else G)
        # The face crop retains the source alpha and original pixel colors.
        face=sprite(("float","blink")[j]).crop((5,6,18,16))
        px=x-325
        enlarged=face.resize((650,500),Image.Resampling.NEAREST)
        f.im.paste(enlarged,(px,273),enlarged)
        for n in range(14):
            f.line(px+n*50,273,px+n*50,773,GRID,1)
        for n in range(11):
            f.line(px,273+n*50,px+650,273+n*50,GRID,1)
        if k>=2:
            for col,row,_,_ in SOURCES["eyeDifferenceZeroBased"]:
                if k==2 and j!=row-10:
                    continue
                x0=px+(col-5)*50
                y0=273+(row-6)*50
                f.d.rectangle((x0+2,y0+2,x0+47,y0+47),outline=MARK if row==10 else Y,width=6)
    f.arrow(867,508,1052,508,G,8)
    f.note(("얼굴 부분만 같은 배율로 확대했습니다.","눈 한쪽의 높이는 두 칸","주황은 지우는 자리, 노랑은 채우는 자리","눈 하나에 두 칸씩   ·   총 네 칸")[k])
    return f


def blink(i,n,grab):
    k=at("13",i)
    switch=min(n-480,cue("13",4))
    if i>=switch:
        f=Frame("움직여야 보이는 차이",ROOM)
        stamp=1680+min(i-switch,479)
        paste(f,grab("room",stamp/60),74,196,1024,576)
        spirit(f,1465,460,22,idle_key(stamp))
        f.text(1465,743,"원본   ·   동시 확대",39,G)
        f.note("책을 읽을 때도 정령의 표정을 찾아보세요.")
        return f
    f=Frame("눈을 감은 시간은 얼마나 될까요?","실제 플레이   ·   정령 확대")
    for j,x in enumerate((481,1439)):
        stamp=15+(i//(1 if not j else 4))%48
        f.text(x,216,("기본 속도","4배 느리게")[j],45,Y if j==0 else G)
        crop=grab("room",stamp/60).crop((1518,840,1678,1000))
        f.im.paste(crop.resize((432,432),Image.Resampling.NEAREST),(x-216,266))
        # The decoded video closes the eyes on source frames 35..40.
        f.line(x-288,742,x+288,742,GRID,18)
        f.line(x-48,742,x+23,742,G,18)
        if 35<=stamp<=40:
            f.d.rectangle((x-219,263,x+219,701),outline=G,width=6)
        f.dot(x-282+12*(stamp-15),742,WHITE,11)
    f.note(("민트 구간에서 눈을 감습니다.","0.1초 동안 눈을 감습니다.","60fps 영상   ·   닫힌 눈 6프레임","다시 방으로 돌아갑니다.")[k])
    return f


def recap(i):
    f=Frame("픽셀아트를 확인하는 순서","오늘의 정리")
    icon(f,360,475,15,22,grid=True)
    f.line(360,292,360,658,Y,6)
    f.line(177,475,543,475,Y,6)
    icon(f,960,475,"metal",22)
    spirit(f,1560,467,19,idle_key(i))
    for x,caption in ((360,"가운데 칸"),(960,"색과 재질"),(1560,"움직이는 표정")):
        f.text(x,731,caption,47,Y)
    f.note("실제 배경 위에서 움직여 보세요." if i>=cue("14",2) else "제한된 칸 안에서 모양을 잡습니다.")
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=PLAN["minActionFrames"][scene]
    i=round(u*n)
    if scene in ("01","10","11"):
        return {"01":opening,"10":follow,"11":seasons}[scene](i,grab).im
    if "05"<=scene<="09":
        return compare(scene,i).im
    if scene=="13":
        return blink(i,n,grab).im
    return {"02":palette,"03":center,"04":houses,"12":eyes,"14":recap}[scene](i).im
