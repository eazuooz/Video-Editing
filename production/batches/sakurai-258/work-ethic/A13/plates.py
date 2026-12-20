"""WE13. Mark the proposed edits as overlays. Never synthesize gameplay or player telemetry."""
import json
from pathlib import Path
from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

MIN_ACTION=json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(
    encoding="utf-8"))["minActionFrames"]
REFERENCE_SECONDS={f"{j:02}":s for j,s in enumerate((18,17,17,15,18,17,17,17,17,17,16,10),1)}
CUE_FRAMES={}
# All clip boundaries are in 1/60 s. grab() selects by the underlying recording's actual timebase.
TAKES={"02":("ink",570),"04":("rescue",4368),"06":("path",0),"09":("ink",630)}
SOUND={"ink":"inkAudio","rescue":"rescue"}
FLOOR="#293c43"
ROAD="#496470"
GREEN="#80efbc"


def length(scene):
    n=round(REFERENCE_SECONDS[scene]*60)
    if n<MIN_ACTION.get(scene,0):
        raise ValueError((scene,n,MIN_ACTION[scene]))
    return n


def cue(scene,k,frac):
    starts=CUE_FRAMES.get(scene,())
    return starts[k-1] if k<=len(starts) else round(length(scene)*frac)


def audio_windows(scene):
    if scene not in TAKES or scene=="06":
        return []
    name,offset=TAKES[scene]
    span=MIN_ACTION[scene]
    return [(SOUND[name],0,span/length(scene),offset/60,(offset+span)/60)]


def pic(f,img,x,y,w,h,crop=None):
    if crop:
        img=img.crop(crop)
    f.im.paste(img.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def station(i):
    f=Frame("갈아타는 길에서 얻은 게임 아이디어","가상 환승 통로")
    # Floor plan with two paths and shapes that still differ in monochrome.
    f.line(803,755,803,335,FLOOR,184)
    f.line(192,345,1510,345,FLOOR,184)
    f.line(803,755,803,345,ROAD,5)
    f.line(192,345,1510,345,ROAD,5)
    f.text(258,212,"출구",42,Y)
    f.text(1426,212,"환승",42,G)
    f.text(1215,648,"어느 쪽으로 갈까요?" if i<cue("01",3,.35) else
           "모퉁이 뒤에도 같은 표시" if i>=cue("01",4,.56) else "바닥에 이어지는 표시",43)
    f.text(529,735,"지금 있는 곳",38,M)
    f.arrow(665,736,739,736,M,5)
    f.dot(803,736,WHITE,21,True)
    count=round(7*max(0,min(1,(i-cue("01",3,.35))/130)))
    for j in range(count):
        f.dot(846,660-j*49,GREEN,15)
        f.d.polygon(((744,676-j*49),(762,643-j*49),(780,676-j*49)),fill=Y)
    if i>=cue("01",4,.56):
        for j in range(8):
            f.dot(902+74*j,345,GREEN,17)
            x=690-62*j
            f.d.polygon(((x-18,345),(x+13,326),(x+13,364)),fill=Y)
        f.arrow(850,340,870,340,G,6)
    if i>=cue("01",6,.84):
        f.note("게임에서도 잘 가고 있다는 느낌을 줄 수 있을까?")
    return f


def live(scene,i,grab):
    key,off=TAKES[scene]
    source=grab(key,(i+off)/60)
    if scene=="06":
        f=Frame("사람이 꺾는 순간, 흰 점은?","Unity  ·  1배속 시연")
        pic(f,source,146,171,1628,552,(306,216,1890,753))
        f.note("오른쪽의 흰 점은 현재 위치, 노란 네모는 목적지입니다.")
        return f
    f=Frame("","")
    pic(f,source,0,0,1552,873)
    f.d.rectangle((1552,0,1919,890),fill=BG)
    if scene=="04":
        lines=("포켓몬","불가사의 던전","구조대 DX")
    else:
        lines=("스플래툰 3","새먼 런")
    for k,line in enumerate(lines):
        f.text(1736,112+59*k,line,41,G)
    question={"02":("잉크가","길이 된다"),"04":("통로에서","다음 방으로"),
              "09":("가장 먼저","본 곳은?")}[scene]
    for k,line in enumerate(question):
        f.text(1736,417+79*k,line,48,Y)
    f.text(1736,721,"1배속",40,M)
    f.line(1616,799,1856,799,GRID,6)
    f.line(1616,799,1616+240*i/MIN_ACTION[scene],799,Y,6)
    return f


def pillar(scene,i,grab):
    first=scene=="02"
    f=Frame("잉크가 길이 되는 순간" if first else "이 장면에서 어디를 먼저 봤나요?",
            "스플래툰 3  ·  정지 비교")
    if first:
        for j,(t,label) in enumerate(((12.5,"기둥 발견"),(13.6,"잉크를 타고"),(15.75,"위에 도착"))):
            x=86+j*598
            pic(f,grab("ink",t),x,270,552,311)
            f.text(x+276,662,label,43,(M,G,Y)[j])
            if j<2:
                f.arrow(x+556,429,x+592,429,M,5)
        f.note("환승선은 방향을 알려 주고, 잉크는 이동할 길이 됩니다.")
    else:
        for j,(t,label) in enumerate(((15.75,"어디로 갈까?"),(13.6,"어떻게 올라갈까?"))):
            x=86+912*j
            pic(f,grab("ink",t),x,223,832,468)
            f.text(x+416,761,label,46,(Y,G)[j])
        f.arrow(1495,583,1495,349,BG,15)
        f.arrow(1495,583,1495,349,Y,8)
    return f


def transfer(i,grab):
    f=Frame("보고 느낀 것을 어떻게 꺼낼까요?","작은 시안의 출발점")
    pic(f,grab("ink",13.6),87,244,792,446)
    f.text(483,750,"인풋   ·   밖에서 받은 자극",41,G)
    if i>=cue("03",2,.18):
        f.arrow(930,462,1030,462,Y,8)
        f.line(1131,607,1438,607,FLOOR,113)
        f.line(1400,624,1400,332,FLOOR,113)
        f.line(1400,337,1770,337,FLOOR,113)
        for x,y in [(1166,607),(1244,607),(1322,607),(1400,607),(1400,525),(1400,443),(1400,359)]:
            f.dot(x,y,GREEN,16)
        if i>=cue("03",5,.69):
            for x in (1486,1568,1650,1732):
                f.dot(x,337,GREEN,16)
        f.text(1429,750,"아웃풋   ·   직접 만든 길 안내",41,Y)
    return f


def rooms(i,grab):
    f=Frame("어디에서 왔는지 남는 지도","포켓몬 불가사의 던전 구조대 DX  ·  왼쪽 지도 확대")
    for j,t in enumerate((74,76)):
        x=86+912*j
        src=grab("rescue",t)
        pic(f,src,x,206,832,468)
        # Preserve the context frame above. Magnify its own map in a second strip.
        pic(f,src,x,601,832,169,(128,280,718,400))
        f.line(x,600,x+832,600,(G,Y)[j],4)
        f.text(x+416,832,("좁은 통로","다음 방과 연결")[j],41,(G,Y)[j])
    return f


def scope(i,grab):
    f=Frame("처음과 끝에서 같은 문제가 보일까요?","왼쪽은 구조대 DX  ·  오른쪽은 가상 지도")
    pic(f,grab("rescue",76),86,242,754,424)
    f.text(463,735,"다른 장르에서 본 연결 방식",38,G)
    for x,y,a,b in [(977,565,1420,565),(1320,565,1320,293),(1320,293,1778,293)]:
        f.line(x,y,a,b,ROAD,41)
    for x,y in [(977,565),(1320,293),(1778,293)]:
        f.d.rectangle((x-51,y-42,x+51,y+42),fill=FLOOR,outline=M,width=5)
    later=i>=cue("05",5,.56)
    if later:
        for x,y,a,b in [(1420,565,1748,565),(1566,566,1566,293),(1077,565,1077,423),(1077,423,1320,423)]:
            f.line(x,y,a,b,ROAD,41)
        f.arrow(1692,565,1601,565,Y)
        f.arrow(1566,518,1566,412,Y)
        f.arrow(1493,294,1390,294,Y)
    f.text(1384,735,"후반  ·  되돌아오는 길" if later else "초반  ·  갈림길 하나",41,Y)
    if later:
        f.note("돌아올 때도 같은 표시가 통할까?")
    return f


def route_patch(f,grab,x,y,w,t=6,after=False):
    # Crop just the walkway, removing the source title, inset map and lower text equally.
    h=round(w*565/1160)
    pic(f,grab("path",t),x,y,w,h,(300,220,1460,785))
    if t==6:
        for px,py in [(526,662),(645,662),(741,662)]+([(1025,574)] if after else []):
            f.dot(x+round((px-300)*w/1160),y+round((py-220)*w/1160),GREEN,round(18*w/830))
    return h


def compare(scene,i,grab):
    f=Frame("지도를 가리면 방향을 알 수 있을까?" if scene=="06" else "돌아선 뒤의 표시 하나",
            "Unity  ·  지도 영역 제외" if scene=="06" else "같은 녹화에 덧그린 시안")
    if scene=="06":
        pic(f,grab("path",6),354,185,1212,589,(300,220,1460,785))
        f.note("지금 잘 가고 있을까?")
        return f
    added=i>=cue(scene,3,.35)
    for j,x in enumerate((86,999)):
        route_patch(f,grab,x,245,834,after=bool(j and added))
        f.text(x+417,723,("돌기 전에만","모퉁이 뒤에 한 번 더" if added else "같은 출발점")[j],42,(M,G)[j])
    if added:
        f.arrow(1607,397,1545,476,Y)
        f.note("방향을 알려 주고, 맞게 왔는지도 확인해 줍니다.")
    return f


def return_route(i):
    f=Frame("돌아올 때도 동그라미를 따르면 될까?","가상의 환승 통로  ·  동료의 질문")
    f.line(220,414,1702,414,FLOOR,131)
    f.line(943,414,943,711,FLOOR,131)
    for x in range(300,1650,83):
        f.dot(x,414,GREEN,16)
    for y in range(495,712,84):
        f.dot(943,y,GREEN,16)
    f.text(237,258,"승강장",46,G)
    f.text(1659,258,"출구",46,Y)
    f.text(1136,669,"갈림길",42,M)
    if i>=cue("08",5,.69):
        f.arrow(1024,297,1323,297,Y,13)
        f.text(1178,229,"출구 방향",41,Y)
        f.note("같은 모양이 이어져도 방향은 따로 알려 줄 수 있습니다.")
    else:
        f.text(941,246,"어느 쪽?",49)
    return f


def report(scene,i,grab):
    today=scene=="10"
    f=Frame("팀에 건넬 화면 한 장" if today else "내일 확인할 일",
            "표시를 덧그린 공유 예시" if today else "Unity  ·  귀환 과제 구상")
    route_patch(f,grab,90,252,967,6 if today else 10,after=today)
    f.text(574,786,"모퉁이를 지난 직후" if today else "도착한 자리에서 시작하기",40,G)
    if today:
        lines=["남겨 둘 경험","표시가 다시 보이니","잘 왔다는 생각이 들었다.","팀에 물어볼 것","지도 없이도","돌아올 수 있을까?"]
        later=i>=cue(scene,5,.66)
    else:
        lines=["부탁할 일","처음 섰던 자리로","다시 돌아가 주세요.","관찰할 일","어디에서 멈추고","무엇을 찾는가?"]
        later=i>=cue(scene,3,.38)
    for j,label in enumerate(lines):
        if j>=3 and not later:
            break
        f.text(1155,239+j*92+(34 if j>=3 else 0),label,40 if j%3==0 else 45,Y if j%3==0 else WHITE,"l")
    return f


def recap(i,grab):
    f=Frame("오늘 본 것을 내일의 질문으로","한눈에 정리")
    f.line(112,526,400,526,FLOOR,82)
    f.line(372,542,372,359,FLOOR,82)
    f.line(372,372,609,372,FLOOR,82)
    for x,y in [(162,526),(232,526),(302,526),(372,526),(372,455),(372,378),(445,372),(520,372),(584,372)]:
        f.dot(x,y,GREEN,14)
    pic(f,grab("ink",13.6),698,297,524,295)
    route_patch(f,grab,1296,320,524,after=True)
    stage=int(i>=cue("12",2,.33))+int(i>=cue("12",3,.65))
    for j,txt in enumerate(("일상에서 관찰","다른 장르와 비교","한 장으로 표현")):
        color=Y if stage==j else M
        f.line(101+599*j,643,622+599*j,643,color,5)
        f.text(361+599*j,711,txt,41,color)
    if i>=cue("12",4,.82):
        f.note("다음에는 무엇을 시험할까요?")
    return f


def render(scene,u,grab):
    i=round(u*length(scene))
    if scene in TAKES and i<MIN_ACTION[scene]:
        frame=live(scene,i,grab)
    elif scene=="01":
        frame=station(i)
    elif scene in ("02","09"):
        frame=pillar(scene,i,grab)
    elif scene=="03":
        frame=transfer(i,grab)
    elif scene=="04":
        frame=rooms(i,grab)
    elif scene=="05":
        frame=scope(i,grab)
    elif scene in ("06","07"):
        frame=compare(scene,i,grab)
    elif scene=="08":
        frame=return_route(i)
    elif scene in ("10","11"):
        frame=report(scene,i,grab)
    elif scene=="12":
        frame=recap(i,grab)
    else:
        raise KeyError(scene)
    return frame.im
