"""GE08 · Match actual lane captures to a 60 fps clock. The mine is a teaching diagram."""
import json
from pathlib import Path

from PIL import Image
from early import Frame, M, G, Y, R, GRID, BG, WHITE, clamp

PLAN = json.loads(Path(__file__).with_name("edit-blueprint.json").read_text("utf-8"))
MIN = PLAN["minActionFrames"]
REFERENCE_SECONDS = {f"{j:02}":v for j,v in enumerate((16,21,17,21,19,20,21,29,25,17,23,22,21,10),1)}
CUE_FRAMES = {}
ICE = "#95ccff"
CREDIT = "Celeste    ·    UltraPita"
SOURCE = "Slime Rancher 2    ·    Marie Moonflower    ·    비공식 팬 해설   /   © Monomi Park LLC"


def audio_windows(scene):
    return []


def gate(s,n,fallback):
    cues = CUE_FRAMES.get(s,())
    return cues[n-1] if len(cues)>=n else round(REFERENCE_SECONDS[s]*60*fallback)


def step(s,i,*marks):
    return sum(i>=gate(s,k,t) for k,t in enumerate(marks,2))


def pic(f,img,x,y,w,h,box=None):
    if box:
        img=img.crop(box)
    f.im.paste(img.resize((w,h),Image.Resampling.BILINEAR),(x,y))


def live(img,game,lines,rate="1배속",slime=False):
    f=Frame("","")
    pic(f,img,0,0,1408,792)
    f.d.rectangle((1408,0,1920,822),fill=BG)
    f.text(1664,121,game,44,Y)
    f.text(1664,208,rate,39,M)
    for j,t in enumerate(lines):
        f.text(1664,372+85*j,t,46,G if j==0 else WHITE)
    f.text(960,844,SOURCE if slime else CREDIT,34,M)
    return f


def pair(grab,title,times,labels):
    f=Frame(title,"셀레스트    ·    정지 비교")
    for j,t in enumerate(times):
        x=84+924*j
        pic(f,grab("bridge",t),x,221,828,466)
        f.line(x,687,x+828,687,(G,Y)[j],6)
        f.text(x+414,752,labels[j],49,(G,Y)[j])
    f.text(960,846,CREDIT,32,M)
    return f


def bridge(s,i,grab):
    if s=="01":
        if i<480:
            return live(grab("bridge",49.5+i/60),"셀레스트",("발밑의 다리","어디까지","갈 수 있을까요?"))
        return pair(grab,"무엇이 우리를 쫓고 있었을까요?",(54,57.35),("아직 남은 길","사라진 발판"))
    if s=="05":
        if i<420:
            return live(grab("bridge",59+i/60),"셀레스트",("다리 끝에서","새가 있는 곳까지"))
        if i<600:
            return live(grab("bridge",64.15+(i-420)/120),"셀레스트",("오른쪽 위로","짧은 대시"),"0.5배속")
        return pair(grab,"발밑에서 긴장이 풀립니다",(64.6,65),("공중에서 한 번 더","발이 닿는 순간"))
    if i<288:
        return live(grab("bridge",79.8+i/60),"셀레스트",("다음 구간","가시 위의 발판"))
    return pair(grab,"뛸 수 있는 거리를 알게 되면",(64.6,81),("공중에서 얻은 단서","다음 발판까지의 틈"))


def turn(i):
    f=Frame("더 센 괴물 다음에는?","목표 찾기")
    k=step("02",i,.2,.43,.58,.80)
    for j,(x,label) in enumerate(((421,"좋은 무기"),(1495,"강한 괴물"))):
        c=(G,R)[j]
        f.text(x,594,label,56,c)
        if j==0:
            f.line(x-65,474,x+67,304,M,18)
            f.line(x-43,439,x+77,287,c,27)
            f.line(x-75,384,x+19,463,Y,17)
            f.dot(x-84,495,Y,19)
        else:
            f.d.polygon([(x-111,288),(x-45,331),(x+42,331),(x+111,288),(x+91,447),(x,500),(x-91,447)],fill=GRID,outline=R,width=8)
            for dx in (-42,42):
                f.dot(x+dx,399,R,13)
    if k>=1:
        f.arrow(650,330,1260,330,G)
        f.text(954,272,"어디에 쓰려고?",40,M)
    if k>=2:
        f.arrow(1260,470,650,470,R)
        f.text(954,532,"왜 싸우려고?",40,M)
    if k>=3:
        f.line(654,709,876,709,G,15)
        f.line(1052,709,1265,709,G,15)
        f.dot(786,670,WHITE,24)
        f.dot(1199,670,Y,21,True)
        f.note("건너편에 닿고 싶다면, 지금 무엇이 길을 막고 있나요?")
    return f


def lane(s,i,grab):
    slow=s=="04"
    title="물건을 얻어도 상대는 남아 있습니다" if slow and i>=480 else "같은 명령으로 빨간 물건에 다가가기"
    rate="정지 비교" if i>=480 else "0.5배속" if slow else "1배속"
    f=Frame(title,"유니티 실측   ·   "+rate)
    # Both sources have the same camera. The second trial starts exactly 720 frames later.
    frame=(228+min(i,479)//2) if slow else min(i,479)
    obtained=frame>=377
    box=(405,377,1515,710) if slow else (180,376,1740,766)
    w,h=(1000,300) if slow else (1200,300)
    x=707-w//2
    for j,(label,c) in enumerate((("계속 발사",R),("발사 멈춤",G))):
        y=168+j*320
        raw=grab("item",(frame+720*j)/60)
        pic(f,raw,x,y,w,h,box)
        f.line(x-9,y,x-9,y+h,c,8)
        f.text(1565,y+91,label,54,c)
        status=("아직 남음","획득")[j] if obtained else "접근 중"
        f.text(1565,y+195,status,46,WHITE if obtained else M)
        if i>=480 and j==0:
            px=x+int((960-box[0])*w/(box[2]-box[0]))
            py=y+int((585-box[1])*h/(box[3]-box[1]))
            f.dot(px,py,Y,49 if slow else 39,True)
    if not obtained:
        f.note("두 화면의 왼쪽 인물이 같은 물건에 접근합니다.")
    else:
        f.note("아래쪽은 약 6.3초에 획득했습니다.  오른쪽 상대는 그대로 서 있습니다.")
    return f


def quarters(i,grab):
    f=Frame("막힌 길에서 다음 길까지","셀레스트   ·   장면별 역할")
    labels=(("긴장","발밑이 무너짐",57.35,R),("해소","착지에 성공",65,G),("성장","대시를 익힘",64.6,Y),("진행","다음 길에 도전",81,ICE))
    marks=(gate("07",2,.16),gate("07",2,.16)+87,gate("07",3,.43),gate("07",4,.68))
    j=max(0,sum(i>=m for m in marks)-1)
    for n,(title,caption,t,c) in enumerate(labels):
        x=64+n*454
        pic(f,grab("bridge",t),x,305,426,240)
        f.text(x+213,233,title,52,c if n<=j else M)
        f.text(x+213,630,caption,44,WHITE if n<=j else M)
        f.line(x,544,x+426,544,c if n<=j else GRID,10)
        if n==j:
            f.d.rectangle((x-2,302,x+428,547),outline=c,width=7)
    f.text(960,756,("이대로 떨어질까?","건넜다!","공중에서도 움직일 수 있다.","이번에는 어디까지 갈 수 있을까?")[j],51,labels[j][3])
    f.text(960,846,CREDIT,32,M)
    return f


def spare(i):
    f=Frame("상대를 살려 두고 지나가려면","언더테일   ·   개념도")
    k=step("08",i,.17,.34,.54,.69,.85)
    f.text(318,282,"마주친 상대",48,M)
    f.dot(318,476,GRID,129,True)
    f.dot(318,505,Y,56)
    for x,y in ((244,455),(286,403),(350,403),(392,455)):
        f.dot(x,y,Y,22)
    if k>=1:
        f.arrow(482,472,735,472,G)
        f.text(982,250,"상대에게 맞는 행동",47,G)
        f.text(982,346,"개를 쓰다듬어 볼까?",44,WHITE if k>=2 else GRID)
        f.line(768,456,1186,456,GRID,5)
    if k>=3:
        f.text(982,545,"그동안 공격 피하기",46,R)
        for j in range(5):
            f.dot(803+90*j,636+(j%2)*52,R,14)
        f.dot(827+min(306,max(0,i-gate("08",4,.54))*1.3),600,WHITE,15)
    if k>=5:
        f.arrow(1245,472,1442,472,G)
        f.text(1640,425,"둘 다",48,WHITE)
        f.text(1640,518,"무사히",57,G)
    f.note("상대의 반응을 살피며 나도 살아서 지나가야 합니다." if k>=3 else "상대를 해치지 않고 만남을 끝낼 방법이 있을까요?")
    return f

def mine(s,i):
    repair=s=="12"
    f=Frame("마지막 광석을 캐고 싶은 이유" if repair else "무전기 너머에서 온 부탁","가상의 갱도   ·   기획 예시")
    k=step(s,i,.17,.36,.54,.78) if repair else step(s,i,.17,.36,.52,.69,.85)
    f.line(130,532,1330,532,M,14)
    f.line(1436,744,1810,744,M,14)
    for j in range(5):
        x=228+j*253
        f.line(x,559,x+95,646,GRID,12)
    if repair:
        f.line(1331,329,1331,756,GRID,14)
        f.line(1569,329,1569,724,GRID,14)
        f.text(1450,243,"수리 완료" if k>=4 else "멈춘 승강기",46,G if k>=4 else R)
        for n in range(3):
            x=367+n*172
            c=Y if k>=4 or n<2 or k<3 else GRID
            f.d.polygon([(x,365),(x+40,420),(x,476),(x-40,420)],fill=GRID,outline=c,width=6)
        f.text(550,253,("계속 캘 수 있는 광석","가득한 보관함","어디에 쓸까요?","승강기 부품  2 / 3","승강기 부품  3 / 3")[k],50,Y)
        if k>=3:
            f.arrow(865,432,1194,432,Y)
        y=530+int(201*clamp((i-gate(s,5,.78))/125))
        f.line(1330,y,1570,y,G if k>=4 else R,18)
        f.dot(1450,y-58,WHITE,33)
        f.text(1730,650,"아래층",41,M)
        if k>=4:
            f.note("광석 하나가 더 있으면 갈 수 있는 곳이 달라집니다.")
    else:
        q=clamp((i-gate(s,5,.69))/125)
        x=414+int(973*clamp((i-gate(s,5,.69)-96)/117))
        f.dot(x,348,Y,34)
        f.line(x,386,x,445,Y,14)
        for sign in (-1,1):
            f.line(x,445,x+28*sign,519,Y,12)
        f.line(x-41,402,x+41,402,Y,11)
        if k>=1:
            f.text(481,242,"물이 무릎까지 찼어" if k<4 else "탈출할 길이 열렸어요",49,Y if k<4 else G)
        if k in (2,3):
            f.arrow(830,270,996,363,G)
            f.text(1122,232,"수문 손잡이",47,G)
        h=int((1-q)*59)
        if h>0:
            f.d.rectangle((130,524-h,1037,524),fill="#285c78")
            f.line(130,524-h,1037,524-h,ICE,6)
        y=406-int(171*q)
        f.line(1041,y-5,1041,y+123,WHITE,15)
        f.dot(1041,y,Y if k>=3 else M,35,True)
        f.line(1041,y-34,1041,y+34,M,7)
        f.line(1007,y,1075,y,M,7)
        f.line(1330,532,1790,532,G,14)
        f.text(1592,398,"출구",49,G)
        if k>=4:
            f.note("물이 빠지고 친구가 밖으로 나옵니다.")
    return f


def cost(s,i,grab):
    if s=="10":
        if i<600:
            return live(grab("slime",11.5+i/60),"슬라임 랜처 2",("정제기","재료 보관") if i<366 else ("제작기","장비 확인"),slime=True)
        f=Frame("모은 재료는 어디에 쓸까요?","슬라임 랜처 2   ·   정지 비교")
        for j,(t,label) in enumerate(((14.7,"정제기   ·   보관 중인 재료"),(21.12,"제작기   ·   만들고 싶은 장비"))):
            x=91+917*j
            pic(f,grab("slime",t),x,208,819,461)
            f.text(x+409,739,label,46,(G,Y)[j])
        f.text(960,845,SOURCE,32,M)
        return f
    if i<222:
        return live(grab("slime",24.2+i/60),"슬라임 랜처 2",("장비의 가격","보유량과 비교"),slime=True)
    k=step("11",i,.19,.38,.61,.8)
    f=Frame("돈을 모아도 재료가 남습니다" if k>=2 else "지금 얼마가 모자랄까요?","녹화 당시 수치   ·   메뉴 확대")
    raw=grab("slime",27.84)
    pic(f,raw,105,219,936,526)
    f.d.rectangle((933,260,1008,302),outline=Y,width=6)
    f.d.rectangle((514,458,784,525),outline=G,width=6)
    f.text(1445,257,"제작 비용",43,M)
    f.text(1445,360,"450" if k==0 else "450  −  250  =  200",55,Y)
    if k>=1:
        f.text(1445,454,"지금 가진 돈  250",43,WHITE)
    if k>=2:
        pic(f,raw,1125,537,638,98,(846,502,1396,586))
        f.text(1445,719,"필요한 재료  0 / 10",48,G)
    f.text(960,845,SOURCE,32,M)
    return f


def choice(i):
    f=Frame("같은 풍경, 다른 건널목","가상 비교   ·   길 설계")
    k=step("13",i,.18,.42,.60,.77)
    for j,(x,c,label) in enumerate(((114,G,"천천히 감상하기"),(1034,Y,"대시로 건너기"))):
        for n,h in enumerate((190,253,119)):
            px=x+32+n*221
            f.d.polygon(((px,513),(px+158,513-h),(px+308,513)),fill="#1b3840" if n==1 else GRID)
        f.line(x,570,x+289,570,c,14)
        f.line(x+480 if j else x+289,570,x+749,570,c,14)
        f.text(x+375,241,label,50,c if k>=2+j else M)
        t0=gate("13",3+j,.42 if not j else .6)
        u=clamp((i-t0)/186)
        if j:
            f.arrow(x+285,498,x+474,415,Y,7)
        f.dot(x+54+640*u,527-(max(0,1-((u-.5)/.22)**2)*126 if j else 0),WHITE,21)
    f.note("어떤 순간을 만들고 싶을까요?" if k<3 else "처음으로 대시를 써서 살아남는 순간을 남깁니다.")
    return f


def recap(i,grab):
    f=Frame("적을 빼도 남길 것","한 번 더 정리")
    k=step("14",i,.35,.66)
    for j,(t,label) in enumerate(((57.35,"무엇이 막을까?"),(65,"어떻게 해결할까?"),(81,"이제 어디로 갈까?"))):
        x=85+595*j
        pic(f,grab("bridge",t),x,236,561,316)
        c=(R,G,Y)[j] if j<=k else M
        f.line(x,552,x+561,552,c,7)
        f.text(x+280,635,label,45,c)
    f.text(960,754,"긴장과 해소에서 성장과 진행까지",51,WHITE)
    f.text(960,846,CREDIT,32,M)
    return f


def render(scene,u,grab):
    n=round(REFERENCE_SECONDS[scene]*60)
    assert n>=MIN.get(scene,0)
    i=round(u*n)
    if scene in {"01","05","06"}:
        f=bridge(scene,i,grab)
    elif scene in {"03","04"}:
        f=lane(scene,i,grab)
    elif scene in {"09","12"}:
        f=mine(scene,i)
    elif scene in {"10","11"}:
        f=cost(scene,i,grab)
    elif scene=="07":
        f=quarters(i,grab)
    elif scene=="14":
        f=recap(i,grab)
    else:
        f={"02":turn,"08":spare,"13":choice}[scene](i)
    return f.im
