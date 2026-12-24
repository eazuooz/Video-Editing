"""GE02. Show a blocked route, the release, and the player’s next choice."""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE

BOARD = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text(encoding="utf-8"))
MIN_ACTION = BOARD["minActionFrames"]
REFERENCE_SECONDS = {f"{j:02}":s for j,s in enumerate((16,17,19,20,20,19,22,20,19,18,23,21,10),1)}
CUE_FRAMES = {}
BLUE = "#9BCBFF"
STONE = "#314342"


def audio_windows(scene):
    # Keep gameplay music out of the commentary and channel bed.
    return []


def cue(scene,k,frac):
    a = CUE_FRAMES.get(scene,())
    return a[k-1] if len(a)>=k else round(REFERENCE_SECONDS[scene]*60*frac)


def stage(scene,i,*fractions):
    return sum(i >= cue(scene,n,frac) for n,frac in enumerate(fractions,2))


def ease(u):
    u = max(0.,min(1.,u))
    return u*u*(3-2*u)


@lru_cache(maxsize=1)
def shot_log():
    data = BOARD["nativeDecision"]
    raw = Path(data["evidence"]).read_bytes()
    if sha256(raw).hexdigest() != data["evidenceSha256"]:
        raise ValueError("Unexpected choice capture")
    frames = []
    for n,line in enumerate(raw.decode("utf-8-sig").splitlines()[:961]):
        row = json.loads(line)
        v = row["state"]
        assert row["frame"] == n and v["episode"] == "DS13" and v["cut"] == "06"
        ball = next(o for o in v["objects"] if o["id"]=="chosenShot")
        frames.append((int(v["values"][1]),ball["position"]["x"] if ball["active"] else None))
    assert [frames[n][0] for n in (540,660,749,750,840)] == [0,2,2,1,1]
    assert [i for i,(_,x) in enumerate(frames) if x is not None] == list(range(840,960))
    return frames


def paste(f,src,x,y,w,h,crop=None):
    if crop:
        src = src.crop(crop)
    f.im.paste(src.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def strip(f,items,active):
    for j,s in enumerate(items):
        x = 353+j*607
        c = Y if j==active else M
        f.line(x-235,663,x+235,663,c,6)
        f.text(x,752,s,50,c)
        if j<2:
            f.arrow(x+264,751,x+343,751,G,7)


def trailer(i,grab,intro):
    again = max(84,cue("02",2,.2))
    if intro:
        t = 69.85+i/60
        rate = "1배속"
        question = ("양쪽에서","다가옵니다") if i<cue("01",2,.2) else ("마법을 쓴","바로 뒤는?")
    elif i<again:
        # Once at speed, then hold on the approaching enemy until the sentence about it starts.
        t = 18.77+(i/60 if i<84 else 0)
        rate = "1배속" if i<84 else "정지"
        question = ("앞을 막은","적 한 명")
    else:
        t = 18.77+(i-again)/120
        rate = "0.5배속"
        question = ("점프할까,","공격할까?")
    f = Frame("","")
    paste(f,grab("ghost",t),0,0,1440,810)
    if not intro and 84<=i<again:
        f.d.rectangle((1092,468,1300,660),outline=R,width=8)
    f.d.rectangle((1440,0,1920,850),fill=BG)
    f.text(1675,115,"돌아온 마계촌",48,Y)
    f.text(1675,214,rate,41,M)
    for j,s in enumerate(question):
        f.text(1675,421+j*84,s,49,WHITE)
    f.text(1675,705,"Capcom France",35,M)
    f.text(1675,766,"CC BY   ·   발췌",33,M)
    return f


def crowd(i,grab):
    if i < 330:
        return trailer(i,grab,True)
    f = Frame("같은 마법이라도","돌아온 마계촌   ·   전후 비교")
    for j,(t,s) in enumerate(((71.32,"양쪽에서 좁혀 오는 적"),(73.81,"개구리로 바뀐 뒤"))):
        x = 84+j*924
        paste(f,grab("ghost",t),x,182,828,466)
        f.text(x+414,712,s,43,(R,G)[j])
    f.arrow(924,424,995,424,Y,7)
    if i>=cue("01",4,.63):
        f.note("적이 하나뿐이어도 이렇게 시원했을까요?")
    return f


def single(i,grab):
    if i<max(84,cue("02",2,.2))+168:
        return trailer(i,grab,False)
    f = Frame("적 하나가 사라진 자리","돌아온 마계촌   ·   다른 장면")
    for j,t in enumerate((18.77,19.30,19.91)):
        x = 69+j*604
        paste(f,grab("ghost",t),x,241,572,322)
        if j!=1:
            f.d.rectangle((x+384,401,x+508,501),outline=R if not j else G,width=6)
    k = stage("02",i,.23,.57,.78)
    strip(f,("다가오는 적","명중","비어 있는 길"),max(0,k-1))
    return f


def gate(f,x,y,t):
    f.line(x,y-106,x,y+107,BG if t else STONE,16)
    v = round(66*t)
    f.line(x,y-108-v,x,y-10-v,R if not t else G,22)
    f.line(x,y+10+v,x,y+108+v,R if not t else G,22)


def paths(i):
    f = Frame("둘 다 도착했다면 뭐가 다를까?","가상 비교   ·   두 갈래 길")
    start = cue("03",3,.36)
    lift = cue("03",4,.6)
    release = ease((i-lift)/35)
    for j,(label,y,c) in enumerate((("열린 길",290,BLUE),("막혔던 길",590,G))):
        f.text(104,y,label,50,c,"l")
        f.line(427,y,1730,y,GRID,16)
        f.dot(1730,y,WHITE,28,True)
        x = (427+round(1260*ease(i/max(90,start))) if not j else
             427+round(480*ease((i-start)/max(50,lift-start)))+round(780*ease((i-lift-20)/69)))
        if j:
            gate(f,1016,y,release)
        f.line(427,y,x,y,c,9)
        f.dot(x,y,c,28)
    if i>=start:
        f.text(1194,440,"길이 열렸다!" if release else "지나갈 수 있을까?",49,Y)
    if i>=cue("03",5,.82):
        f.note("긴장과 이완   ·   잠시 망설인 뒤, 막혔던 길을 통과합니다.")
    return f


def obstacles(i):
    f = Frame("앞을 막는 방법은 여러 가지","예시   ·   진행을 멈추게 하는 것")
    active = stage("04",i,.16,.34,.56,.81)
    opened = ease((i-cue("04",5,.81))/40)
    for j,(label,task) in enumerate((("다가오는 적","피할까, 잡을까?"),("끊긴 발판","어디서 뛸까?"),("잠긴 문","어떤 순서일까?"))):
        x = 348+j*610
        c = Y if j==active-1 or (j==2 and active>=3) else M
        f.text(x,261,label,53,c)
        f.text(x,712,task,45,c)
        if j!=1:
            f.line(x-224,565,x+223,565,GRID,12)
        if not j:
            f.dot(x-128,527,G,30)
            f.d.polygon(((x+45,559),(x+98,459),(x+150,559)),fill=R)
            f.arrow(x+142,413,x+26,413,R,6)
        elif j==1:
            f.line(x-228,563,x-78,563,WHITE,12)
            f.line(x+78,563,x+228,563,WHITE,12)
            f.d.arc((x-149,390,x+149,673),185,355,fill=BLUE,width=6)
            f.dot(x-142,522,G,26)
        else:
            for a in range(2):
                f.dot(x-142+a*123,488,G if active==4 else BLUE,43,True)
                f.text(x-142+a*123,487,str(a+1),36)
            f.line(x+130,565,x+130,363,GRID,9)
            f.line(x+130,554-176*opened,x+130,365,R if not opened else G,28)
    if opened:
        f.note("순서를 찾는 순간, 지나갈 수 있는 길이 생깁니다.")
    return f


def crossing(grab,t):
    # The native room load flashes solid black, white, then black for 16 frames.
    # Keep the original duration and dissolve only across that room transition.
    n = round(t*60)
    if 4628<n<4666:
        return Image.blend(grab("kirby",4628/60),grab("kirby",4666/60),ease((n-4628)/38))
    return grab("kirby",t)


def tower(i,grab):
    t = max(66.3,4628/60-cue("05",5,.72)/60)+i/60
    if t<78.5:
        f = Frame("","")
        paste(f,crossing(grab,t),0,0,960,864)
        f.d.rectangle((960,0,1920,884),fill=BG)
        f.text(1440,96,"별의 커비",58,Y)
        f.text(1440,175,"캐슬 로로로   ·   1배속",39,M)
        if i<cue("05",2,.17):
            f.text(1440,430,"성벽을 따라",57,WHITE)
            f.text(1440,524,"위로 올라갑니다",57,G)
        elif t<75.4:
            paste(f,grab("kirby",73),1125,247,630,305,(439,145,1069,450))
            f.d.rectangle((1156,275,1294,426),outline=R,width=8)
            f.text(1440,627,"포탄이 날아오는 길",51,WHITE)
        else:
            paste(f,grab("kirby",76.63),1125,247,630,305,(507,90,1137,395))
            f.d.rectangle((1454,300,1588,532),outline=G,width=8)
            f.text(1440,627,"위쪽에 보이는 문",51,G)
        if i>=cue("05",2,.17):
            f.text(1440,715,"확대 정지 화면",34,M)
        f.text(1440,817,"LongplayArchive  /  Terua",34,M)
    else:
        f = before_after(grab,"포탄을 피해 올라온 곳")
    return f


def before_after(grab,title):
    f = Frame(title,"별의 커비   ·   문 앞과 다음 방")
    for j,(t,s) in enumerate(((76.63,"출입문 앞"),(78.2,"다음 방"))):
        x = 228+j*904
        paste(f,grab("kirby",t),x,171,560,504)
        f.text(x+280,743,s,49,(Y,G)[j])
    f.arrow(837,431,1082,431,G,9)
    f.text(960,845,"LongplayArchive  /  Terua",31,M)
    return f


def through(i,grab):
    if i>=min(480,cue("06",4,.56)):
        return before_after(grab,"다음 방으로 가는 것도 보상입니다")
    f = Frame("","")
    enter = max(0,cue("06",2,.17)-76)
    paste(f,crossing(grab,4628/60+((i-enter)//2)/60),0,0,960,864)
    f.d.rectangle((960,0,1920,880),fill=BG)
    f.text(1437,113,"문을 지나는 순간",58,Y)
    f.text(1437,218,"별의 커비   ·   0.5배속",39,M)
    if i<cue("06",3,.31):
        f.text(1437,418,"포탄을 보던 눈이",57,WHITE)
        f.text(1437,524,"어디로 옮겨 가나요?",57,G)
    else:
        paste(f,grab("kirby",73),1125,300,630,305,(439,145,1069,450))
        f.d.rectangle((1156,328,1294,479),outline=M,width=8)
        f.text(1440,680,"방금 지나온 포탄",51,G)
    f.text(1437,809,"LongplayArchive  /  Terua",34,M)
    return f


def towers(i):
    f = Frame("더 높은 성벽이 기다린다면","가상 설계   ·   다음 도전")
    step = stage("07",i,.2,.38,.61,.81)
    f.line(129,702,1782,702,M,7)
    for x,y,k in ((338,438,"첫 성벽"),(1573,292,"두 번째 성벽")):
        f.d.rectangle((x-117,y,x+117,700),fill=STONE)
        for dx in (-117,-26,65):
            f.d.rectangle((x+dx,y-41,x+dx+52,y),fill=STONE)
        f.text(x,y-100,k,45,M)
        f.d.rectangle((x-40,599,x+40,696),fill=BG)
    for j,(s,c) in enumerate((("경험치로 성장",BLUE),("새 기술 습득",G),("돈을 모아 방패 구입",Y))):
        y=318+j*132
        if step>=(2 if j<2 else 3):
            f.text(951,y,s,47,c)
            f.line(704,y+51,1198,y+51,c,5)
    if step:
        f.arrow(495,702,1405,702,G,8)
    f.note("첫 성벽에서 무엇을 얻으면 다음에 도움이 될까요?")
    return f

def menu(f,grab,n):
    paste(f,grab("choice",n/60),81,240,1060,530,(974,336,1834,766))
    cursor,_ = shot_log()[n]
    return 287+round(88.7*cursor)


def ask(i,grab):
    f = Frame("무엇을 챙겨서 올라갈까요?","유니티   ·   선택 전의 가정")
    menu(f,grab,540)
    step = stage("08",i,.15,.34,.56,.82)
    if step<2:
        f.text(1485,399,"네 가지 후보",53,Y)
        f.text(1485,523,"한 번의 선택",51,WHITE)
        f.note("화면의 노란 표시는 처음 놓인 커서입니다.")
    else:
        low = step==2
        f.text(1487,317,"체력이 적다면?" if low else "멀리 있는 적이 문제라면?",43,M)
        f.text(1487,472,"회복" if low else "빠른 탄",72,G if low else Y)
        y = 466 if low else 377
        f.d.rounded_rectangle((479,y-39,754,y+39),radius=8,outline=G if low else Y,width=6)
        f.note("체력과 적의 거리를 달리 가정해 고른 후보입니다.")
    return f


def choose(i,grab):
    if i>=900:
        return pair(grab,"선택과 실행을 나란히 보세요")
    k = (i>=cue("09",3,.44))+(i>=cue("09",4,.53))
    n = 660+i%300
    f = Frame(("어떤 줄을 골랐나요?","노란 표시의 이동","공은 언제 출발할까요?")[k],f"유니티   ·   1배속   {i//300+1} / 3")
    y = menu(f,grab,n)
    if k==1:
        f.arrow(263,y,189,y,Y,7)
    row,x = shot_log()[n]
    if k==2 and x is not None:
        at = 244+round(585*(x-1.5)/5)
        f.line(242,705,at,705,G,6)
        f.dot(at,705,G,10)
    f.text(1479,285,"커서가 있는 줄",40,M)
    f.text(1479,400,"회복" if row==2 else "빠른 탄",63,Y)
    f.line(1198,517,1768,517)
    f.text(1479,634,"선택 중" if n<840 else "발사",52,G)
    f.note("후보에 커서를 올린 뒤, 고른 동작이 실행됩니다.")
    return f


def pair(grab,title):
    f = Frame(title,"유니티   ·   두 시점")
    for j,(n,s) in enumerate(((770,"빠른 탄 선택"),(900,"발사한 뒤"))):
        x = 89+922*j
        paste(f,grab("choice",n/60),x,228,820,410,(974,336,1834,766))
        f.text(x+410,716,s,48,(Y,G)[j])
    f.arrow(927,451,992,451,Y,6)
    return f


def reason(i,grab):
    if i<min(240,max(120,cue("10",2,.24))):
        f = Frame("고른 탄이 나가는 순간","유니티   ·   0.5배속")
        n = 840+i//2
        menu(f,grab,n)
        f.text(1481,369,"회복 대신",46,M)
        f.text(1481,485,"빠른 탄 선택",60,Y)
        at = 1263+round(451*(shot_log()[n][1]-1.5)/5)
        f.line(1263,619,1714,619,GRID,8)
        f.line(1263,619,at,619,G,8)
        f.dot(at,619,G,13)
        f.note("선택한 탄의 이동 거리")
        return f
    f = Frame("매번 같은 것만 고르게 된다면?","가상 질문   ·   다음 테스트")
    menu(f,grab,770)
    f.text(1481,310,"앞으로도",46,M)
    f.text(1481,413,"빠른 탄만?",62,Y)
    if i>=cue("10",4,.74):
        f.line(1214,516,1754,516)
        f.text(1481,627,"회복이 필요한 때는?",45,G)
        f.d.rounded_rectangle((479,427,754,505),radius=8,outline=G,width=6)
    f.note("선택지가 몇 개인지 세고 나서, 고를 이유도 찾아보세요.")
    return f


def magic(i,grab):
    f = Frame("그 마법을 쓰기 전에는","돌아온 마계촌   ·   습득 과정은 도식")
    step = stage("11",i,.15,.39,.55,.73)
    for j,(s,c) in enumerate((("빛나는 벌레 수집",Y),("나무에 돌려주기",G),("마법과 기술 습득",BLUE))):
        x = 351+j*609
        f.text(x,241,s,46,c if step>=1+(j==2) else M)
        if j<2:
            f.arrow(x+221,241,x+378,241,G,7)
    for j,(t,label) in enumerate(((71.32,"포위"),(72.4,"마법"),(73.81,"달라진 상황"))):
        x = 68+j*604
        paste(f,grab("ghost",t),x,343,573,322)
        f.text(x+287,736,label,44,Y if step>=3 else M)
    f.text(960,845,"Capcom France   ·   CC BY   /   발췌",32,M)
    return f


def polyline(f,points,fraction,color):
    lengths = [abs(a-c)+abs(b-d) for (a,b),(c,d) in zip(points,points[1:])]
    rest = sum(lengths)*fraction
    for ((a,b),(c,d),length) in zip(points,points[1:],lengths):
        u = min(1.,rest/length)
        x,y = round(a+(c-a)*u),round(b+(d-b)*u)
        f.line(a,b,x,y,color,10)
        rest -= length
        if rest<=0:
            break
    f.dot(x,y,color,18)


def shortcut(i):
    f = Frame("보상은 지름길일 수도 있습니다","성벽을 위에서 본 가상 지도")
    a,b,c = cue("12",2,.2),cue("12",3,.4),cue("12",4,.59)
    f.d.rectangle((835,396,1090,719),fill=STONE)
    for j in range(4):
        f.line(835,440+j*75,1090,440+j*75,GRID,4)
    f.text(264,693,"바깥",44,M)
    f.text(1650,693,"안쪽",44,M)
    f.text(957,277,"첫 번째 길",40,Y)
    polyline(f,[(264,592),(264,335),(1650,335),(1650,592)],ease((i-a)/max(60,b-a)),Y)
    opened = ease((i-b)/36)
    f.d.rectangle((829,587-52*opened,1097,595+52*opened),fill=BG if opened else R)
    if opened:
        f.text(960,480,"빗장 해제",41,G)
    if i>=c:
        polyline(f,[(1650,592),(264,592)],ease((i-c)/88),G)
        f.note("앞으로는 안쪽에서도 곧장 돌아올 수 있어요.")
    return f


def recap(i,grab):
    f = Frame("내 게임에서 찾을 세 순간","한 번 더 정리")
    for j,(k,t,crop) in enumerate((("kirby",73,(367,119,1119,612)),("kirby",76.63,(359,79,1111,572)),("choice",14.5,(977,316,1729,809)))):
        x = 79+j*606
        paste(f,grab(k,t),x,224,550,361,crop)
    active = min(2,stage("13",i,.17,.41,.83))
    strip(f,("긴장한 순간","문을 통과할 때","다음에 쓸 수단"),active)
    f.text(960,856,"별의 커비   ·   LongplayArchive / Terua      |      얌얌코딩 유니티 시연",32,M)
    return f


def render(scene,u,grab):
    n = round(REFERENCE_SECONDS[scene]*60)
    if n<MIN_ACTION.get(scene,0):
        raise ValueError((scene,n,MIN_ACTION[scene]))
    i = round(u*n)
    cuts = {"01":crowd,"02":single,"05":tower,"06":through,"08":ask,"09":choose,
            "10":reason,"11":magic,"13":recap}
    if scene in cuts:
        return cuts[scene](i,grab).im
    return {"03":paths,"04":obstacles,"07":towers,"12":shortcut}[scene](i).im
