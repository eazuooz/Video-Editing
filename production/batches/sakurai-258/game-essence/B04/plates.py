"""GE04 · Seven questions about fun. Measurements and mockups stay separate."""
import json
from math import pi, cos, sin
from pathlib import Path

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION = BOARD["minActionFrames"]
REFERENCE_SECONDS = {f"{n:02}":v for n,v in enumerate(
    (21,23,19,22,21,22,22,20,21,23,19,21,21,19,21,18,22,22,19,20,23,10),1)}
CUE_FRAMES = {}
SOLO_AUDIO_SCENES = ('11','12','16','17','18')
SOUND = {s["id"]:s["audio"] for s in BOARD["scenes"] if "audio" in s}
assert tuple(SOUND)==SOLO_AUDIO_SCENES
BLUE, CREAM = "#97cdeb", "#efe7cf"
CASES = ("조작","대화","연출","팬의 기억","현실감","만들기","박자")


def length(s):
    n=round(REFERENCE_SECONDS[s]*60)
    if n < MIN_ACTION.get(s,0):
        raise ValueError((s,n))
    return n


def audio_windows(scene):
    if scene not in SOUND:
        return []
    spec = SOUND[scene]
    n=length(scene)
    a,b=spec["startSec"],spec["endSec"]
    start=spec["actionStartSec"]*60
    end=start+round((b-a)*60)
    assert end<=n
    return [(spec["media"],start/n,end/n,a,b)]


def cue(s,k,t):
    loc=CUE_FRAMES.get(s,())
    return loc[k-1] if len(loc)>=k else round(t*length(s))


def stage(s,i,*t):
    return sum(i>=cue(s,k,time) for k,time in enumerate(t,2))


def eased(u):
    u=max(0.,min(1.,u))
    return u*u*(3-2*u)


def pic(f,img,x,y,w,h,crop=None):
    if crop:
        img=img.crop(crop)
    f.im.paste(img.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def pair(f,a,b,labels,tints=(G,Y)):
    for j,img in enumerate((a,b)):
        x=85+j*924
        pic(f,img,x,210,828,466)
        f.line(x,680,x+828,680,tints[j],6)
        f.text(x+414,745,labels[j],45,tints[j])


def side(src,title,lines,by,sub="실제 플레이   ·   1배속"):
    f=Frame("","")
    pic(f,src,0,0,1408,792)
    f.d.rectangle((1408,0,1920,822),fill=BG)
    f.text(1664,106,title,42,Y)
    f.text(1664,182,sub,32,M)
    for j,line in enumerate(lines):
        f.text(1664,351+j*77,line,45,G if j==0 else WHITE)
    f.text(960,846,by,34,M)
    return f


def plot(i):
    f=Frame("계속하고 싶은 이유가 뭘까요?","일곱 가지 관찰")
    step=stage("02",i,.2,.5,.72,.86)
    for j,s in enumerate(CASES):
        a=-pi*.5+2*pi*j/7
        x=round(960+666*cos(a))
        y=round(501+276*sin(a))
        c=Y if step==4 and j==0 else G if step>=3 else M
        f.line(960,500,round(960+508*cos(a)),round(501+201*sin(a)),GRID)
        f.text(x,y,s,48,c)
    f.d.rounded_rectangle((604,405,1316,592),radius=18,fill=BG,outline=GRID,width=4)
    f.text(960,499,("다시 하고 싶다","위험과 보상","점수를 덜어 내면?","다시 하고 싶은 일","움직여 보는 즐거움")[step],54,Y)
    return f


def release(i):
    f=Frame("손을 놓는 순간 뭘 느끼나요?","가상 조작 비교")
    t=i%328
    progress=min(1,t/127)
    slide=eased((t-127)/79)
    f.line(1152,261,1152,708,Y,6)
    f.text(1152,213,"손을 뗀 위치",42,Y)
    for j,(s,c) in enumerate((("바로 멈춤",G),("감속 후 멈춤",BLUE))):
        y=369+j*230
        f.text(88,y,s,44,c,"l")
        f.line(486,y,1755,y,GRID,11)
        x=round(489+663*progress+366*slide*j)
        f.line(486,y,x,y,c,11)
        f.dot(x,y,c,38)
        if t>=206 and j:
            f.line(1152,679,x,679,BLUE)
            f.text(1335,743,"더 간 거리",38,BLUE)
    f.note("같은 위치에서 손을 놓아도 멈추는 거리는 달라집니다.")
    return f


def story(i,grab):
    f=Frame("돌아온 열쇠","가상 비주얼 노벨   ·   우리 방으로 만든 예시")
    step=stage("05",i,.21,.41,.64,.75)
    pair(f,grab("room",40),grab("room",56),("책상의 편지","고양이 옆 열쇠"))
    if step>=2:
        f.d.rectangle((613,488,813,616),fill=CREAM,outline=BG,width=6)
        f.d.line([(616,495),(713,558),(810,495)],fill="#8e7243",width=6)
        f.dot(1156,562,Y,30,True)
        f.line(1186,562,1290,562,Y,12)
        for x in (1260,1286):
            f.line(x,560,x,593,Y,12)
    if step>=3:
        f.note("무엇부터 살펴볼까요?")
    return f


def read(i):
    f=Frame("같은 이야기, 다른 순서","대화형 서사   ·   가상 예시")
    step=stage("06",i,.2,.4,.6,.8)
    f.d.rectangle((246,190,1674,331),fill=CREAM)
    f.text(960,260,"“두고 간 열쇠를 돌려줄게.”",54,BG)
    for j,(s,q,c) in enumerate((("편지부터 읽으면","열쇠가 어디 있지?",G),("열쇠부터 찾으면","누가 가져왔지?",Y))):
        y=463+j*147
        f.text(487,y,s,48,c)
        f.arrow(780,y,1060,y,c)
        if step>j:
            f.text(1380,y,q,50,WHITE)
    if step>=3:
        f.note("다음 선택   ·   어느 물건이 증언과 맞지 않을까요?")
    return f


def frame_games(s,i,grab):
    key,start,count,name,words,pair_label,hold,by={
        "03":("goose",0,390,"거위 게임",("바구니와","부리를","따라가세요"),("당길 때","놓은 뒤"),(1.7,4.1),"Untitled Goose Game   ·   LongplayArchive  /  Spazbo4"),
        "07":("hospital",1.3,690,"고스트와이어 도쿄",("목표","마리의 병실로","이동"),("비어 있는 복도","위층으로"),(2.1,8.3),"Ghostwire: Tokyo   ·   N00B13   /   CC BY   ·   발췌 · 한국어 해설"),
        "08":("hospital",17,420,"고스트와이어 도쿄",("바닥에 남은","옷가지는","누구의 것일까?"),("병원 복도","바닥에 남은 것"),(20,20),"Ghostwire: Tokyo   ·   N00B13   /   CC BY   ·   발췌 · 확대"),
        "13":("fish",4,660,"동물의 숲",("낚싯줄이","움직이는","순간"),("물에 이는 파문","들어 보인 물고기"),(8,13),"모여봐요 동물의 숲   ·   LongplayArchive  /  SpectreBull"),
        "19":("sport",3.1,600,"스위치 스포츠",("검술 연습","검의 방향을","보세요"),("세로로 막을 때","가로로 막을 때"),(3.4,10.3),"Nintendo Switch Sports   ·   LongplayArchive  /  SpectreBull")
    }[s]
    if i<count:
        return side(grab(key,start+i/60),name,words,by)
    title={"03":"마음대로 당겼다가 놓는 맛","07":"위층에서 어떤 일이 벌어졌을까요?",
           "08":"바닥에 남은 단서","13":"이 물고기와 어울리는 방은?",
           "19":"상대의 행동이 내 선택을 바꿉니다"}[s]
    f=Frame(title,name+"   ·   정지 화면")
    a,b=(grab(key,t) for t in hold)
    if s=="08":
        b=b.crop((820,409,1668,886))
    pair(f,a,b,pair_label)
    if s=="19":
        for j in range(2):
            x=496+924*j
            f.d.rectangle((x-95,318,x+119,556),outline=(G,Y)[j],width=7)
    f.text(960,849,by,31,M)
    return f


def fan(i,grab):
    f=Frame("좋아하던 작품 속으로","가상 설정   ·   만화 속 고양이라면?")
    step=stage("09",i,.14,.45,.7)
    for j,label in enumerate(("만화 표지","수집 카드","찾아간 방")):
        x=349+j*610
        c=(BLUE,G,Y)[j]
        f.d.rounded_rectangle((x-206,204,x+206,666),radius=(8,43,8)[j],outline=c,width=6)
        if j<2:
            pic(f,grab("room",57+j*5),x-181,309,362,281,(306,203,1526,1150-203))
            f.text(x,257,("삼색이의 하루","오후의 낮잠")[j],40,c)
        if j==2 and step>=2:
            pic(f,grab("room",3),x-184,277,368,300,(300,0,1620,1076))
        elif j==2:
            f.text(x,428,"?",90,c)
        f.text(x,750,label,49,c)
    if step>=3:
        f.note("팬은 어떤 순간을 직접 만나 보고 싶을까요?")
    return f


def place(i,grab):
    if i<360:
        return side(grab("room",i/60),"단골 독자의 시선",("늘 눕는","방석은","어디일까요?"),"얌얌코딩 로파이 방   ·   만화의 설정은 가정","유니티   ·   1배속")
    f=Frame("여기 오면 제일 먼저 뭘 해 보고 싶었어요?","팬에게 묻기")
    pair(f,grab("room",3),grab("room",52+min(i-360,479)/60),("처음 온 사람에게는 방 한 칸","팬에게는 익숙한 자리"))
    f.d.ellipse((511,499,666,605),outline=Y,width=6)
    f.note("방석을 미리 펴 주는 기능을 만든다면?   ·   가상 제안")
    return f


def fireplace(i,grab):
    on=240<=i<720
    t=12+(i/60 if i<240 else min(479,i-240)/60)
    if i<720:
        f=side(grab("room",t),"벽난로 소리",("켜짐" if on else "꺼짐","같은 방에서","들어 보세요"),"얌얌코딩 유니티 방   ·   장작 소리   PagDev  /  CC0","환경음 비교   ·   1배속")
    else:
        f=Frame("소리가 더한 공간감","얌얌코딩 유니티 방   ·   소리 비교")
        pic(f,grab("room",16),84,214,945,532)
        f.text(1440,331,"눈으로 본 것",42,M)
        f.text(1440,412,"불꽃",55,Y)
        f.line(1100,488,1775,488)
        f.text(1440,567,"귀로 채운 것",42,M)
        f.text(1440,654,"타닥거리는 장작",52,G)
        f.text(960,831,"Fireplace Sound loop    ·    PagDev  /  CC0",37,M)
    return f


def hallway(i,grab):
    if i<660:
        return side(grab("room",73),"창문을 보며",("화면 밖에서","무슨 일이","있었을까요?"),"얌얌코딩 유니티 방   ·   설명용 합성 효과음","소리만 듣고 상상하기")
    f=Frame("화면 밖에 생긴 복도","설명용 소리   ·   직접 합성")
    f.line(202,477,1710,477,GRID,12)
    for j,(start,count,s,c) in enumerate(((282,2,"노크",Y),(875,1,"걸쇠",BLUE),(1431,3,"발걸음",G))):
        for k in range(count):
            f.dot(start+k*101,477,c,31)
        x=start+50*(count-1)
        f.text(x,332,s,53,c)
        f.text(x,624,("두 번","문이 열리는 기척","세 걸음")[j],42,M)
    f.note("보이지 않는 사람이 어떻게 움직였는지 상상해 보세요.")
    return f

def couch(f,x,y,vertical=False):
    w,h=(94,219) if vertical else (219,94)
    f.d.rounded_rectangle((x,y,x+w,y+h),radius=21,fill="#967447",outline=Y,width=5)
    if vertical:
        f.line(x+17,y+23,x+17,y+h-23,Y,9)
        f.line(x+22,y+h//2,x+w,y+h//2,Y,5)
    else:
        f.line(x+25,y+19,x+w-25,y+19,Y,9)
        f.line(x+w//2,y+21,x+w//2,y+h,Y,5)


def furnish(i,grab):
    f=Frame("어디에 소파를 놓을까요?","유니티 방과 가상 배치도")
    step=stage("14",i,.16,.38,.56,.78)
    pic(f,grab("room",3 if step<2 else 17),80,214,914,514)
    f.d.rectangle((1092,226,1822,711),outline=GRID,width=8)
    f.line(1310,226,1613,226,BLUE,17)
    f.text(1461,289,"창가",44,BLUE)
    f.line(1092,418,1092,610,R,16)
    f.text(1205,382,"벽난로",37,R)
    if step:
        if step==1:
            couch(f,1352,356)
        else:
            couch(f,1185,419,True)
    f.note("게임의 실제 화면은 왼쪽, 소파를 옮겨 보는 구상은 오른쪽입니다.")
    return f


def danger(i):
    f=Frame("원하는 것을 만드는 데 조건을 더하면","가상 설계")
    step=stage("15",i,.15,.34,.55,.76)
    for j,(s,t,c) in enumerate((("높은 곳","먼저 발판 놓기",Y),("다가오는 적","울타리 세우기",R),("개울 건너 재료","건널지 정하기",BLUE))):
        x=349+j*610
        f.text(x,241,s,46,c)
        f.line(x-214,605,x+214,605,GRID,9)
        if j==0:
            for k in range(3):
                if step>=1 or k==2:
                    f.line(x-197+k*131,525-k*81,x-92+k*131,525-k*81,c,12)
        elif j==1:
            f.d.polygon(((x-180,571),(x-134,481),(x-88,571)),fill=R)
            if step>=2:
                for k in range(4):
                    f.line(x+k*42,402,x+k*42,596,Y,12)
                f.line(x-10,453,x+144,453,Y,9)
        else:
            for k in range(5):
                f.d.arc((x-68,356+k*49,x+88,414+k*49),0,180,fill=c,width=7)
            f.dot(x+170,550,Y,29)
            f.dot(x-169,550,G,24)
        if step>j:
            f.text(x,718,t,43,WHITE)
    if step>=4:
        f.note("준비할 것과 감수할 위험이 생깁니다.")
    return f


def count(s,i):
    f=Frame("손가락으로 두드려 보세요" if s=="16" else "다시 한 번 네 박자","직접 만든 리듬   ·   분당 120박")
    start = 60*SOUND[s]["actionStartSec"]
    tick = i-start-15
    hit = tick//30
    line = min(2,max(0,hit//4))
    rest = s=="17" and i>=start+345
    f.text(950,246,("준비" if tick<0 else "세 번의 반복" if hit>=12 else f"{line+1} / 3"),44,M)
    for k in range(4):
        x=360+400*k
        active=hit in range(12) and k==hit%4 and not rest
        silence=rest and k==3
        c=Y if active else R if silence else G
        r=101+round(17*(1-(tick%30)/30)) if active else 101
        f.dot(x,473,c,r,not active)
        f.text(x,473,"쉼" if silence else str(k+1),67,BG if active else c)
    for k in range(12):
        x=402+97*k
        f.dot(x,693,R if k==11 and rest else G if k<=hit else GRID,19,k>hit or (k==11 and rest))
    if i>=start+360:
        f.note("마지막 한 박은 쉬었습니다. 손은 움직였나요?" if s=="17" else "맞힌 횟수를 세지 않아도 다음 소리를 기다리게 됩니다.")
    else:
        f.note("낮은 소리부터 함께 짚어 보세요." if s=="16" else "다음에 올 소리를 떠올리며 들어 보세요.")
    return f


def timing(i):
    f=Frame("같은 입력, 다른 판정","설명용 판정 예시   ·   초당 60프레임")
    tick = i-255
    mark = 945+5*55
    f.text(945,214,"기준 박",39,M)
    f.text(mark+23,216,"5프레임 늦게",40,Y)
    for j,(label,w,c) in enumerate((("좁게  ±3",3,R),("넓게  ±7",7,G))):
        y=379+j*227
        f.text(93,y,label,52,c,"l")
        f.line(382,y,1503,y,GRID,8)
        f.d.rectangle((945-55*w,y-48,945+55*w,y+48),fill=GRID,outline=c,width=5)
        for k in range(-9,10):
            x=945+55*k
            f.line(x,y-11,x,y+11,M,4)
        f.line(945,y-68,945,y+68,WHITE,9)
        if tick>=5:
            f.dot(mark,y,Y,26)
            f.text(1661,y,"놓침" if j==0 else "성공",57,c)
    if 0<=tick<360:
        f.dot(946,760,Y if tick%30<7 else M,16 if tick%30<7 else 9)
    f.note("같은 박자에 조금 늦게 눌렀다고 가정한 예시입니다.")
    return f


def team(i):
    f=Frame("마지막 슛을 직접 찬다면?","가상 경기   ·   응원과 조작")
    step=stage("20",i,.18,.41,.76)
    f.d.rectangle((130,217,1170,755),fill="#173a30",outline=G,width=6)
    f.line(650,221,650,751,G,4)
    f.dot(650,486,G,96,True)
    f.d.rectangle((1007,358,1170,615),outline=G,width=5)
    f.d.rectangle((1165,393,1215,580),outline=WHITE,width=7)
    for x,y in ((283,430),(480,324),(440,618),(811,532)):
        f.dot(x,y,Y,22)
    for x,y in ((795,297),(660,661),(878,414),(1097,527)):
        f.dot(x,y,BLUE,22)
    f.dot(854,522,WHITE,14)
    f.text(1524,299,"1  :  1",76,WHITE)
    f.text(1524,452,"마지막 공격",50,Y)
    if step>=2:
        f.arrow(887,515,1161,427,Y,6)
        f.text(1524,594,"내 손으로 슛",48,G)
    if step>=3:
        f.note("응원하던 팀의 마지막 선택이 내 손에 있습니다.")
    return f


def home(s,i,grab):
    if s=="01" and i<660:
        return side(grab("room",51+i/60),"잠든 삼색이",("점수도 없는데","조금만 더","보고 싶다면?"),"얌얌코딩   ·   유니티 로파이 방","실제 녹화   ·   1배속")
    if s=="21" and i<720:
        a,b=(12+i/60,("가구의 배치","장작 타는 소리")) if i<360 else (55+(i-360)/60,("익숙한 자리","다시 보는 얼굴"))
        return side(grab("room",a),"같은 방의 재미",b,"얌얌코딩   ·   유니티 로파이 방","실제 녹화   ·   1배속")
    if s=="22":
        f=Frame("점수를 잠깐 가려 보세요","한 번 더 정리")
        pic(f,grab("goose",2.5),88,202,543,305)
        pic(f,grab("room",56),683,202,543,305)
        for j in range(4):
            f.dot(1343+j*134,354,Y if (i//30)%4==j else G,48,True)
        for j,t in enumerate(("당기기","지켜보기","박자 맞추기")):
            f.text(354+610*j,588,t,45,M)
        f.text(960,721,"그래도 한 번 더 하고 싶은 행동은?",58,Y)
        f.text(960,842,"Untitled Goose Game   ·   LongplayArchive / Spazbo4      |      얌얌코딩 유니티 방",30,M)
        return f
    f=Frame("이 방에서 잠시 더 머무는 이유" if s=="01" else "한 장면에 여러 재미가 겹칩니다","얌얌코딩 유니티 방")
    pair(f,grab("room",16),grab("room",56),("쉬고 싶은 자리","다시 보고 싶은 고양이"))
    if s=="21":
        f.note("어느 쪽이 사라지면 다시 오고 싶은 마음이 줄어들까요?")
    return f


def render(scene,u,grab):
    i=round(u*length(scene))
    if scene in ("03","07","08","13","19"):
        return frame_games(scene,i,grab).im
    if scene in ("01","21","22"):
        return home(scene,i,grab).im
    if scene in ("16","17"):
        return count(scene,i).im
    real={"05":story,"09":fan,"10":place,"11":fireplace,"12":hallway,"14":furnish}
    if scene in real:
        return real[scene](i,grab).im
    return {"02":plot,"04":release,"06":read,"15":danger,"18":timing,"20":team}[scene](i).im
